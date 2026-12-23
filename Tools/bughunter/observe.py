"""Lecture seule : état courant, bilan V2 et simulation des décisions. Aucune VM, aucune écriture dans la base active.

Diffusion : identifiants, codes et compteurs seulement. Jamais de titre rédigé par le modèle, de source, de diff ou de
sortie brute (restrictions du bot Orca, SOUL.md règle 4).
"""
import json
import sqlite3
import time
from collections import Counter
from contextlib import closing
from datetime import datetime
from pathlib import Path
from . import evidence as e, hunter as h, ledger as l, routing as r

CONCLUSIVE = ('NO_DEFECT_CONFIRMED', 'TASK_CREATED', 'CONFIRMED_MINOR', 'CONFIRMED_MAJOR', 'CONFIRMED_CRITICAL',
              'NOT_REPRODUCED')
INFRA_FAMILIES = ('infra', 'version', 'planning', 'protocole')


def stamp(t):
    return datetime.fromtimestamp(t, h.TZ).strftime('%Y-%m-%d %H:%M:%S') if t else '—'


def tables(db):
    return {x[0] for x in db.execute("select name from sqlite_master where type='table'")}


def readonly(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    return db


def label(a):
    return r.LABELS.get(a['next_action'], a['next_action'] or '—')


def line(a, db=None):
    refused = ''
    if db is not None and a.get('review') == 'REFUSED' and 'bh_flow' not in tables(db):
        last = db.execute("""select cause from bh_attempts where anomaly=? and kind='review' and category='REFUSED'
                             order by seq desc limit 1""", (a['id'],)).fetchone()
        refused = f" · refus de la contre-expertise : {last[0]}" if last and last[0] else ''
    return (f"- {a['id']} · {a['repo']} · {a['component']}/{a['feature']} · {a['operation']} · "
            f"{a['confidence']} ({a['confidence_reason']}) · {a['severity']} · décision {a['decision']} · "
            f"motif {a['reason'] or '—'} · suite : {label(a)}" + (f" · tâche {a['task']}" if a['task'] else '')
            + (f" · erreur {a['error_category']}@{a['error_phase']}" if a['error_category'] else '') + refused)


# --------------------------------------------------------------------------------------------- état

def status(path, state, now=None):
    """Texte de `night status`. Ne prend aucun verrou, n'écrit rien."""
    now = now or time.time()
    out = ['# BugHunter — état (lecture seule)', '']
    marker = (Path(state) / 'enabled').is_file()
    v2 = h.CFG.get('v2', {})
    out.append(f"Activation : marqueur {'présent' if marker else 'absent'} · config {h.CFG['enabled']} · "
               f"V2 {v2.get('enabled')} · publication de tâches {v2.get('publish_tasks')} · push {v2.get('push_tasks')}")
    beat = Path(state) / 'active.json'
    active = json.loads(beat.read_text('utf8')) if beat.is_file() else {}
    if active and not active.get('ended'):
        out.append(f"Campagne active : {active['session']} depuis {stamp(active['started'])}, dernier signe de vie "
                   f"{int(now - active['updated'])} s · VM de recherche {', '.join(active.get('vms', [])) or '—'} · "
                   f"contre-expertise {active.get('reviewer') or '—'}")
        busy = sorted({j['vm'] for j in active.get('jobs', {}).values() if j.get('vm')} | set(active.get('vms', []))
                      | ({active['reviewer']} if active.get('reviewer') else set()))
        out.append('VM occupées par BugHunter : ' + (', '.join(busy) or 'aucune'))
    else:
        out.append('Campagne active : aucune' + (f" (dernière {active['session']}, terminée {stamp(active['ended'])})"
                                                 if active else ''))
    if not Path(path).exists():
        return '\n'.join(out + ['', 'Mémoire absente.'])
    with closing(readonly(path)) as db:
        names = tables(db)
        last = db.execute('select max(started) from history').fetchone()[0]
        out += ['', *progress_line(db).split('\n')]
        out += ['', '## Investigations en cours']
        jobs = {}
        if 'bh_jobs' in names:
            jobs = {x['token']: x for x in db.execute('select * from bh_jobs where ended is null')}
        running = db.execute("select * from history where state='IN_PROGRESS' order by started").fetchall()
        lease = {x['owner']: x['lease'] for x in db.execute("select owner,lease from frontier where state='IN_PROGRESS'")}
        for x in running:
            u = json.loads(x['unit'])
            j = jobs.get(x['token'])
            expiry = lease.get(x['token'])
            out.append(f"- {x['token']} · {u['component']}/{u['feature']} · {j['kind'] if j else 'v1'} · phase "
                       f"{j['phase'] if j else 'inconnue'} · VM {j['vm'] if j and j['vm'] else '—'} · bail "
                       + (f"{int(expiry - now)} s" if expiry and expiry > now else 'expiré'))
        if not running:
            out.append('Aucune.')
        out += ['', '## Investigations terminées']
        for night, n in db.execute("select night,count(*) from history where state!='IN_PROGRESS' "
                                   "group by night order by max(started) desc limit 5"):
            states = Counter(x[0] for x in db.execute('select state from history where night=?', (night,)))
            out.append(f"- {night} : {n} · " + ', '.join(f'{k} {v}' for k, v in sorted(states.items())))
        partial = db.execute("select count(*) from frontier where active=1 and state in "
                             "('PARTIAL','INFRASTRUCTURE_ERROR')").fetchone()[0]
        out += ['', '## Reprises en attente', f'Unités interrompues à reprendre : {partial}']
        if 'bh_anomalies' not in names:
            out += ['', 'Schéma V2 non migré : `python -m Tools.bughunter.night migrate --dry-run` pour simuler.',
                    f'Dernière activité connue : {stamp(last)}']
            return '\n'.join(out)
        from . import metrics3
        out.extend(metrics3.status(db))
        anomalies = [l.load(x) for x in db.execute('select * from bh_anomalies order by updated desc')]
        for a in anomalies:
            if a['operation'] in (l.RETRY, l.INFRA):
                due = f"échéance {stamp(a['due'])}" if a['operation'] == l.RETRY else 'bloquée'
                out.append(f"- {a['id']} · {a['operation']} · {a['error_category']}@{a['error_phase']} · "
                           f"reprises {a['retries']} · {due}")
        out += ['', f'## Anomalies détectées ({len(anomalies)})']
        out.extend(line(a) for a in anomalies)
        out += ['', '## Tâches et propositions']
        made = [a for a in anomalies if a['task'] or a['draft']]
        out.extend(f"- {a['id']} · " + (f"tâche {a['task']}" if a['task'] else f"proposition {Path(a['draft']).name}")
                   for a in made)
        if not made:
            out.append('Aucune.')
        event = db.execute('select max(at) from bh_events').fetchone()[0]
        out += ['', f'Dernière activité connue : {stamp(max(filter(None, (last, event)), default=None))}']
    return '\n'.join(out)


# --------------------------------------------------------------------------------------------- bilan

def coverage(db, night=None):
    active = dict(db.execute('select id,state from frontier where active=1'))
    rows = db.execute('select id,state,night from history order by started').fetchall()
    latest = {}
    for x in rows:
        latest[x['id']] = x['state']
    scope = {x['id'] for x in rows if night is None or x['night'] == night} & active.keys()
    open_units = {x[0] for x in db.execute("select unit from bh_anomalies where operation!='COMPLETED'")}
    validated = {u for u in scope if latest.get(u) in CONCLUSIVE and active[u] in CONCLUSIVE and u not in open_units}
    return len(active), len(scope), len(validated), len(scope - validated)


# Une unité n'est pas explorée tant qu'aucune investigation n'y a conclu (une panne d'infrastructure ne compte pas).
UNSEEN = ('UNEXPLORED', 'STALE', 'IN_PROGRESS', 'INFRASTRUCTURE_ERROR')


def pct(n, total):
    value = 100 * n / total if total else 0
    return (f'{value:.1f}' if value >= 1 or not n else f'{value:.2f}').replace('.', ',') + ' %'


def progress(db):
    """Couverture cumulée : (fonctionnalités vues, total), (unités vues, total), {composant: (vues, total)}.
    Fonctionnalité = communauté graphify (l.ZONE) ; elle est vue dès qu'une de ses unités a été explorée."""
    rows = db.execute(f"""select json_extract(unit,'$.component'), {l.ZONE}, state
                          from frontier where active=1""").fetchall()
    features, seen, parts = set(), set(), {}
    for component, feature, state in rows:
        features.add((component, feature))
        if state not in UNSEEN:
            seen.add((component, feature))
    for component, feature in features:
        done, total = parts.get(component, (0, 0))
        parts[component] = (done + ((component, feature) in seen), total + 1)
    units = sum(state not in UNSEEN for *_, state in rows)
    return (len(seen), len(features)), (units, len(rows)), dict(sorted(parts.items()))


def progress_line(db):
    (f, ft), (u, ut), parts = progress(db)
    return (f'Couverture : fonctionnalités {f}/{ft} ({pct(f, ft)}) · unités {u}/{ut} ({pct(u, ut)})\n'
            + 'fonctionnalités par dépôt : ' + ' · '.join(f'{k} {pct(d, t)}' for k, (d, t) in parts.items()))


def push_line(events):
    """Dernière issue du push de la vague : les tasks restées sur le poste sont invisibles des VM et de /pilote."""
    pushes = [x for x in events if x['category'] == 'PUSHED' or x['category'].startswith('PUSH_')]
    if not pushes:
        return ''
    last = pushes[-1]
    ids = (last['action'] or '').replace(',', ', ')
    if last['category'] == 'PUSHED':
        return f'poussées sur develop : {ids}\n'
    return f'⚠️ tasks restées sur le poste{" : " + ids if ids else ""} ({last["cause"]})\n'


def summary(db, night, since, failure=None):
    """Seul message Telegram d'une vague (décision humaine du 2026-12-21) : compteurs, identifiants des tasks créées et
    des questions écrites, couverture. Jamais le contenu d'un constat. Rien quand la vague n'a rien lancé et n'a pas
    échoué (une nuit compte plusieurs vagues)."""
    jobs = db.execute('select kind from bh_jobs where session=? and started>=?', (night, since)).fetchall()
    events = db.execute("""select category, action, anomaly, cause from bh_events where session=? and at>=?
                           and phase='publish' order by at""", (night, since)).fetchall()
    if not jobs and not failure:
        return None
    from . import metrics3
    folder = Path(db.execute('pragma database_list').fetchone()[2]).parent / 'tasks'
    tasks = metrics3.tasks(db, night, since, folder if folder.is_dir() else None)
    drafts = sorted({Path(a['draft']).name for a in (l.row(db, x['anomaly']) for x in events
                                                     if x['category'] == 'BUG_CONFIRMATION') if a and a['draft']})
    kinds = Counter(x['kind'] for x in jobs)
    # Toutes sessions : une anomalie qui attend l'humain doit se voir à chaque vague, pas seulement au rapport.
    waiting = [x['id'] for x in db.execute("select id from bh_anomalies where operation=? order by id", (l.HUMAN,))]
    head = ('⚠️ BugHunter — vague interrompue (' + e.redact(failure, 80) + ')') if failure else '📦 BugHunter — vague terminée'
    return (f'{head}\n{night} · investigations {len(jobs)} (exploration {len(jobs) - kinds["validate"]}, '
            f'validation {kinds["validate"]})\n'
            f'tasks créées {len(tasks)}{" : " + ", ".join(tasks) if tasks else ""} · questions à trancher '
            f'{len(drafts)}{" : " + ", ".join("questions/" + d for d in drafts) if drafts else ""}\n'
            + push_line(events)
            + (f'à arbitrer {len(waiting)} : {", ".join(waiting)} (night requeue / reject)\n' if waiting else '')
            + progress_line(db))


def bilan(db, night):
    """Bilan V2 en français. Identifiants et compteurs uniquement."""
    jobs = db.execute('select * from bh_jobs where session=? order by started', (night,)).fetchall()
    events = db.execute('select * from bh_events where session=?', (night,)).fetchall()
    tried = db.execute('select * from bh_attempts where session=?', (night,)).fetchall()
    touched = {x['anomaly'] for x in [*events, *tried] if x['anomaly']}
    anomalies = [a for i in sorted(touched) if (a := l.row(db, i))]
    found = {x['anomaly'] for x in tried if x['kind'] == 'discover'}
    conf = Counter(a['confidence'] for a in anomalies)
    infra = Counter(x['category'] for x in events
                    if e.CATEGORIES.get(x['category'], ('',))[0] in INFRA_FAMILIES and x['phase'] != 'decision')
    publish = Counter(x['category'] for x in events if x['phase'] == 'publish')
    from . import metrics3
    publish['PUBLISHED'] = len(metrics3.tasks(db, night))
    duplicates = (sum(x['category'] == 'DUPLICATE_FINDING' for x in events) + publish['EXISTING']
                  + publish['CHECK_DUPLICATE'] + sum(a['decision'] == 'DUPLICATE' for a in anomalies))
    starts = [x['started'] for x in jobs]
    ends = [x['ended'] for x in jobs if x['ended']]
    duration = int(max(ends) - min(starts)) if starts and ends else 0
    total, explored, validated, remaining = coverage(db, night)
    pending = [l.load(x) for x in db.execute("select * from bh_anomalies where operation!='COMPLETED' order by id")]
    title = ('lancements manuels du ' + night[7:]) if night.startswith('manuel-') else 'nuit du ' + night
    out = [f'# BugHunter V2 — {title}', '',
           f'Durée observée {duration} s · investigations {len(jobs)} '
           f"({', '.join(f'{k} {v}' for k, v in sorted(Counter(x['kind'] for x in jobs).items())) or 'aucune'})",
           f"Unités explorées {sum(x['kind'] in ('discover', 'resume', 'reinvestigate') for x in jobs)} · "
           f'anomalies détectées {len(found)} · examinées {len(anomalies)}',
           f"Confirmées {conf['CONFIRMED']} · probables {conf['PROBABLE']} · suspectées {conf['SUSPECTED']} · "
           f"faux positifs écartés {conf['REJECTED']}",
           f"Erreurs d’infrastructure {sum(infra.values())} "
           + (('(' + ', '.join(f'{k} {v}' for k, v in sorted(infra.items())) + ')') if infra else ''),
           f"Tests réparés automatiquement {sum(x['kind'] == 'repair' for x in tried)} · "
           f"investigations à reprendre {len(pending)}",
           f"Tâches de correction créées {publish['PUBLISHED']} · propositions de confirmation "
           f"{publish['BUG_CONFIRMATION']} · doublons évités {duplicates}",
           *progress_line(db).split('\n'),
           f'Session : unités investiguées {explored}/{total} · validées {validated}/{total} · '
           f'restant à investiguer {remaining} (parmi les explorées) · non explorée {total - explored}',
           '', '## Anomalies de la session']
    out.extend(line(a) for a in anomalies)
    if not anomalies:
        out.append("Aucune anomalie examinée. Une unité conclue ne garantit jamais l'absence de bugs.")
    out += ['', '## À reprendre (toutes sessions)']
    out.extend(line(a) for a in pending)
    if not pending:
        out.append('Rien.')
    out += ['', '## Investigations']
    out.extend(f"- {x['token']} · {x['kind']} · VM {x['vm'] or '—'} · {x['outcome'] or 'en cours'}"
               + (f" · {x['category']}" if x['category'] else '') for x in jobs)
    head = out.index('## Anomalies de la session')
    if 'bh_log' in tables(db):
        out.append(metrics3.report(db, night))
        out[0] = out[0].replace('BugHunter V2', 'BugHunter V3')
    return '\n'.join(out[:2] + ['- ' + x for x in out[2:head - 1]] + out[head - 1:]) + '\n'


# --------------------------------------------------------------------------------------------- simulation

def simulate(path, state, now=None, picks=6):
    """Décisions que prendrait le coordinateur, sur une copie en mémoire. Aucun effet externe."""
    now = now or time.time()
    c = l.cfg()
    out = ['# SIMULATION BugHunter V2 — aucune tâche, aucun push, aucune VM, base active intacte', '']
    with l.preview(path) as db:
        anomalies = [l.load(x) for x in db.execute('select * from bh_anomalies order by discovered')]
        out.append(f'Anomalies après migration de la copie : {len(anomalies)}')
        out += ['', '## Qualification et décision']
        for a in anomalies:
            route, level = e.route(a['severity'], a['confidence']) if a['severity'] else ('—', None)
            out.append(line(a, db) + f' · matrice {route}{" " + level if level else ""} · investigation {a["origin"]}')
        settled = r.settle(db, c, now, tasks=Path(state).parents[2] / 'tasks', po=Path(state) / 'po',
                           drafts=Path(state).parents[2] / 'questions', dry=True, session='simulation')
        out += ['', '## Publication (simulée)']
        out.extend(f'- {aid} → {what}' for aid, what in settled)
        if not settled:
            out.append('Aucune publication ni proposition à cette étape.')
        out += ['', f'## Ordre de traitement de la prochaine vague (budget {h.CFG["budget"]}, '
                    f'part réservée au neuf {c["new_share"]} %)']
        for i in range(picks):
            tiers = {a['id']: l.tier(a) for a in l.queue(db, now + i)}
            job = h.claim_in(db, 'simulation', now + i, 60, h.CFG['budget'], policy=l.select)
            if not job:
                break
            a = l.row(db, job['anomaly']) if job['anomaly'] else None
            out.append(f"{i + 1}. {job['kind']} · " + (f"{a['id']} (niveau {tiers.get(a['id'])}, {label(a)})" if a else
                                                      f"unité {job['unit']['component']}/{job['unit']['feature']}"))
    return '\n'.join(out) + '\n'
