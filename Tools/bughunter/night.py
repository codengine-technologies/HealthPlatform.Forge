"""Une vague par réveil nocturne Orca ou demande manuelle de journée."""
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import threading
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager, ExitStack
from datetime import datetime
from . import hunter as h
from .mapping import STATE,ROOT,git
from .territories import index
from .qualification import qualify,audit

DB = STATE/'memory.sqlite'
CFG = h.CFG
SSH = ['ssh','-o','BatchMode=yes','-o','ConnectTimeout=5']
REVIEW = threading.Lock()


@contextmanager
def lock():
    STATE.mkdir(exist_ok=True)
    with (STATE/'night.lock').open('a+b') as f:
        f.seek(0)
        if os.name=='nt':
            import msvcrt
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def free(vm):
    cmd = 'cd ~/HealthPlatform && python3 Tools/e2e/nightly.py busy && command -v bwrap && ~/.local/bin/codex login status'
    try:
        return subprocess.run(SSH+[vm,cmd],capture_output=True,timeout=25).returncode==0
    except subprocess.TimeoutExpired:
        return False


def workers():
    listing = subprocess.check_output(['orca','environment','list'],text=True,timeout=15)
    hosts = sorted(set(re.findall(r'\bforge-\d+\b',listing)))
    with ThreadPoolExecutor(6) as pool:
        return [v for v,ok in zip(hosts,pool.map(free,hosts)) if ok][:min(CFG['workers'],3)]


def dispatch(vm,request,deadline):
    sha = git(ROOT,'rev-parse','HEAD').decode().strip()
    if not re.fullmatch('[a-f0-9]{40}',sha):
        raise ValueError('révision')
    seconds = int(deadline-time.time())
    if seconds<90:
        raise TimeoutError()
    # Contrôler toutes les données entrantes, avant d'ajouter l'UUID local
    # que le protocole de worker appelle « token ».
    incoming = json.dumps(request,ensure_ascii=False)
    if 'token' in request or any(rx.search(incoming) for _,rx in audit.SENSITIVE):
        raise ValueError('entrée sensible')
    request.update(token=uuid.uuid4().hex,minutes=max(1,(seconds-30)//60))
    payload = json.dumps(request,ensure_ascii=False)
    cmd = (f'set -eo pipefail; umask 077; cd ~/HealthPlatform; git fetch -q origin develop; '
           f'git diff --exit-code --quiet {sha} origin/develop -- Tools/bughunter Tools/audit CLAUDE.md AGENTS.md; '
           'dir=$(mktemp -d); git archive origin/develop Tools/audit Tools/bughunter '
           'Docs/audits/code/registre.md | tar -x -C "$dir"; cd "$dir"; '
           f'timeout -k 10 {seconds-15} python3 -m Tools.bughunter.worker')
    result = subprocess.run(SSH+[vm,cmd],input=payload.encode(),timeout=seconds,capture_output=True,check=True)
    if any(rx.search(result.stdout.decode()) for _,rx in audit.SENSITIVE):
        raise ValueError('sortie sensible')
    return json.loads(result.stdout)


def investigate(job,vm,reviewer,deadline):
    u = job['unit']
    scope = {u['component'],*u['peers']}
    job['versions'] = {k:v for k,v in job['versions'].items() if k in scope}
    record = dict(job=job,vm=vm)
    proof = STATE/'proofs'/(job['token']+'.json')
    proof.parent.mkdir(exist_ok=True)
    def save(key,value):
        record[key] = value
        tmp = proof.with_suffix('.tmp')
        tmp.write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf8')
        tmp.replace(proof)
    def remote(host,mode,data):
        if mode=='review':
            with REVIEW:
                return dispatch(host,dict(mode=mode,versions=job['versions'],**data),deadline)
        return dispatch(host,dict(mode=mode,versions=job['versions'],**data),deadline)
    state = 'INFRASTRUCTURE_ERROR'
    try:
        save('started',time.time())
        discovery = remote(vm,'discover',dict(unit=u))
        save('discovery',discovery)
        state = qualify(job,vm,reviewer,discovery,remote,save)
    except (TimeoutError,subprocess.TimeoutExpired):
        state = 'PARTIAL'
    except Exception as exc:
        save('incident',type(exc).__name__+' '+str(getattr(exc,'returncode','')))
    finally:
        record['end'] = time.time()
        h.finish(DB,job,state,record)


def report(db,night,folder):
    with h.tx(db) as con:
        rows = list(con.execute('select * from history where night=? order by started',(night,)))
        totals = Counter()
        done = Counter()
        fresh = []
        for r in con.execute('select unit,state,last from frontier where active=1'):
            u = json.loads(r['unit'])
            dims = ['unités','composant '+u['component'],'axe '+u['axis'],'fonction '+u['feature'],
                    'communauté '+str(u['community']),'scénario '+u['scenario']]
            if u.get('peers'):
                dims.append('parcours '+u['component']+' / '+','.join(u['peers']))
            totals.update(dims)
            if r['state'] in ('NO_DEFECT_CONFIRMED','TASK_CREATED','CONFIRMED_MAJOR','CONFIRMED_CRITICAL','CONFIRMED_MINOR'):
                done.update(dims)
                fresh.append(r['last'])
    records = [json.loads(r['result'] or '{}') for r in rows]
    confirmed = Counter(r.get('confirmed') for r in records)
    findings = [f for r in records for f in audit.parse_findings(r.get('discovery',{}).get('report',''))]
    tasks = [r['task'] for r in records if r.get('task')]
    states = Counter(r['state'] for r in rows)
    prior = Counter(r['previous'] for r in rows)
    end = max([r.get('end',0) for r in records]+[0])
    duration = max(0,int(end-rows[0]['started'])) if rows else 0
    title = ('lancements manuels du '+night[7:]) if night.startswith('manuel-') else 'nuit du '+night
    lines = [f'# BugHunter — {title}', f'Durée observée {duration} s',
             f"Nouvelles unités {prior['UNEXPLORED']} · reprises {prior['PARTIAL']} · invalidées reprises {prior['STALE']}",
             f"Constats examinés {len(findings)} · critiques {confirmed['CRITICAL']} · majeurs {confirmed['MAJOR']}",
             f"Mineurs écartés {sum(f['fields'].get('gravité')=='mineur' for f in findings)} · non reproduits {states['NOT_REPRODUCED']}",
             f"Tâches créées {len(tasks)} "+' '.join(tasks),
             f"Doublons {sum(bool(r.get('duplicate')) for r in records)}/{len(findings)} · reproduits et validés {sum(confirmed[k] for k in ('MAJOR','CRITICAL'))}/{len(findings)}"]
    if not confirmed['CRITICAL'] and not confirmed['MAJOR']:
        lines.append("Aucun nouveau bug critique ou majeur n'a été confirmé durant cette session.")
    for row,r in zip(rows,records):
        u = json.loads(row['unit'])
        lines.append(f"- {row['token']} · {u['component']} · {u['feature']} · {row['state']} {r.get('incident','')} · {row['versions']}")
    incident = folder/(night+'.log')
    if incident.exists():
        lines.extend(['## Incidents du coordinateur',incident.read_text('utf8')[-2000:]])
    lines.append('## À poursuivre')
    lines.extend(r['id'] for r in rows if r['state'] in (*h.PARTIAL,'IN_PROGRESS','UNVERIFIED','FLAKY','AMBIGUOUS_CONTRACT'))
    lines.append('## Couverture des unités actives par dimension')
    lines.append('Une unité conclue ne garantit jamais l’absence de bugs. Fraîches à 30 jours parmi les conclusions '+str(sum(t>time.time()-2592000 for t in fresh))+'/'+str(len(fresh)))
    lines.extend(f'- {k} — {done[k]}/{n} ({100*done[k]/n:.1f} %)' for k,n in sorted(totals.items()))
    folder.mkdir(exist_ok=True)
    (folder/(night+'.md')).write_text('\n\n'.join(lines)+'\n','utf8')


def wave(night,stop):
    try:
        if time.time()+60*CFG['margin']>=stop:
            return
        index(fetch=True)
        hosts = workers()
        if not hosts:
            raise RuntimeError('aucune VM libre')
        reviewer = hosts.pop() if len(hosts)>1 else None
        with ThreadPoolExecutor(len(hosts)) as pool:
            jobs = []
            for vm in hosts:
                now = time.time()
                if now+60*CFG['margin']>=stop:
                    break
                deadline = min(stop-30,now+60*CFG['minutes'])
                job = h.claim(DB,night,now,deadline-now,CFG['budget'])
                if not job:
                    break
                jobs.append(pool.submit(investigate,job,vm,reviewer,deadline))
            for future in jobs:
                future.result()
    except Exception as exc:
        folder = STATE/'reports'
        folder.mkdir(exist_ok=True)
        with (folder/(night+'.log')).open('a',encoding='utf8') as log:
            print(datetime.now(h.TZ).isoformat(),type(exc).__name__,file=log)
        raise
    finally:
        report(DB,night,STATE/'reports')


def exhausted(session):
    if CFG['budget']<=0:
        return True
    if not DB.exists():
        return False
    with closing(sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True)) as con:
        used = con.execute('select count(*) from history where night=?',(session,)).fetchone()[0]
        return used>=CFG['budget']


def main(args):
    manual = args in (['manual'],['manual','--check'])
    if not manual and args not in (['tick'],['precheck']):
        return 64
    if not (CFG['enabled'] or (STATE/'enabled').is_file()):
        if manual:
            print('BugHunter est désactivé.')
        return 1
    if not 1<=CFG['workers']<=3 or CFG['attempts']<3 or CFG['margin']<1:
        return 'configuration refusée'
    if not manual and not h.window(datetime.now(h.TZ)):
        return 1
    with ExitStack() as stack:
        try:
            stack.enter_context(lock())
        except OSError:
            if manual:
                print('Verrou indisponible ou session déjà en cours.')
            return 1
        now = datetime.now(h.TZ)
        current = h.window(now)
        margin = 60*CFG['margin']
        if manual:
            start = h.datetime.combine(now.date(),h.time.fromisoformat(CFG['start']),h.TZ)
            if start<now:
                start += h.timedelta(days=1)
            if current or now.timestamp()+margin>=start.timestamp():
                print('Lancement refusé pendant la nuit ou sa marge de préparation.')
                return 1
            session = 'manuel-'+now.date().isoformat()
            if exhausted(session):
                print('Budget manuel du jour épuisé.')
                return 1
            if args==['manual','--check']:
                print('Lancement manuel autorisé. Disponibilité des VM non vérifiée.')
                return 0
            wave(session,start.timestamp())
            print('Bilan du jour',STATE/'reports'/(session+'.md'))
            return 0
        if not current:
            return 1
        session,stop = current
        if args==['precheck']:
            return int(now.timestamp()+margin<stop and exhausted(session))
        wave(session,stop)
        return 0


if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
