"""Mémoire V2, additive. Les tables V1 (frontier, history) ne sont jamais réécrites par la migration.

bh_anomalies  une ligne par anomalie, unique par empreinte de déduplication
bh_jobs       une ligne par investigation (jeton de history) : type, VM, phase courante, issue
bh_attempts   historique des validations : découverte, rejeux, réparations, revue (append-only)
bh_events     diagnostics structurés et décisions (append-only)
bh_meta       version du schéma
"""
import json
import math
import re
import sqlite3
import time
from contextlib import closing, contextmanager
from pathlib import Path
from . import evidence as e, hunter as h, routing as r

SCHEMA = 2
PENDING, RUNNING, RETRY, INFRA, HUMAN, DONE = ('PENDING', 'RUNNING', 'RETRY_PENDING', 'BLOCKED_INFRA',
                                               'AWAITING_HUMAN', 'COMPLETED')
OPERATIONS = (PENDING, RUNNING, RETRY, INFRA, HUMAN, DONE)
# Actions qui demandent une VM. PUBLISH n'en fait pas partie : routing.settle publie en fin de vague, sans VM ; le
# réclamer gaspillait une VM et une unité de budget pour une investigation vide.
ACTIONABLE = ('VALIDATE', 'VALIDATE_OTHER_VM', 'REINVESTIGATE', 'REVIEW', 'RESUME')
COLUMNS = ('id', 'fingerprint', 'unit', 'repo', 'component', 'feature', 'scenario', 'code', 'site', 'severity',
           'confidence', 'confidence_reason', 'operation', 'decision', 'priority', 'next_action', 'reason',
           'error_category', 'error_phase', 'versions', 'sha', 'test', 'assertion', 'diff', 'runnable',
           'validation', 'reproductions', 'passes', 'attempts', 'retries', 'repairs', 'visits', 'vms', 'last_vm',
           'due', 'review', 'task', 'draft', 'known', 'multiple', 'origin', 'proofs', 'discovered',
           'investigated', 'updated')
JSONS = ('versions', 'vms', 'proofs', 'repairs_done')
TABLES = f'''
create table if not exists bh_meta(key text primary key, value text);
create table if not exists bh_anomalies(
  id text primary key, fingerprint text not null unique, unit text, repo text, component text, feature text,
  scenario text, code text, site text, severity text, confidence text, confidence_reason text,
  operation text not null, decision text, priority text, next_action text, reason text,
  error_category text, error_phase text, versions text, sha text, test text, assertion text, diff text,
  runnable integer default 0, validation text default 'OPEN', reproductions integer default 0,
  passes integer default 0, attempts integer default 0, retries integer default 0, repairs integer default 0,
  repairs_done text default '[]', visits integer default 0, vms text default '[]', last_vm text,
  due real default 0, review text, task text, draft text, known integer default 0, multiple integer default 0,
  origin text, proofs text default '[]', discovered real, investigated real, updated real);
create table if not exists bh_business(
  anomaly text primary key, sha text not null, story text not null);
create table if not exists bh_jobs(
  token text primary key, session text, kind text, anomaly text, unit text, vm text, phase text,
  started real, ended real, outcome text, category text);
create table if not exists bh_attempts(
  seq integer primary key autoincrement, anomaly text, token text, campaign text, session text, kind text,
  vm text, started real, seconds real, sha text, test_digest text, category text, rc integer, verdict text,
  repair text, cause text);
create table if not exists bh_events(
  seq integer primary key autoincrement, at real, session text, token text, anomaly text, unit text, vm text,
  phase text, category text, rc integer, seconds real, attempt integer, cause text, action text);
create index if not exists bh_attempts_anomaly on bh_attempts(anomaly);
create index if not exists bh_events_token on bh_events(token);
create index if not exists bh_jobs_unit on bh_jobs(unit);
'''


def cfg():
    return h.CFG['v2']


def validate(c=None):
    c = c or cfg()
    limits = [('infra_retries', 0, 2), ('repairs', 0, 2), ('backoff_seconds', 1, 86400),
              ('new_share', 10, 100), ('investigations_per_case', 1, 50), ('reproductions', 2, 5)]
    for key, lo, hi in limits:
        if type(c.get(key)) is not int or not lo <= c[key] <= hi:
            raise ValueError('configuration V2 invalide : ' + key)
    for key in ('enabled', 'publish_tasks', 'push_tasks', 'confirm_distinct_vms', 'auto_conformity'):
        if type(c.get(key)) is not bool:
            raise ValueError('configuration V2 invalide : ' + key)


def ensure(db):
    db.row_factory = sqlite3.Row
    for statement in filter(str.strip, TABLES.split(';')):
        db.execute(statement)
    db.execute("insert or ignore into bh_meta values('schema',?)", (str(SCHEMA),))


def row(db, aid):
    found = db.execute('select * from bh_anomalies where id=?', (aid,)).fetchone()
    return load(found) if found else None


def load(found):
    a = dict(found)
    for k in JSONS:
        if k in a:
            a[k] = json.loads(a[k] or '[]' if k != 'versions' else a[k] or '{}')
    return a


def store(db, a, now):
    a['updated'] = now
    keys = [k for k in (*COLUMNS, 'repairs_done') if k in a]
    values = [json.dumps(a[k], ensure_ascii=False) if k in JSONS else a[k] for k in keys]
    db.execute(f'insert into bh_anomalies({",".join(keys)}) values({",".join("?" * len(keys))}) '
               f'on conflict(id) do update set {",".join(k + "=excluded." + k for k in keys if k != "id")}',
               values)


def event(db, now, *, session=None, token=None, anomaly=None, unit=None, vm=None, phase='', category='',
          rc=None, seconds=0.0, attempt=0, cause='', action=''):
    db.execute('insert into bh_events(at,session,token,anomaly,unit,vm,phase,category,rc,seconds,attempt,cause,action)'
               ' values(?,?,?,?,?,?,?,?,?,?,?,?,?)',
               (now, session, token, anomaly, unit, vm, phase, category, rc if type(rc) is int else None,
                round(max(seconds or 0, 0), 3), attempt, e.redact(cause), action))


def attempt(db, now, *, anomaly, token, kind, vm=None, campaign=None, session=None, seconds=0.0, sha=None,
            diff=None, category='', rc=None, verdict='', repair='', cause=''):
    db.execute('insert into bh_attempts(anomaly,token,campaign,session,kind,vm,started,seconds,sha,test_digest,'
               'category,rc,verdict,repair,cause) values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
               (anomaly, token, campaign, session, kind, vm, now, round(max(seconds or 0, 0), 3), sha,
                h.digest(diff) if diff else None, category, rc if type(rc) is int else None, verdict, repair,
                e.redact(cause)))


def decide(db, a, now, *, session=None, token=None):
    """Applique la politique (routing.plan) et trace la décision quand elle change."""
    before = (a.get('operation'), a.get('next_action'), a.get('decision'))
    from . import flow
    if flow.get(db, a['id']):
        return a
    a.update(r.plan(a, cfg()))
    if (a['operation'], a['next_action'], a['decision']) != before:
        event(db, now, session=session, token=token, anomaly=a['id'], unit=a.get('unit'), phase='decision',
              category=a['confidence'] or '', action=f"{a['decision']}:{a['next_action']}", cause=a.get('reason') or '')
    store(db, a, now)
    return a


def upsert(db, found, *, unit, unit_id, versions, token, now, proof=None, candidate=None, diff=None, session=None):
    """Une empreinte = une anomalie. Une nouvelle observation ne dégrade jamais une preuve acquise."""
    old = db.execute('select * from bh_anomalies where fingerprint=?', (found['fp'],)).fetchone()
    candidate = candidate or {}
    from . import flow
    if old and flow.mode() in flow.ENABLED and old['confidence_reason'] != 'HUMAN_REJECTED':
        # Même texte ne vaut pas même défaut. Identité stable pour le même cas au même SHA.
        identity = (found['repo'], versions.get(found['repo']), found.get('site'), candidate.get('test'),
                    h.digest(diff), unit.get('scenario'))
        previous = (old['repo'], old['sha'], old['site'], old['test'], h.digest(old['diff']), old['scenario'])
        if identity != previous or not candidate.get('test'):
            found = dict(found, fp=h.digest([found['fp'], identity, unit_id]))
            old = db.execute('select * from bh_anomalies where fingerprint=?', (found['fp'],)).fetchone()
    if old:
        a = load(old)
        if flow.get(db, a['id']):
            if proof and proof not in a['proofs']:
                a['proofs'].append(proof)
                store(db, a, now)
            return a
        if a['confidence'] == 'REJECTED' and found['confidence'] == 'PROBABLE' and \
                a['confidence_reason'] != 'HUMAN_REJECTED':
            # Une nouvelle preuve expérimentale rouvre une hypothèse écartée par les rejeux ; l'historique reste.
            # Un rejet humain (night reject) ne se rouvre jamais seul.
            a.update(confidence='PROBABLE', confidence_reason=found['reason'], validation='OPEN', passes=0)
        elif e.CONFIDENCE.index(found['confidence']) < e.CONFIDENCE.index(a['confidence']) and \
                a['confidence'] != 'REJECTED' and found['confidence'] != 'REJECTED':
            a.update(confidence=found['confidence'], confidence_reason=found['reason'])
        if found['runnable'] and not a['runnable']:
            a.update(runnable=1, diff=diff, test=candidate.get('test'), assertion=candidate.get('assertion'),
                     sha=versions.get(found['repo']), validation='OPEN')
        a['visits'] += 1
        a['investigated'] = now
        if proof and proof not in a['proofs']:
            a['proofs'].append(proof)
        event(db, now, session=session, token=token, anomaly=a['id'], unit=unit_id, phase='discover',
              category='DUPLICATE_FINDING', action='MERGED')
    else:
        a = dict(id='BH-' + found['fp'][:16], fingerprint=found['fp'], unit=unit_id, repo=found['repo'],
                 component=unit.get('component'), feature=unit.get('feature'), scenario=unit.get('scenario'),
                 code=found.get('code'), site=e.redact(found.get('site'), 160), severity=found['severity'],
                 confidence=found['confidence'], confidence_reason=found['reason'], operation=PENDING,
                 decision=None, priority=None, next_action=None, reason=None, error_category=None, error_phase=None,
                 versions=versions, sha=versions.get(found['repo']), test=candidate.get('test'),
                 assertion=candidate.get('assertion'), diff=diff if found['runnable'] else None,
                 runnable=int(found['runnable']), validation='OPEN', reproductions=0, passes=0, attempts=0,
                 retries=0, repairs=0, repairs_done=[], visits=1, vms=[], last_vm=None, due=0, review=None,
                 task=None, draft=None, known=int(found['known']), multiple=int(found['multiple']), origin=token,
                 proofs=[proof] if proof else [], discovered=now, investigated=now)
    return decide(db, a, now, session=session, token=token)


def retry(db, a, category, now, *, vm=None, phase='', rc=None, cause='', session=None, token=None, seconds=0.0):
    """Incident technique. Les preuves et la confiance restent intactes."""
    c = cfg()
    a.update(error_category=category, error_phase=phase, last_vm=vm or a.get('last_vm'))
    if category == 'DEADLINE':
        a.update(operation=RETRY, due=now, next_action=a.get('next_action') or 'RESUME')
        action = 'RESUME'
    elif category == 'VERSION_MOVED':
        # Pas une panne : la référence a avancé. La preuve reste attachée à son SHA ; on revalide sur la pointe.
        a.update(review=None, validation='OPEN', reproductions=0, operation=PENDING, due=0, next_action=None)
        if a['confidence'] == 'CONFIRMED':
            a.update(confidence='PROBABLE', confidence_reason='CONFIRMED_ON_OLDER_SHA')
        a.update(r.plan(a, c))
        action = 'REVALIDATE'
    elif category in e.BLOCKING:
        a.update(operation=INFRA, next_action='CHECK_INFRA', reason=category)
        action = 'CHECK_INFRA'
    elif category in e.TRANSIENT and a['retries'] < c['infra_retries']:
        a.update(retries=a['retries'] + 1, operation=RETRY, due=now + c['backoff_seconds'] * 2 ** a['retries'])
        action = 'RETRY_OTHER_VM' if category in e.OTHER_VM else 'RETRY'
    else:
        a.update(operation=INFRA, next_action='CHECK_INFRA', reason='RETRY_LIMIT' if category in e.TRANSIENT
                 else category)
        action = 'CHECK_INFRA'
    event(db, now, session=session, token=token, anomaly=a['id'], unit=a.get('unit'), vm=vm, phase=phase,
          category=category, rc=rc, seconds=seconds, attempt=a['retries'], cause=cause, action=action)
    store(db, a, now)
    return a


def legacy_category(incident):
    found = re.fullmatch(r'CalledProcessError (-?\d+)', incident or '')
    rc = int(found[1]) if found else None
    category = {255: 'VM_UNAVAILABLE', 3: 'LOCKED', 124: 'TIMEOUT', 137: 'TIMEOUT'}.get(rc, 'REPLAY_FAILED')
    return category, rc


def migrate(db, proofs=None, now=None):
    """Création des tables et import des seules investigations absentes. Idempotent, sans perte."""
    validate()
    ensure(db)
    now = now or time.time()
    for hist in db.execute('select * from history where token not in (select token from bh_jobs)').fetchall():
        record = json.loads(hist['result'] or '{}')
        if proofs and re.fullmatch('[a-f0-9]{32}', hist['token']):
            file = Path(proofs) / (hist['token'] + '.json')
            if not record and file.is_file():
                record = json.loads(file.read_text('utf8'))
        import_record(db, hist, record, now, proofs)
    # Une politique changée (décision humaine) s'applique aussi aux anomalies qui attendent déjà : seules celles qui
    # ne sont ni en cours, ni en reprise, ni bloquées sont réévaluées. decide() ne trace que ce qui change.
    for found in db.execute(f"select * from bh_anomalies where operation in ('{PENDING}','{HUMAN}')").fetchall():
        decide(db, load(found), now, session='politique')


def import_record(db, hist, record, now, proofs=None):
    token, unit = hist['token'], json.loads(hist['unit'])
    end = record.get('end') or hist['started']
    db.execute('insert into bh_jobs values(?,?,?,?,?,?,?,?,?,?,?)',
               (token, hist['night'], 'discover', None, hist['id'], record.get('vm'), 'legacy', hist['started'],
                None if hist['state'] == 'IN_PROGRESS' else end, hist['state'], None))
    discovery = record.get('discovery') or {}
    count = len(e.audit.parse_findings(discovery.get('report', '')))
    proof = f'state/proofs/{token}.json' if proofs and (Path(proofs) / (token + '.json')).is_file() else None
    for i in range(count):
        found = e.assess(discovery, i)
        candidate = (discovery.get('details') or {}).get('candidate') or {}
        versions = (record.get('job') or {}).get('versions') or json.loads(hist['versions'] or '{}')
        a = upsert(db, found, unit=unit, unit_id=hist['id'], versions=versions, token=token, now=end, proof=proof,
                   candidate=candidate if count == 1 else {}, diff=(discovery.get('diffs') or {}).get(found['repo']),
                   session=hist['night'])
        a.update(investigated=end, discovered=min(a.get('discovered') or end, hist['started']))
        attempt(db, end, anomaly=a['id'], token=token, kind='discover', vm=record.get('vm'),
                session=hist['night'], seconds=end - hist['started'], sha=a['sha'], category='DISCOVERED',
                verdict=found['reason'])
        a['attempts'] += 1
        if record.get('vm') and record['vm'] not in a['vms']:
            a['vms'].append(record['vm'])
        if record.get('incident'):
            # V1 : l'incident après découverte survient au rejeu, sans diagnostic. La preuve reste.
            category, rc = legacy_category(record['incident'])
            phase = 'replay' if 'replay' not in record else 'review'
            attempt(db, end, anomaly=a['id'], token=token, kind=phase, vm=record.get('vm'), session=hist['night'],
                    category=category, rc=rc, cause=f'code {rc} sans diagnostic (V1)')
            a['attempts'] += 1
            retry(db, a, category, end, vm=record.get('vm'), phase=phase, rc=rc, session=hist['night'],
                  token=token, cause=f'code {rc} sans diagnostic (V1)')
        else:
            store(db, a, end)


@contextmanager
def preview(path):
    """Copie cohérente (WAL compris) en mémoire, migrée. La base active est ouverte en lecture seule."""
    if not Path(path).exists():
        raise FileNotFoundError('mémoire absente')
    with closing(sqlite3.connect(':memory:')) as db:
        with closing(sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)) as src:
            src.backup(db)
        db.row_factory = sqlite3.Row
        with db:
            migrate(db, Path(path).parent / 'proofs')
        yield db


def backup(path, target):
    """Sauvegarde par l'API sqlite3, jamais une copie du fichier ouvert."""
    with Path(target).open('xb'):
        pass
    with closing(sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)) as src, \
            closing(sqlite3.connect(target)) as dst:
        src.backup(dst)


# ------------------------------------------------------------------------------------------------ sélection

def recover(db, now, session=None):
    """Investigation RUNNING dont le bail a expiré (V1 a repassé la ligne en PARTIAL) : reprise, preuves gardées."""
    for found in db.execute("""select a.* from bh_anomalies a where a.operation='RUNNING' and not exists(
            select 1 from frontier f where f.id=a.unit and f.state='IN_PROGRESS')""").fetchall():
        retry(db, load(found), 'INTERRUPTED', now, phase='lease', session=session, cause='bail expiré')
    db.execute("""update bh_jobs set ended=?,outcome='INTERRUPTED',category='INTERRUPTED' where ended is null and
               token in (select token from history where state!='IN_PROGRESS')""", (now,))


def tier(a):
    """Ordre de priorité des reprises (section 8 de la mission). Le neuf a sa part réservée à part."""
    if a['severity'] in ('CRITICAL', 'MAJOR') and a['confidence'] in ('PROBABLE', 'SUSPECTED'):
        return 0
    if a['operation'] == RETRY and a['error_category'] in e.TRANSIENT:
        return 1
    return 2


def queue(db, now):
    """Anomalies dues, sans bail en cours, dans l'ordre de traitement."""
    rows = db.execute(f"""select a.* from bh_anomalies a join frontier f on f.id=a.unit
        where a.operation in ('PENDING','RETRY_PENDING') and a.due<=? and f.state!='IN_PROGRESS'
        and a.next_action in ({','.join('?' * len(ACTIONABLE))})""", (now, *ACTIONABLE)).fetchall()
    items = [load(x) for x in rows if x['visits'] < cfg()['investigations_per_case']]
    return sorted(items, key=lambda a: (tier(a), e.LEVELS.index(a['severity']) if a['severity'] in e.LEVELS else 9,
                                        a['due'], a['id']))


def interrupted_units(db, now):
    """Unités dont la découverte a échoué pour une raison transitoire, sans anomalie, dans la limite des reprises."""
    c = cfg()
    out = []
    for f in db.execute("""select * from frontier where active=1 and state in ('PARTIAL','INFRASTRUCTURE_ERROR')
            and id not in (select unit from bh_anomalies where operation!='COMPLETED')""").fetchall():
        jobs = db.execute("select * from bh_jobs where unit=? order by started desc", (f['id'],)).fetchall()
        failed = 0
        for j in jobs:
            if j['category'] in e.TRANSIENT or j['outcome'] in ('PARTIAL', 'INFRASTRUCTURE_ERROR', 'INTERRUPTED'):
                failed += 1
            else:
                break
        last = jobs[0]['ended'] or jobs[0]['started'] if jobs else 0
        if failed <= c['infra_retries'] and last + c['backoff_seconds'] * 2 ** max(failed - 1, 0) <= now:
            out.append(f)
    return out


# Fonctionnalité d'une unité : sa communauté graphify (fichiers qui travaillent ensemble), sinon dépôt/nom de domaine.
ZONE = ("coalesce('c'||json_extract(unit,'$.community'), "
        "json_extract(unit,'$.component')||'/'||json_extract(unit,'$.feature'))")


def select(db, night, now, duration, count, budget):
    """Politique V2 de hunter.claim : reprises prioritaires, avec une part du budget réservée au neuf."""
    recover(db, now, night)
    c = cfg()
    used = db.execute("select count(*) from bh_jobs where session=? and kind!='discover'", (night,)).fetchone()[0]
    cap = budget - math.ceil(budget * c['new_share'] / 100)
    pending = queue(db, now)
    # Décision humaine du 2026-12-21 : une fonctionnalité jamais vue passe avant un nouvel axe d'une fonctionnalité
    # déjà explorée ou en cours. Fonctionnalité = communauté graphify du symbole d'ancrage (ZONE).
    fresh = db.execute(f"""select * from frontier where active=1 and state in ('UNEXPLORED','STALE')
        and id not in (select unit from bh_anomalies where operation!='COMPLETED')
        order by state='STALE',
                 {ZONE} in (select {ZONE} from frontier where active=1 and state not in ('UNEXPLORED','STALE')),
                 json_extract(unit,'$.bucket')!=?, json_extract(unit,'$.score') desc, id limit 1""",
                       (h.bucket(count),)).fetchone()
    retake = interrupted_units(db, now)
    from . import flow
    if flow.mode() in flow.ENABLED:
        return flow.select(db, night, now, duration, count, budget, fresh, pending, retake)
    # Ordre stable : niveau 0, puis reprises techniques (anomalies et unités), puis le reste.
    work = sorted([(tier(a), 0, a) for a in pending] + [(1, 1, u) for u in retake], key=lambda x: x[:2])
    if work and (used < cap or fresh is None):
        _, unit_only, item = work[0]
        if unit_only:
            return begin(db, h.reserve(db, item, night, now, duration), night, now, 'resume', None)
        a = item
        kind = 'reinvestigate' if a['next_action'] == 'REINVESTIGATE' else 'validate'
        frontier = db.execute('select * from frontier where id=?', (a['unit'],)).fetchone()
        job = h.reserve(db, frontier, night, now, duration)
        a.update(operation=RUNNING, visits=a['visits'] + 1, investigated=now)
        store(db, a, now)
        return begin(db, job, night, now, kind, a)
    if fresh is None:
        return None
    return begin(db, h.reserve(db, fresh, night, now, duration), night, now, 'discover', None)


def begin(db, job, night, now, kind, a):
    db.execute('insert into bh_jobs values(?,?,?,?,?,?,?,?,?,?,?)',
               (job['token'], night, kind, a and a['id'], job['id'], None, 'reserve', now, None, None, None))
    event(db, now, session=night, token=job['token'], anomaly=a and a['id'], unit=job['id'], phase='reserve',
          category='RESERVED', action=kind)
    return dict(job, kind=kind, anomaly=a and a['id'])


def phase(path, job, name, vm=None):
    with h.tx(path) as db:
        db.execute('update bh_jobs set phase=?,vm=coalesce(?,vm) where token=?', (name, vm, job['token']))


def lease(db, job):
    return db.execute("select 1 from frontier where id=? and owner=? and state='IN_PROGRESS'",
                      (job['id'], job['token'])).fetchone() is not None
