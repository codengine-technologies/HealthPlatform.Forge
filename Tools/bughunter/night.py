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
from .qualification import qualify,audit,TASKS
from . import backlog, flow, ledger, metrics3, observe, routing, validation
from .evidence import CAUSES, redact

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


def remote_category(rc,mode,stderr):
    """Code de retour SSH ou distant vers (catégorie, cause expurgée). Jamais le texte brut."""
    if rc==255:
        return 'VM_UNAVAILABLE','connexion SSH impossible'
    if rc==65:
        return 'CONFIGURATION','outillage de la VM différent de celui du coordinateur'
    if rc==66:
        return 'DEPENDENCY','mise à jour du plan de contrôle impossible sur la VM'
    if rc in (124,137):
        return 'TIMEOUT','délai dépassé sur la VM'
    last = (stderr.strip().splitlines() or [''])[-1]
    found = re.fullmatch(r'(\w+(?:Error|Exception)): (.*)',last)
    if found and found[2] in CAUSES:
        return CAUSES[found[2]],found[2]
    return ('REPLAY_FAILED' if mode=='replay' else 'COORDINATOR'),(found[1] if found else f'code {rc}')


def dispatch(vm,request,deadline,protocol=1):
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
    if protocol==2:
        return dispatch2(vm,request,sha,seconds)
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


def dispatch2(vm,request,sha,seconds):
    """Protocole 2 : toujours un dict. Panne distante → error, rc, cause expurgée et identifiant de campagne."""
    request['protocol'] = 2
    token = request['token']
    cmd = (f'set -eo pipefail; umask 077; cd ~/HealthPlatform; git fetch -q origin develop || exit 66; '
           f'git diff --exit-code --quiet {sha} origin/develop -- Tools/bughunter Tools/audit CLAUDE.md AGENTS.md '
           '|| exit 65; dir=$(mktemp -d); git archive origin/develop Tools/audit Tools/bughunter '
           'Docs/audits/code/registre.md | tar -x -C "$dir"; cd "$dir"; '
           f'timeout -k 10 {seconds-15} python3 -m Tools.bughunter.worker')
    try:
        result = subprocess.run(SSH+[vm,cmd],input=json.dumps(request,ensure_ascii=False).encode(),
                                timeout=seconds,capture_output=True)
    except subprocess.TimeoutExpired:
        return dict(error='TIMEOUT',rc=None,cause='délai SSH dépassé',campaign=token)
    out = result.stdout.decode('utf8','replace')
    if any(rx.search(out) for _,rx in audit.SENSITIVE):
        return dict(error='CONFIGURATION',rc=result.returncode,cause='sortie sensible',campaign=token)
    if result.returncode:
        category,cause = remote_category(result.returncode,request['mode'],result.stderr.decode('utf8','replace'))
        return dict(error=category,rc=result.returncode,cause=cause,campaign=token)
    try:
        data = json.loads(out)
    except json.JSONDecodeError:
        return dict(error='REPLAY_FAILED' if request['mode']=='replay' else 'COORDINATOR',rc=0,
                    cause='sortie illisible',campaign=token)
    data['campaign'] = token
    if data.get('error'):
        data['cause'] = redact(data.get('cause'))
    return data


class Heartbeat:
    """Signe de vie lu par `night status` : session, VM, investigations. Écriture atomique, sans secret."""
    def __init__(self,session,vms,reviewer):
        self.lock = threading.Lock()
        self.data = dict(session=session,pid=os.getpid(),started=time.time(),updated=time.time(),
                         vms=list(vms),reviewer=reviewer,jobs={},ended=None)
        self.write()

    def write(self):
        self.data['updated'] = time.time()
        STATE.mkdir(exist_ok=True)
        tmp = STATE/'active.json.tmp'
        tmp.write_text(json.dumps(self.data,ensure_ascii=False),'utf8')
        tmp.replace(STATE/'active.json')

    def job(self,token,**fields):
        with self.lock:
            self.data['jobs'].setdefault(token,{}).update(fields)
            self.write()

    def close(self):
        with self.lock:
            self.data['ended'] = time.time()
            self.write()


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


# Ce que les VM comparent à origin/develop avant de travailler (dispatch). Le coordinateur, lui, importe ses
# fichiers de travail : une modification non commitée y tournerait en campagne sans avoir été relue ni poussée.
# Constaté la nuit du 2026-12-23 : le lot 3 de flow.py a classé BH-d285080752cc8529 avant son commit.
TOOLING = ('Tools/bughunter', 'Tools/audit', 'CLAUDE.md', 'AGENTS.md')


def committed(root=None):
    """Refuse la vague si l'outillage du coordinateur diffère de ses fichiers commités (suivis ou nouveaux)."""
    if git(root or ROOT, 'status', '--porcelain', '--', *TOOLING).strip():
        raise ValueError('outillage local non commité')


def wave2(night,stop):
    """Vague V2 : reprises prioritaires, boucle de reproduction bornée, publication gardée par la gouvernance."""
    committed()
    c = ledger.cfg()
    if flow.mode() in flow.ENABLED:
        with closing(observe.readonly(DB)) as check:
            if 'bh_meta' not in observe.tables(check) or check.execute("select value from bh_meta where key='schema'").fetchone()[0] != '3':
                raise ValueError('migration V3 requise')
    index(fetch=True)
    with h.tx(DB) as db:
        ledger.migrate(db,STATE/'proofs')
    hosts = workers()
    if not hosts:
        with h.tx(DB) as db:
            ledger.event(db,time.time(),session=night,phase='workers',category='VM_UNAVAILABLE',
                         cause='aucune VM libre',action='WAIT')
        raise RuntimeError('aucune VM libre')
    reviewer = hosts.pop() if len(hosts)>1 else None
    beat = Heartbeat(night,hosts,reviewer)
    try:
        with ThreadPoolExecutor(len(hosts)) as pool:
            jobs = []
            for vm in hosts:
                now = time.time()
                if now+60*CFG['margin']>=stop:
                    break
                deadline = min(stop-30,now+60*CFG['minutes'])
                job = h.claim(DB,night,now,deadline-now,CFG['budget'],policy=ledger.select)
                if not job:
                    break
                u = job['unit']
                scope = {u['component'],*u.get('peers',[])}
                if job.get('repo'):
                    scope.add(job['repo'])
                job['versions'] = {k:v for k,v in job['versions'].items() if k in scope}

                def remote(host,mode,data,job=job,deadline=deadline):
                    data = dict(data)
                    versions = data.pop('versions',None) or job['versions']
                    beat.job(job['token'],vm=host,phase=mode)
                    return dispatch(host,dict(mode=mode,versions=versions,**data),deadline,protocol=2)
                beat.job(job['token'],vm=vm,kind=job['kind'],anomaly=job['anomaly'],phase='reserve')
                ctx = validation.Context(path=DB,session=night,job=job,vm=vm,remote=remote,deadline=deadline,
                                         proofs=STATE/'proofs',spare=reviewer,spare_lock=REVIEW)
                jobs.append(pool.submit(validation.investigate,ctx))
            for future in jobs:
                future.result()
        with h.tx(DB) as db:
            routing.settle(db,c,time.time(),tasks=TASKS,po=STATE/'po',drafts=TASKS.parent/'questions',session=night)
        # Hors transaction : le push (réseau, jusqu'à 5 essais) ne garde pas la base verrouillée.
        outcome = routing.push(ROOT,night=night) if c.get('push_tasks') and flow.mode() != 'ASSISTED' else ('NONE',[])
        if outcome[0]!='NONE':
            with h.tx(DB) as db:
                routing.pushed(db,time.time(),*outcome,session=night)
    finally:
        beat.close()


def wave(night,stop):
    if flow.mode() == 'SHADOW':
        return backlog.command(['--dry-run'], DB, STATE, lock)
    if ledger.cfg().get('enabled'):
        since, failure = time.time(), None
        try:
            return wave2(night,stop)
        except Exception as exc:
            failure = exc.args[0] if exc.args and isinstance(exc.args[0],str) and \
                (exc.args[0] in CAUSES or exc.args[0]=='aucune VM libre') else type(exc).__name__
            folder = STATE/'reports'
            folder.mkdir(exist_ok=True)
            with (folder/(night+'.log')).open('a',encoding='utf8') as log:
                print(datetime.now(h.TZ).isoformat(),type(exc).__name__,redact(exc.args[0] if exc.args and
                      isinstance(exc.args[0],str) and exc.args[0] in CAUSES else ''),file=log)
            raise
        finally:
            with h.tx(DB) as db:
                ledger.migrate(db,STATE/'proofs')
                if flow.mode() in flow.ENABLED and 'bh_coverage' in observe.tables(db):
                    metrics3.snapshot(db, night)
                text = observe.bilan(db,night)
                note = observe.summary(db,night,since,failure)
            (STATE/'reports').mkdir(exist_ok=True)
            (STATE/'reports'/(night+'.md')).write_text(text,'utf8')
            if note:
                routing.notify(note)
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


def admin(args):
    """Commandes de consultation et d'exploitation. Aucune ne lance d'investigation."""
    if args[:1] == ['remediate']:
        return backlog.command(args[1:], DB, STATE, lock)
    if args == ['backlog', '--status']:
        args = ['status']
    if len(args) == 3 and args[:2] == ['status', '--id'] and re.fullmatch('BH-[a-f0-9]{16}', args[2]):
        with closing(observe.readonly(DB)) as db:
            print(metrics3.detail(db, args[2]))
        return 0
    if args==['status']:
        print(observe.status(DB,STATE))
        return 0
    if args==['manual','--dry-run']:
        ledger.validate()
        if not DB.exists():
            print('Mémoire absente : rien à simuler.')
            return 1
        print(observe.simulate(DB,STATE))
        return 0
    if args in (['migrate'],['migrate','--dry-run']):
        ledger.validate()
        if not DB.exists():
            print('Mémoire absente : rien à migrer.')
            return 1
        if args[-1]=='--dry-run':
            with ledger.preview(DB) as db:
                n = db.execute('select count(*) from bh_anomalies').fetchone()[0]
                flow.migrate(db)
                jobs = db.execute('select count(*) from bh_jobs').fetchone()[0]
            print(f'Migration simulée sur une copie : {jobs} investigations, {n} anomalies importées. Base intacte.')
            return 0
        with lock():
            target = STATE/'backups'/f"memory-{datetime.now(h.TZ).strftime('%Y%m%d-%H%M%S')}.sqlite"
            target.parent.mkdir(exist_ok=True)
            ledger.backup(DB,target)
            with h.tx(DB) as db:
                if 'bh_anomalies' not in observe.tables(db):
                    ledger.migrate(db,STATE/'proofs')
                flow.migrate(db)
                n = db.execute('select count(*) from bh_anomalies').fetchone()[0]
        print(f'Migration V3 appliquée, sauvegarde {target.name}, {n} anomalies.')
        return 0
    if len(args)==2 and args[0]=='reject' and re.fullmatch(r'BH-[a-f0-9]{16}',args[1]):
        # Geste humain : l'anomalie est écartée (faux positif, comportement voulu). Ni task, ni nouvelle validation, et
        # une nouvelle découverte de la même empreinte ne la rouvre pas.
        with lock(), h.tx(DB) as db:
            a = ledger.row(db,args[1])
            if not a:
                print('Anomalie inconnue.')
                return 1
            if a.get('task'):
                print(f"Anomalie déjà publiée en {a['task']} : écarter la task elle-même.")
                return 1
            if flow.get(db, a['id']):
                return flow.human(db, a, 'REJECT', time.time())
            a.update(confidence='REJECTED',confidence_reason='HUMAN_REJECTED',operation=ledger.PENDING,
                     next_action=None,due=0,error_category=None)
            ledger.event(db,time.time(),anomaly=a['id'],unit=a['unit'],phase='human',category='REJECT',
                         action='REJECT')
            ledger.decide(db,a,time.time())
        print(f"{args[1]} écartée par décision humaine : {a['decision']}.")
        return 0
    if len(args)==2 and args[0]=='extend' and re.fullmatch(r'BH-[a-f0-9]{16}',args[1]):
        # Geste humain : un cycle de remédiation de plus pour un dossier V3 qui a épuisé les siens.
        with lock(), h.tx(DB) as db:
            a = ledger.row(db,args[1])
            if not a or not flow.get(db, a['id']):
                print('Dossier V3 inconnu.')
                return 1
            done = flow.human(db, a, 'EXTEND', time.time())
            if done:
                print(f"{args[1]} : cycles non épuisés ou dossier hors décision humaine, rien changé.")
            return done
    if len(args)==2 and args[0]=='requeue' and re.fullmatch(r'BH-[a-f0-9]{16}',args[1]):
        # Geste humain après réparation de l'infrastructure ou arbitrage : remet l'anomalie en file.
        with lock(), h.tx(DB) as db:
            a = ledger.row(db,args[1])
            if not a:
                print('Anomalie inconnue.')
                return 1
            if flow.get(db, a['id']):
                return flow.human(db, a, 'REQUEUE', time.time())
            a.update(operation=ledger.PENDING,retries=0,due=0,error_category=None,next_action=None)
            if a.get('review')=='REFUSED':
                # L'humain a arbitré le refus : une nouvelle contre-expertise, jamais une approbation d'office.
                a.update(review=None,reason=None)
            ledger.event(db,time.time(),anomaly=a['id'],unit=a['unit'],phase='human',category='REQUEUE',
                         action='REQUEUE')
            ledger.decide(db,a,time.time())
        print(f"{args[1]} remise en file : {a['next_action']}.")
        return 0
    return None


def main(args):
    try:
        mode = flow.mode()
        if mode == 'SHADOW' and args == ['precheck']:
            active = CFG['enabled'] or (STATE/'enabled').is_file()
            return int(not (active and h.window(datetime.now(h.TZ))))
        if mode == 'SHADOW' and args in (['tick'], ['manual'], ['manual','--dry-run']):
            return backlog.command(['--dry-run'], DB, STATE, lock)
        if mode == 'SHADOW' and args[:1] in (['reject'], ['requeue'], ['extend'], ['migrate']) and '--dry-run' not in args:
            return 1
        done = admin(args)
    except ValueError:
        return 64
    except OSError:
        print('Verrou indisponible ou session déjà en cours.')
        return 1
    if done is not None:
        return done
    manual = args in (['manual'],['manual','--check'],['manual','--v3-only'])
    if args==['manual','--v3-only']:
        if flow.mode() not in flow.ENABLED:
            print('--v3-only exige la V3 en ASSISTED ou AUTO.')
            return 1
        flow.ONLY_V3 = True
    if not manual and args not in (['tick'],['precheck']):
        return 64
    if not (CFG['enabled'] or (STATE/'enabled').is_file()):
        if manual:
            print('BugHunter est désactivé.')
        return 1
    if not 1<=CFG['workers']<=3 or CFG['attempts']<3 or CFG['margin']<1:
        return 'configuration refusée'
    try:
        ledger.validate()
    except ValueError:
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
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass
    sys.exit(main(sys.argv[1:]))
