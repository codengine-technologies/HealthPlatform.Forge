#!/usr/bin/env python3
"""Épreuve de règles métier (/epreuve) : des règles vérifiées sur des milliers de cas générés.

    epreuve.py prepare {périmètre} [--refaire]            copie jetable d'api-mail, kit et graphe du code
    epreuve.py carte   {périmètre} --cible Classe[.Méthode] …   portes d'entrée et tests, lus dans le graphe
    epreuve.py run     {périmètre} --projet NOM --filtre CLASSE [--graines 3] [--secondes 40] [--sabotage R1]
    epreuve.py check   {périmètre} --dossier Docs/audits/epreuves/{campagne}
    epreuve.py clean   {périmètre}

Tout se passe dans la copie : le clone d'api-mail n'est ni modifié ni basculé (un `git fetch` seulement).
Codes : 0 fait ; 1 contrôle refusé ou sabotage non vu ; 2 erreur d'outil ; 4 graphify absent (repli : Serena ou grep).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / 'audit'), str(HERE.parent / 'contre-analyse')]
from audit import SENSITIVE  # noqa: E402
from gate import matrix  # noqa: E402

MARK = '.forge-epreuve'
SLUG = re.compile(r'^[a-z0-9][a-z0-9-]{1,50}$')
RULE_ROW = re.compile(r'^\|\s*(R\d+)\s*\|(.+)\|\s*$', re.M)
STATUSES = ('validée', 'écrite', 'proposée')
FINDING = re.compile(r'^### (E\d+) — (.+)$', re.M)
FIELD = re.compile(r'^- \*\*([^*]+)\*\* : (.+)$', re.M)
FIELDS = ('Règle', 'Verdict', 'Site', 'Cause', 'Effet pour le médecin', 'Gravité', 'Fréquence', 'Issue', 'Rejeu')
VERDICTS = ('défaut', 'question', 'voulu', 'déjà connu', 'règle trop stricte')


class ToolError(Exception):
    pass


def copy_dir(name: str) -> Path:
    if not SLUG.match(name):
        raise ToolError(f'périmètre invalide : {name}')
    return Path(tempfile.gettempdir()) / 'forge-epreuves' / name


def repo(name: str) -> Path:
    path = copy_dir(name) / 'api-mail'
    if not (path.parent / MARK).is_file():
        raise ToolError(f'aucune copie pour « {name} » : lancer prepare')
    return path


def git(path: Path, *args: str) -> str:
    r = subprocess.run(['git', '-C', str(path), *args], capture_output=True, text=True, encoding='utf-8')
    if r.returncode:
        raise ToolError(f'git {args[0]} : {r.stderr.strip()[:300]}')
    return r.stdout


def remove(path: Path) -> None:
    """N'efface qu'un dossier créé par l'outil. Les objets git sont en lecture seule sous Windows."""
    if not path.exists():
        return
    if not (path / MARK).is_file():
        raise ToolError(f'{path} ne porte pas la marque {MARK} : non effacé')

    def writable(func, target, _):
        os.chmod(target, stat.S_IWRITE)
        func(target)
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=writable)
    else:
        shutil.rmtree(path, onerror=writable)


# ---------------------------------------------------------------- prepare

def prepare(args) -> int:
    base = copy_dir(args.perimetre)
    if base.exists():
        if not args.refaire:
            print(f'copie déjà prête : {base} (--refaire pour repartir de zéro)')
            return 0
        remove(base)
    source = Path(args.source).resolve()
    git(source, 'fetch', '-q', 'origin', 'develop')
    sha = git(source, 'rev-parse', args.ref).strip()
    base.mkdir(parents=True)
    (base / MARK).write_text(sha, encoding='utf-8')
    clone = base / 'api-mail'
    try:
        # --shared : rien à copier ; les liens physiques de --local échouent entre deux disques.
        subprocess.run(['git', 'clone', '-q', '--shared', '--no-checkout', str(source), str(clone)], check=True)
        git(clone, 'checkout', '-q', '--detach', sha)
        git(clone, 'remote', 'remove', 'origin')
    except (ToolError, subprocess.CalledProcessError):
        remove(base)  # une copie à moitié faite passerait pour « déjà prête »
        raise
    print(f'copie : {clone}\nrévision : {sha}')
    if not shutil.which('graphify'):
        print('graphify absent : carte indisponible, repli sur Serena ou git grep', file=sys.stderr)
        return 4
    with (base / 'graphe.log').open('w', encoding='utf-8') as log:
        code = subprocess.run(['graphify', 'update', '.', '--no-cluster'], cwd=clone, stdout=log, stderr=log).returncode
    if code or not (clone / 'graphify-out/graph.json').is_file():
        print(f'graphify en échec (voir {base / "graphe.log"}) : repli sur Serena ou git grep', file=sys.stderr)
        return 4
    return 0


# ---------------------------------------------------------------- carte

class Graph:
    """Le graphe du code, lu à rebours : qui appelle, directement ou par une interface."""

    def __init__(self, data: dict):
        self.nodes = {n['id']: n for n in data['nodes']}
        self.up = collections.defaultdict(set)
        self.down = collections.defaultdict(set)
        for e in data.get('links') or data.get('edges') or []:
            if e.get('relation') in ('calls', 'dispatches_to') and e['source'] in self.nodes and e['target'] in self.nodes:
                self.up[e['target']].add(e['source'])
                self.down[e['source']].add(e['target'])

    def file(self, i: str) -> str:
        return self.nodes[i].get('source_file') or ''

    def label(self, i: str) -> str:
        return self.nodes[i]['label'].removesuffix('()')

    def where(self, i: str) -> str:
        return f"{self.file(i)}:{(self.nodes[i].get('source_location') or '').lstrip('L')}"

    def find(self, target: str) -> list[str]:
        return sorted((i for i in self.nodes if self.file(i).startswith('src/') and '.' in self.label(i)
                       and not self.label(i).endswith('.cs') and len(set(self.label(i).split('.')[-2:])) == 2
                       and (self.label(i) == target or self.label(i).startswith(target + '.'))), key=self.where)

    def walk(self, start: str, edges: dict, depth: int = 12) -> set[str]:
        seen, level = {start}, {start}
        for _ in range(depth):
            level = {n for i in level for n in edges[i]} - seen
            seen |= level
        return seen

    def callers(self, i: str) -> set[str]:
        return {n for n in self.walk(i, self.up) if self.file(n).startswith('src/')}

    def doors(self, i: str) -> list[str]:
        """Les entrées de l'application : contrôleurs et hubs, sinon ce que rien n'appelle (tâche de fond, bus)."""
        found = self.callers(i)
        return sorted(n for n in found if not any(self.file(u).startswith('src/') for u in self.up[n]))

    def is_store(self, i: str) -> bool:
        """Une méthode publique de dépôt : elle réalise une interface. Le reste est de la plomberie."""
        return '/Repositories/' in self.file(i) and any(self.label(u).split('.')[-1] == self.label(i).split('.')[-1] for u in self.up[i])

    def door_list(self, i: str, most: int = 8) -> str:
        names = [self.label(d) for d in self.doors(i) if d != i and self.file(d) and not self.label(d).startswith('I' + self.label(i))]
        more = f' et {len(names) - most} autres' if len(names) > most else ''
        return ', '.join(f'`{n}`' for n in names[:most]) + more

    def tests(self, i: str) -> int:
        """Tests qui appellent la méthode elle-même ou l'interface qu'elle réalise."""
        near = {i} | {u for u in self.up[i] if self.label(u).split('.')[-1] == self.label(i).split('.')[-1]}
        return len({u for n in near for u in self.up[n] if self.file(u).startswith('tests/')})


def carte_text(graph: Graph, targets: list[str]) -> str:
    out, stores = [], set()
    for target in targets:
        found = graph.find(target)
        if not found:
            raise ToolError(f'« {target} » introuvable dans src/ : vérifier le nom de la classe ou de la méthode')
        out += [f'## {target}', '', '| Méthode | Portes d\'entrée | Tests directs |', '|---|---|---|']
        for i in found:
            out.append(f"| `{graph.label(i)}` ({graph.where(i)}) | {graph.door_list(i, 20) or '—'} | {graph.tests(i)} |")
            stores |= {n for n in graph.walk(i, graph.down) if graph.is_store(n)}
        out.append('')
    classes = sorted({graph.label(n).split('.')[0] for n in stores})
    if classes:
        out += ['## Même donnée, autres portes', '',
                'Écritures des dépôts atteints. Une règle doit tenir par **chaque** porte, pas seulement la première.', '',
                '| Écriture | Portes d\'entrée | Tests directs |', '|---|---|---|']
        reading = re.compile(r'\.(Get|Find|Search|List|Count|Has|Is|Exists|Any|Load|Read|To|Map|Build|Query)[A-Z]?')
        used = {graph.label(n) for n in stores}
        for i in sorted(graph.nodes, key=graph.label):
            name = graph.label(i)
            if name.split('.')[0] in classes and graph.is_store(i) and not reading.search(name) and graph.door_list(i):
                out.append(f"| `{name}`{' ←' if name in used else ''} | {graph.door_list(i)} | {graph.tests(i)} |")
        out += ['', '`←` : écriture atteinte depuis la cible.', '']
    return '\n'.join(out)


def carte(args) -> int:
    path = repo(args.perimetre) / 'graphify-out/graph.json'
    if not path.is_file():
        print('pas de graphe : repli sur Serena ou git grep', file=sys.stderr)
        return 4
    text = carte_text(Graph(json.loads(path.read_text(encoding='utf-8'))), args.cible)
    (copy_dir(args.perimetre) / 'carte.md').write_text(text, encoding='utf-8')
    print(text)
    return 0


# ---------------------------------------------------------------- run

def merge(files: list[Path]) -> dict:
    total = {'cas': 0, 'regles': {}}
    for f in files:
        data = json.loads(f.read_text(encoding='utf-8'))
        total['cas'] += data['cas']
        for rule, b in data['regles'].items():
            t = total['regles'].setdefault(rule, {'verifications': 0, 'ecarts': 0, 'genres': {}})
            t['verifications'] += b['Verifications']
            t['ecarts'] += b['Ecarts']
            for kind, g in b['Genres'].items():
                o = t['genres'].setdefault(kind, {'nombre': 0, 'graine': g['Graine'], 'exemple': g['Exemple']})
                o['nombre'] += g['Nombre']
                if len(g['Exemple']) < len(o['exemple']):
                    o['graine'], o['exemple'] = g['Graine'], g['Exemple']
    return total


def summary(result: dict) -> str:
    out = [f"{result['cas']} cas", '', '| Règle | Vérifiée | Écarts | Genres |', '|---|---|---|---|']
    for rule, b in sorted(result['regles'].items()):
        out.append(f"| {rule} | {b['verifications']} | {b['ecarts']} | {len(b['genres'])} |")
    for rule, b in sorted(result['regles'].items()):
        for kind, g in sorted(b['genres'].items(), key=lambda x: -x[1]['nombre'])[:12]:
            out += ['', f"### {rule} — {kind} (×{g['nombre']}, graine {g['graine']})", g['exemple'][:1500]]
    return '\n'.join(out)


def run(args) -> int:
    clone, base = repo(args.perimetre), copy_dir(args.perimetre)
    changed = git(clone, 'status', '--porcelain', '--', 'src').strip()
    if changed and not args.sabotage:
        raise ToolError('src/ est modifié dans la copie : un résultat normal se mesure sur le code intact\n' + changed)
    if args.sabotage and not changed:
        raise ToolError('--sabotage demande un défaut volontaire dans src/ de la copie')
    project = clone / 'tests' / args.projet
    if not project.is_dir():
        raise ToolError(f'projet introuvable : tests/{args.projet}')
    (project / 'Epreuves').mkdir(exist_ok=True)
    shutil.copyfile(HERE / 'kit/Epreuve.cs', project / 'Epreuves/Epreuve.cs')
    build = subprocess.run(['dotnet', 'build', str(project), '-v', 'q', '-nologo', '-clp:ErrorsOnly'], capture_output=True, text=True,
                           encoding='utf-8', errors='replace')
    if build.returncode:
        raise ToolError('build en échec\n' + (build.stdout + build.stderr)[-3000:])
    out = base / 'sorties' / (args.sabotage or args.filtre)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    seeds = [1] if args.rejoue is not None else range(1, args.graines + 1)
    jobs = []
    for seed in seeds:
        env = os.environ | {'EPREUVE_GRAINE': str(seed), 'EPREUVE_SECONDES': str(args.secondes), 'EPREUVE_SORTIE': str(out)}
        if args.rejoue is not None:
            env['EPREUVE_REJOUE'] = str(args.rejoue)
        log = (out / f'graine-{seed}.log').open('w', encoding='utf-8')
        jobs.append((seed, log, subprocess.Popen(['dotnet', 'test', str(project), '--no-build', '--filter', f'FullyQualifiedName~{args.filtre}'],
                                                 env=env, stdout=log, stderr=log)))
    failed = []
    for seed, log, job in jobs:
        code = job.wait()
        log.close()
        if code:
            failed.append(seed)
    files = sorted(out.glob('*.json'))
    # Le test n'échoue jamais sur une règle : un échec, ou une graine sans résultat, est une panne du montage.
    if failed or len(files) < len(jobs) or len(files) % len(jobs):
        raise ToolError(f'graines en échec : {failed or "résultats manquants"} ; voir {out}')
    result = merge(files)
    print(summary(result))
    if args.rejoue is not None:
        return 0
    if args.sabotage:
        return record_sabotage(base, clone, args, result)
    store = base / 'resultats.json'
    known = json.loads(store.read_text(encoding='utf-8')) if store.is_file() else {}
    known[args.filtre] = result | {'revision': (base / MARK).read_text(encoding='utf-8')}
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


def record_sabotage(base: Path, clone: Path, args, result: dict) -> int:
    """Une règle qui tient ne vaut que si un défaut volontaire la fait casser."""
    seen = result['regles'].get(args.sabotage, {}).get('ecarts', 0)
    normal = base / 'resultats.json'
    before = 0
    if normal.is_file():
        for r in json.loads(normal.read_text(encoding='utf-8')).values():
            before += r['regles'].get(args.sabotage, {}).get('ecarts', 0)
    store = base / 'sabotages.json'
    known = json.loads(store.read_text(encoding='utf-8')) if store.is_file() else {}
    known[args.sabotage] = {'vu': seen > before, 'ecarts': seen, 'diff': git(clone, 'diff', '--', 'src')}
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding='utf-8')
    git(clone, 'checkout', '--', 'src')
    print(f"\nsabotage de {args.sabotage} : {'VU' if seen > before else 'PAS VU, la règle ne protège pas'} ; src/ remis en état")
    return 0 if seen > before else 1


# ---------------------------------------------------------------- check

def parse_rules(text: str) -> dict[str, str]:
    return {m[1]: m[2].split('|')[-1].strip() for m in RULE_ROW.finditer(text)}


def check_text(rules_text: str, report: str, results: dict, sabotages: dict, line_exists) -> list[str]:
    errors = []
    rules = parse_rules(rules_text)
    if not rules:
        errors.append('regles.md : aucune règle')
    for rule, status in rules.items():
        if not status.startswith(STATUSES):
            errors.append(f'{rule} : statut inconnu « {status} » ({", ".join(STATUSES)})')
    totals = collections.defaultdict(lambda: [0, 0])
    for r in results.values():
        for rule, b in r['regles'].items():
            totals[rule][0] += b['verifications']
            totals[rule][1] += b['ecarts']
    marks = list(FINDING.finditer(report))
    cited = set()
    for n, m in enumerate(marks):
        body = report[m.end():marks[n + 1].start() if n + 1 < len(marks) else len(report)]
        fields = {k.strip(): v.strip() for k, v in FIELD.findall(body)}
        missing = [f for f in FIELDS if f not in fields]
        if missing:
            errors.append(f'{m[1]} : champs absents : {", ".join(missing)}')
            continue
        cited.add(fields['Règle'])
        if fields['Règle'] != 'R0' and fields['Règle'] not in rules:
            errors.append(f"{m[1]} : règle {fields['Règle']} absente de regles.md")
        if not totals[fields['Règle']][1]:
            errors.append(f"{m[1]} : aucun écart de {fields['Règle']} dans les résultats")
        if not fields['Verdict'].startswith(VERDICTS):
            errors.append(f"{m[1]} : verdict inconnu « {fields['Verdict']} »")
        if fields['Verdict'].startswith('défaut') and rules.get(fields['Règle'], '').startswith('proposée'):
            errors.append(f"{m[1]} : « défaut » sur une règle non validée : c'est une question")
        if not re.search(r'\d', fields['Rejeu']):
            errors.append(f'{m[1]} : Rejeu sans numéro de graine')
        site = re.match(r'^`?([^`:\s]+):(\d+)`?', fields['Site'])
        if not site or not line_exists(site[1], int(site[2])):
            errors.append(f"{m[1]} : site introuvable « {fields['Site']} »")
        try:
            expected = matrix(fields['Gravité'], fields['Fréquence'])
            if fields['Issue'] != expected:
                errors.append(f"{m[1]} : issue « {fields['Issue']} », la matrice dit « {expected} »")
        except ValueError as e:
            errors.append(f'{m[1]} : {e}')
    for rule in sorted({*rules, 'R0'}):
        seen, broken = totals[rule]
        if not seen:
            errors.append(f'{rule} : jamais vérifiée, elle ne peut pas être dite « tenue »')
        elif broken and rule not in cited:
            errors.append(f'{rule} : {broken} écarts, aucun constat dans le rapport')
        elif not broken and rule != 'R0' and not sabotages.get(rule, {}).get('vu'):
            errors.append(f'{rule} : tenue sans sabotage vu, un vert non prouvé')
    for name, pattern in SENSITIVE:
        if pattern.search(report) or pattern.search(rules_text):
            errors.append(f'donnée sensible possible : {name}')
    return errors


def check(args) -> int:
    clone, base, folder = repo(args.perimetre), copy_dir(args.perimetre), Path(args.dossier)
    sha = (base / MARK).read_text(encoding='utf-8')

    def load(name: str) -> dict:
        path = base / name
        return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}

    def line_exists(path: str, line: int) -> bool:
        try:
            return 0 < line <= len(git(clone, 'show', f'{sha}:{path}').splitlines())
        except ToolError:
            return False

    errors = check_text((folder / 'regles.md').read_text(encoding='utf-8'), (folder / 'rapport.md').read_text(encoding='utf-8'),
                        load('resultats.json'), load('sabotages.json'), line_exists)
    print('\n'.join('REFUS ' + e for e in errors) or 'rapport conforme')
    return 1 if errors else 0


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    c = {n: sub.add_parser(n) for n in ('prepare', 'carte', 'run', 'check', 'clean')}
    for s in c.values():
        s.add_argument('perimetre')
    c['prepare'].add_argument('--refaire', action='store_true')
    c['prepare'].add_argument('--source', default=str(ROOT / 'Api/Mail'))
    c['prepare'].add_argument('--ref', default='origin/develop')
    c['carte'].add_argument('--cible', nargs='+', required=True)
    c['run'].add_argument('--projet', required=True)
    c['run'].add_argument('--filtre', required=True)
    c['run'].add_argument('--graines', type=int, choices=range(1, 5), default=3)
    c['run'].add_argument('--secondes', type=int, default=40)
    c['run'].add_argument('--sabotage', metavar='R1')
    c['run'].add_argument('--rejoue', type=int, metavar='GRAINE')
    c['check'].add_argument('--dossier', required=True)
    args = p.parse_args(argv)
    try:
        if args.cmd == 'clean':
            remove(copy_dir(args.perimetre))
            return 0
        return {'prepare': prepare, 'carte': carte, 'run': run, 'check': check}[args.cmd](args)
    except (ToolError, subprocess.CalledProcessError, OSError) as e:
        print(f'ERREUR {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
