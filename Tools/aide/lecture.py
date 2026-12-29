"""Lire l'application : ce que le médecin voit et peut faire, relevé dans le code des clients.

Trois lectures, sans dépendance hors PyYAML :

- `Source` : les fichiers d'un dépôt, à un commit donné ou dans l'arbre de travail ;
- `strings_of` : les chaînes d'un fichier TypeScript ou C#, hors commentaires ;
- `Template` : les éléments interactifs et les textes d'un gabarit Angular.

Un morceau calculé à l'affichage (nombre, nom) devient `HOLE`. Un libellé qui en contient se compare par ses parties
fixes : « Hors norme · 3 » correspond à « Hors norme · {{ n }} ».
"""
from __future__ import annotations

import html
import io
import re
import subprocess
import tarfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

HOLE = '\x00'


class ToolError(Exception):
    """Une source introuvable ou illisible. Jamais un feu vert (code 2)."""


# ---------------------------------------------------------------- dépôts

def git(repo: Path, *args: str) -> bytes:
    done = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, check=False)
    if done.returncode:
        raise ToolError(f'{repo} : git {" ".join(args[:3])} — {done.stderr.decode("utf-8", "replace").strip()}')
    return done.stdout


def read_source(repo: Path, ref: str | None, prefix: str, suffixes: tuple[str, ...]) -> dict[str, str]:
    """Les fichiers de `prefix`, au commit `ref`, ou dans l'arbre de travail si `ref` est nul."""
    files: dict[str, str] = {}
    if ref is None:
        listed = git(repo, 'ls-files', '-co', '--exclude-standard', '-z', '--', prefix).decode('utf-8').split('\0')
        for name in filter(None, listed):
            path = repo / name
            if name.endswith(suffixes) and path.is_file():
                files[name] = path.read_bytes().decode('utf-8-sig', 'replace').replace('\r\n', '\n')
    else:
        with tarfile.open(fileobj=io.BytesIO(git(repo, 'archive', '--format=tar', ref, '--', prefix))) as tar:
            for entry in tar:
                if entry.isfile() and entry.name.endswith(suffixes):
                    raw = tar.extractfile(entry).read()
                    files[entry.name] = raw.decode('utf-8-sig', 'replace').replace('\r\n', '\n')
    if not files:
        raise ToolError(f'{repo} : aucun fichier lu sous « {prefix} » ({ref or "arbre de travail"})')
    return files


# ---------------------------------------------------------------- textes

def clean(text: str) -> str:
    """Texte tel que le médecin le lit : entités décodées, espaces simples, apostrophes et points de suspension unifiés."""
    text = unicodedata.normalize('NFC', html.unescape(text)).replace('’', "'").replace('…', '...')
    return re.sub(r'\s+', ' ', text).strip()


def fold(text: str) -> str:
    """Forme de comparaison : sans casse, sans ponctuation finale."""
    return clean(text).casefold().rstrip(' .:?!').strip()


def fixed_part(text: str) -> str:
    return re.sub(r'[\W\d_\x00]+', '', text)


def is_label(text: str) -> bool:
    """Un libellé porte au moins deux lettres hors des parties calculées."""
    return len(fixed_part(text)) >= 2


def pattern_of(text: str) -> re.Pattern[str]:
    return re.compile('.*?'.join(re.escape(part) for part in fold(text).split(HOLE)))


# ---------------------------------------------------------------- TypeScript et C#

@dataclass(frozen=True)
class Literal:
    text: str
    start: int
    before: str  # les 80 caractères de code qui précèdent, pour savoir à quoi sert la chaîne


def strings_of(code: str, csharp: bool = False) -> list[Literal]:
    """Les chaînes du code, commentaires et expressions régulières exclus. `${x}` et `{x}` (C#) deviennent HOLE."""
    found: list[Literal] = []
    i, n = 0, len(code)
    while i < n:
        two = code[i:i + 2]
        if two == '//':
            i = code.find('\n', i)
            if i < 0:
                break
        elif two == '/*':
            end = code.find('*/', i + 2)
            i = n if end < 0 else end + 2
        elif code[i] == '/' and not csharp and re.search(r'(?:[(,=:\[!&|?{};+]|\breturn|^)\s*$', code[max(0, i - 20):i]):
            i = _skip_regex(code, i)
        elif code[i] in '"\'`' and not (csharp and code[i] != '"'):
            text, end = _read_string(code, i, csharp)
            found.append(Literal(text, i, code[max(0, i - 80):i]))
            i = end
        elif csharp and code[i] == "'":
            i += 4 if code[i + 1:i + 2] == '\\' else 3
        else:
            i += 1
    return found


def _skip_regex(code: str, i: int) -> int:
    in_class, j = False, i + 1
    while j < len(code) and code[j] != '\n':
        if code[j] == '\\':
            j += 1
        elif code[j] == '[':
            in_class = True
        elif code[j] == ']':
            in_class = False
        elif code[j] == '/' and not in_class:
            return j + 1
        j += 1
    return i + 1


def _read_string(code: str, i: int, csharp: bool) -> tuple[str, int]:
    quote, j, out = code[i], i + 1, []
    if csharp and code.startswith('"""', i):
        end = code.find('"""', i + 3)
        return code[i + 3:end], (len(code) if end < 0 else end + 3)
    prefix = code[max(0, i - 2):i]
    verbatim, interpolated = csharp and '@' in prefix, (csharp and '$' in prefix) or quote == '`'
    while j < len(code):
        char = code[j]
        if char == quote:
            if verbatim and code[j + 1:j + 2] == quote:
                j += 1
            else:
                return ''.join(out), j + 1
        elif char == '\\' and not verbatim:
            j += 1
            if code[j:j + 1] == 'u' and re.match(r'[0-9a-fA-F]{4}', code[j + 1:j + 5]):
                out.append(chr(int(code[j + 1:j + 5], 16)))
                j += 5
                continue
            char = {'n': '\n', 't': ' ', '\n': ''}.get(code[j:j + 1], code[j:j + 1])
        elif interpolated and (code.startswith('${', j) if not csharp else char == '{' and code[j + 1:j + 2] != '{'):
            j = _skip_braces(code, code.index('{', j))
            out.append(HOLE)
            continue
        elif char == '\n' and quote != '`' and not verbatim:
            return ''.join(out), j  # chaîne non fermée : on repart à la ligne
        out.append(char)
        j += 1
    return ''.join(out), j


def _skip_braces(code: str, i: int) -> int:
    depth, j = 0, i
    while j < len(code):
        if code[j] in '"\'`':
            _, j = _read_string(code, j, False)
            continue
        depth += {'{': 1, '}': -1}.get(code[j], 0)
        j += 1
        if depth == 0:
            return j
    return j


# ---------------------------------------------------------------- gabarits Angular

VOID = {'input', 'br', 'img', 'hr', 'meta', 'link', 'source', 'col', 'wbr'}
CONTROLS = {
    'button', 'a', 'input', 'select', 'textarea', 'ds-button', 'ds-button-icon', 'ds-input', 'ds-input-date', 'ds-select',
    'ds-checkbox', 'ds-toggle', 'ds-radio-button', 'ds-menu-item', 'ion-button', 'ion-segment-button', 'ion-input',
    'ion-toggle', 'ion-checkbox', 'ion-radio', 'ion-select', 'ion-select-option', 'ion-searchbar', 'ion-textarea',
    'ion-item-option', 'ion-tab-button', 'ion-back-button', 'ion-fab-button',
}
FIELDS = {'input', 'select', 'textarea', 'ds-input', 'ds-input-date', 'ds-select', 'ion-input', 'ion-toggle', 'ion-checkbox',
          'ion-radio', 'ion-select', 'ion-searchbar', 'ion-textarea'}
NAMES = ('label', 'arialabel', 'aria-label', 'attr.aria-label', 'title', 'attr.title', 'placeholder', 'message')
TAG = re.compile(r"""<(/?)([a-zA-Z][\w-]*)((?:"[^"]*"|'[^']*'|[^'">])*)>""")
ATTR = re.compile(r"""([^\s=/"'>]+)(?:\s*=\s*("[^"]*"|'[^']*'))?""")
FLOW = re.compile(r'@(?:if|else if|for|switch|case|defer|placeholder|loading|error)\s*(?=\()|@(?:else|empty|default|defer|placeholder|loading|error)\s*\{'
                  r'|@let\b[^;]*;')


@dataclass
class Node:
    tag: str
    attrs: dict[str, str]
    parent: 'Node | None' = None
    parts: list = field(default_factory=list)  # str ou Node

    def own_text(self) -> str:
        """Le texte de l'élément, sans celui des contrôles qu'il contient."""
        return ''.join(p if isinstance(p, str) else ('' if p.interactive else ' ' + p.own_text() + ' ') for p in self.parts)

    @property
    def interactive(self) -> bool:
        return self.tag in CONTROLS or '(click)' in self.attrs

    @property
    def test_id(self) -> str:
        for name in ('data-testid', '[attr.data-testid]', 'id', '[id]'):
            value = self.attrs.get(name)
            if value:
                literal = re.search(r"['`]([^'`$]+)", value) if name.startswith('[') else None
                return literal.group(1) if literal else value if not name.startswith('[') else ''
        return ''


def parse_template(source: str) -> Node:
    source = re.sub(r'<!--.*?-->', '', source, flags=re.S)
    root = Node('#', {})
    node, at = root, 0
    for match in TAG.finditer(source):
        node.parts.append(source[at:match.start()])
        at = match.end()
        closing, tag, raw = match.groups()
        tag = tag.lower()
        if closing:
            walk = node
            while walk is not root and walk.tag != tag:
                walk = walk.parent
            if walk is not root:
                node = walk.parent
            continue
        attrs = {name.lower(): (value or '""')[1:-1] for name, value in ATTR.findall(raw)}
        child = Node(tag, attrs, node)
        node.parts.append(child)
        if tag not in VOID and not raw.rstrip().endswith('/'):
            node = child
    node.parts.append(source[at:])
    return root


def nodes_of(node: Node):
    for part in node.parts:
        if isinstance(part, Node):
            yield part
            yield from nodes_of(part)


def expression_texts(expression: str, resolve=None) -> list[str]:
    """Les textes possibles d'une expression de gabarit : ses chaînes, ou celles du membre qu'elle appelle."""
    values = [part for part in re.split(r'\?\?|\|\||[?:]', _hide_strings(expression)[0])]
    literals = [lit.text for lit in strings_of(expression) if not re.search(r'[=!]==?\s*$|\bcase\s*$|\(\s*$|\|\s*\w+\s*:\s*$', lit.before)]
    texts = [text for text in literals if is_label(text)]
    if resolve:
        for name in {m for value in values for m in re.findall(r'([A-Za-z_]\w*)\s*(?:\(|$|\.|\))', value.strip())}:
            texts += resolve(name)
    return texts


def _hide_strings(expression: str) -> tuple[str, list[str]]:
    hidden = [lit for lit in strings_of(expression)]
    for lit in reversed(hidden):
        _, end = _read_string(expression, lit.start, False)
        expression = expression[:lit.start] + ' ' + expression[end:]
    return expression, [lit.text for lit in hidden]


def visible_texts(raw: str, resolve=None) -> list[str]:
    """Les textes affichés par un fragment : un par variante (`@if` / `@else`, ou `{{ a ? 'X' : 'Y' }}`)."""
    variants = ['']
    for piece in _split_flow(raw):
        choices = [HOLE]
        if piece.startswith('{{'):
            choices = [t for t in expression_texts(piece[2:-2], resolve)] or [HOLE]
        else:
            choices = [piece]
        variants = [v + c for v in variants[:12] for c in choices[:12]]
    seen = dict.fromkeys(clean(v) for v in variants)
    return [v for v in seen if is_label(v)]


def _split_flow(raw: str) -> list[str]:
    return [p for p in re.split(r'(\{\{.*?\}\})', raw, flags=re.S) if p]


def branches(raw: str) -> list[str]:
    """Découpe un texte à ses blocs `@if (…) { … } @else { … }` : chaque branche est un texte affiché à part."""
    out, buffer, i = [], '', 0
    while i < len(raw):
        if raw.startswith('{{', i):
            end = raw.find('}}', i)
            end = len(raw) if end < 0 else end + 2
            buffer += raw[i:end]
            i = end
            continue
        flow = FLOW.match(raw, i)
        if flow:
            i = flow.end()
            if raw[i:i + 1] == '(':
                i = _skip_parens(raw, i)
                i += len(raw[i:]) - len(raw[i:].lstrip())
                i += raw[i:i + 1] == '{'
            out.append(buffer)
            buffer = ''
            continue
        if raw[i] == '}':
            out.append(buffer)
            buffer = ''
        else:
            buffer += raw[i]
        i += 1
    out.append(buffer)
    return [b for b in out if b.strip()]


def _skip_parens(raw: str, i: int) -> int:
    depth = 0
    while i < len(raw):
        if raw[i] in '"\'`':
            _, i = _read_string(raw, i, False)
            continue
        depth += {'(': 1, ')': -1}.get(raw[i], 0)
        i += 1
        if depth == 0:
            return i
    return i
