"""Compteurs de cohorte et indicateurs sans sorties brutes."""
import json
import time
from collections import Counter
from . import backlog, business, flow as f, hunter as h, ledger as l, observe, routing as r


def snapshot(db, session):
    db.execute('insert or replace into bh_coverage values(?,?,?)',
               (session, time.time(), json.dumps(observe.progress(db))))


def tasks(db, session, since=0, folder=None):
    verified = backlog.verified(db, folder)
    return sorted({x['action'] for x in db.execute("""select anomaly,action from bh_events e
                   where phase='publish' and category='PUBLISHED' and session=? and at>=?
                   and not exists(select 1 from bh_events p where p.seq<e.seq and p.anomaly=e.anomaly
                   and p.category=e.category and p.action=e.action)""", (session, since))
                   if verified.get(x['anomaly']) == x['action']})


def detail(db, aid):
    a = l.row(db, aid)
    if not a:
        return 'Dossier inconnu.'
    data = f.get(db, aid)
    out = [observe.line(a), f"Rejeux {a['reproductions']} · preuves {len(a['proofs'])} · version {(a['sha'] or '')[:12]}"]
    if data:
        out.append(f"{data['state']} · verdict {data['verdict']} · cycles restants {data['limit']-data['cycles']} · "
                   f"dernière progression {observe.stamp(data['progress'])} · reprise {observe.stamp(data['due'])}")
        out.extend(i['category'] + ' → ' + i['suggested_action'] for i in data['objections'])
        out.append('Historique ' + ' → '.join(x[0] for x in db.execute(
            "select json_extract(data,'$.state') from bh_log where id=? order by seq", (aid,))))
    if data and data['state'] == f.HUMAN and data.get('card'):
        out.append(data['card'])
    return '\n'.join(out)


def status(db):
    flows = [json.loads(x[0]) for x in db.execute('select data from bh_flow')] if 'bh_flow' in observe.tables(db) else []
    counts = Counter(x['state'] for x in flows)
    cats = Counter(i['category'] for x in flows if x['state'] in f.WORK or x['state'] in f.BLOCKS
                   for i in x['objections'])
    legacy = db.execute("select count(*) from bh_anomalies where operation=? and next_action!=?",
                        (l.HUMAN, f.HUMAN)).fetchone()[0]
    return [f"Attentes V2 à classifier {legacy}", f"Coordinateur V3 · mode {f.mode()} · tâches vérifiées {len(backlog.verified(db))}",
            f"Remédiations {counts[f.REPAIR]} · revues {counts[f.REVIEW]} · décisions humaines V3 {counts[f.HUMAN]}",
            'Objections ' + str(dict(cats.most_common(6))),
            *(f"{x['id']} · {x['state']} · reste {x['limit'] - x['cycles']} · {observe.stamp(x['progress'])}"
              for x in flows if x['state'] in f.WORK or x['state'] in f.BLOCKS)]


def card(data):
    story = data['proposal'].get(business.KEY)
    try:
        business.section(story)
    except ValueError:
        story = {}
    expected = story.get('expected_behavior', 'Préciser le comportement attendu sur un exemple fictif.')
    fields = {
        'Décision attendue': data.get('question', f'Confirmez-vous cette règle pour votre messagerie ? {expected}'),
        'Situation métier': story.get('situation', 'Le contexte du geste reste à préciser.'),
        'Problème constaté': story.get('problem', 'Le résultat rapporté reste à vérifier.'),
        'Risque potentiel': story.get('user_risk', 'Les conséquences pour votre activité restent incertaines.'),
        'Ce que BugHunter a déjà vérifié': story.get('evidence_summary', 'Aucun constat suffisamment précis.'),
        'Pourquoi l’automatisation ne peut pas conclure': (
            'Les essais ne permettent plus de départager les interprétations.' if data['cycles'] else
            'La règle applicable ou l’autorisation requise reste à confirmer.'),
        'Options proposées': f'Valider cette règle pour poursuivre la vérification — {expected} '
                             'Ou préciser une exception pour éviter une correction inadaptée.',
        'Recommandation': 'Conserver les preuves et préciser la règle avant toute transmission afin de protéger les autres usages.',
    }
    return '\n\n'.join(f'### {k}\n\n{f.e.redact(v, 1200)}' for k, v in fields.items())


def ratio(n, total):
    return observe.pct(n, total) if total else 'non mesuré'


def report(db, session):
    rows = db.execute('select * from bh_log where session=? order by seq', (session,)).fetchall()
    logs = [(x['phase'], json.loads(x['data'])) for x in rows]
    first = db.execute("""select * from bh_attempts a where kind='review' and session=?
                       and seq=(select min(seq) from bh_attempts where anomaly=a.anomaly and kind='review'
                       and category in ('APPROVED','REFUSED'))""", (session,)).fetchall()
    accepted = sum(x['category'] == 'APPROVED' for x in first)
    cohort = [l.load(x) for x in db.execute("""select a.* from bh_anomalies a join bh_jobs j on j.token=a.origin
                                            where j.session=?""", (session,))]
    confirmed = [a for a in cohort if a['confidence'] == 'CONFIRMED']
    edits = Counter(d['amendment'] for k, d in logs if k == 'amend' and d['reason'] != 'NO_PROGRESS')
    reviewed = [d for k, d in logs if k == 'review']
    # Un même grief maintenu ne peut être « résolu » qu'une fois par dossier.
    objections = set()
    cleared = set()
    for row in db.execute("select id,session,phase,data from bh_log where phase in ('enroll','review') order by seq"):
        data = json.loads(row['data'])
        aid = row['id']
        objections.update((aid, i['category'], i['expected_resolution']) for i in data['objections'])
        if row['phase'] == 'review' and data['verdict'] == 'ACCEPTED' and data['cycles']:
            cleared.update(x for x in objections if x[0] == aid)
    resolved = {d['id'] for d in reviewed if d['cycles'] and d['verdict'] == 'ACCEPTED'}
    repaired = {d['id'] for k, d in logs if k == 'amend'}
    linked = {d['id'] for _, d in logs if d['state'] == f.LINK}
    humans = {d['id'] for _, d in logs if d['state'] == f.HUMAN}
    delays = [x[0] for x in db.execute("""select b.at-a.discovered from bh_log b join bh_anomalies a on a.id=b.id
              where b.session=? and b.seq=(select min(seq) from bh_log where id=b.id and json_extract(data,'$.state')
              in ('READY_FOR_TASK','LINKED_TO_EXISTING','REJECTED','AWAITING_HUMAN'))""", (session,))]
    rejected = Counter(x[0] for x in db.execute("""select category from bh_events where session=? and phase='publish'
                       and category in ('CHECK_GATE','CHECK_DUPLICATE','PUBLISH_DISABLED','WAIT_PO','REVALIDATE')""",
                                               (session,)))
    made = backlog.verified(db)
    pending = db.execute("select min(discovered) from bh_anomalies where operation!='COMPLETED'").fetchone()[0]
    jobs = dict(db.execute('select kind,count(*) from bh_jobs where session=? group by kind', (session,)))
    (seen, total), (units, size), parts = observe.progress(db)
    prev = db.execute("""select data from bh_coverage where at<(select at from bh_coverage where session=?)
                      order by at desc limit 1""", (session,)).fetchone()
    old = json.loads(prev[0]) if prev else None
    ids = {x[0] for x in db.execute("select id from bh_anomalies where confidence='CONFIRMED' and decision!='DUPLICATE'")}
    delta = '' if not old else f" · variation du total {total-old[0][1]:+d} fonctionnalités, {size-old[1][1]:+d} unités"
    evolution = ' · '.join(f"{repo} {done}/{n}" +
                          (f" (variation {done-old[2].get(repo,[0,0])[0]:+d}/{n-old[2].get(repo,[0,0])[1]:+d})"
                           if old else '') for repo,(done,n) in parts.items())
    return '\n'.join([
        '', '## Découverte', f"Nouvelles investigations {jobs.get('discover',0)} · identifiants nouveaux {len(cohort)} · "
        f"confirmés {len(confirmed)} {dict(Counter(a['severity'] for a in confirmed))}",
        '## Contre-expertise', f"Revues V3 {len(reviewed)} · premier passage {accepted}/{len(first)} "
        f"({ratio(accepted,len(first))}) · refus initiaux {len(first)-accepted} · refus persistants "
        f"{sum(d['reason']=='NO_PROGRESS' for d in reviewed)} · objections résolues par correction (cumul) "
        f"{len(cleared)}/{len(objections)} ({ratio(len(cleared),len(objections))})",
        '## Remédiation', f"Dossiers repris {len(repaired)} · montages {edits['SETUP']} · assertions {edits['TEST']} · "
        f"recettes {edits['TEXT']} · preuves clients {edits['CLIENT']} · rapprochés {len(linked)} · "
        f"résolus {len(resolved)} · soumis à l’humain {len(humans)}",
        '## Production', f"Tâches vérifiées {tasks(db,session)} · liens {len(linked)} · confirmées distinctes "
        f"sans tâche vérifiée (cumul) {len(ids-made.keys())} · refus {dict(rejected)}",
        '## Couverture', f"Fonctionnalités restantes {total-seen} · unités vues {units}/{size} · "
        f"validées {observe.coverage(db)[2]}{delta} · {evolution}",
        '## Efficacité', f"Résolution après reprise {ratio(len(resolved),len(repaired | resolved))} · "
        f"transformation de la cohorte {ratio(sum(a['id'] in made for a in cohort),len(cohort))} · "
        f"délai moyen en secondes {round(sum(delays)/len(delays)) if delays else 'non mesuré'} · "
        f"plus ancien dossier ouvert en jours {int((time.time()-pending)/86400) if pending else 0} · "
        f"budget {sum(jobs.values())}/{h.CFG['budget']} {jobs}", ''])
