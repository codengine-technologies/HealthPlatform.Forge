"""Détecteur de cycle silencieux des couloirs de la forge (bot pilote-forge, automation « pilote-point »).

    python Tools/pilot/point.py precheck   # precheck Orca : 0 un silence NOUVEAU (le bot se réveille), 1 rien, 2 panne
    python Tools/pilot/point.py rapport    # les silences en cours, une ligne chacun (lecture seule, sort en 0)

Principe (bonne pratique de supervision : séparer la vie du processus de la progression du travail) :
- la **progression** d'un cycle se lit sur `origin/develop`, où chaque couloir pousse le journal de mesure
  (`metrics/timings.jsonl` : `step_start` et `step`) à chaque étape. Aucun accès aux VM, aucune écriture ;
- le **seuil** de chaque étape est son p95 mesuré sur le journal (plancher 30 min), pas un chiffre fixé à la main :
  `/e2e` est anormal à 40 min, `/develop` non ;
- une task qui **attend l'humain par construction** (question ouverte, étape en échec, fin de chaîne) n'est jamais
  un silence : Telegram l'a déjà signalée ;
- un même silence ne réveille le bot **qu'une fois** (état dans `metrics/.state/pilote-point.json`, non versionné).

Seules les tasks `wip-*` / `review-*` dont le `**Couloir**` est une VM (`forge-…`) sont suivies : le poste de l'humain
n'est pas surveillé.
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
ETAT = RACINE / 'metrics' / '.state' / 'pilote-point.json'
PLANCHER_MIN = 30
PREFIXE_VM = 'forge-'

# Étape qui peut suivre une étape finie (la chaîne de la règle 13, reprises comprises).
SUITES = {
    'start': ['develop'],
    'develop': ['review-code'],
    'review-code': ['develop', 'sonar'],
    'sonar': ['mutation', 'lint-angular'],  # lint-angular : couloirs encore sur la chaîne d'avant task-592
    'mutation': ['lint-angular'],
    'lint-angular': ['lint-mobile'],
    'lint-mobile': ['e2e'],
    'e2e': ['review'],
    'review': ['develop', 'tech-writer'],
    'tech-writer': [],
    'merge': [],
}


class OrigineIllisible(Exception):
    """origin/develop n'a pas pu être lu : on ne conclut rien."""


def lire_journal(texte):
    """Les événements d'étape par task, triés par date."""
    par_task = defaultdict(list)
    for ligne in texte.splitlines():
        try:
            r = json.loads(ligne)
        except ValueError:
            continue
        task = str(r.get('task', ''))
        if not task.startswith('task-') or r.get('type') not in ('step', 'step_start'):
            continue
        try:
            r['_ts'] = datetime.fromisoformat(r['ts'])
        except (KeyError, TypeError, ValueError):
            continue
        par_task[task].append(r)
    for events in par_task.values():
        events.sort(key=lambda e: e['_ts'])
    return par_task


def seuils(par_task):
    """Seuil de silence par étape, en minutes : p95 des durées réussies, plancher PLANCHER_MIN."""
    durees = defaultdict(list)
    for events in par_task.values():
        for e in events:
            if e.get('type') == 'step' and e.get('status') == 'ok' and e.get('duration_ms'):
                durees[e['step']].append(e['duration_ms'] / 60000)
    resultat = {}
    for etape, v in durees.items():
        v.sort()
        resultat[etape] = max(PLANCHER_MIN, round(v[int(0.95 * (len(v) - 1))]))
    return resultat


def diagnostic(events, maintenant, seuils_min):
    """Le silence d'une task s'il dépasse le seuil de l'étape en cours, sinon None."""
    if not events:
        return None
    dernier = events[-1]
    etape = dernier.get('step', '?')
    if dernier.get('type') == 'step_start':
        libelle, seuil = etape, seuils_min.get(etape, PLANCHER_MIN)
    elif dernier.get('status') == 'failed':
        return None                                   # attend l'humain, Telegram l'a dit
    else:
        suites = SUITES.get(etape)
        if suites == []:
            return None                               # fin de chaîne
        candidats = suites or []
        seuil = max([seuils_min.get(s, PLANCHER_MIN) for s in candidats] or [PLANCHER_MIN])
        libelle = f'après {etape}'
    silence = int((maintenant - dernier['_ts']).total_seconds() // 60)
    if silence <= seuil:
        return None
    return {'etape': libelle, 'silence_min': silence, 'seuil_min': seuil, 'depuis': dernier['ts']}


def suivies(fichiers):
    """task-id → couloir, pour les tasks wip-/review- d'un couloir VM. `fichiers` : chemin → contenu."""
    resultat = {}
    for chemin, contenu in fichiers.items():
        m = re.match(r'tasks/(wip|review)-(task-\d+)[_.]', chemin)
        c = re.search(r'^\*\*Couloir\*\*:\s*(\S+)', contenu or '', re.M)
        if m and c and c.group(1).startswith(PREFIXE_VM):
            resultat[m.group(2)] = c.group(1)
    return resultat


def question_ouverte(contenu):
    return bool(contenu) and not contenu.lstrip().startswith('Résolu')


def _git(*args, timeout=60):
    try:
        return subprocess.run(['git', *args], cwd=RACINE, capture_output=True, text=True, encoding='utf-8',
                              timeout=timeout, check=True).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        raise OrigineIllisible(' '.join(args[:2])) from exc


def lire_origin():
    """Ce que le détecteur lit d'origin/develop, après un fetch (jamais de merge : l'arbre n'est pas touché)."""
    _git('fetch', '-q', 'origin', 'develop', timeout=90)
    noms = _git('ls-tree', '--name-only', 'origin/develop', 'tasks/').split()
    fichiers = {n: _git('show', f'origin/develop:{n}') for n in noms if re.match(r'tasks/(wip|review)-task-', n)}
    questions = {}
    for n in _git('ls-tree', '--name-only', 'origin/develop', 'questions/').split():
        m = re.match(r'questions/(task-\d+)\.md$', n)
        if m:
            questions[m.group(1)] = _git('show', f'origin/develop:{n}')
    return {'fichiers': fichiers, 'journal': _git('show', 'origin/develop:metrics/timings.jsonl'),
            'questions': questions}


def silences(origine, maintenant):
    par_task = lire_journal(origine['journal'])
    seuils_min = seuils(par_task)
    resultat = []
    for task, couloir in sorted(suivies(origine['fichiers']).items()):
        if question_ouverte(origine['questions'].get(task)):
            continue
        d = diagnostic(par_task.get(task, []), maintenant, seuils_min)
        if d:
            resultat.append({'task': task, 'couloir': couloir, **d})
    return resultat


def precheck(maintenant, etat):
    try:
        courants = silences(lire_origin(), maintenant)
    except OrigineIllisible as exc:
        print(f'origin/develop illisible : {exc}', file=sys.stderr)
        return 2
    cles = {f"{s['task']}@{s['depuis']}" for s in courants}
    try:
        deja = set(json.loads(etat.read_text(encoding='utf-8')))
    except (OSError, ValueError):
        deja = set()
    try:
        etat.parent.mkdir(parents=True, exist_ok=True)
        etat.write_text(json.dumps(sorted(cles)), encoding='utf-8')
    except OSError:
        pass
    nouveaux = cles - deja
    for s in courants:
        if f"{s['task']}@{s['depuis']}" in nouveaux:
            print(ligne(s))
    return 0 if nouveaux else 1


def ligne(s):
    return (f"{s['task']} @{s['couloir']} : {s['etape']}, silencieux depuis {s['silence_min']} min "
            f"(seuil {s['seuil_min']} min)")


def main(argv):
    # Sous Windows, une console cp1252 ferait lever le premier accent : le precheck sortirait en erreur et Orca
    # sauterait la veille sans rien dire.
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding='utf-8', errors='replace')
        except (AttributeError, ValueError):
            pass
    maintenant = datetime.now(timezone.utc)
    if argv[:1] == ['precheck']:
        return precheck(maintenant, ETAT)
    if argv[:1] == ['rapport']:
        try:
            courants = silences(lire_origin(), maintenant)
        except OrigineIllisible as exc:
            print(f'origin/develop illisible : {exc}')
            return 2
        print('\n'.join(ligne(s) for s in courants) or 'aucun silence')
        return 0
    print(__doc__)
    return 64


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
