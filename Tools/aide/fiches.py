"""Les fiches d'aide : leur en-tête, et les libellés qu'elles citent, chacun rattaché à l'application qui le montre."""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cached_property
from pathlib import PurePosixPath

import yaml

from lecture import HOLE, ToolError, clean, fixed_part, fold, pattern_of

QUOTE = re.compile(r'«\s*(.+?)\s*»', re.S)
MARK = re.compile(r'\b(web|mobile)\b', re.I)


@dataclass(frozen=True)
class Citation:
    text: str
    apps: tuple[str, ...]  # une seule application si la phrase la nomme, sinon toutes celles de la fiche
    line: int


@dataclass(frozen=True)
class Sheet:
    name: str
    title: str
    apps: tuple[str, ...]
    scenarios: dict[str, int]
    citations: tuple[Citation, ...]
    body: str = ''

    def explains(self, label: str) -> bool:
        """La fiche parle-t-elle de cet élément ? Entre guillemets ou non : « civilité, prénom, nom » en explique trois.

        Constate qu'un sujet est abordé, pas qu'il l'est bien : cela, la relecture seule le dit.
        """
        text = self._folded
        pieces = [p for p in (re.sub(r'^\W+|\W+$', '', fold(part)) for part in label.split(HOLE)) if len(p) > 2]
        if pieces and all(re.search(rf'(?<!\w){re.escape(p)}(?!\w)', text) for p in pieces):
            return True
        # Un libellé suivi de sa description à l'écran : la fiche cite le libellé seul.
        return any(' ' in q and fold(label).startswith(q + ' ') for q in (fold(c.text) for c in self.citations))

    @cached_property
    def _folded(self) -> str:
        return fold(self.body)


def read_sheet(path: str, text: str) -> Sheet:
    name = PurePosixPath(path).stem
    parts = re.split(r'^---\n', text, maxsplit=2, flags=re.M)
    if len(parts) != 3 or parts[0]:
        raise ToolError(f'fiche {name} : en-tête absent')
    try:
        head = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as error:
        raise ToolError(f'fiche {name} : en-tête illisible ({error})') from error
    apps = tuple(head.get('applications') or ())
    if not apps or set(apps) - {'web', 'mobile'}:
        raise ToolError(f'fiche {name} : applications attend « web », « mobile », ou les deux')
    scenarios = head.get('scenarios') or {}
    if not all(isinstance(v, int) for v in scenarios.values()):
        raise ToolError(f'fiche {name} : une version de scénario est un nombre entier')
    offset = parts[1].count('\n') + 2
    return Sheet(name, str(head.get('titre', '')), apps, dict(scenarios), tuple(citations(parts[2], apps, offset)), parts[2])


def citations(body: str, apps: tuple[str, ...], offset: int = 0):
    section: str | None = None
    intro: str | None = None  # « … sur le mobile : », puis une liste
    for number, line in enumerate(body.split('\n'), offset + 1):
        if line.startswith('#'):
            named = {m.lower() for m in MARK.findall(line)}
            section = named.pop() if len(named) == 1 else None
        in_list = bool(re.match(r'\s*(?:[-*]|\d+\.)\s', line))
        if line.strip() and not in_list and not line.startswith(' '):
            intro = _last_mark(line) if line.rstrip().endswith(':') else None
        for quote in QUOTE.finditer(line):
            app = _app_of(line, quote) or intro or section
            yield Citation(clean(quote.group(1)), (app,) if app in apps else apps, number)


def _app_of(line: str, quote: re.Match[str]) -> str | None:
    """L'application que la phrase nomme pour ce libellé."""
    after = re.match(r'[^«».;:]{0,40}?\b(?:sur|du) le? ?(web|mobile)\b', line[quote.end():], re.I)
    if after and not re.search(r'\bcomme\b|\bet\b', after.group(0)):
        return after.group(1).lower()
    return _last_mark(line[:quote.start()])


def _last_mark(text: str) -> str | None:
    """La dernière application nommée par la phrase en cours ; aucune si elle nomme les deux."""
    before = QUOTE.sub(lambda m: ' ' * len(m.group(0)), text)
    sentence = re.split(r'(?<=[.!?])\s+(?=[A-ZÀ-Ý])', before)
    if re.search(r'\bweb (?:comme|et) (?:sur )?le mobile', sentence[-1], re.I):
        return None
    for part in reversed(sentence):
        opened = part.rfind('(') > part.rfind(')')
        text = part if opened else re.sub(r'\([^()]*\)', '', part)
        marks = MARK.findall(text)
        if marks:
            return marks[-1].lower()
    return None


class Corpus:
    """Les textes d'une application, interrogeables par un libellé cité."""

    def __init__(self, texts: set[str]):
        self.fixed = {fold(t) for t in texts if HOLE not in t}
        self.joined = '\n'.join(sorted(fold(t).replace(HOLE, '\n') for t in texts))
        self.composed = [(pattern_of(t), len(fixed_part(t))) for t in texts if HOLE in t]

    def has(self, label: str) -> bool:
        wanted = fold(label)
        if wanted in self.fixed:
            return True
        if re.search(rf'(?<!\w){re.escape(wanted)}(?!\w)', self.joined):
            return True
        # Un texte surtout calculé (« … de … ») correspondrait à tout : ses parties fixes doivent porter le libellé.
        letters = len(fixed_part(wanted))
        return any(fixed * 5 >= letters * 3 and p.fullmatch(wanted) for p, fixed in self.composed)
