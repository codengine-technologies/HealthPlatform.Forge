"""Le rejeu de nuit des épreuves (task-645) : les générateurs gardés dans api-mail, joués sur un clone.

La suite vit dans api-mail : `tests/epreuves.json` dit quels tests d'épreuve jouer (`generateurs`) et quels écarts sont déjà
expliqués par un constat (`connus`). Deux tirs par générateur :
- `fixe` : toujours les mêmes cas, à nombre de cas fixe. Non-régression : deux machines jouent la même chose ;
- `neuf` : des cas tirés de la date, pendant `SECONDES_NEUF`. Il cherche ce que personne n'a encore vu.

Rien ici ne corrige, ne rédige ni ne bloque : l'outil rend un constat, l'humain décide.
"""
from __future__ import annotations

import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'audit'), str(HERE.parent / 'mutation')]
from audit import SENSITIVE  # noqa: E402
from mutation import kill_tree, launch  # noqa: E402

MANIFEST = 'tests/epreuves.json'
CAMPAGNES = Path('Docs/audits/epreuves')
SECONDES_NEUF = int(os.environ.get("FORGE_EPREUVE_SECONDES_NEUF", "60"))
MINUTES = 30
PARALLELE = 3
PREMIER_JOUR = datetime.date(2026, 1, 1)
PAR_JOUR = 100_000           # cas réservés à une nuit : deux nuits ne rejouent jamais les mêmes cas neufs
DEPART_NEUF = 1_000_000_000  # loin des cas fixes (10 000 000 et suivants)
RULE_ROW = re.compile(r'^\|\s*(R\d+)\s*\|(.+)\|\s*$', re.M)


class ReplayError(Exception):
    """Une panne du rejeu : jamais confondue avec un écart."""


def fresh_start(date: str) -> int:
    """Le premier cas neuf de la nuit. Écrit au compte rendu : il suffit à tout rejouer."""
    return DEPART_NEUF + ((datetime.date.fromisoformat(date) - PREMIER_JOUR).days % 10_000) * PAR_JOUR


def matches(pattern: str, kind: str) -> bool:
    """Un genre déclaré, `*` valant n'importe quoi : un même constat se voit sous plusieurs gestes et circonstances."""
    return re.fullmatch('.*'.join(map(re.escape, pattern.split('*'))), kind, re.S) is not None


def statuses(root: Path, campaign: str) -> dict[str, str]:
    """Le statut de chaque règle, lu dans la campagne d'origine."""
    path = root / CAMPAGNES / campaign / 'regles.md'
    if not path.is_file():
        raise ReplayError(f'campagne introuvable : {campaign}')
    return {m[1]: m[2].split('|')[-1].strip() for m in RULE_ROW.finditer(path.read_text(encoding='utf-8'))}


def findings(root: Path, campaign: str) -> dict[str, str]:
    """La règle de chaque constat du rapport d'origine."""
    path = root / CAMPAGNES / campaign / 'rapport.md'
    parts = re.split(r'^### (E\d+) — ', path.read_text(encoding='utf-8'), flags=re.M) if path.is_file() else []
    return {name: (re.search(r'^- \*\*Règle\*\* : (R\d+)', body, re.M) or ('', ''))[1] for name, body in zip(parts[1::2], parts[2::2])}


def load(depot: Path, root: Path) -> dict | None:
    """La suite du clone, contrôlée. None : ce clone n'en a pas (révision antérieure à task-645)."""
    path = depot / MANIFEST
    if not path.is_file():
        return None
    suite = json.loads(path.read_text(encoding='utf-8'))
    errors, names = [], set()
    for g in suite['generateurs']:
        missing = [k for k in ('nom', 'campagne', 'projet', 'test', 'cas') if not g.get(k)]
        if missing or g['nom'] in names:
            errors.append(f'générateur {g.get("nom", "?")} : ' + (f'champs absents : {", ".join(missing)}' if missing else 'en double'))
            continue
        names.add(g['nom'])
        statuses(root, g['campagne'])
    campaigns = {g['nom']: g['campagne'] for g in suite['generateurs']}
    for k in suite['connus']:
        label = f'écart connu {k.get("generateur")}/{k.get("regle")} « {k.get("genre")} »'
        if k.get('generateur') not in names:
            errors.append(f'{label} : générateur inconnu')
            continue
        campaign = k.get('campagne', campaigns[k['generateur']])
        found = findings(root, campaign)
        if k.get('regle') not in statuses(root, campaign):
            errors.append(f'{label} : règle inconnue de la campagne')
        if k.get('constat') not in found:
            errors.append(f'{label} : constat {k.get("constat")} introuvable')
        elif found[k['constat']] != k.get('regle') and not k.get('note'):
            errors.append(f'{label} : {k["constat"]} porte sur {found[k["constat"]]} ; le dire dans `note`')
        if not k.get('genre', '').strip('* '):
            errors.append(f'{label} : un motif vide cacherait tout')
    for t in suite.get('temoins', []):  # un genre attendu, ou un voisin qui doit rester nouveau (`constat` nul)
        seen = {k['constat'] for k in suite['connus'] if (k.get('generateur'), k.get('regle')) == (t['generateur'], t['regle'])
                and matches(k.get('genre', ''), t['genre'])}
        if seen != ({t['constat']} if t['constat'] else set()):
            errors.append(f'témoin {t["generateur"]}/{t["regle"]} « {t["genre"]} » : {t["constat"] or "aucun constat"} attendu, '
                          f'{", ".join(sorted(seen)) or "aucun"} trouvé')
    if errors:
        raise ReplayError('tests/epreuves.json : ' + ' ; '.join(errors))
    return suite


def compare(suite: dict, results: dict, rules: dict[str, dict[str, str]]) -> dict:
    """Trie les écarts. `results` : {(générateur, tir): {règle: {verifications, ecarts, genres}}}."""
    new, known, gone, silent = {}, 0, [], []
    for (name, shot), found in sorted(results.items()):
        generator = next(g for g in suite['generateurs'] if g['nom'] == name)
        declared = [k for k in suite['connus'] if k['generateur'] == name]
        for rule, b in sorted(found.items()):
            for kind, g in sorted(b['genres'].items()):
                if any(k['regle'] == rule and matches(k['genre'], kind) for k in declared):
                    known += g['nombre']
                    continue
                entry = new.setdefault((name, rule, kind), {
                    'generateur': name, 'campagne': generator['campagne'], 'regle': rule, 'genre': kind, 'nombre': 0, 'tirs': [],
                    'graine': g['graine'], 'exemple': g['exemple'], 'simultane': bool(generator.get('simultane')),
                    # R0 (aucune exception) vaut pour toute épreuve : elle est écrite dans le kit.
                    'nature': 'question' if rules[name].get(rule, 'écrite' if rule == 'R0' else 'proposée').startswith('proposée')
                    else 'constat'})
                entry['nombre'] += g['nombre']
                entry['tirs'].append(shot)
                if len(g['exemple']) < len(entry['exemple']):
                    entry['graine'], entry['exemple'] = g['graine'], g['exemple']
        if shot == 'fixe':
            gone += [{'generateur': name, 'regle': k['regle'], 'genre': k['genre'], 'constat': k['constat']} for k in declared
                     if k.get('fixe') and found.get(k['regle'], {}).get('verifications') and not any(matches(k['genre'], kind) for kind in found.get(k['regle'], {}).get('genres', {}))]
            silent += [f'{name} {rule}' for rule in generator.get('regles', []) if not found.get(rule, {}).get('verifications')]
    return {'nouveaux': [new[key] for key in sorted(new)], 'connus': known, 'disparus': gone, 'muettes': silent}


def read(path: Path) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    return {'cas': data['cas'], 'regles': {rule: {
        'verifications': b['Verifications'], 'ecarts': b['Ecarts'],
        'genres': {kind: {'nombre': g['Nombre'], 'graine': g['Graine'], 'exemple': g['Exemple']} for kind, g in b['Genres'].items()}}
        for rule, b in data['regles'].items()}}


def build(depot: Path, projects: list[str], out: Path, deadline: float) -> None:
    for project in projects:
        log = out / f'build-{project}.log'
        code = launch(['dotnet', 'build', str(depot / 'tests' / project), '-v', 'q', '-nologo', '-clp:ErrorsOnly'], depot, log,
                      deadline - time.monotonic())
        if code is None:
            raise ReplayError(f'build de {project} : borne de durée atteinte')
        if code:
            raise ReplayError(f'build de {project} en échec : {log.read_text(encoding="utf-8", errors="replace").strip()[:300]}')


def shoot(depot: Path, out: Path, generator: dict, shot: str, variables: dict, deadline: float, running: set) -> tuple[str, dict | None]:
    """Un tir. Rend (état, résultat) : `fait`, `non joué` (borne) ou `panne`. Le test ne rougit jamais sur une règle."""
    if deadline - time.monotonic() <= 5:
        return 'non joué', None
    folder = out / f'{generator["nom"]}-{shot}'
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith('EPREUVE_')}
    env |= {'EPREUVE_SORTIE': str(folder)} | {k: str(v) for k, v in variables.items()}
    code = launch(['dotnet', 'test', str(depot / 'tests' / generator['projet']), '--no-build', '-nologo',
                   '--filter', f'FullyQualifiedName={generator["test"]}', '--', 'xUnit.Explicit=on'],
                  depot, folder / 'tir.log', deadline - time.monotonic(), env, running)
    if code is None:
        return 'non joué', None
    files = sorted(folder.glob('*.json'))
    if code or len(files) != 1:
        return 'panne', None
    try:
        return 'fait', read(files[0])
    except (ValueError, KeyError, TypeError, OSError):  # écriture coupée : ce tir seul est perdu
        return 'panne', None


def replay(depot: Path, root: Path, out: Path, date: str, minutes: float = MINUTES, only: list[str] | None = None,
           case: int | None = None, parallel: int = PARALLELE) -> dict:
    """Joue la suite et rend le constat : {etat, nouveaux, connus, disparus, muettes, non_joues, pannes, tirs,
    depart_neuf, minutes}. `partiel` dès qu'un tir ou une règle attendue manque : une nuit partielle n'est jamais une référence."""
    started = time.monotonic()
    deadline = started + minutes * 60
    suite = load(depot, root)
    if suite is None:
        return {'etat': 'absente'}
    chosen = [g for g in suite['generateurs'] if not only or g['nom'] in only]
    unknown = set(only or []) - {g['nom'] for g in chosen}
    if unknown or (case is not None and len(chosen) != 1):
        raise ReplayError(f'générateur inconnu : {", ".join(sorted(unknown))}' if unknown else '--rejoue demande un seul --seul')
    out.mkdir(parents=True, exist_ok=True)
    build(depot, sorted({g['projet'] for g in chosen}), out, deadline)
    start = fresh_start(date)
    if case is not None:
        plan = [(chosen[0], 'rejeu', {'EPREUVE_REJOUE': case})]
    else:  # la non-régression d'abord : c'est elle qui doit tenir dans la borne
        plan = [(g, 'fixe', {'EPREUVE_GRAINE': 1, 'EPREUVE_CAS': g['cas']}) for g in chosen]
        turn = datetime.date.fromisoformat(date).toordinal() % len(chosen)  # la borne ne coupe pas toujours les mêmes
        plan += [(g, 'neuf', {'EPREUVE_GRAINE': 2, 'EPREUVE_DEPART': start, 'EPREUVE_SECONDES': SECONDES_NEUF,
                              'EPREUVE_PLAFOND': PAR_JOUR}) for g in chosen[turn:] + chosen[:turn]]
    results, shots, states = {}, [], {'non joué': [], 'panne': []}
    pool, running, jobs = concurrent.futures.ThreadPoolExecutor(parallel), set(), []
    try:
        for g, shot, variables in plan:
            jobs.append((g, shot, pool.submit(shoot, depot, out, g, shot, variables, deadline, running)))
        for g, shot, job in jobs:
            state, found = job.result()
            if found is None:
                states[state].append(f'{g["nom"]} ({shot})')
                continue
            results[g['nom'], shot] = found['regles']
            shots.append({'generateur': g['nom'], 'tir': shot, 'cas': found['cas'],
                          'verifications': sum(b['verifications'] for b in found['regles'].values())})
    except BaseException:  # arrêt demandé : rendre la main vite, sans laisser un test ni ses conteneurs tourner
        pool.shutdown(wait=False, cancel_futures=True)
        limit = time.monotonic() + 20
        while any(not job.done() for _, _, job in jobs) and time.monotonic() < limit:
            for process in list(running):
                kill_tree(process)
            time.sleep(0.1)
        raise
    pool.shutdown()
    verdict = compare(suite, results, {g['nom']: statuses(root, g['campagne']) for g in chosen})
    missing = states['panne'] or states['non joué'] or verdict['muettes']
    state = 'outillage' if not results else 'partiel' if missing else 'ecarts' if verdict['nouveaux'] else 'ok'
    return {'etat': state, **verdict, 'non_joues': states['non joué'], 'pannes': states['panne'], 'tirs': shots, 'depart_neuf': start,
            'minutes': round((time.monotonic() - started) / 60, 1)}


def safe(text: str, width: int = 500) -> str:
    """Un exemple publiable : synthétique, mais un contenu qui ressemble à une donnée sensible reste sur la machine."""
    if any(pattern.search(text) for _, pattern in SENSITIVE):
        return 'exemple non publié (forme de donnée sensible) : le rejouer'
    text = ' ⏎ '.join(line.strip() for line in text.splitlines() if line.strip()).replace('`', "'")
    return text if len(text) <= width else text[:width] + '…'


def render(result: dict, since: str | None = None, commits: dict[str, list[str]] | None = None) -> list[str]:
    """La section « Épreuves » du compte rendu de nuit."""
    lines = ['', '## Épreuves', '']
    if result['etat'] == 'absente':
        return lines + ['Aucune suite `tests/epreuves.json` dans la révision jouée.']
    count = f'{len(result.get("nouveaux", []))} écart(s) nouveau(x)'
    head = {'ok': '✅ aucun écart nouveau', 'ecarts': f'🔎 {count}', 'partiel': f'🟠 partiel, {count}', 'outillage': '🔧 outillage'}[result['etat']]
    lines += [f'**{head}** — constat, sans effet sur le verdict e2e ni sur `/merge`.'
              + (f' Raison : {safe(result["raison"], 300)}' if result.get('raison') else '')]
    if 'tirs' not in result:
        return lines
    lines += ['', f'- {len(result["tirs"])} tirs, {sum(t["cas"] for t in result["tirs"])} cas, '
              f'{sum(t["verifications"] for t in result["tirs"])} vérifications, {result["minutes"]} min ; écarts connus : {result["connus"]} ; '
              f'premier cas neuf : {result["depart_neuf"]}']
    for key, label in (('non_joues', 'Non joués, borne de durée atteinte'), ('pannes', 'En panne'),
                       ('muettes', 'Règles jamais vérifiées par les cas fixes')):
        if result[key]:
            lines.append(f'- {label} : {", ".join(result[key])}')
    for e in result['nouveaux']:
        rerun = f'`python Tools/epreuve/epreuve.py rejouer --depot {{clone d\'api-mail}} --seul {e["generateur"]} --rejoue {e["graine"]}`'
        lines += ['', f'### {"Question" if e["nature"] == "question" else "Constat"} — {e["regle"]}, {safe(e["genre"], 200)}', '',
                  f'- Campagne d\'origine : `{e["campagne"]}` ; {e["nombre"]} fois, tir {" et ".join(e["tirs"])} ; graine **{e["graine"]}**',
                  f'- Rejeu : {rerun}' + (' (gestes simultanés possibles : rejeu non garanti)' if e['simultane'] else ''),
                  f'- Plus petit exemple : {safe(e["exemple"])}']
    if result['nouveaux'] and commits is not None:
        lines += ['', f'**Merges depuis la dernière nuit sans écart** ({since or "aucune connue"}) :']
        for repo, entries in commits.items():
            lines += [f'- {repo} : ' + ('aucun' if not entries else '')] + [f'  - `{entry}`' for entry in entries]
    if result['disparus']:
        lines += ['', '**Corrigé ? À retirer de `tests/epreuves.json`** (les graines fixes ne le trouvent plus) :']
        lines += [f'- {k["generateur"]}, {k["regle"]}, {k["constat"]} : {safe(k["genre"], 200)}' for k in result['disparus']]
    return lines


def counters(result: dict) -> str:
    """Telegram : des compteurs, jamais un contenu généré."""
    if result['etat'] == 'absente':
        return 'épreuves : absentes'
    if result['etat'] == 'outillage':
        return 'épreuves : outillage'
    lacks = ''.join(f', {len(result[key])} {label}' for key, label in (
        ('non_joues', 'tir(s) non joué(s)'), ('pannes', 'en panne'), ('muettes', 'règle(s) non vérifiée(s)')) if result[key])
    gone = f', {len(result["disparus"])} à retirer' if result['disparus'] else ''
    return f'épreuves : {len(result["nouveaux"])} écart(s) nouveau(x), {result["connus"]} connus{gone}{lacks}'


def today() -> str:
    return datetime.date.today().isoformat()
