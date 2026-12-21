"""Mémoire locale. Un seul coordinateur, transactions courtes, bail par tentative."""
import hashlib
import json
import re
import sqlite3
import sys
import uuid
from contextlib import contextmanager, closing
from datetime import datetime, timedelta, time
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'.runtime'))
CFG = json.loads((HERE/'config.json').read_text('utf8'))
TZ = ZoneInfo(CFG['timezone'])
STATES = set('''UNEXPLORED QUEUED IN_PROGRESS PARTIAL NO_DEFECT_CONFIRMED UNVERIFIED
NOT_REPRODUCED AMBIGUOUS_CONTRACT INFRASTRUCTURE_ERROR FLAKY CONFIRMED_MINOR
CONFIRMED_MAJOR CONFIRMED_CRITICAL STALE TASK_CREATED'''.split())
PARTIAL = ('PARTIAL','INFRASTRUCTURE_ERROR','QUEUED')


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def window(now):
    now = now.astimezone(TZ)
    start, end = [time.fromisoformat(CFG[k]) for k in ('start','end')]
    day = now.date() - timedelta(days=int(start > end and now.time() < end))
    stop = datetime.combine(day + timedelta(days=int(start > end)),end,TZ)
    if datetime.combine(day,start,TZ) <= now < stop:
        return day.isoformat(), stop.timestamp()


@contextmanager
def tx(path):
    with closing(sqlite3.connect(path,timeout=30)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute('pragma journal_mode=WAL')
        db.execute('begin immediate')
        db.execute('''create table if not exists frontier(
          id text primary key, unit text, fingerprint text, versions text,
          state text, active integer, lease real default 0, owner text, last real default 0)''')
        db.execute('''create table if not exists history(
          token text primary key, id text, night text, started real, previous text,
          unit text, versions text, state text, result text)''')
        yield db


def refresh(path, units, blobs, versions):
    with tx(path) as db:
        db.execute('update frontier set active=0')
        follow = {}
        for r in db.execute('select unit,result from history where result is not null'):
            u = json.loads(r['unit'])
            if u.get('follow'):
                continue
            suggestions = json.loads(r['result']).get('discovery',{}).get('details',{}).get('next',[])
            if isinstance(suggestions,list):
                follow.setdefault((u.get('anchor'),u['axis']),set()).update(
                    s.strip() for s in suggestions[:3] if isinstance(s,str) and 8<=len(s.strip())<=200)
        units = list(units)
        units += [dict(u,scenario=s,hypothesis=s,follow=True,bucket='free',depth=3)
                  for u in units for s in sorted(follow.get((u.get('anchor'),u['axis']),()))]
        for u in units:
            key = digest([u.get(k) for k in ('component','feature','axis','scenario','anchor','depth','hypothesis')])
            fp = digest({n:blobs[n] for n in u['dependencies']})
            db.execute("""insert into frontier(id,unit,fingerprint,versions,state,active)
              values(?,?,?,?,'UNEXPLORED',1) on conflict(id) do update set
              active=1, unit=excluded.unit, versions=excluded.versions,
              state=case when fingerprint!=excluded.fingerprint and state!='UNEXPLORED'
              then 'STALE' else state end, fingerprint=excluded.fingerprint""",
                       (key,json.dumps(u),fp,json.dumps(versions)))


def bucket(slot):
    weights = CFG['weights']
    if sum(weights.values()) != 100 or min(weights.values()) < 0:
        raise ValueError('répartition invalide')
    credit = dict.fromkeys(weights,0)
    for _ in range(slot % 100+1):
        for k,w in weights.items():
            credit[k] += w
        winner = max(credit,key=credit.get)
        credit[winner] -= 100
    return winner


def claim(path, night, now, duration, budget, *, policy=None):
    with tx(path) as db:
        return claim_in(db, night, now, duration, budget, policy=policy)


def claim_in(db, night, now, duration, budget, *, policy=None):
    """Corps de claim sur une connexion déjà en transaction (copie en mémoire de la simulation comprise)."""
    for row in db.execute("select * from frontier where state='IN_PROGRESS' and lease<=?",(now,)).fetchall():
        db.execute("update history set state='PARTIAL' where token=?",(row['owner'],))
        db.execute("update frontier set state='PARTIAL' where id=?",(row['id'],))
    count = db.execute('select count(*) from history where night=?',(night,)).fetchone()[0]
    if count >= budget:
        return
    if policy:
        return policy(db,night,now,duration,count,budget)
    slot = db.execute('select count(*) from history').fetchone()[0]
    target = bucket(slot)
    prior = {}
    for r in db.execute('select unit,started from history order by started'):
        u = json.loads(r['unit'])
        prior[u['component']] = r['started']
        prior[u['feature']] = r['started']
    def rank(r):
        u = json.loads(r['unit'])
        group = {'STALE':'changed','UNEXPLORED':u['bucket']}.get(r['state'],'partial')
        return (group!=target,prior.get(u['component'],0),prior.get(u['feature'],0),
                r['last'],-u['score'],r['id'])
    rows = db.execute("""select * from frontier where active=1 and state in
      ('UNEXPLORED','STALE','PARTIAL','INFRASTRUCTURE_ERROR','QUEUED')
      and not exists(select 1 from history h where h.id=frontier.id and h.night=?
      and h.state='INFRASTRUCTURE_ERROR')""",(night,)).fetchall()
    if not rows:
        return
    return reserve(db,min(rows,key=rank),night,now,duration)


def reserve(db,r,night,now,duration):
    token = uuid.uuid4().hex
    db.execute("update frontier set state='IN_PROGRESS',owner=?,lease=?,last=? where id=?",
               (token,now+duration,now,r['id']))
    db.execute("insert into history values(?,?,?,?,?,?,?,'IN_PROGRESS',null)",
               (token,r['id'],night,now,r['state'],r['unit'],r['versions']))
    return dict(token=token,id=r['id'],previous=r['state'],unit=json.loads(r['unit']),
                versions=json.loads(r['versions']))


def finish(path, job, state, result, *, checkpoint=None):
    if state not in STATES:
        raise ValueError(state)
    with tx(path) as db:
        if not db.execute("""update frontier set state=?,owner=null where id=? and
                          owner=? and state='IN_PROGRESS'""",(state,job['id'],job['token'])).rowcount:
            return False
        if checkpoint:
            checkpoint(db)
        db.execute('update history set state=?,result=? where token=?',
                   (state,json.dumps(result),job['token']))
        return True


def fingerprint(p):
    def norm(s):
        return ' '.join(re.findall(r'\w+',s.casefold()))
    if p.get('cause'):
        return digest([norm(p[k]) for k in ('feature','invariant','cause')])
    return digest([norm(p[k]) for k in ('feature','invariant','trigger','symptom')]+[sorted(p['components'])])


def eligible(p,*,minor=False):
    if p.get('severity') not in ('MAJOR','CRITICAL') and not (minor and p.get('severity')=='MINOR'):
        return False
    if not all(p.get(k) is True for k in ('approved','unique','current','added')):
        return False
    if not all(p.get(k) for k in ('author','reviewer','source','assertion','test','invariant','components')):
        return False
    if p['author']==p['reviewer'] or not re.fullmatch('[a-f0-9]{40}',p.get('sha','')):
        return False
    return reproduced(p)


def reproduced(p):
    if not re.fullmatch(r'tests/[\w./-]+Tests\.cs',p.get('path','')) or '..' in p['path']:
        return False
    def red(run):
        out = run['output']
        return (run['exit']==1 and re.search(r'Failed\s+'+re.escape(p['test'])+r'(?=\s|$)',out)
                and re.search(r'Assert\.\w+\(\) Failure',p['assertion']) and p['assertion'] in out
                and not re.search(r'error (CS|TS|MSB|NU)\d|Build FAILED|Compilation failed|ECONNREFUSED',out,re.I))
    return 2 <= len(p['runs']) <= CFG['attempts'] and all(map(red,p['runs']))


def publish(folder,p,title,name,body,*,minor=False):
    if not eligible(p,minor=minor):
        return
    return write_task(folder,fingerprint(p),title,name,body)


def write_task(folder,fp,title,name,body,taken=()):
    """Écriture atomique et idempotente d'un todo : l'empreinte écrite empêche tout doublon après reprise.
    `taken` : noms de task files publiés ailleurs (origin/develop), pour ne jamais réutiliser un numéro."""
    numbers = [0]+[int(m[1]) for m in (re.search(r'task-(\d+)',n) for n in taken) if m]
    for f in folder.rglob('*.md'):
        if fp in f.read_text('utf8'):
            return
        m = re.search(r'task-(\d+)',f.name)
        if m:
            numbers.append(int(m[1]))
    tid = f'task-{max(numbers)+1:03}'
    filename = name(tid,title)
    if Path(filename).name != filename:
        raise ValueError(filename)
    import os
    temp = folder/('.bughunter-'+uuid.uuid4().hex)
    try:
        temp.write_text(body.replace('{task-id}',tid)+'\n\nEmpreinte BugHunter '+fp+'\n','utf8')
        os.link(temp,folder/filename)
    finally:
        temp.unlink(missing_ok=True)
    return tid
