"""L'inventaire : chaque action, réglage et message d'erreur que le médecin rencontre, sur le web et sur le mobile.

Relevé dans le code, jamais dans une liste écrite à la main : une fonction ajoutée demain y entre seule. Un composant que
rien n'affiche (ni route, ni gabarit affiché, ni ouverture par le code) est écarté et compté à part.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from lecture import (FIELDS, HOLE, Literal, Node, branches, clean, expression_texts, fold, is_label, nodes_of,
                     parse_template, strings_of, visible_texts, NAMES)

ERROR = re.compile(r"impossible|échec|échou|indisponible|\bn'(?:a|ont|est|était) pas|\bne (?:peut|peuvent|répond\w*) pas|erreur|expiré|"
                   r"refus|introuvable|invalide|réessay|\binterrompu|\bincorrect|\binterdit|\bne sont pas\b|\bdéjà\b|\bobligatoire", re.I)
SILENT = re.compile(r'(?:\bnew \w*Error|\bconsole\.\w+|\blogger?\.\w+|\bLog\w*|\bwarn|\bdebug)\s*\(\s*(?:\w+,\s*)*\$?@?$|[=!]==?\s*$|'
                    r'\bcase\s*$|\bimport\b.*$|\bfrom\s*$|selector:\s*$', re.S)
TS_ACTION = re.compile(r'\b(?:text|label|libelle|placeholder|confirmLabel|cancelLabel|actionLabel|ariaLabel|actionText|okText|cancelText)\s*:\s*'
                       r'(?:[^,;{}\n]*\?\s*|[^,;{}\n]*:\s*)?$')
TS_STATE = re.compile(r'\[\w+\.\w+\]\s*:\s*$|\breturn\s*$')  # table d'états, ou état rendu par une fonction
TS_CONFIRM = re.compile(r'\b(?:header|title|question)\s*:\s*(?:[^,;{}\n]*[?:]\s*)?$|\bconfirm\w*\(\s*$')


@dataclass(frozen=True)
class Element:
    app: str
    kind: str  # action, reglage, information, erreur
    component: str
    label: str
    others: tuple[str, ...] = ()  # autres noms du même élément (nom accessible, infobulle)
    test_id: str = ''

    @property
    def key(self) -> str:
        return f'{self.app}|{self.component}|{self.label or "#" + self.test_id}'

    @property
    def names(self) -> tuple[str, ...]:
        return tuple(n for n in (self.label, *self.others) if n)

    def shown(self) -> str:
        return self.label.replace(HOLE, '…') if self.label else f'(sans libellé lisible : {self.test_id or "?"})'


@dataclass
class Inventory:
    app: str
    elements: list[Element] = field(default_factory=list)
    unreachable: list[str] = field(default_factory=list)


def component_name(path: str, prefix: str) -> str:
    rel = PurePosixPath(path).relative_to(prefix)
    return re.sub(r'\.(?:component|page|service|util|utils|model|store|ts|html)', '', str(rel))


class App:
    def __init__(self, app: str, prefix: str, files: dict[str, str], host: str = ''):
        self.app, self.prefix, self.host = app, prefix, host  # host : gabarits de l'application qui embarque la messagerie
        self.ts = {p: t for p, t in files.items() if p.endswith('.ts') and not re.search(r'\.(spec|stories|mock)\.ts$|/testing/|/mocks?/', p)}
        self.html = {p: t for p, t in files.items() if p.endswith('.html')}
        self.strings = {p: strings_of(t) for p, t in self.ts.items()}
        self.consts = self._constants()
        self.templates = self._templates()

    def _constants(self) -> dict[str, list[str]]:
        found: dict[str, list[str]] = {}
        for path, code in self.ts.items():
            for match in re.finditer(r'^(?:export )?(?:const (\w+)[^=\n]*=|(?:async )?function (\w+))', code, re.M):
                end = re.compile(r'^(?=\S)(?![\])}])', re.M).search(code, match.end() + 1)
                stop = end.start() if end else len(code)
                texts = [s.text for s in self.strings[path] if match.end() <= s.start < stop and self._shown(s)]
                if texts and len(texts) <= 30:
                    found.setdefault(match.group(1) or match.group(2), texts)
        return found

    def _templates(self) -> dict[str, tuple[str, str]]:
        """Fichier TS du composant -> (nom affiché, gabarit)."""
        out = {}
        for path, code in self.ts.items():
            if '@Component(' not in code:
                continue
            url = re.search(r"templateUrl:\s*['\"`](?:\./)?([^'\"`]+)", code)
            if url:
                target = str(PurePosixPath(path).parent / url.group(1))
                out[path] = (component_name(target, self.prefix), self.html.get(target, ''))
            else:
                inline = next((s.text for s in self.strings[path] if re.search(r'\btemplate:\s*$', s.before)), '')
                out[path] = (component_name(path, self.prefix), inline)
        return out

    def resolver(self, path: str):
        code, literals = self.ts[path], self.strings[path]

        def resolve(name: str, depth: int = 0) -> list[str]:
            if name in self.consts:
                return self.consts[name]
            texts: list[str] = []
            for match in re.finditer(rf'^[ \t]+(?:(?:public|protected|private|readonly|static|get|async)\s+)*{re.escape(name)}\s*(?:[=(:<]|$)',
                                     code, re.M):
                indent = re.match(r'[ \t]+', match.group(0)).group(0)
                end = re.compile(rf'^{indent}(?=[\w@/])|^\S', re.M).search(code, match.end())
                stop = end.start() if end else len(code)
                texts += [s.text for s in literals if match.start() <= s.start < stop and self._shown(s)]
                if depth < 2:
                    for called in set(re.findall(r'\bthis\.(\w+)|\b([A-Z][A-Z_\d]{3,})\b|\b([a-z]\w+)\(', code[match.end():stop])):
                        other = next(filter(None, called))
                        if other in self.consts or called[0]:
                            texts += resolve(other, depth + 1) if other != name else []
            return list(dict.fromkeys(texts))[:20]
        return resolve

    @staticmethod
    def _shown(literal: Literal) -> bool:
        text = literal.text
        return (is_label(text) and not SILENT.search(literal.before)
                and bool(re.search(r"[A-ZÀ-Ý]|[à-ÿ]| ", text)) and not re.match(r'^[\w./:-]*$', text.lstrip()) or bool(re.match(r'^[A-ZÀ-Ý][a-zà-ÿ]+$', text)))

    def reachable(self) -> set[str]:
        """Les composants que l'application affiche : routes et ouvertures par le code, puis gabarits, de proche en proche."""
        classes, selectors = {}, {}
        for path in self.templates:
            for name in re.findall(r'export (?:default )?class (\w+)', self.ts[path]):
                classes[name] = path
            selector = re.search(r"@Component\(.*?selector:\s*['\"`]([^'\"`]+)", self.ts[path], re.S)
            for one in (selector.group(1).split(',') if selector else []):
                selectors.setdefault(re.sub(r'[\[\]]', '', one.strip()).lower(), []).append(path)
        opened: dict[str, set[str]] = {}
        for path, code in self.ts.items():
            body = re.sub(r'^import\b.*?;?$|\bimports:\s*\[.*?\]|\bdeclarations:\s*\[.*?\]|\bexports:\s*\[.*?\]', '', code, flags=re.M | re.S) \
                if '@NgModule' in code else re.sub(r'\bimports:\s*\[.*?\]', '', re.sub(r'^import\s[^;]*?from\s*[^\n]+$', '', code, flags=re.M | re.S), flags=re.S)
            opened[path] = {classes[c] for c in re.findall(r'\b(?:component|bootstrap)\s*:\s*\[?\s*(\w+)|\bm\.(\w+)|\.(?:open|create|createComponent)\w*(?:<[^>]*>)?\(\s*(\w+)', body)
                            for c in c if c in classes and classes[c] != path}
        seen: set[str] = set()
        todo = [p for source, targets in opened.items() if source not in self.templates for p in targets]
        todo += [p for tag in self._tags(self.host) for p in selectors.get(tag, [])]
        while todo:
            path = todo.pop()
            if path in seen:
                continue
            seen.add(path)
            todo += [p for tag in self._tags(self.templates[path][1]) for p in selectors.get(tag, [])]
            todo += opened[path]
        return seen

    @staticmethod
    def _tags(template: str) -> set[str]:
        return {tag.lower() for tag in re.findall(r'<([a-zA-Z][\w-]*)', template)}

    def inventory(self) -> Inventory:
        shown = self.reachable()
        result = Inventory(self.app)
        result.unreachable = sorted(self.templates[p][0] for p in self.templates if p not in shown)
        found: dict[tuple, Element] = {}

        def keep(element: Element) -> None:
            known = found.get((element.kind, element.key))
            if known is None or len(element.others) > len(known.others):
                found[(element.kind, element.key)] = element

        for path in shown:
            name, template = self.templates[path]
            for element in self._template_elements(name, template, self.resolver(path)):
                keep(element)
        for path, literals in self.strings.items():
            if path in self.templates and path not in shown:
                continue
            for element in self._code_elements(component_name(path, self.prefix), literals):
                keep(element)
        result.elements = sorted(found.values(), key=lambda e: (e.component, e.kind, e.label))
        return result

    def _kind(self, component: str) -> str:
        return 'reglage' if re.search(r'(^|/)settings/', component) else 'action'

    def _template_elements(self, component: str, template: str, resolve):
        root = parse_template(template)
        for node in nodes_of(root):
            if not node.interactive:
                continue
            texts = [t for b in branches(node.own_text()) for t in visible_texts(b, resolve)]
            names = list(texts)
            for attr in NAMES:
                if attr in node.attrs:
                    names += [t for t in visible_texts(node.attrs[attr], resolve)]
                if f'[{attr}]' in node.attrs:
                    names += [clean(t) for t in expression_texts(node.attrs[f'[{attr}]'], resolve)]
            if not names and node.tag in FIELDS:
                names = self._field_label(node, resolve)
            names = [n for n in dict.fromkeys(names) if is_label(n)]
            if not names and '(click)' in node.attrs and node.tag in {'div', 'span', 'section', 'li', 'ul', 'form', 'ds-card'}:
                continue  # fond de fenêtre, arrêt de propagation : rien à lire pour le médecin
            if node.tag == 'ion-item' and any(k.tag in FIELDS for k in nodes_of(node)):
                continue  # le réglage qu'elle contient porte déjà son libellé
            alternatives = texts or names[:1]
            for label in (alternatives or ['']):
                yield Element(self.app, self._kind(component), component, label, tuple(n for n in names if n != label and n not in texts), node.test_id)
        for node in [root, *nodes_of(root)]:
            if node.interactive:
                continue
            if self._is_information(node):
                for label in {t for b in branches(node.own_text()) for t in visible_texts(b, resolve)}:
                    if len(label) <= 80 and not self._is_message(label):
                        yield Element(self.app, 'information', component, label, (), node.test_id)
            for label in [t for a in ('title', 'label', 'aria-label') for t in visible_texts(node.attrs.get(a, ''))]:
                if len(label) <= 80:
                    yield Element(self.app, 'information', component, label, (), node.test_id)
            direct = ''.join(p if isinstance(p, str) else HOLE if p.tag in {'strong', 'b', 'em', 'span'} else '\x01' for p in node.parts)
            for piece in direct.split('\x01'):
                for branch in branches(piece):
                    for text in visible_texts(branch):
                        if self._is_message(text):
                            yield Element(self.app, 'erreur', component, text)

    @staticmethod
    def _is_information(node: Node) -> bool:
        """Titre, badge ou état : ce que l'écran dit sans qu'on y touche (« Espace utilisé », « non distribué »)."""
        if re.fullmatch(r'h[1-6]|ds-card-title|ion-title|ion-badge|ion-card-title|legend|summary|dt', node.tag):
            return True
        named = node.attrs.get('class', '') + ' ' + node.attrs.get('data-testid', '')
        return bool(re.search(r'title|badge|chip|status|state|delivery|score|label|heading|legend', named))

    @staticmethod
    def _field_label(node: Node, resolve) -> list[str]:
        walk = node
        for _ in range(3):
            walk = walk.parent
            if walk is None or walk.tag == '#':
                break
            texts = [t for b in branches(walk.own_text()) for t in visible_texts(b, resolve)]
            if texts:
                return texts[:1]
        return []

    @staticmethod
    def _is_message(text: str) -> bool:
        words = re.findall(r"[^\W\d_]{2,}", text)
        return ' ' in text and len(words) >= 3 and bool(ERROR.search(text)) and bool(re.match(r'[A-ZÀ-Ý«\x00]', text))

    def _code_elements(self, component: str, literals: list[Literal]):
        for literal in literals:
            if SILENT.search(literal.before) or not is_label(literal.text) or '<' in literal.text:
                continue
            text = clean(literal.text)
            if TS_ACTION.search(literal.before) and re.match(r'[A-ZÀ-Ý«+\x00]', text):
                yield Element(self.app, self._kind(component), component, text)
            elif self._is_message(text):
                yield Element(self.app, 'erreur', component, text)
            elif TS_STATE.search(literal.before) and len(text) <= 60 and App._shown(literal):
                yield Element(self.app, 'information', component, text)
            elif TS_CONFIRM.search(literal.before) and text.endswith('?'):
                yield Element(self.app, self._kind(component), component, text)

    def corpus(self) -> set[str]:
        """Tous les textes de l'application, pour savoir si un libellé cité existe encore."""
        texts: set[str] = set()
        for path, (_, template) in self.templates.items():
            root = parse_template(template)
            for node in [root, *nodes_of(root)]:
                texts.update(t for b in branches(node.own_text()) for t in visible_texts(b))
                direct = ''.join(p if isinstance(p, str) else '\x01' for p in node.parts)
                texts.update(t for b in branches(direct.replace('\x01', '}')) for t in visible_texts(b))
                for name, value in node.attrs.items():
                    texts.update(clean(s.text) for s in strings_of(value))
                    if not re.match(r'[\[(*]', name):
                        texts.update(visible_texts(value))
                for part in node.parts:
                    if isinstance(part, str):
                        texts.update(clean(s.text) for i in re.findall(r'\{\{(.*?)\}\}', part, re.S) for s in strings_of(i))
        for path, literals in self.strings.items():
            texts.update(clean(s.text) for s in literals)
        return {t for t in texts if is_label(t)}


def server_messages(files: dict[str, str], prefix: str) -> list[Element]:
    """Les messages que le serveur rend au médecin (`detail` d'un `ProblemDetails`), affichés par les deux clients."""
    found = {}
    for path, code in files.items():
        for literal in strings_of(code, csharp=True):
            text = clean(literal.text)
            if SILENT.search(literal.before) or not App._is_message(text) or not re.search(r'[à-ÿ]|\b(?:le|la|les|un|une|de)\b', text):
                continue
            if not SERVER_CONTEXT.search(literal.before):
                continue
            component = 'serveur/' + PurePosixPath(path).stem
            for app in ('web', 'mobile'):
                found[(app, component, text)] = Element(app, 'erreur', component, text)
    return list(found.values())


SERVER_CONTEXT = re.compile(r'(?:Exception\(|[Dd]etail\s*[:=]|[Tt]itle\s*[:=]|Problem\w*\(|const string \w+\s*=|=>|\?|:)\s*(?:\w+,\s*)*[$@]*$')
