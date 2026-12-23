"""Exécution d'une investigation V2 : découverte, boucle de reproduction bornée, contre-expertise.

Le coordinateur ne modifie jamais le code applicatif : il ne fait que rejouer, sur un clone neuf, le seul test
ajouté par le chercheur, éventuellement réparé par une transformation du catalogue fermé (evidence.REPAIRS).
Chaque étape est enregistrée avant la suivante ; une panne ne retire aucune preuve.
"""
import json
import time
from contextlib import nullcontext
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional
from . import business, evidence as e, hunter as h, ledger as l, routing as r

DISCOVERY_STATES = ('NO_DEFECT_CONFIRMED', 'PARTIAL', 'UNVERIFIED', 'NOT_REPRODUCED', 'AMBIGUOUS_CONTRACT',
                    'INFRASTRUCTURE_ERROR', 'FLAKY')


class LeaseLost(RuntimeError):
    pass


@dataclass
class Context:
    """Ce dont une investigation a besoin. `remote(vm, mode, data)` rend toujours un dict (jamais d'exception
    pour une panne distante : clé error) ; `spare` est la VM de contre-expertise, partagée sous `spare_lock`."""
    path: object
    session: str
    job: dict
    vm: str
    remote: Callable
    deadline: float
    proofs: object
    spare: Optional[str] = None
    spare_lock: object = None
    clock: Callable = time.time
    record: dict = field(default_factory=dict)

    @property
    def token(self):
        return self.job['token']


def save(ctx, key, value):
    """Preuve append-only sur disque, en plus de SQLite. Jamais d'effacement."""
    if key == 'steps':
        ctx.record.setdefault('steps', []).append(value)
    else:
        ctx.record[key] = value
    ctx.proofs.mkdir(parents=True, exist_ok=True)
    proof = ctx.proofs / (ctx.token + '.json')
    tmp = proof.with_suffix('.tmp')
    tmp.write_text(json.dumps(ctx.record, ensure_ascii=False, indent=2), 'utf8')
    tmp.replace(proof)


def write(ctx, fn):
    """Une transaction courte, refusée si le bail de l'unité a été perdu (réponse tardive)."""
    with h.tx(ctx.path) as db:
        if not l.lease(db, ctx.job):
            raise LeaseLost()
        return fn(db)


def call(ctx, vm, mode, data):
    """Appel distant mesuré. Toute exception locale est classée, jamais propagée brute."""
    started = ctx.clock()
    try:
        result = ctx.remote(vm, mode, data)
    except Exception as exc:
        category, rc, cause = e.diagnose(exc, mode)
        if isinstance(exc, TimeoutError) and not getattr(exc, 'args', None):
            category, cause = 'DEADLINE', 'fin de fenêtre'
        result = dict(error=category, rc=rc, cause=cause)
    result.setdefault('seconds', round(ctx.clock() - started, 3))
    return result


def step(ctx, kind, vm, result, **extra):
    """Trace l'étape dans la preuve : catégorie, campagne, durée ; jamais la sortie brute au-delà de 6 000 car."""
    item = dict(kind=kind, vm=vm, at=ctx.clock(), campaign=result.get('campaign'), seconds=result.get('seconds'),
                error=result.get('error'), rc=result.get('rc'), cause=e.redact(result.get('cause')), **extra)
    if result.get('runs'):
        item['run'] = {k: v for k, v in result['runs'][0].items() if k != 'output'}
        item['output'] = result['runs'][0].get('output', '')[-6000:]
        item['shas'] = result.get('shas')
    save(ctx, 'steps', item)


# ------------------------------------------------------------------------------------------- découverte

def discover(ctx, anomaly=None):
    """Une découverte (ou réinvestigation ciblée). Rend la liste des anomalies enregistrées."""
    unit = ctx.job['unit']
    focus = None
    if anomaly:
        focus = dict(anomaly=anomaly['id'], repo=anomaly['repo'], site=anomaly['site'],
                     missing='preuve xUnit exécutable atteignant l’assertion cible')
    # Ce que BugHunter a déjà relevé dans ce dépôt (task-590 doublait task-587, 2026-12-22) : un défaut de même cause se
    # déclare « déjà connu » au lieu d'être reprouvé. Jamais l'anomalie réinvestiguée elle-même.
    with h.tx(ctx.path) as db:
        known = r.relatives(db, anomaly['repo'] if anomaly else unit.get('component'),
                            exclude=anomaly['id'] if anomaly else None)
    request = dict(unit=unit, known=known)
    if focus:
        request['focus'] = focus
    l.phase(ctx.path, ctx.job, 'discover', ctx.vm)
    result = call(ctx, ctx.vm, 'discover', request)
    if result.get('error'):
        step(ctx, 'discover', ctx.vm, result)
        return failure(ctx, 'discover', ctx.vm, result, anomaly)
    save(ctx, 'discovery', {k: result[k] for k in ('report', 'diffs', 'details') if k in result})
    step(ctx, 'discover', ctx.vm, result)
    count = len(e.audit.parse_findings(result.get('report', '')))
    now = ctx.clock()
    if not count:
        state = (result.get('details') or {}).get('state')
        inspected = (result.get('details') or {}).get('inspected')
        ctx.record['outcome'] = state if state in DISCOVERY_STATES and inspected else 'UNVERIFIED'
        if anomaly:
            def keep(db):
                a = l.row(db, anomaly['id'])
                a['visits'] += 1
                l.decide(db, a, now, session=ctx.session, token=ctx.token)
            write(ctx, keep)
        return []
    details = result.get('details') or {}
    candidate = details.get('candidate') or {}

    def record(db):
        out = []
        for i in range(count):
            found = e.assess(result, i)
            a = l.upsert(db, found, unit=unit, unit_id=ctx.job['id'], versions=ctx.job['versions'], token=ctx.token,
                         now=now, proof=f'state/proofs/{ctx.token}.json', candidate=candidate if count == 1 else {},
                         diff=(result.get('diffs') or {}).get(found['repo']), session=ctx.session)
            l.attempt(db, now, anomaly=a['id'], token=ctx.token, kind='discover', vm=ctx.vm,
                      campaign=result.get('campaign'), session=ctx.session, seconds=result['seconds'], sha=a['sha'],
                      category='DISCOVERED', verdict=found['reason'])
            a['attempts'] += 1
            if ctx.vm not in a['vms']:
                a['vms'].append(ctx.vm)
            l.store(db, a, now)
            out.append(a)
        return out
    return write(ctx, record)


def failure(ctx, phase, vm, result, anomaly=None):
    """Incident : classé, journalisé ; reprise programmée ou blocage. Les preuves restent."""
    category = result['error']
    now = ctx.clock()
    ctx.record.setdefault('incidents', []).append(dict(phase=phase, category=category, rc=result.get('rc')))

    def note(db):
        db.execute('update bh_jobs set category=? where token=?', (category, ctx.token))
        if anomaly:
            a = l.row(db, anomaly['id'])
            a['attempts'] += 1
            l.attempt(db, now, anomaly=a['id'], token=ctx.token, kind=phase, vm=vm, campaign=result.get('campaign'),
                      session=ctx.session, seconds=result.get('seconds'), category=category, rc=result.get('rc'),
                      cause=result.get('cause'))
            return l.retry(db, a, category, now, vm=vm, phase=phase, rc=result.get('rc'), cause=result.get('cause'),
                           session=ctx.session, token=ctx.token, seconds=result.get('seconds') or 0)
        l.event(db, now, session=ctx.session, token=ctx.token, unit=ctx.job['id'], vm=vm, phase=phase,
                category=category, rc=result.get('rc'), seconds=result.get('seconds') or 0, cause=result.get('cause'),
                action='RESUME_UNIT' if category in e.TRANSIENT or category == 'DEADLINE' else 'CHECK_INFRA')
    write(ctx, note)
    ctx.record['outcome'] = 'PARTIAL' if category in ('DEADLINE', 'TIMEOUT') else 'INFRASTRUCTURE_ERROR'
    return []


# ------------------------------------------------------------------------------------------- reproduction

def candidates(ctx, a, used):
    """VM pour le prochain rejeu : une autre que celles des reproductions acquises si l'indépendance l'exige,
    et de préférence une autre que la dernière en panne."""
    pool = [ctx.vm] + ([ctx.spare] if ctx.spare else [])
    if l.cfg()['confirm_distinct_vms'] and used:
        pool = [v for v in pool if v not in used]
    failed = a.get('last_vm') if a.get('error_category') in e.OTHER_VM else None
    return sorted(pool, key=lambda v: (v == failed, v != ctx.vm))


def replay(ctx, a, vm):
    data = dict(repo=a['repo'], test=a['test'], diff=a['diff'], versions={a['repo']: a['sha']})
    from . import flow
    if flow.mode() in flow.ENABLED:
        data['v3'] = True
    with (ctx.spare_lock or nullcontext()) if vm == ctx.spare else nullcontext():
        return call(ctx, vm, 'replay', data)


def validate(ctx, a):
    """Boucle bornée : au plus (reproductions + réparations + reprises + 1) rejeux dans cette investigation."""
    c = l.cfg()
    l.phase(ctx.path, ctx.job, 'replay', ctx.vm)
    for _ in range(c['reproductions'] + c['repairs'] + c['infra_retries'] + 1):
        with h.tx(ctx.path) as db:
            a = l.row(db, a['id'])
            done = r.reproductions(db, a, c)
        used = {x['vm'] for x in done}
        if len(done) >= c['reproductions'] and (not c['confirm_distinct_vms'] or len(used) >= 2):
            break
        if a['validation'] != 'OPEN' or a['confidence'] == 'REJECTED':
            break
        if ctx.clock() + 120 >= ctx.deadline:
            failure(ctx, 'replay', ctx.vm, dict(error='DEADLINE', cause='fin de fenêtre'), a)
            return
        pool = candidates(ctx, a, used)
        if not pool:
            def wait(db):
                b = l.row(db, a['id'])
                b.update(next_action='VALIDATE_OTHER_VM', operation=l.RETRY, due=ctx.clock())
                l.event(db, ctx.clock(), session=ctx.session, token=ctx.token, anomaly=b['id'], phase='replay',
                        category='NO_INDEPENDENT_VM', action='VALIDATE_OTHER_VM')
                l.store(db, b, ctx.clock())
            write(ctx, wait)
            return
        vm = pool[0]
        l.phase(ctx.path, ctx.job, 'replay', vm)
        result = replay(ctx, a, vm)
        step(ctx, 'replay', vm, result, anomaly=a['id'])
        if result.get('error'):
            failure(ctx, 'replay', vm, result, a)
            with h.tx(ctx.path) as db:
                a = l.row(db, a['id'])
            if a['operation'] == l.RETRY and result['error'] in e.OTHER_VM and len(pool) > 1:
                continue
            return
        outcome(ctx, a, vm, result)
        from . import flow
        if flow.mode() in flow.ENABLED:
            with h.tx(ctx.path) as db:
                if l.row(db, a['id'])['operation'] in (l.RETRY, l.INFRA):
                    return
    finish_validation(ctx, a)


def outcome(ctx, a, vm, result):
    """Classe un rejeu exécuté et met à jour l'anomalie. Une assertion jamais affaiblie, un test jamais réécrit
    hors du catalogue de réparations."""
    c = l.cfg()
    run = result['runs'][0]
    sha = (result.get('shas') or {}).get(a['repo']) or a['sha']
    category = e.verdict(run, a['test'], a['assertion'], a['diff'])
    now = ctx.clock()

    if category in e.TRANSIENT or category == 'DEPENDENCY':
        # Panne pendant l'exécution (restauration, réseau) : aucune conclusion sur le code.
        failure(ctx, 'replay', vm, dict(error=category, rc=run.get('exit'), campaign=result.get('campaign'),
                                        cause=e.CATEGORIES[category][1], seconds=result.get('seconds')), a)
        return

    def apply(db):
        b = l.row(db, a['id'])
        if sha != b['sha']:
            # La référence a avancé : les reproductions de l'ancien SHA restent dans l'historique, sans compter ici.
            l.event(db, now, session=ctx.session, token=ctx.token, anomaly=b['id'], vm=vm, phase='replay',
                    category='VERSION_MOVED', cause=f"{(b['sha'] or '')[:12]} -> {sha[:12]}", action='REVALIDATE')
            b.update(sha=sha, passes=0)
        l.attempt(db, now, anomaly=b['id'], token=ctx.token, kind='replay', vm=vm, campaign=result.get('campaign'),
                  session=ctx.session, seconds=result.get('seconds'), sha=sha, diff=b['diff'], category=category,
                  rc=run.get('exit'), verdict=e.CATEGORIES.get(category, ('', ''))[1])
        b['attempts'] += 1
        if vm not in b['vms']:
            b['vms'].append(vm)
        b.update(last_vm=vm, error_category=None, error_phase=None, retries=0, investigated=now)
        b['reproductions'] = len(r.reproductions(db, b, c))
        if category == 'ASSERTION':
            if b['confidence'] == 'SUSPECTED':
                b.update(confidence='PROBABLE', confidence_reason='ONE_REPLAY')
            if b['passes']:
                b.update(validation='EXHAUSTED', reason='NON_DETERMINISTIC')
        elif category == 'PASSED':
            b['passes'] += 1
            if b['reproductions']:
                b.update(validation='EXHAUSTED', reason='NON_DETERMINISTIC')
            elif b['passes'] >= 2:
                b.update(confidence='REJECTED', confidence_reason='NOT_REPRODUCED', validation='EXHAUSTED',
                         reason='PASSED_TWICE')
        elif category in ('SETUP', 'COMPILE'):
            fixed = e.repair(b['diff'], category, b['repairs_done']) if b['repairs'] < c['repairs'] else None
            if fixed:
                name, diff = fixed
                b['repairs'] += 1
                b['repairs_done'].append(name)
                l.attempt(db, now, anomaly=b['id'], token=ctx.token, kind='repair', vm=vm, session=ctx.session,
                          diff=diff, category=category, repair=name, verdict='montage réparé, assertions inchangées')
                b.update(diff=diff, reproductions=0)
            else:
                b.update(validation='EXHAUSTED', reason='TEST_SETUP_FAILED' if category == 'SETUP' else 'TEST_COMPILE_FAILED')
        elif category in ('NOT_REACHED', 'NOT_STARTED'):
            b.update(validation='EXHAUSTED', reason='ASSERTION_NOT_REACHED' if category == 'NOT_REACHED'
                     else 'TEST_NOT_STARTED')
        return l.decide(db, b, now, session=ctx.session, token=ctx.token)
    write(ctx, apply)


def finish_validation(ctx, a):
    c = l.cfg()

    def close(db):
        b = l.row(db, a['id'])
        done = r.reproductions(db, b, c)
        if r.consistent(db, b, c) and b['confidence'] != 'REJECTED' and b['validation'] == 'OPEN':
            b.update(confidence='CONFIRMED', confidence_reason='REPRODUCED_TWICE', validation='DONE',
                     reproductions=len(done), reason=None)
        if b['operation'] in (l.RETRY, l.INFRA):
            l.store(db, b, ctx.clock())
            return b
        return l.decide(db, b, ctx.clock(), session=ctx.session, token=ctx.token)
    return write(ctx, close)


# ------------------------------------------------------------------------------------------- contre-expertise

def replay_evidence(folder, token, campaign):
    """Ce que le rejeu a réellement observé (preuve du coordinateur) : test, issue, fichier, ligne, message, extrait
    de sortie. Sans cela, la contre-expertise ne peut pas vérifier quelle assertion a échoué (2026-12-21)."""
    try:
        proof = json.loads((Path(folder) / f'{token}.json').read_text('utf8'))
    except (OSError, ValueError):
        return {}
    for s in proof.get('steps') or []:
        if s.get('kind') == 'replay' and s.get('campaign') == campaign and isinstance(s.get('run'), dict):
            run = s['run']
            found = {k: run.get(k) for k in ('test', 'outcome', 'exit', 'file', 'line') if run.get(k) is not None}
            found['message'] = e.redact(run.get('message') or '', 600)
            found['output'] = e.redact((s.get('output') or '')[-1500:], 1500)
            return found
    return {}


def titles_for(db, a, title):
    """Ce que la contre-expertise compare pour les doublons : les anomalies déjà relevées du dépôt, puis les 25 titres
    de tâches les plus proches. Le plan de contrôle local suffit : BugHunter y écrit ses propres tâches, et la publication
    revérifie les titres d'origin/develop. Avant le 2026-12-22, la liste était vide (task-590, doublon de task-587)."""
    from . import qualification as q
    names = sorted({x.stem for x in q.TASKS.rglob('*.md')})
    return r.relatives(db, a['repo'], exclude=a['id']) + (q.similar(title, names)[0] if title and names else [])


def review(ctx, a):
    """Une seconde VM cherche à réfuter le constat confirmé. Elle n'écrit aucun test ; tout doute refuse.
    Relecture seule (aucun rejeu ni relecture sur la VM du job) : la VM du job relit elle-même, au lieu de rester
    inactive pendant que la VM de relecture, partagée par tous les jobs, fait la file (2026-12-21)."""
    own = ctx.vm not in (a.get('vms') or [])
    host = ctx.vm if own else ctx.spare
    if not host or (not own and host == ctx.vm):
        def wait(db):
            b = l.row(db, a['id'])
            b.update(operation=l.PENDING)
            l.event(db, ctx.clock(), session=ctx.session, token=ctx.token, anomaly=b['id'], phase='review',
                    category='NO_REVIEWER', action='REVIEW')
            l.store(db, b, ctx.clock())
        return write(ctx, wait)
    with h.tx(ctx.path) as db:
        p = r.proposal(db, a, l.cfg(), record=ctx.record if a.get('origin') == ctx.token else None)
        runs = [dict(campaign=x['campaign'], vm=x['vm'], sha=x['sha'], verdict=x['verdict'],
                     **replay_evidence(ctx.proofs, x['token'], x['campaign']))
                for x in r.reproductions(db, a, l.cfg())]
        titles = titles_for(db, a, p.get('title'))
    try:
        from . import qualification as q
        draft = q.render(p, preview=True)
    except (ValueError, KeyError):
        draft = json.dumps({k: p.get(k) for k in ('title', 'feature', 'invariant', 'trigger', 'symptom', 'expected')},
                           ensure_ascii=False)
    l.phase(ctx.path, ctx.job, 'review', host)
    with nullcontext() if own else (ctx.spare_lock or nullcontext()):
        result = call(ctx, host, 'review', dict(draft=draft, diff=a['diff'], runs=runs, titles=list(titles),
                                                     versions={a['repo']: a['sha']}))
    decision = result.get('details') or {}
    story = business.reviewed(p, decision)
    approved = (story is not None and decision.get('approved') is True and bool(decision.get('reason')) and not result.get('diffs')
                and not e.audit.parse_findings(result.get('report', '')))
    motive = e.redact(str(decision.get('reason') or ''), 600)
    if not story and decision.get('approved') is True:
        motive = 'Explication métier à compléter ou à valider.'
    step(ctx, 'review', host, result, anomaly=a['id'], business_explanation=story,
         **({} if result.get('error') else dict(approved=approved, reason=motive)))
    if result.get('error'):
        return failure(ctx, 'review', host, result, a)
    now = ctx.clock()

    def apply(db):
        b = l.row(db, a['id'])
        l.attempt(db, now, anomaly=b['id'], token=ctx.token, kind='review', vm=host,
                  campaign=result.get('campaign'), session=ctx.session, seconds=result.get('seconds'),
                  category='APPROVED' if approved else 'REFUSED', verdict='contre-expertise',
                  cause=e.redact(motive, 240))
        if approved:
            db.execute('insert or replace into bh_business values(?,?,?)',
                       (a['id'], a['sha'], json.dumps(story, ensure_ascii=False)))
        b.update(review='APPROVED' if approved else 'REFUSED', reason=None if approved else 'REVIEW_REFUSED')
        if host not in b['vms']:
            b['vms'].append(host)
        return l.decide(db, b, now, session=ctx.session, token=ctx.token)
    return write(ctx, apply)


# ------------------------------------------------------------------------------------------- investigation

def frontier_state(ctx, anomalies):
    if not anomalies:
        return ctx.record.get('outcome') or 'UNVERIFIED'
    a = anomalies[0]
    if a.get('task'):
        return 'TASK_CREATED'
    if a['confidence'] == 'CONFIRMED':
        return 'CONFIRMED_' + ('MINOR' if a['severity'] in ('MINOR', 'COSMETIC') else a['severity'])
    if a['confidence'] == 'REJECTED':
        return 'NOT_REPRODUCED'
    if a['operation'] in (l.RETRY, l.INFRA):
        return 'INFRASTRUCTURE_ERROR'
    return 'UNVERIFIED'


def investigate(ctx):
    """Point d'entrée par investigation. Clôt toujours le bail, même après une erreur du coordinateur."""
    job = ctx.job
    ctx.record.update(job={k: job[k] for k in ('token', 'id', 'previous', 'unit', 'versions', 'kind', 'anomaly')
                           if k in job}, vm=ctx.vm, started=ctx.clock(), protocol=2)
    save(ctx, 'session', ctx.session)
    anomalies = []
    try:
        if not job.get('anomaly') and job['kind'] in ('discover', 'resume'):
            anomalies = discover(ctx)
        else:
            with h.tx(ctx.path) as db:
                a = l.row(db, job['anomaly'])
            if job['kind'] == 'reinvestigate':
                anomalies = discover(ctx, a)
                with h.tx(ctx.path) as db:
                    anomalies = [l.row(db, a['id'])] + [x for x in anomalies if x['id'] != a['id']]
            else:
                anomalies = [a]
        for a in anomalies[:1]:
            with h.tx(ctx.path) as db:
                a = l.row(db, a['id'])
            from . import flow
            moved = flow.mode() in flow.ENABLED and a['sha'] != job['versions'].get(a['repo'])
            if not moved and a['next_action'] in ('VALIDATE', 'VALIDATE_OTHER_VM', 'RESUME') and a['runnable']:
                validate(ctx, a)
            with h.tx(ctx.path) as db:
                a = l.row(db, a['id'])
            if flow.mode() in flow.ENABLED and a['operation'] not in (l.RETRY, l.INFRA):
                flow.run(ctx, a)
            elif a['next_action'] == 'REVIEW' and ctx.clock() + 300 < ctx.deadline:
                review(ctx, a)
    except LeaseLost:
        ctx.record['outcome'] = 'PARTIAL'
    except Exception as exc:
        category, rc, cause = e.diagnose(exc, 'coordinator')
        save(ctx, 'incident', dict(category=category, rc=rc, cause=cause))
        with h.tx(ctx.path) as db:
            from . import flow
            if job.get('v3') and l.lease(db, job):
                case = flow.get(db, job['anomaly'])
                if case['state'] in flow.WORK:
                    flow.move(db, l.row(db, job['anomaly']), case, flow.INFRA, 'incident', ctx.clock(),
                              ctx.session, ctx.token, reason=category)
            l.event(db, ctx.clock(), session=ctx.session, token=ctx.token, unit=job['id'], vm=ctx.vm,
                    phase='coordinator', category=category, rc=rc, cause=cause, action='CHECK_INFRA')
        ctx.record['outcome'] = 'INFRASTRUCTURE_ERROR'
    finally:
        with h.tx(ctx.path) as db:
            anomalies = [l.row(db, a['id']) for a in anomalies]
            for a in anomalies:
                if l.lease(db, job) and a['operation'] == l.RUNNING:
                    l.decide(db, a, ctx.clock(), session=ctx.session, token=ctx.token)
        state = frontier_state(ctx, anomalies)
        ctx.record['end'] = ctx.clock()
        save(ctx, 'end', ctx.record['end'])

        def close(db):
            db.execute('update bh_jobs set ended=?,outcome=?,phase=? where token=?',
                       (ctx.record['end'], state, 'done', ctx.token))
        h.finish(ctx.path, job, state, ctx.record, checkpoint=close)
    return state
