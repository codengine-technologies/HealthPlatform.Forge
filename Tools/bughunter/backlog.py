"""Reprise explicite. Aucun accès distant, aucune exécution des contenus historiques."""
import argparse
import json
import re
import time
from collections import Counter
from pathlib import Path
from . import flow as f, hunter as h, ledger as l, mapping, qualification as q, review3 as policy, routing as r

RULES = (
    ('doublon|déjà connu', 'DUPLICATE_SUSPECTED'),
    ('copies cumulées|compensation', 'MISSING_FINAL_STATE_CHECK'),
    ('le double|surcharge', 'INVALID_TEST_DOUBLE'),
    ('imbrique|précondition du test', 'INVALID_TEST_SETUP'),
    ('ne détecterait|ni le fact|ne vérifie pas le maintien', 'INSUFFICIENT_ASSERTION'),
    ('scénario cible|diffère d.e2e', 'SCENARIO_MISMATCH'),
    ('critère', 'INVALID_ACCEPTANCE_CRITERIA'),
    ('recette|fiche|glisser-déposer', 'INVALID_USER_RECIPE'),
)


def classify(a, reason):
    if a['next_action'] == 'CLIENT_REPLAY_UNAVAILABLE':
        return 'CLIENT_REPLAY_UNAVAILABLE'
    if a['next_action'] == 'CHECK_DUPLICATE':
        return 'DUPLICATE_SUSPECTED'
    if a['reason'] in ('TEST_SETUP_FAILED', 'TEST_COMPILE_FAILED'):
        return 'INVALID_TEST_SETUP'
    if a['review'] != 'REFUSED':
        return 'HUMAN_DECISION_REQUIRED'
    return next((cat for rx, cat in RULES if re.search(rx, reason, re.I)), 'LEGACY_UNCERTAIN')


def heads():
    out = {}
    for key in (*f.e.REPLAYABLE, 'client-angular', 'client-mobile'):
        repo = mapping.ROOT / mapping.REPOS[key]
        if repo.is_dir() and Path(mapping.git(repo, 'rev-parse', '--show-toplevel').decode().strip()).resolve() == repo:
            ref = mapping.ANGULAR if key == 'client-angular' else 'develop'
            out[key] = mapping.git(repo, 'rev-parse', 'origin/' + ref).decode().strip()
    return out


def proofs(db, a, folder):
    last = db.execute("select token,cause from bh_attempts where anomaly=? and kind='review' order by seq desc limit 1",
                      (a['id'],)).fetchone()
    reason = last['cause'] if last else ''
    tokens = {x[0] for x in db.execute('select distinct token from bh_attempts where anomaly=?', (a['id'],))}
    tokens.add(a['origin'])
    for token in sorted(tokens):
        if not isinstance(token, str) or not re.fullmatch('[a-f0-9]{32}', token):
            raise ValueError('jeton')
        path = folder / (token + '.json')
        if path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):
            raise ValueError('preuve')
        doc = json.loads(path.read_text('utf8'))
        if last and token == last['token']:
            for step in doc.get('steps', []):
                if step.get('kind') == 'review' and step.get('reason'):
                    reason = step['reason']
        ref = f'state/proofs/{token}.json'
        if ref not in a['proofs']:
            a['proofs'].append(ref)
    return reason or ''


def prepare(db, folder, tasks, versions, *, aid=None, major=False, limit=None):
    f.migrate(db)
    rows = db.execute("""select * from bh_anomalies where operation='AWAITING_HUMAN' and task is null
                       and confidence in ('CONFIRMED','PROBABLE','SUSPECTED')
                       and id not in (select id from bh_flow)
                       order by case severity when 'CRITICAL' then 0 when 'MAJOR' then 1 else 2 end,
                       discovered, id""").fetchall()
    output = []
    index = task_index(tasks)
    for row in rows:
        a = l.load(row)
        if aid and a['id'] != aid or major and a['severity'] not in ('CRITICAL', 'MAJOR'):
            continue
        target = versions.get(a['repo'])
        active = db.execute('select active from frontier where id=?', (a['unit'],)).fetchone()
        missing = not target or not active or not active[0]
        try:
            reason = proofs(db, a, Path(folder))
        except (OSError, ValueError, TypeError, AttributeError):
            reason, missing = '', True
        cat = classify(a, reason)
        code = policy.ACTIONS[cat]
        p = r.proposal(db, a, l.cfg())
        tid = index.get(a['fingerprint'])
        state = {'HUMAN': f.HUMAN, 'COMPARE': f.COMPARE, 'CHECK': f.REVIEW}.get(code, f.REPAIR)
        if missing:
            state = f.DEPEND
        elif target != a['sha']:
            state = f.CHECK if code != 'HUMAN' else f.HUMAN
        if tid:
            state = f.LINK
        description = f.e.redact(reason, 600) or cat
        if policy.UNSAFE.search(description):
            cat, description, state = 'LEGACY_UNCERTAIN', 'Texte non exploitable', f.INFRA
        item = policy.objection(cat, description, 'historique V2',
                                'Réexaminer le contrat et les preuves en revue indépendante')
        item['inferred'] = True
        current = f.enroll(db, a, p, state, [item], time.time(), 'backlog', historical=True, target=target, related_task=tid)
        if tid and state == f.LINK:
            l.event(db, time.time(), anomaly=a['id'], phase='backlog', category='EXISTING', action=tid)
        output.append((a['id'], cat, state, current['limit'] if state in f.WORK else 0))
        if limit and len(output) >= limit:
            break
    return output


def task_index(tasks):
    """Le marqueur exact écrit par hunter.write_task, même après ajout de journaux de développement."""
    index = {}
    for path in Path(tasks).rglob('*.md'):
        match = re.fullmatch(r'(?:todo|wip|review|done|archived)-(task-\d+)(?:_.*)?\.md', path.name)
        if not match or path.is_symlink() or not path.resolve().is_relative_to(Path(tasks).resolve()):
            continue
        with path.open('rb') as stream:
            mark = re.search(rb'(?m)^Empreinte BugHunter ([a-f0-9]{64})[ \t\r]*$', stream.read())
        if mark:
            index[mark[1].decode()] = match[1]
    return index


def verified(db, tasks=None):
    index = task_index(q.TASKS if tasks is None else tasks)
    return {a['id']: a['task'] for a in db.execute('select id,task,fingerprint from bh_anomalies where task is not null')
            if a['task'] == index.get(a['fingerprint'])}


def command(args, path, state, lock):
    parser = argparse.ArgumentParser(prog='night remediate', allow_abbrev=False)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--limit', type=int)
    parser.add_argument('--major-only', action='store_true')
    parser.add_argument('--id')
    opt = parser.parse_args(args)
    if (opt.limit is not None and opt.limit < 1) or (opt.id and not re.fullmatch('BH-[a-f0-9]{16}', opt.id)):
        return 64
    dry = opt.dry_run or f.mode() == 'SHADOW'
    if not dry and f.mode() not in f.ENABLED:
        print('V3 inactive. Utiliser --dry-run.')
        return 1
    options = dict(aid=opt.id, major=opt.major_only, limit=opt.limit)
    if dry:
        with l.preview(path) as db:
            rows = prepare(db, state / 'proofs', q.TASKS, heads(), **options)
    else:
        with lock(), h.tx(path) as db:
            if db.execute("select value from bh_meta where key='schema'").fetchone()[0] != '3':
                print('Migration V3 préalable nécessaire.')
                return 1
            rows = prepare(db, state / 'proofs', q.TASKS, heads(), **options)
    print('Simulation V2 AWAITING_HUMAN → V3' if dry else 'Mise en file V3', len(rows))
    for row in rows:
        print(*row)
    print('Catégories', dict(Counter(policy.ACTIONS[x[1]] for x in rows)))
    print('États', dict(Counter(x[2] for x in rows)), 'Plafond de cycles', sum(x[3] for x in rows))
    return 0
