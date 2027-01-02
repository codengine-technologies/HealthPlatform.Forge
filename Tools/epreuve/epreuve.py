#!/usr/bin/env python3
"""Épreuve de règles métier (/epreuve) : des règles vérifiées sur des milliers de cas générés.

    epreuve.py prepare {périmètre} [--refaire]            copie jetable d'api-mail, kit et graphe du code
    epreuve.py carte   {périmètre} --cible Classe[.Méthode] …   portes d'entrée et tests, lus dans le graphe
    epreuve.py run     {périmètre} --projet NOM --filtre CLASSE [--graines 3] [--secondes 40] [--sabotage R1]
    epreuve.py mutation {périmètre} --cible src/….cs:120-180 …   Stryker sur ces lignes : ce qu'aucun test unitaire ne voit
    epreuve.py filet   {périmètre} --tests PROJET[:Classe|Classe] …   les tests existants voient-ils chaque sabotage ?
    epreuve.py check   {périmètre} --dossier Docs/audits/epreuves/{campagne} [--livrables]
    epreuve.py clean   {périmètre}
    epreuve.py rejouer --depot {clone} [--seul NOM --rejoue GRAINE]   la suite gardée dans api-mail (rejeu.py)

Tout se passe dans la copie : le clone d'api-mail n'est ni modifié ni basculé (un `git fetch` seulement).
Codes : 0 fait ; 1 contrôle refusé, sabotage non vu ou écart nouveau ; 2 erreur d'outil ou rejeu partiel ; 4 graphify absent (repli : Serena ou grep).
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
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent / 'audit'), str(HERE.parent / 'contre-analyse'), str(HERE.parent / 'mutation')]
import mutation as stryker  # noqa: E402
import rejeu  # noqa: E402
from audit import SENSITIVE  # noqa: E402
from gate import matrix  # noqa: E402

MARK = '.forge-epreuve'
OLD_DAYS = 14
KIT = 'tests/mss.mail.testing.shared/Epreuves/Epreuve.cs'  # la seule source du kit : la suite d'api-mail et les campagnes le partagent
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
    return copies() / name


def copies() -> Path:
    """Un dossier durable, hors des dépôts : sous le dossier temporaire, un redémarrage perdait la campagne."""
    return Path(os.environ.get('FORGE_EPREUVES') or Path.home() / '.forge-epreuves')


def old_copies(root: Path, now: float) -> list[str]:
    """Les copies oubliées : signalées, jamais effacées d'office."""
    return [f'{p.name} ({int((now - (p / MARK).stat().st_mtime) / 86400)} jours)' for p in sorted(root.glob('*'))
            if (p / MARK).is_file() and now - (p / MARK).stat().st_mtime > OLD_DAYS * 86400]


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
    for old in old_copies(copies(), time.time()):
        print(f'copie de plus de {OLD_DAYS} jours : {old} ; à retirer par clean si la campagne est close', file=sys.stderr)
    if base.exists():
        if not args.refaire:
            print(f'copie déjà prête : {base} (--refaire pour repartir de zéro)')
            return 0
        remove(base)
    source = Path(args.source).resolve()
    git(source, 'fetch', '-q', 'origin')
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
    if args.sabotage:
        same_shot(base, args)
    install_kit(clone, project)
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
        jobs.append((seed, log, subprocess.Popen(['dotnet', 'test', str(project), '--no-build', '--filter', f'FullyQualifiedName~{args.filtre}',
                                                  '--', 'xUnit.Explicit=on'],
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
    known[args.filtre] = result | {'revision': (base / MARK).read_text(encoding='utf-8'), 'secondes': args.secondes, 'graines': args.graines}
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0


def install_kit(clone: Path, project: Path) -> None:
    """Le kit vient d'api-mail. Un projet qui ne référence pas les outils partagés en reçoit une copie, dans la copie."""
    kit = clone / KIT
    if not kit.is_file():
        raise ToolError(f'{KIT} absent : révision antérieure à task-645')
    if not any('mss.mail.testing.shared' in f.read_text(encoding='utf-8-sig') for f in project.glob('*.csproj')):
        (project / 'Epreuves').mkdir(exist_ok=True)
        shutil.copyfile(kit, project / 'Epreuves/Epreuve.cs')


def same_shot(base: Path, args) -> dict:
    """Le tir normal du même test, de même durée : sinon les deux comptes ne se comparent pas."""
    store = base / 'resultats.json'
    normal = json.loads(store.read_text(encoding='utf-8')).get(args.filtre) if store.is_file() else None
    if normal is None:
        raise ToolError(f'aucun tir normal de {args.filtre} : le jouer avant le sabotage')
    if (normal.get('secondes'), normal.get('graines')) != (args.secondes, args.graines):
        raise ToolError(f"tir normal de {normal.get('graines')} graines × {normal.get('secondes')} s, sabotage de {args.graines} × "
                        f'{args.secondes} s : durées différentes, rien à comparer')
    return normal


def judge(before: dict, after: dict) -> tuple[bool, str]:
    """Un sabotage est vu à un genre d'écart nouveau, ou à un taux d'écarts par vérification nettement plus haut."""
    new = sorted(set(after.get('genres', {})) - set(before.get('genres', {})))
    if new:
        return True, 'genres nouveaux : ' + ' ; '.join(new[:5])
    seen, checks = after.get('ecarts', 0), after.get('verifications', 0)
    expected = before.get('ecarts', 0) / max(before.get('verifications', 0), 1) * checks
    return (seen >= 1.5 * expected and seen - expected >= 5), f'{seen} écarts sur {checks}, {expected:.1f} attendus au taux normal'


def record_sabotage(base: Path, clone: Path, args, result: dict) -> int:
    """Une règle qui tient ne vaut que si un défaut volontaire la fait casser."""
    after = result['regles'].get(args.sabotage, {})
    seen, why = judge(same_shot(base, args)['regles'].get(args.sabotage, {}), after)
    store = base / 'sabotages.json'
    known = json.loads(store.read_text(encoding='utf-8')) if store.is_file() else {}
    known[args.sabotage] = {'vu': seen, 'raison': why, 'ecarts': after.get('ecarts', 0), 'diff': git(clone, 'diff', '--', 'src')}
    store.write_text(json.dumps(known, ensure_ascii=False, indent=1), encoding='utf-8')
    git(clone, 'checkout', '--', 'src')
    print(f"\nsabotage de {args.sabotage} : {'VU' if seen else 'PAS VU, la règle ne protège pas'} ({why}) ; src/ remis en état")
    return 0 if seen else 1


# ---------------------------------------------------------------- mutation

TARGET = re.compile(r'^(src/[^:]+\.cs)(?::(\d+)-(\d+))?$')


def parse_target(text: str) -> tuple[str, int | None, int | None]:
    m = TARGET.match(text.replace('\\', '/'))
    if not m or not stryker.select([m[1]]) or (m[2] and int(m[2]) > int(m[3])):
        raise ToolError(f'cible invalide : {text} (attendu src/….cs ou src/….cs:120-180)')
    return m[1], int(m[2]) if m[2] else None, int(m[3]) if m[3] else None


def span(source: str, first: int | None, last: int | None) -> str:
    """Les lignes voulues en positions de caractères, la seule forme que Stryker accepte (`fichier.cs{120..480}`)."""
    if first is None:
        return ''
    lines = source.splitlines(keepends=True)
    if last > len(lines):
        raise ToolError(f'la cible dépasse la fin du fichier ({len(lines)} lignes)')
    return f"{{{sum(map(len, lines[:first - 1]))}..{sum(map(len, lines[:last]))}}}"


def fresh_clone(name: str, folder: str) -> Path:
    """Une seconde copie, à la même révision : celle de l'épreuve garde son générateur et son src/ intacts."""
    base, target = copy_dir(name), copy_dir(name) / folder
    sha = (base / MARK).read_text(encoding='utf-8').strip()
    if target.exists():
        (target / MARK).touch()
        remove(target)
    subprocess.run(['git', 'clone', '-q', '--shared', '--no-checkout', str(base / 'api-mail'), str(target)], check=True)
    git(target, 'checkout', '-q', '--detach', sha)
    return target


def mutation_text(result: dict) -> str:
    out = [f"Stryker.NET {result['version']}, {result['secondes']} s, tests unitaires seuls", '',
           *(f"Classes jouées de `{tests}` : {', '.join(names)}\n" for tests, names in result.get('classes', {}).items()),
           *(f'Aucune classe de tests liée, non muté : `{path}`\n' for path in result.get('sans_classe', [])),
           '| Fichier | Vus | Survivants | Sans test | Score |', '|---|---|---|---|---|']
    for path, r in sorted(result['fichiers'].items()):
        c = r['counts']
        out.append(f"| `{path}` | {sum(c.get(x, 0) for x in stryker.DETECTED)} | {c.get('Survived', 0)} | {c.get('NoCoverage', 0)} "
                   f"| {stryker.fmt(stryker.score(c))} |")
    out += ['', *stryker.unjudged_note(result['fichiers'])]
    static = stryker.per_file(result['fichiers'], 'static')
    if static:
        out += ['', f'Mutants statiques, hors score et non listés (verdict instable) : {static}.']
    out += ['', '| Site | Statut | Avant → après |', '|---|---|---|']
    for path, r in sorted(result['fichiers'].items()):
        out += [f"| `{path}:{s['line']}` | {s['status']} | `{stryker.change(s['original'], s['replacement'], 70)}` |" for s in r['survivors']]
    return '\n'.join(out)


def mutation(args) -> int:
    repo(args.perimetre)
    base = copy_dir(args.perimetre)
    targets = [parse_target(t) for t in args.cible]
    exe = stryker.find_stryker(None)
    version = stryker.installed_version(exe) if exe else None
    if version != stryker.STRYKER_VERSION:
        raise ToolError(f'dotnet-stryker {stryker.STRYKER_VERSION} attendu, trouvé : {version or "aucun"}')
    clone = fresh_clone(args.perimetre, 'mutation')
    out = base / 'sorties' / 'mutation'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    started, found, played, alone = time.monotonic(), {}, {}, []
    for prefix, paths in stryker.group(sorted({t[0] for t in targets})).items():
        project, tests = stryker.PROJECTS[prefix]
        if stryker.switch_to_mtp(clone, tests) is None:
            raise ToolError(f'{tests} : moteur de test inconnu, le score ne voudrait rien dire')
        stryker.protect_expressions(clone, prefix)
        options: dict = {'ignore-methods': stryker.IGNORE_METHODS}
        if prefix in stryker.RELATED_TESTS_ONLY:  # la suite entière viderait la borne avant le premier mutant
            classes, unreached = stryker.related_tests(clone, prefix, tests, paths)
            alone += unreached
            paths = [path for path in paths if path not in unreached]
            if not paths:
                continue
            played[Path(tests).stem] = classes
            options['test-case-filter'] = '|'.join(f'FullyQualifiedName~{c}' for c in classes)
        config = out / f'{Path(tests).stem}.config.json'
        config.write_text(json.dumps({'stryker-config': options}), encoding='utf-8')
        spans = [path + span((clone / path).read_bytes().decode('utf-8-sig'), first, last)
                 for path, first, last in targets if path in paths]
        run_out = out / Path(tests).stem
        code, log = stryker.run_stryker(exe, (clone / tests).parent, project, spans, prefix, run_out, config,
                                        args.minutes * 60 - (time.monotonic() - started))
        report = stryker.find_report(run_out)
        if code != 0 or report is None:
            raise ToolError(f"Stryker {'arrêté à la borne de durée' if code is None else 'en erreur'} sur {tests} ; voir {run_out}.log")
        results = stryker.parse_report(json.loads(report.read_text(encoding='utf-8')), clone)
        wrong = stryker.false_zero(log, results)
        if wrong:
            raise ToolError(f'{tests} : {wrong}')
        found |= results
    if not found:
        raise ToolError('aucun mutant produit : vérifier les lignes visées' + (f' ; sans classe de tests : {", ".join(alone)}' if alone else ''))
    result = {'version': version, 'secondes': round(time.monotonic() - started), 'cibles': args.cible, 'classes': played,
              'sans_classe': alone, 'fichiers': found}
    (base / 'mutation.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    print(mutation_text(result))
    return 0


# ---------------------------------------------------------------- filet

FAILED = re.compile(r'^\s*(?:Failed|Échec|\[xUnit\.net [^\]]+\])\s+(\S+\.\S+?)(?:\(.*)?\s*\[(?:FAIL|[\d<].*)\]', re.M)


def build(clone: Path, projects: list[str]) -> None:
    for project in projects:  # l'un après l'autre : ils partagent les mêmes obj/
        r = subprocess.run(['dotnet', 'build', str(clone / 'tests' / project), '-v', 'q', '-nologo', '-clp:ErrorsOnly'],
                           capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode:
            raise ToolError(f'build de {project} en échec\n' + (r.stdout + r.stderr)[-2000:])


def failures(text: str) -> list[str]:
    return sorted(set(FAILED.findall(text)))


def chosen_defects(base: Path, names: list[str] | None) -> dict[str, str]:
    """Les sabotages des règles, et les survivants de Stryker retenus, écrits en `survivants/S1.diff`."""
    store = base / 'sabotages.json'
    found = {k: v['diff'] for k, v in json.loads(store.read_text(encoding='utf-8')).items()} if store.is_file() else {}
    found |= {f.stem: f.read_text(encoding='utf-8') for f in sorted((base / 'survivants').glob('*.diff'))}
    unknown = set(names or []) - set(found)
    if unknown or not found:
        raise ToolError(f'défaut inconnu : {", ".join(sorted(unknown))}' if unknown else 'aucun défaut enregistré : lancer run --sabotage')
    return {k: v for k, v in found.items() if not names or k in names}


def put(clone: Path, name: str, diff: str) -> bool:
    """Pose un défaut. Faux s'il ne se pose pas ; un diff qui ne change rien est une erreur, jamais un « non vu »."""
    before = git(clone, 'diff', '--', 'src')
    r = subprocess.run(['git', '-C', str(clone), 'apply', '--ignore-whitespace', '-'], input=diff, text=True, encoding='utf-8',
                       capture_output=True)
    if r.returncode:
        return False
    if git(clone, 'diff', '--', 'src') == before:
        raise ToolError(f'défaut {name} : posé, mais src/ n\'a pas changé')
    return True


def groups(clone: Path, defects: dict[str, str]) -> list[list[str]]:
    """Les défauts à poser ensemble. Deux défauts sur les mêmes lignes vont dans deux groupes."""
    found, left = [], dict(defects)
    while left:
        group = [name for name, diff in left.items() if put(clone, name, diff)]
        git(clone, 'checkout', '--', 'src')
        if not group:
            raise ToolError(f'défaut non applicable : {", ".join(left)}')
        found.append(group)
        left = {k: v for k, v in left.items() if k not in group}
    return found


INTEGRATION = 'mss.mail.integration.tests'


def sift(defects: dict[str, str], plans: list[tuple[str, str | None]], play, save) -> None:
    """Du moins cher au plus cher : unitaires, puis intégration ciblée, puis une suite entière avec ce qui reste.

    `play(nom, défauts posés, plans)` rend les tests rouges {test: projet} ; `save(défaut, rouges, étape)` garde le verdict."""
    left = dict(defects)
    for stage, chosen in (('unitaires', [p for p in plans if p[0] != INTEGRATION]),
                          ('intégration ciblée', [p for p in plans if p[0] == INTEGRATION and p[1]])):
        if not left or not chosen:
            continue
        normal = play('intact', [], chosen)  # un rouge déjà présent sans défaut ne garde rien
        for name in list(left):
            red = {t: p for t, p in play(name, [name], chosen).items() if t not in normal}
            if red:
                save(name, red, stage)
                del left[name]
    if not left:
        return
    whole = [(project, None) for project in dict.fromkeys(p for p, _ in plans)]
    suspects = play('ensemble', list(left), whole)
    if suspects:  # un rouge ne dit pas quel défaut il voit : le rejouer seul, sur le code intact puis sous chaque défaut
        only = [(project, '|'.join(t for t, p in suspects.items() if p == project)) for project in dict.fromkeys(suspects.values())]
        normal = play('ensemble-intact', [], only)
        for name in list(left):
            red = {t: p for t, p in play(f'ensemble-{name}', [name], only).items() if t not in normal}
            if red:
                save(name, red, 'suite entière')
                del left[name]
    for name in left:
        save(name, {}, 'suite entière')


def filet(args) -> int:
    """Remet chaque sabotage et joue les tests **existants** : une règle que rien ne garde a besoin d'un test."""
    repo(args.perimetre)
    base = copy_dir(args.perimetre)
    defects = chosen_defects(base, args.defauts)
    clone, out = fresh_clone(args.perimetre, 'filet'), base / 'sorties' / 'filet'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    plans = [tuple((t.split(':', 1) + [None])[:2]) for t in args.tests]
    groups(clone, defects)  # un défaut qui ne se pose pas arrête tout avant le premier tir

    def round_(name: str, targets: list) -> dict:
        build(clone, [p for p, _ in targets])
        jobs = []
        for project, classes in targets:  # puis ensemble : rien n'est plus écrit
            cmd = ['dotnet', 'test', str(clone / 'tests' / project), '--no-build', '-nologo']
            if classes:
                cmd += ['--filter', '|'.join(f'FullyQualifiedName~{c}' for c in classes.split('|'))]
            log = out / f'{name}-{project}.log'
            with log.open('w', encoding='utf-8') as f:
                jobs.append((project, log, subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)))
        codes = [(project, log, job.wait()) for project, log, job in jobs]
        red = {}
        for project, log, code in codes:
            text = log.read_text(encoding='utf-8', errors='replace')
            failed = failures(text)
            if bool(code) != bool(failed) or not re.search(r'(?:Passed|Failed|Réussi|Échec)!\s+-', text):
                raise ToolError(f'{name} : {project} sans résultat lisible (code {code}) ; voir {log}')
            red |= {f: project for f in failed}
        return red

    def play(name: str, posed: list[str], targets: list) -> dict:
        red = {}
        for n, group in enumerate(groups(clone, {k: defects[k] for k in posed}) if posed else [[]]):
            for defect in group:
                put(clone, defect, defects[defect])
            try:
                red |= round_(f'{name}-{n}' if n else name, targets)
            finally:
                git(clone, 'checkout', '--', 'src')
        return red

    store = base / 'filet.json'
    result = json.loads(store.read_text(encoding='utf-8')) if store.is_file() else {}

    def save(name: str, red: dict, stage: str) -> None:
        result[name] = {'garde': bool(red), 'tests': red, 'joues': args.tests, 'etape': stage}
        store.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f"{name} : {'GARDÉ' if red else 'AUCUN TEST NE LE VOIT'} ({stage}, {len(red)} rouges) {', '.join(list(red)[:5])}", flush=True)

    sift(defects, plans, play, save)
    return 0


# ---------------------------------------------------------------- check

def parse_rules(text: str) -> dict[str, str]:
    return {m[1]: m[2].split('|')[-1].strip() for m in RULE_ROW.finditer(text)}


def check_net(rules: dict, broken: set, report: str, measured: bool, net: dict) -> list[str]:
    """Le rapport dit aussi ce que les tests existants ne gardent pas : Stryker joué, défauts rejoués, manques nommés."""
    errors = []
    if not measured:
        errors.append('Stryker non joué : lancer `epreuve.py mutation` sur les méthodes du périmètre')
    for rule in sorted(set(rules) - broken - set(net)):
        errors.append(f'{rule} : tenue, mais les tests existants n\'ont pas été éprouvés : lancer `epreuve.py filet`')
    section = re.search(r'^## Tests à ajouter$(.*?)(?=^## |\Z)', report, re.M | re.S)
    if not section:
        return errors + ['section « ## Tests à ajouter » absente (écrire « Aucun » s\'il n\'en manque pas)']
    for name in sorted(k for k, v in net.items() if not v['garde']):
        if not re.search(rf'\b{name}\b', section[1]):
            errors.append(f'{name} : aucun test ne le voit, et « Tests à ajouter » ne le nomme pas')
    return errors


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


TEST_NAME = re.compile(r'^\s*public\s+(?:async\s+)?(?:Task|ValueTask|void)\s+(\w+)\s*\(', re.M)
TRIAGE = (('mérite un test', r'mérite\w* un test'), ('à vérifier en intégration', r'(?:vérifier|vus?) (?:en|par) l?\W?intégration'),
          ('équivalent ou sans intérêt', r'équivalent|sans intérêt'))


def test_names(text: str) -> list[str]:
    """Les méthodes de test d'un fichier publié : celles qui suivent un `[Fact]` ou un `[Theory]`."""
    found = []
    for part in re.split(r'(?=^\s*\[(?:Fact|Theory)\b)', text, flags=re.M)[1:]:
        name = TEST_NAME.search(part)
        if name:
            found.append(name[1])
    return found


def check_deliverables(files: dict[str, str], report: str) -> list[str]:
    """Ce qu'une campagne laisse : tests séparés, mutants triés, générateur. `files` : nom → texte du dossier."""
    errors = [f'{name} absent' for name in ('regles.md', 'mutants.md', 'mutation.json') if name not in files]
    if not any(re.match(r'Epreuve\w*\.cs\.txt$', name) for name in files):
        errors.append('générateur absent : Epreuve*.cs.txt')
    greens = [name for name in files if name.endswith('TestsVerts.cs.txt')]
    errors += [f'{name} : aucun test ([Fact] ou [Theory])' for name in greens if not test_names(files[name])]
    if not greens and not re.search(r'^- \*\*Tests verts\*\* : aucun : .{10,}', report, re.M):
        errors.append('*TestsVerts.cs.txt absent, sans ligne « - **Tests verts** : aucun : {raison} » au rapport')
    marks = list(FINDING.finditer(report))
    known = {m[1] for m in marks}
    proven = set()
    for file in sorted(name for name in files if name.endswith('TestsRouges.cs.txt')):
        for name in test_names(files[file]):
            ids = {f'E{n}' for n in re.findall(r'(?:^|_)E(\d+)(?=_|$)', name)}
            if not ids or ids - known:
                errors.append(f'{file} : {name} sans constat ({", ".join(sorted(ids - known)) or "aucun E… dans son nom"})')
            proven |= ids
    for n, m in enumerate(marks):
        body = report[m.end():marks[n + 1].start() if n + 1 < len(marks) else len(report)]
        fields = {k.strip(): v.strip() for k, v in FIELD.findall(body)}
        if m[1] in proven or not fields.get('Verdict', 'défaut').startswith(('défaut', 'question')):
            continue
        if not re.match(r'aucun : .{10,}', fields.get('Test rouge', '')):
            errors.append(f'{m[1]} : ni test rouge, ni « - **Test rouge** : aucun : {{raison}} »')
    if 'mutants.md' in files:
        text = files['mutants.md']
        # Un titre, un tableau, une liste ou un texte en gras : une phrase qui cite le tri n'est pas un tri.
        sorting = '\n'.join(line for line in text.splitlines() if re.match(r'\s*(?:#|\||[-*]|\d+[.)])', line))
        errors += [f'mutants.md : tri absent, « {label} » (écrire « aucun » s\'il n\'y en a pas)' for label, pattern in TRIAGE
                   if not re.search(pattern, sorting, re.I)]
        if not re.search(r'\d+(?:[.,]\d+)?\s*%', text):
            errors.append('mutants.md : score absent')
        if not re.search(r'par méthode', text, re.I):
            errors.append('mutants.md : liste groupée par méthode absente')
    for name, text in sorted(files.items()):
        errors += [f'{name} : donnée sensible possible : {label}' for label, pattern in SENSITIVE if pattern.search(text)]
    return errors


def read_folder(folder: Path) -> dict[str, str]:
    return {f.name: f.read_text(encoding='utf-8-sig') for f in sorted(folder.iterdir()) if f.is_file()}


def check(args) -> int:
    folder = Path(args.dossier)
    if args.livrables:  # la copie est partie : seul le dossier publié se relit
        files = read_folder(folder)
        errors = check_deliverables(files, files.get('rapport.md', ''))
        print('\n'.join('REFUS ' + e for e in errors) or 'livrables conformes')
        return 1 if errors else 0
    clone, base = repo(args.perimetre), copy_dir(args.perimetre)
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
    broken = {k for r in load('resultats.json').values() for k, b in r['regles'].items() if b['ecarts']}
    errors += check_net(parse_rules((folder / 'regles.md').read_text(encoding='utf-8')), broken,
                        (folder / 'rapport.md').read_text(encoding='utf-8'), bool(load('mutation.json')), load('filet.json'))
    files = read_folder(folder)
    errors += check_deliverables(files, files['rapport.md'])
    print('\n'.join('REFUS ' + e for e in errors) or 'rapport conforme')
    return 1 if errors else 0


# ---------------------------------------------------------------- rejouer

def replay(args) -> int:
    """La commande unique de la suite gardée dans api-mail : celle de la nuit, et celle d'un rejeu à la main."""
    try:
        result = rejeu.replay(Path(args.depot).resolve(), ROOT, Path(args.sortie or copies() / 'rejeu').resolve(), args.date,
                              minutes=args.minutes, only=args.seul, case=args.rejoue)
    except rejeu.ReplayError as e:
        raise ToolError(str(e)) from e
    print('\n'.join(rejeu.render(result)))
    return 1 if result.get('nouveaux') else 0 if result['etat'] in ('ok', 'absente') else 2


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8', errors='replace')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    c = {n: sub.add_parser(n) for n in ('prepare', 'carte', 'run', 'mutation', 'filet', 'check', 'clean')}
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
    c['mutation'].add_argument('--cible', nargs='+', required=True)
    c['mutation'].add_argument('--minutes', type=float, default=20)
    c['filet'].add_argument('--tests', nargs='+', required=True)
    c['filet'].add_argument('--defauts', nargs='+', metavar='R1', help='seulement ceux-là (R1 : sabotage, S1 : survivant)')
    c['check'].add_argument('--dossier', required=True)
    c['check'].add_argument('--livrables', action='store_true', help='le dossier publié seul, sans la copie de travail')
    r = c['rejouer'] = sub.add_parser('rejouer')
    r.add_argument('--depot', required=True, help='un clone d\'api-mail où construire ; jamais choisi à la place de l\'appelant')
    r.add_argument('--date', default=rejeu.today())
    r.add_argument('--minutes', type=float, default=rejeu.MINUTES)
    r.add_argument('--sortie')
    r.add_argument('--seul', nargs='+', metavar='NOM')
    r.add_argument('--rejoue', type=int, metavar='GRAINE', help='un seul cas, avec un seul --seul')
    args = p.parse_args(argv)
    try:
        if args.cmd == 'clean':
            remove(copy_dir(args.perimetre))
            return 0
        return {'prepare': prepare, 'carte': carte, 'run': run, 'mutation': mutation, 'filet': filet, 'check': check, 'rejouer': replay}[args.cmd](args)
    except (ToolError, subprocess.CalledProcessError, OSError) as e:
        print(f'ERREUR {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
