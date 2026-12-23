"""Machine V3. Le journal porte les versions entières. V2 ne publie jamais un dossier suspendu."""
import json
import re
from contextlib import nullcontext
from . import business, evidence as e, hunter as h, ledger as l, qualification as q, routing as r
from . import review3 as policy
from .review3 import require

REPAIR = 'REMEDIATION_PENDING'
VALIDATE = 'REVALIDATION_PENDING'
REVIEW = 'REVIEW_PENDING'
COMPARE = 'DUPLICATE_ANALYSIS_PENDING'
CHECK = 'RELEVANCE_PENDING'
HUMAN = 'AWAITING_HUMAN'
DEPEND = 'BLOCKED_DEPENDENCY'
INFRA = 'BLOCKED_INFRA'
READY = 'READY_FOR_TASK'
LINK = 'LINKED_TO_EXISTING'
REJECT = 'REJECTED'
TASK = 'TASK_CREATED'
WORK = (REPAIR, VALIDATE, REVIEW, COMPARE, CHECK)
BLOCKS = {DEPEND, INFRA, HUMAN}
EDGES = {
    'NEW': {*WORK, LINK}, REPAIR: {VALIDATE, REVIEW, CHECK}, VALIDATE: {VALIDATE, REVIEW, REPAIR, CHECK},
    REVIEW: {READY, REPAIR, COMPARE, REJECT, LINK, CHECK}, COMPARE: {READY, REPAIR, REVIEW, LINK, REJECT, CHECK},
    CHECK: {CHECK, REPAIR, VALIDATE, REVIEW, COMPARE}, READY: {TASK, LINK, COMPARE, CHECK, REVIEW},
    HUMAN: {REVIEW, CHECK, REPAIR, VALIDATE}, DEPEND: {*WORK}, INFRA: {*WORK},
}
ENABLED = ('ASSISTED', 'AUTO')
# Lancement manuel « --v3-only » : seulement les dossiers V3 en file, ni découverte ni reprise V2 (2026-12-23).
ONLY_V3 = False


def mode():
    cfg = h.CFG.get('v3', {})
    value = cfg.get('mode', 'OFF')
    require(value in ('OFF', 'SHADOW', *ENABLED))
    if value != 'OFF':
        require(h.CFG['v2']['enabled'] and l.cfg()['confirm_distinct_vms'])
        require(type(cfg.get('cycles')) is int and 1 <= cfg['cycles'] <= 3)
        shares = cfg.get('shares')
        require(isinstance(shares, list) and len(shares) == 4 and all(type(n) is int and n >= 0 for n in shares)
                and shares[0] > 0 and sum(shares) == 100)
    return value


def migrate(db):
    if not db.in_transaction:
        db.execute('begin immediate')
    version = db.execute("select value from bh_meta where key='schema'").fetchone()
    require(version and version[0] in ('2', '3'))
    db.execute('create table if not exists bh_flow(id text primary key, state text, data text not null)')
    db.execute('''create table if not exists bh_log(seq integer primary key, id text, at real,
               session text, token text, phase text, data text not null)''')
    db.execute('create index if not exists bh_log_id on bh_log(id,seq)')
    db.execute('create table if not exists bh_coverage(session text primary key, at real, data text)')
    db.execute("update bh_meta set value='3' where key='schema' and value='2'")


def get(db, aid):
    if not db.execute("select 1 from sqlite_master where name='bh_flow'").fetchone():
        return None
    row = db.execute('select data from bh_flow where id=?', (aid,)).fetchone()
    return json.loads(row[0]) if row else None


def move(db, a, f, state, phase, now, session=None, token=None, *, reason=None):
    """Transaction de l'appelant, contrôle de révision en plus du bail de l'unité."""
    prev = get(db, a['id'])
    old = prev['state'] if prev else 'NEW'
    require((prev or {}).get('revision', 0) == f.get('revision', 0))
    require(old in EDGES and (state in EDGES[old] | BLOCKS or state == old or phase == 'human'))
    if state in (READY, TASK):
        require(f['verdict'] == 'ACCEPTED' and not f['objections'] and a['review'] == 'APPROVED'
                and a['confidence'] == 'CONFIRMED' and r.consistent(db, a, l.cfg()))
    if state == REPAIR and f['cycles'] >= f['limit']:
        state, reason = HUMAN, 'CYCLE_LIMIT'
    if state == TASK:
        require(old == READY and a['task'])
    if state in BLOCKS and old in WORK:
        f['resume'] = old
    if state == HUMAN:
        f['reason'] = reason
        from .metrics3 import card
        f['card'] = card(f)
    if state not in BLOCKS and phase not in ('retry', 'reserve'):
        f['progress'] = now
    for item in f['objections']:
        item['remaining'] = max(0, f['limit'] - f['cycles'])
    f.update(state=state, reason=reason, revision=f.get('revision', 0) + 1,
             confidence=a['confidence'], severity=a['severity'], decision=a['decision'],
             sha=a['sha'], proofs=a['proofs'], task=a.get('task'), review=a.get('review'))
    a.update(operation=l.DONE if state in (TASK, LINK, REJECT) else HUMAN if state == HUMAN else 'V3_HOLD',
             next_action=state, reason=reason, due=f.get('due', 0))
    l.store(db, a, now)
    data = json.dumps(f, ensure_ascii=False)
    db.execute('insert into bh_flow values(?,?,?) on conflict(id) do update set state=excluded.state,data=excluded.data',
               (a['id'], state, data))
    db.execute('insert into bh_log(id,at,session,token,phase,data) values(?,?,?,?,?,?)',
               (a['id'], now, session, token, phase, data))
    l.event(db, now, session=session, token=token, anomaly=a['id'], phase='v3', category=phase, action=state)


def enroll(db, a, p, state, items, now, session, *, historical=False, target=None, token=None, related_task=None):
    require(not get(db, a['id']) and not a['task'] and a['confidence_reason'] != 'HUMAN_REJECTED')
    p['diff'] = a['diff']
    f = dict(id=a['id'], proposal=p, objections=items, cycles=0, retries=0, due=0, signatures=[],
             proposals=[h.digest(p)], outcomes=[], verdict=None, author=r.origin(db, a).get('vm') or
             next(iter(a['vms']), None), historical=historical, target=target or a['sha'], related_task=related_task,
             limit=h.CFG.get('v3', {}).get('cycles', 3), progress=now, resume=state)
    move(db, a, f, state, 'enroll', now, session, token)
    return f


def packet(db, a, f, folder):
    from . import validation as v
    p = dict(f['proposal'])
    p.pop('token', None)
    prior = []
    for row in db.execute("select phase,data from bh_log where id=? order by seq", (a['id'],)):
        data = json.loads(row['data'])
        if row['phase'] in ('enroll', 'review', 'amend', 'replay'):
            prior.append({k: data.get(k) for k in ('sha', 'objections', 'justification', 'verdict', 'result', 'reason', 'rationale')})
    runs = [dict(vm=x['vm'], sha=x['sha'], category=x['category'], digest=x['test_digest'],
                 **v.replay_evidence(folder, x['token'], x['campaign']))
            for x in db.execute("select * from bh_attempts where anomaly=? and kind='replay'", (a['id'],))]
    initial = json.loads(db.execute('select data from bh_log where id=? order by seq limit 1',
                                    (a['id'],)).fetchone()[0])['proposal']
    initial.pop('token', None)
    return dict(v3=True, initial=initial, candidate=p, history=prior, objections=f['objections'],
                runs=runs, titles=v.titles_for(db, a, p.get('title')), diff=a['diff'],
                action=policy.action(f['objections']), versions={a['repo']: f['target']},
                **({'refusal': f['refusal']} if f.get('refusal') else {}))


def result_state(f, items):
    action = policy.action(items)
    sig = policy.signature(items)
    if action == 'INFRA':
        return INFRA, 'INFRASTRUCTURE_ERROR'
    if sig in f['signatures']:
        return HUMAN, 'NO_PROGRESS'
    f['signatures'].append(sig)
    if action == 'HUMAN':
        return HUMAN, items[0]['category']
    if len(f['signatures']) > f['limit'] or f['cycles'] >= f['limit']:
        return HUMAN, 'CYCLE_LIMIT'
    return {'COMPARE': COMPARE, 'CHECK': CHECK}.get(action, REPAIR), items[0]['category']


def witnesses(db, a, folder):
    """Ne pas confondre deux lignes SQL et deux résultats encore consultables."""
    from pathlib import Path
    from .clients import verdict as client_verdict
    runs = r.reproductions(db, a, l.cfg())
    if len({x['vm'] for x in runs}) < 2:
        return False
    for run in runs:
        if not re.fullmatch('[a-f0-9]{32}', run['token']):
            return False
        path = Path(folder) / (run['token'] + '.json')
        if not path.is_file() or path.is_symlink():
            return False
        try:
            proof = json.loads(path.read_text('utf8'))
            step, = [s for s in proof['steps'] if s['kind'] == 'replay' and s['campaign'] == run['campaign']]
            if (step['vm'] != run['vm'] or step['anomaly'] != a['id']
                    or step['shas'].get(a['repo']) != a['sha']):
                return False
            category = (e.verdict(step['run'], a['test'], a['assertion'], a['diff']) if a['repo'] in e.REPLAYABLE
                        else client_verdict(step['run'], a))
            if category != 'ASSERTION':
                return False
        except (OSError, KeyError, TypeError, ValueError, AttributeError, IndexError):
            return False
    return True


def decide_review(db, a, f, result, vm):
    parsed = policy.parse(result)
    verdict = parsed['verdict']
    for field in ('distinct_from', 'coverage', 'reference'):
        f.pop(field, None)
    if 'distinct_from' in parsed:
        require(f['state'] == COMPARE and f.get('compared'))
    f.update(parsed, reviewer=vm, rationale=parsed['reason'])
    a['review'] = 'REFUSED'
    if verdict == 'ACCEPTED':
        f.pop('question', None)
    if verdict == 'FALSE_POSITIVE':
        a.update(confidence='REJECTED', confidence_reason='INDEPENDENT_REFUTATION', decision='ARCHIVE')
        return REJECT, 'FALSE_POSITIVE'
    if verdict == 'DUPLICATE':
        ref = l.row(db, parsed['reference'])
        require(ref and ref['id'] != a['id'] and ref['repo'] == a['repo'] and ref['confidence'] == 'CONFIRMED'
                and ref['decision'] != 'DUPLICATE' and ref['discovered'] < a['discovered'])
        other = r.proposal(db, ref, l.cfg())
        f.update(related_proofs=ref['proofs'], related_task=ref['task'],
                 relation=policy.relation(f['proposal'], other))
        # Une correction déjà intégrée n'absorbe pas une régression prouvée.
        if f['relation'] == 'OTHER_IMPACT':
            return HUMAN, 'UNVERIFIED_DUPLICATE'
        if f['relation'] in ('OTHER_CAUSE', 'UNKNOWN'):
            # Une décision de revue ne suffit pas à elle seule pour rapprocher des causes différentes.
            mine, theirs = r.site_of(a['site']), r.site_of(ref['site'])
            if not (mine and theirs and mine[0] == theirs[0] and abs(mine[1]-theirs[1]) <= r.NEAR_LINES):
                return HUMAN, 'UNVERIFIED_DUPLICATE'
        if ref['task'] and any(q.TASKS.rglob('archived-' + ref['task'] + '_*.md')) and not f.get('green'):
            return HUMAN, 'POSSIBLE_REGRESSION'
        a.update(decision='DUPLICATE')
        return LINK, 'DUPLICATE_CONFIRMED'
    if verdict == 'HUMAN_DECISION_REQUIRED':
        return HUMAN, 'HUMAN_DECISION_REQUIRED'
    if verdict == 'CHANGES_REQUIRED':
        return result_state(f, parsed['objections'])
    require(not f.get('green') and r.consistent(db, a, l.cfg()) and a['confidence'] == 'CONFIRMED')
    p = f['proposal']
    require(len({x['vm'] for x in results(db, a) if x['category'] == 'ASSERTION'}) >= 2)
    require(not any(x['category'] == 'PASSED' for x in results(db, a)))
    require(p['diff'] == a['diff'] and p['sha'] == a['sha'] and p['test'] == a['test'])
    for key in ('title', 'trigger', 'symptom', 'analysis', 'criteria', 'steps', 'acceptance', 'source',
                'impact', 'launch', 'suggestions', 'invariant', 'expected', 'prerequisites'):
        policy.prose(p[key])
    q.render(p)
    story = business.reviewed(p, result['details'])
    require(story)
    db.execute('insert or replace into bh_business values(?,?,?)', (a['id'], a['sha'], json.dumps(story)))
    a.update(review='APPROVED', decision='BUGFIX', priority=e.PRIORITY[a['severity']][0])
    f['approved_digest'] = h.digest([a['sha'], a['diff'], p])
    return READY, None


def amend(a, f, result, vm):
    kind = policy.action(f['objections'])
    require(f['cycles'] < f['limit'])
    if a['repo'] not in e.REPLAYABLE and kind != 'TEXT':
        kind = 'CLIENT'
    d = result.get('details')
    if (kind != 'TEXT' and isinstance(d, dict) and set(d) == {'changes', 'justification'} and d['changes'] == {}
            and not result.get('diffs')):
        # Refus motivé prévu par le protocole (« Si impossible, renvoie changes vide et la limite ») : un arbitrage,
        # pas une réponse invalide (BH-2cb7f79823376216 mis en BLOCKED_INFRA le 2026-12-23).
        f['justification'] = policy.prose(d['justification'])
        f['cycles'] += 1
        return HUMAN, 'REMEDIATION_IMPOSSIBLE'
    if kind == 'CLIENT':
        from .clients import proposal
        new, note = proposal(f['proposal'], result)
    else:
        new, note = policy.amend(f['proposal'], result, kind)
    digest = h.digest(new)
    f['cycles'] += 1
    if digest in f['proposals'] or digest == h.digest(f['proposal']):
        return HUMAN, 'NO_PROGRESS'
    f['proposals'].append(digest)
    f.update(proposal=new, justification=note, author=vm, amendment=kind, green=False)
    f.pop('refusal', None)
    a.update(review=None)
    if kind == 'TEXT' and a['sha'] == f['target'] and a['confidence'] == 'CONFIRMED':
        return REVIEW, None
    a.update(diff=new['diff'], test=new['test'], assertion=new['assertion'], reproductions=0, passes=0,
             validation='OPEN', runnable=1)
    return VALIDATE, None


GENERIC = 'BugHunterTests'


def relocate(db, a, f, now, session=None, token=None):
    """Une preuve .NET nommée BugHunterTests.cs n'est plus rejouable : ce nom existe dans api-mail depuis les merges
    de task-587 (le worker refuse un fichier déjà présent), et la remédiation doit garder le même fichier. Renommage
    mécanique du fichier et de la classe vers BugHunter{Id}Tests, Fact, assertions et cibles inchangés."""
    diff = a.get('diff') or ''
    match = re.search(r'(?m)^\+\+\+ b/(\S+)$', diff)
    if a['repo'] not in e.REPLAYABLE or not match or match[1].rsplit('/', 1)[-1] != GENERIC + '.cs':
        return False
    name = 'BugHunter' + a['id'].replace('-', '').capitalize() + 'Tests'
    test = re.sub(rf'\.{GENERIC}\.', f'.{name}.', a['test'] or '', count=1)
    moved = re.sub(rf'\b{GENERIC}\b', name, diff)
    try:
        path, code = e.new_test(moved)
        ok = (test != a['test'] and name not in diff and re.search(rf'\bclass\s+{name}\b', code)
              and path == match[1].rsplit('/', 1)[0] + f'/{name}.cs' and code.count('[Fact]') == 1
              and e.assertions(code) == e.assertions(e.new_test(diff)[1]))
    except ValueError:
        ok = False
    if not ok:
        return False
    a.update(diff=moved, test=test)
    for key, value in (('diff', moved), ('test', test)):
        if key in f['proposal']:
            f['proposal'][key] = value
    move(db, a, f, f['state'], 'relocate', now, session, token, reason=f.get('reason'))
    return True


def replay_result(db, a, f, result, vm, ctx):
    require(result.get('shas') == {a['repo']: a['sha']} and result.get('campaign') and len(result['runs']) == 1)
    run = result['runs'][0]
    if a['repo'] in e.REPLAYABLE:
        category = e.verdict(run, a['test'], a['assertion'], a['diff'])
    else:
        from .clients import verdict
        category = verdict(run, a)
    if category in e.TRANSIENT:
        l.attempt(db, ctx.clock(), anomaly=a['id'], token=ctx.token, kind='replay', vm=vm,
                  session=ctx.session, campaign=result['campaign'], category=category, sha=a['sha'], diff=a['diff'])
        return retry(f, category, ctx.clock())
    l.attempt(db, ctx.clock(), anomaly=a['id'], token=ctx.token, kind='replay', vm=vm,
              campaign=result['campaign'], session=ctx.session, seconds=result['seconds'], sha=a['sha'],
              diff=a['diff'], category=category, rc=run.get('exit'), verdict=e.CATEGORIES[category][1])
    a['attempts'] += 1
    f['result'] = category
    if category not in ('ASSERTION', 'PASSED'):
        key = h.digest([category, run.get('message'), run.get('line')])
        if key in f['outcomes']:
            return HUMAN, 'SAME_RESULT'
        f['outcomes'].append(key)
        f['objections'] = [policy.objection('INVALID_TEST_SETUP', category, 'rejeu', 'Atteindre la cible')]
        return (REPAIR, category) if f['cycles'] < f['limit'] else (HUMAN, 'CYCLE_LIMIT')
    runs = results(db, a)
    if len({x['category'] for x in runs}) > 1:
        f['objections'] = [policy.objection('NON_DETERMINISTIC_REPRODUCTION', 'Résultats divergents',
                                           'rejeux', 'Stabiliser les préconditions')]
        return result_state(f, f['objections'])
    if len({x['vm'] for x in runs}) < 2 or len({x['campaign'] for x in runs}) < l.cfg()['reproductions']:
        return VALIDATE, None
    f['green'] = category == 'PASSED'
    if f['green']:
        a.update(passes=len(runs), validation='EXHAUSTED', confidence='PROBABLE', confidence_reason='PASSED_TWICE')
    else:
        a.update(confidence='CONFIRMED', confidence_reason='REPRODUCED_TWICE', validation='DONE',
                 reproductions=len(runs))
    return REVIEW, None


def results(db, a):
    return db.execute("""select * from bh_attempts where anomaly=? and kind='replay' and sha=? and test_digest=?
                        and category in ('ASSERTION','PASSED')""", (a['id'], a['sha'], h.digest(a['diff']))).fetchall()


def retry(f, category, now):
    if category == 'DEADLINE':
        return f['state'], category
    if category == 'VERSION_MOVED':
        if f['retries'] >= l.cfg()['infra_retries']:
            return INFRA, category
        f['retries'] += 1
        f['due'] = now + l.cfg()['backoff_seconds']
        return CHECK, category
    if category in e.TRANSIENT and f['retries'] < l.cfg()['infra_retries']:
        f['due'] = now + l.cfg()['backoff_seconds'] * 2 ** f['retries']
        f['retries'] += 1
        return f['state'], category
    return (DEPEND if category == 'DEPENDENCY' else INFRA), category


def relevance(a, f, result):
    d = result.get('details')
    require(isinstance(d, dict) and set(d) == {'relevant', 'justification'} and not result.get('diffs'))
    require(type(d['relevant']) is bool)
    f['justification'] = policy.prose(d['justification'])
    if not d['relevant']:
        return HUMAN, 'SCOPE_MISMATCH'
    moved = a['sha'] != f['target']
    if moved:
        a.update(sha=f['target'], review=None, reproductions=0, passes=0, validation='OPEN')
        a['versions'][a['repo']] = a['sha']
        f['proposal'].update(sha=a['sha'], versions=json.dumps(a['versions']))
        if a['confidence'] == 'CONFIRMED':
            a.update(confidence='PROBABLE', confidence_reason='CONFIRMED_ON_OLDER_SHA')
    if policy.action(f['objections']) in ('TEXT', 'TEST', 'SETUP', 'CLIENT'):
        return REPAIR, None
    return (VALIDATE if moved or a['confidence'] != 'CONFIRMED' else REVIEW), None


def request(db, ctx, a, f):
    stage = f['state']
    if stage == VALIDATE:
        seen = {x['vm'] for x in results(db, a)}
        vm = ctx.spare if ctx.vm in seen and len(seen) < 2 else ctx.vm
        return vm, 'replay', dict(v3=True, repo=a['repo'], test=a['test'], diff=a['diff'],
                                  versions={a['repo']: a['sha']})
    data = packet(db, a, f, ctx.proofs)
    if stage == REPAIR:
        if a['repo'] not in e.REPLAYABLE and data['action'] != 'TEXT':
            data['action'] = 'CLIENT'
        return ctx.vm, 'remediate', data
    vm = ctx.spare if ctx.vm == f['author'] else ctx.vm
    if stage == CHECK:
        data['comparison'] = comparisons(db, a, f)
        return vm, 'relevance', data
    try:
        data['draft'] = q.render(f['proposal'], preview=True)
    except (ValueError, KeyError):
        data['draft'] = 'Fiche incomplète à reprendre'
    data['comparison'] = comparisons(db, a, f)
    if stage == COMPARE and f.get('compared'):
        data['check_twin'] = r.twin(db, a)
    return vm, 'review', data


def comparisons(db, a, f):
    other = []
    for row in db.execute("""select * from bh_anomalies where repo=? and id!=? and confidence='CONFIRMED'
                           order by task is null, discovered desc limit 40""", (a['repo'], a['id'])):
        ref = l.load(row)
        p = r.proposal(db, ref, l.cfg())
        other.append(dict(id=ref['id'], site=ref['site'], task=ref['task'], sha=ref['sha'],
                          relation=policy.relation(f['proposal'], p),
                          **{k: e.redact(p.get(k), 300) for k in ('feature', 'source', 'cause', 'invariant',
                                                                   'trigger', 'symptom', 'prerequisites', 'impact')}))
    def rank(ref):
        mine, theirs = r.site_of(a.get('site')), r.site_of(ref['site'])
        cited = any(ref['id'] in item['description'] for item in f['objections'])
        return (not cited, not (mine and theirs and mine[0] == theirs[0]), ref['relation'] == 'UNKNOWN')
    return sorted(other, key=rank)[:8]


def apply(ctx, db, aid, phase, vm, result):
    a, f = l.row(db, aid), get(db, aid)
    now = ctx.clock()
    f['due'] = 0
    ref = f'state/proofs/{ctx.token}.json'
    if ref not in a['proofs']:
        a['proofs'].append(ref)
    if result.get('error'):
        category = result['error']
        l.attempt(db, now, anomaly=aid, token=ctx.token, kind=phase, vm=vm, session=ctx.session,
                  category=category, campaign=result.get('campaign'))
        state, reason = retry(f, category, now)
        phase = 'retry'
    else:
        db.execute('savepoint response')
        try:
            if phase == 'review':
                require(vm != f['author'] and result.get('campaign'))
                state, reason = decide_review(db, a, f, result, vm)
                if reason == 'INFRASTRUCTURE_ERROR':
                    state, reason = retry(f, 'REPLAY_FAILED', now)
                if state == READY:
                    require(witnesses(db, a, ctx.proofs))
                l.attempt(db, now, anomaly=aid, token=ctx.token, kind=phase, vm=vm, session=ctx.session,
                          category=a['review'], campaign=result.get('campaign'), verdict=f['verdict'],
                          cause=f['reason'], sha=a['sha'], diff=a['diff'])
            elif phase == 'remediate':
                state, reason = amend(a, f, result, vm)
                phase = 'amend'
            elif phase == 'relevance':
                state, reason = relevance(a, f, result)
            else:
                state, reason = replay_result(db, a, f, result, vm, ctx)
        except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            db.execute('rollback to response')
            a, f = l.row(db, aid), get(db, aid)
            if ref not in a['proofs']:
                a['proofs'].append(ref)
            state, reason = refused(f, phase, exc, result)
            phase = 'invalid'
        finally:
            db.execute('release response')
    if not result.get('error') and state not in (INFRA, DEPEND) and reason not in e.TRANSIENT | {'INVALID_RESPONSE'}:
        # Une étape aboutie remet le compteur de pannes à zéro : BH-7cb3d54a71e0cdc0 a été bloqué le 2026-12-23
        # sur un déplacement de version, ses deux essais consommés par une panne Vite déjà corrigée.
        f['retries'] = 0
    move(db, a, f, state, phase, now, ctx.session, ctx.token, reason=reason)
    return state


def refused(f, phase, exc, result):
    """Une correction hors protocole est un refus de contenu, pas une panne : elle repart chez Codex avec le
    contrôle qui l'a refusée, dans la limite des cycles, puis attend l'humain (BH-2cb7f79823376216, 2026-12-23).
    Une réponse qui porte une commande ou une donnée sensible ne repart jamais : l'humain la voit. Les autres
    phases gardent BLOCKED_INFRA."""
    if phase != 'remediate':
        return INFRA, 'INVALID_RESPONSE'
    if unsafe(result.get('details')):
        f['cycles'] += 1
        return HUMAN, 'UNSAFE_RESPONSE'
    f['refusal'] = refusal(exc)
    f['cycles'] += 1
    return (REPAIR if f['cycles'] < f['limit'] else HUMAN), 'INVALID_RESPONSE'


def unsafe(value):
    # Le code d'une preuve client a ses propres interdits (clients.FORBIDDEN) ; ses commentaires // ne sont pas
    # une injection.
    if isinstance(value, dict):
        return any(unsafe(v) for k, v in value.items() if k != 'code')
    if isinstance(value, list):
        return any(unsafe(v) for v in value)
    return isinstance(value, str) and bool(policy.UNSAFE.search(value) or
                                           any(rx.search(value) for _, rx in e.audit.SENSITIVE))


def refusal(exc):
    """Le contrôle qui a refusé : la ligne de notre code qui a levé, jamais une donnée de la réponse."""
    import traceback
    import os
    here = os.path.normcase(os.path.dirname(os.path.abspath(__file__)))
    frames = [x for x in traceback.extract_tb(exc.__traceback__)
              if os.path.normcase(os.path.dirname(os.path.abspath(x.filename))) == here and x.name != 'require']
    check = (frames[-1].line or '').strip() if frames else ''
    if check.startswith('raise'):
        # « raise ValueError('situation') » ne dit pas ce qui manque : la condition de la ligne au-dessus le dit
        # (BH-d285080752cc8529, refusé le 2026-12-23 sur un champ situation sans « vous »).
        import linecache
        above = linecache.getline(frames[-1].filename, frames[-1].lineno - 1).strip()
        if above.startswith(('if ', 'elif ')):
            check = f'{above} {check}'
    return dict(check=check[:300], error=type(exc).__name__ + ' ' + str(exc)[:80])


def start(ctx, a):
    """Adoption à la frontière V2, y compris les échecs de montage avant revue."""
    from . import validation as v

    def init(db):
        b = l.row(db, a['id'])
        f = get(db, b['id'])
        if f:
            return f['state'] if ctx.job.get('v3') else None
        if b['task'] or b['known'] or b['multiple'] or b['severity'] not in e.PRIORITY:
            return None
        if b['confidence'] == 'REJECTED':
            return None
        if b['runnable'] and b['sha'] != ctx.job['versions'].get(b['repo']):
            state, items = CHECK, [policy.objection('VERSION_MOVED', 'Version différente', 'SHA', 'Relire le contrat')]
        elif b['next_action'] == 'REVIEW':
            state, items = REVIEW, []
        elif b['next_action'] == 'CLIENT_REPLAY_UNAVAILABLE' or b['reason'] in (
                'TEST_SETUP_FAILED', 'TEST_COMPILE_FAILED', 'ASSERTION_NOT_REACHED', 'NON_DETERMINISTIC'):
            cat = ('CLIENT_REPLAY_UNAVAILABLE' if b['repo'] not in e.REPLAYABLE else 'INVALID_TEST_SETUP')
            state, items = REPAIR, [policy.objection(cat, 'Rejeu à compléter', 'essai', 'Atteindre la cible')]
        else:
            return None
        p = r.proposal(db, b, l.cfg(), ctx.record if b['origin'] == ctx.token else None)
        enroll(db, b, p, state, items, ctx.clock(), ctx.session, token=ctx.token)
        return state
    return v.write(ctx, init)


def run(ctx, a):
    """Une seule correction par bail. Après chaque appel, reprise au dernier point validé."""
    from . import validation as v
    state = start(ctx, a)
    repaired = False
    for _ in range(l.cfg()['reproductions'] + 4):
        if state not in WORK or (state == REPAIR and repaired) or ctx.clock() + 120 >= ctx.deadline:
            return
        with h.tx(ctx.path) as db:
            b, f = l.row(db, a['id']), get(db, a['id'])
            if not l.lease(db, ctx.job) or f['due'] > ctx.clock():
                return
            target = ctx.job['versions'].get(b['repo'])
            if not target:
                move(db, b, f, DEPEND, 'scope', ctx.clock(), ctx.session, ctx.token, reason='NO_REFERENCE')
                return
            if target != f['target']:
                f['target'] = target
                move(db, b, f, CHECK, 'version', ctx.clock(), ctx.session, ctx.token, reason='VERSION_MOVED')
            relocate(db, b, f, ctx.clock(), ctx.session, ctx.token)
            vm, phase, data = request(db, ctx, b, f)
        if not vm or (phase in ('review', 'relevance') and vm == f['author']):
            v.write(ctx, lambda db: apply(ctx, db, a['id'], phase, ctx.vm, dict(error='VM_UNAVAILABLE')))
            return
        l.phase(ctx.path, ctx.job, phase, vm)
        with (ctx.spare_lock or nullcontext()) if vm == ctx.spare else nullcontext():
            result = v.call(ctx, vm, phase, data)
        v.step(ctx, phase, vm, result, anomaly=a['id'], response=result.get('details'), diffs=result.get('diffs'))
        state = v.write(ctx, lambda db: apply(ctx, db, a['id'], phase, vm, result))
        if result.get('error') or phase == 'review' or (phase == 'replay' and state == REPAIR):
            return
        repaired |= phase == 'remediate'


def select(db, night, now, duration, count, budget, fresh, pending, retake):
    """Partage par déficit de créneaux, redistribution aux seules files disponibles."""
    groups = ('discover', 'remediate', 'validate', 'resume')
    if ONLY_V3:
        fresh, pending, retake = None, [], []
    shares = h.CFG['v3']['shares']
    queues = {k: [] for k in groups}
    if fresh:
        queues['discover'].append((fresh, None))
    for row in db.execute("""select b.data,u.active from bh_flow b join bh_anomalies a on a.id=b.id
                          join frontier u on u.id=a.unit where u.state!='IN_PROGRESS' and a.due<=?
                          and a.operation='V3_HOLD'""", (now,)).fetchall():
        f = json.loads(row[0])
        if f['state'] not in WORK:
            continue
        a = l.row(db, f['id'])
        if not row['active']:
            move(db, a, f, DEPEND, 'scope', now, night, reason='INACTIVE_UNIT')
            continue
        kind = ('resume' if f['state'] in (CHECK, COMPARE) or f['reason'] in e.TRANSIENT else
                'remediate' if f['state'] == REPAIR else 'validate')
        rank = (e.LEVELS.index(a['severity']), f['state'] != REVIEW, policy.action(f['objections']) != 'TEXT',
                a['discovered'], a['id'])
        queues[kind].append((rank, a))
    for kind in groups[1:]:
        queues[kind].sort(key=lambda pair: pair[0])
    for a in pending:
        queues['resume' if a['operation'] == l.RETRY else 'validate'].append((None, a))
    queues['resume'].extend((u, None) for u in retake)
    used = dict(db.execute('select kind,count(*) from bh_jobs where session=? group by kind', (night,)))
    candidates = [i for i, k in enumerate(groups) if queues[k]]
    if not candidates:
        return None
    idx = max(candidates, key=lambda i: shares[i] * (count + 1) - 100 * used.get(groups[i], 0))
    kind = groups[idx]
    unit, a = queues[kind][0]
    if a:
        unit = db.execute('select * from frontier where id=?', (a['unit'],)).fetchone()
        if not get(db, a['id']):
            a.update(operation=l.RUNNING, visits=a['visits'] + 1, investigated=now)
            l.store(db, a, now)
            if a['next_action'] == 'REINVESTIGATE':
                kind = 'reinvestigate'
    job = l.begin(db, h.reserve(db, unit, night, now, duration), night, now, kind, a)
    if a and get(db, a['id']):
        job['v3'] = True
        job['repo'] = a['repo']
    return job


def human(db, a, choice, now):
    f = get(db, a['id'])
    if mode() not in ENABLED or f['state'] not in BLOCKS | {READY}:
        return 1
    if choice == 'REJECT':
        a.update(confidence='REJECTED', confidence_reason='HUMAN_REJECTED', decision='ARCHIVE')
        state = REJECT
    elif choice == 'EXTEND':
        # Un cycle de plus, accordé par l'humain à un dossier qui a épuisé les siens : il repart en remédiation
        # avec ses objections et son dernier refus (BH-d285080752cc8529, décision humaine du 2026-12-23).
        if f['state'] != HUMAN or f['cycles'] < f['limit']:
            return 1
        f['limit'] += 1
        state = REPAIR
        f.update(retries=0, due=0)
    else:
        state = f.get('resume') if f['state'] in (INFRA, DEPEND) else REVIEW
        if state not in WORK:
            state = CHECK
        a['review'] = None
        f.update(retries=0, due=0)
    f['human_decision'] = choice
    move(db, a, f, state, 'human', now, reason=choice)
    l.event(db, now, anomaly=a['id'], phase='human', category=choice, action=choice)
    print(a['id'], state)
    return 0
