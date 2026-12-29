#!/usr/bin/env python3
"""La documentation du médecin est-elle à jour (`check`) et complète (`couverture`) ? (task-631)

    python Tools/aide/aide.py check                       toutes les fiches, sur les branches d'intégration
    python Tools/aide/aide.py check --task task-640       ce que la task rend périmé, ou ajoute sans fiche
    python Tools/aide/aide.py couverture [--domaine D] [--detail] [--strict] [--json]
    python Tools/aide/aide.py inventaire --cherche MOT    où une fonction apparaît dans les applications
    python Tools/aide/aide.py sans-scenario               les actions qu'aucun test e2e ne nomme

Sorties : 0 rien à redire, 1 fiche à mettre à jour (ou manque, avec `--strict`), 2 erreur d'outil. Une source
introuvable est une erreur d'outil, jamais un feu vert. L'outil lit les dépôts ; il n'y écrit rien.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from fnmatch import fnmatchcase
from functools import cached_property
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fiches import Corpus, Sheet, read_sheet  # noqa: E402
from inventaire import App, Element, server_messages  # noqa: E402
from lecture import HOLE, ToolError, clean, fold, git, read_source, strings_of  # noqa: E402

HERE = Path(__file__).resolve().parent
API, WEB, MOBILE = 'api-mail', 'web', 'mobile'
APPS = (WEB, MOBILE)
REPOS = {API: 'Api/Mail', WEB: 'Client/Angular', MOBILE: 'Client/Mobile'}
INTEGRATION = {API: 'origin/develop', WEB: 'origin/feature/nova-mss-weda-integration', MOBILE: 'origin/develop'}
CODE = {WEB: 'front/libs/mss/src', MOBILE: 'src/app'}
HOST = 'front/apps/weda2/src/app'  # weda2 embarque la messagerie web : ses gabarits disent par où l'on y entre
E2E = {WEB: 'front/e2e/mss-e2e', MOBILE: 'e2e'}
REQUIRED = ('action', 'reglage', 'erreur')  # les titres et états sont relevés pour la recherche, pas exigés


# ---------------------------------------------------------------- ce que l'on lit

class State:
    """Les fiches, le catalogue et les deux applications, chacun à un commit (ou dans l'arbre de travail : None)."""

    def __init__(self, workspace: Path, refs: dict[str, str | None]):
        self.workspace, self.refs = workspace, refs

    def files(self, key: str, prefix: str, suffixes: tuple[str, ...]) -> dict[str, str]:
        return read_source(self.workspace / REPOS[key], self.refs[key], prefix, suffixes)

    @cached_property
    def sheets(self) -> list[Sheet]:
        return [read_sheet(path, text) for path, text in sorted(self.files(API, 'docs/aide', ('.md',)).items())
                if not path.lower().endswith('readme.md')]

    @cached_property
    def scenarios(self) -> dict[str, int]:
        text = next(iter(self.files(API, 'e2e/scenarios.yml', ('.yml',)).values()))
        try:
            found = {s['id']: int(s['version']) for s in yaml.safe_load(text)['scenarios']}
        except (yaml.YAMLError, KeyError, TypeError, ValueError) as error:
            raise ToolError(f'catalogue e2e illisible : {error}') from error
        if not found:
            raise ToolError('catalogue e2e vide')
        return found

    @cached_property
    def _server(self) -> dict[str, str]:
        return self.files(API, 'src', ('.cs',))

    @cached_property
    def _apps(self) -> dict[str, App]:
        host = ''.join(self.files(WEB, HOST, ('.html',)).values())
        return {a: App(a, CODE[a], self.files(a, CODE[a], ('.ts', '.html')), host if a == WEB else '') for a in APPS}

    @cached_property
    def corpora(self) -> dict[str, Corpus]:
        server = {clean(s.text) for code in self._server.values() for s in strings_of(code, csharp=True)}
        return {a: Corpus(app.corpus() | server) for a, app in self._apps.items()}

    @cached_property
    def elements(self) -> list[Element]:
        found = []
        for name, app in self._apps.items():
            elements = app.inventory().elements
            if not elements:
                raise ToolError(f'{name} : aucune action relevée, le lecteur de gabarits est périmé')
            found += elements
        return found + server_messages(self._server, 'src')


# ---------------------------------------------------------------- ce que la forge déclare

@dataclass
class Rules:
    domains: dict[str, list[str]]
    sheets: dict[str, list[str]]
    excluded: list[dict[str, str]]
    excluded_scenarios: dict[str, str]

    @classmethod
    def read(cls, path: Path) -> 'Rules':
        try:
            raw = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError) as error:
            raise ToolError(f'{path.name} illisible : {error}') from error
        rules = cls(raw['domaines'], raw['fiches'], raw['ecartes'], raw['scenarios_ecartes'])
        for entry in rules.excluded:
            if not str(entry.get('raison', '')).strip():
                raise ToolError(f'{path.name} : élément écarté sans raison ({entry.get("composant", "*")} / {entry.get("libelle", "*")})')
            if not {'composant', 'libelle'} & entry.keys():
                raise ToolError(f'{path.name} : une mise à l\'écart nomme un composant ou un libellé')
        for scenario, reason in rules.excluded_scenarios.items():
            if not str(reason).strip():
                raise ToolError(f'{path.name} : scénario écarté sans raison ({scenario})')
        return rules

    def domain_of(self, name: str) -> str:
        return next((d for d, globs in self.domains.items() if any(fnmatchcase(name, g) for g in globs)), 'À classer')

    def exclusion(self, element: Element) -> str | None:
        for entry in self.excluded:
            if (entry.get('app', element.app) == element.app and entry.get('nature', element.kind) == element.kind
                    and fnmatchcase(element.component, entry.get('composant', '*'))
                    and ('libelle' not in entry or fnmatchcase(fold(element.shown()), fold(entry['libelle'])))):
                return entry['raison']
        return None

    def sheets_for(self, component: str) -> set[str]:
        return {s for s, globs in self.sheets.items() if any(fnmatchcase(component, g) for g in globs)}


# ---------------------------------------------------------------- périmé (R2)

@dataclass(frozen=True)
class Stale:
    sheet: str
    what: str
    line: int = field(default=0, compare=False)

    def __str__(self) -> str:
        return f'{self.sheet}.md{f" ligne {self.line}" if self.line else ""} : {self.what}'


def stale(state: State) -> list[Stale]:
    found = []
    for sheet in state.sheets:
        for scenario, read_at in sheet.scenarios.items():
            now = state.scenarios.get(scenario)
            if now is None:
                found.append(Stale(sheet.name, f'le scénario {scenario} n\'existe plus au catalogue'))
            elif now != read_at:
                found.append(Stale(sheet.name, f'le scénario {scenario} est en version {now}, la fiche a été écrite pour la version {read_at}'))
        for cited in sheet.citations:
            for app in cited.apps:
                if not state.corpora[app].has(cited.text):
                    found.append(Stale(sheet.name, f'« {cited.text} » n\'existe pas sur le {app}', cited.line))
    return list(dict.fromkeys(found))


# ---------------------------------------------------------------- le contrôle d'une task (R3, R4)

def task_refs(workspace: Path, task: str) -> tuple[dict[str, str | None], dict[str, str | None]]:
    """(avant, après). Un dépôt hors de la branche de la task se lit sur sa branche d'intégration, des deux côtés."""
    number = re.fullmatch(r'(?:task-)?(\d+)', task)
    if not number:
        raise ToolError(f'task attendue sous la forme task-NNN, reçu « {task} »')
    before: dict[str, str | None] = {}
    after: dict[str, str | None] = {}
    for key, path in REPOS.items():
        repo = workspace / path
        branch = git(repo, 'rev-parse', '--abbrev-ref', 'HEAD').decode().strip()
        if re.match(rf'(?:feat|fix|chore)/(?:hpf-)?task-{number.group(1)}-', branch):
            before[key] = git(repo, 'merge-base', 'HEAD', INTEGRATION[key]).decode().strip()
            after[key] = None
        else:
            before[key] = after[key] = INTEGRATION[key]
    if None not in after.values():
        raise ToolError(f'aucun dépôt (api-mail, web, mobile) n\'est sur une branche de task-{number.group(1)}')
    return before, after


@dataclass
class Verdict:
    refused: list[str]
    older: list[str]
    news: list[str]


def check_task(before: State, after: State, rules: Rules) -> Verdict:
    known, now = set(stale(before)), stale(after)
    refused = [str(s) for s in now if s not in known]
    older = [str(s) for s in now if s in known]
    covered = {i for s in after.sheets for i in s.scenarios}
    for scenario, version in sorted(after.scenarios.items()):
        if scenario in covered or scenario in rules.excluded_scenarios:
            continue
        if scenario not in before.scenarios:
            refused.append(f'le scénario ajouté {scenario} n\'est dans aucune fiche, et n\'est pas écarté avec une raison')
        elif before.scenarios[scenario] != version:
            older.append(f'le scénario {scenario} change de version et n\'avait déjà aucune fiche')
    had = {(e.kind, e.key) for e in before.elements}
    news = [f'{e.app} · {e.component} · {e.kind} « {e.shown()} »' for e in after.elements
            if e.kind in REQUIRED and (e.kind, e.key) not in had]
    return Verdict(refused, older, news)


# ---------------------------------------------------------------- complète (R1)

@dataclass(frozen=True)
class Item:
    domain: str
    kind: str
    app: str
    where: str
    label: str
    status: str  # couvert, écarté, manquant
    reason: str = ''


def coverage(state: State, rules: Rules) -> list[Item]:
    items = []
    screens: dict[tuple[str, str], set[str]] = {}
    for element in state.elements:
        if element.kind not in REQUIRED:
            continue
        mapped = rules.sheets_for(element.component)
        # Un message d'erreur s'explique dans n'importe quelle fiche de l'application ; le reste, dans celle de son écran.
        read = [s for s in state.sheets if element.app in s.apps and (element.kind == 'erreur' or s.name in mapped)]
        reason = rules.exclusion(element) or ''
        status = 'couvert' if any(s.explains(name) for s in read for name in element.names) else 'écarté' if reason else 'manquant'
        items.append(Item(rules.domain_of(element.component), element.kind, element.app, element.component, element.shown(), status, reason))
        if not element.component.startswith('serveur/') and element.kind != 'erreur':
            screens.setdefault((element.app, element.component), set()).add(status)
    for (app, component), found in screens.items():
        status = next(s for s in ('couvert', 'manquant', 'écarté') if s in found)
        items.append(Item(rules.domain_of(component), 'ecran', app, component, component.rsplit('/', 1)[-1], status))
    covered = {i for s in state.sheets for i in s.scenarios}
    for scenario in state.scenarios:
        reason = rules.excluded_scenarios.get(scenario, '')
        items.append(Item(rules.domain_of(scenario), 'scenario', '-', scenario, scenario,
                          'couvert' if scenario in covered else 'écarté' if reason else 'manquant', reason))
    return items


KINDS = {'ecran': 'écrans', 'action': 'actions', 'reglage': 'réglages', 'erreur': 'messages d\'erreur', 'scenario': 'scénarios e2e'}


def coverage_report(items: list[Item], stale_count: int, detail: bool) -> str:
    def row(name: str, chosen: list[Item]) -> str:
        count = Counter(i.status for i in chosen)
        return f'| {name} | {count["couvert"]} | {count["écarté"]} | {count["manquant"]} |'
    head = '| {} | couverts | écartés | manquants |\n|---|---|---|---|'
    lines = [f'Fiches périmées : {stale_count}', '', head.format('Domaine')]
    domains = sorted({i.domain for i in items})
    lines += [row(d, [i for i in items if i.domain == d]) for d in domains] + [row('**Total**', items)]
    lines += ['', head.format('Nature')] + [row(label, [i for i in items if i.kind == k]) for k, label in KINDS.items()]
    if detail:
        for domain in domains:
            missing = [i for i in items if i.domain == domain and i.status == 'manquant' and i.kind != 'ecran']
            if missing:
                lines += ['', f'## {domain} — {len(missing)} manquants']
                lines += [f'- {i.kind} · {i.app} · {i.where} · « {i.label} »' if i.kind != 'scenario' else f'- scénario {i.label}' for i in missing]
    return '\n'.join(lines)


# ---------------------------------------------------------------- le filet e2e

def without_scenario(state: State) -> list[Element]:
    """Les actions et réglages qu'aucun test e2e de leur application ne nomme, ni par identifiant, ni par libellé."""
    found = []
    for app in APPS:
        tests = '\n'.join(state.files(app, E2E[app], ('.ts',)).values())
        folded = fold(tests)
        for element in state.elements:
            if element.app != app or element.kind not in ('action', 'reglage'):
                continue
            test_id = element.test_id.split(HOLE)[0]
            if len(test_id) > 3 and test_id in tests:
                continue
            if any(len(part) > 2 and part in folded for n in element.names for part in [fold(max(n.split(HOLE), key=len))]):
                continue
            found.append(element)
    return found


# ---------------------------------------------------------------- commande

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--workspace', type=Path, default=HERE.parents[1], help='dossier qui contient Api/, Client/ (défaut : ce plan de contrôle)')
    parser.add_argument('--regles', type=Path, default=HERE / 'couverture.json')
    parser.add_argument('--ref', action='append', default=[], metavar='DEPOT=REF', help='lire api-mail, web ou mobile à ce commit')
    commands = parser.add_subparsers(dest='command', required=True)
    one = commands.add_parser('check')
    one.add_argument('--task', help='limiter le refus à ce que cette task rend périmé ou ajoute')
    one = commands.add_parser('couverture')
    one.add_argument('--domaine')
    one.add_argument('--detail', action='store_true', help='lister chaque manque')
    one.add_argument('--strict', action='store_true', help='1 s\'il reste un manque')
    one.add_argument('--json', action='store_true')
    one = commands.add_parser('inventaire')
    one.add_argument('--cherche', required=True)
    commands.add_parser('sans-scenario')
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    try:
        return run(args)
    except ToolError as error:
        print(f'ERREUR D\'OUTIL — {error}', file=sys.stderr)
        return 2


def run(args: argparse.Namespace) -> int:
    rules = Rules.read(args.regles)
    refs: dict[str, str | None] = dict(INTEGRATION)
    for pair in args.ref:
        key, _, ref = pair.partition('=')
        if key not in refs or not ref:
            raise ToolError(f'--ref attend api-mail=…, web=… ou mobile=…, reçu « {pair} »')
        refs[key] = ref
    if args.command == 'check' and args.task:
        before, after = (State(args.workspace, r) for r in task_refs(args.workspace, args.task))
        return print_task(check_task(before, after, rules))
    state = State(args.workspace, refs)
    if args.command == 'check':
        found = stale(state)
        print('\n'.join(map(str, found)) or f'{len(state.sheets)} fiches à jour.')
        return 1 if found else 0
    if args.command == 'inventaire':
        wanted = fold(args.cherche)
        hits = [e for e in state.elements if any(wanted in fold(t) for t in (*e.names, e.component, e.test_id))]
        print('\n'.join(f'{e.app} · {e.component} · {e.kind} · « {e.shown()} »' for e in hits) or 'introuvable')
        return 0 if hits else 1
    if args.command == 'sans-scenario':
        for element in without_scenario(state):
            print(f'{rules.domain_of(element.component)} · {element.app} · {element.component} · « {element.shown()} »')
        return 0
    items, outdated = coverage(state, rules), len(stale(state))
    for name in rules.sheets.keys() - {s.name for s in state.sheets}:
        print(f'avertissement : {name} est déclarée dans {args.regles.name}, sans fiche', file=sys.stderr)
    for name in {s.name for s in state.sheets} - rules.sheets.keys():
        print(f'avertissement : la fiche {name} ne déclare aucun écran dans {args.regles.name}', file=sys.stderr)
    if args.domaine:
        if args.domaine not in rules.domains:
            raise ToolError(f'domaine inconnu ; attendus : {", ".join(rules.domains)}')
        items = [i for i in items if i.domain == args.domaine]
    missing = sum(i.status == 'manquant' for i in items)
    if args.json:
        count = Counter(i.status for i in items)
        print(json.dumps({'perimees': outdated, 'couverts': count['couvert'], 'ecartes': count['écarté'], 'manquants': missing}))
    else:
        print(coverage_report(items, outdated, args.detail))
    return 1 if args.strict and missing else 0


def print_task(verdict: Verdict) -> int:
    for title, lines in (('REFUS — à corriger dans cette task', verdict.refused), ('Déjà en retard avant la task (non bloquant)', verdict.older),
                         ('Nouveau à l\'écran : la fiche en parle-t-elle ? (à juger)', verdict.news)):
        if lines:
            print(f'{title} :')
            print('\n'.join(f'- {line}' for line in lines))
    if not verdict.refused:
        print('Aide : aucune fiche rendue périmée par cette task.')
    return 1 if verdict.refused else 0


if __name__ == '__main__':
    sys.exit(main())
