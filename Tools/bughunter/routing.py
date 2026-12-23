"""Politique V2 : de l'anomalie qualifiée à sa suite. Seule une correction confirmée peut devenir un todo.

plan()   décision pure (gravité × confiance × état de la validation), sans effet
issue()  publication BUGFIX par le mécanisme officiel (task-file.sh name, tasks/todo-*.md), après tous les contrôles
push()   fin de vague : les tasks écrites par BugHunter partent sur origin/develop par lane.sh sync
draft()  BUG_CONFIRMATION : questions/bh-<id>.md + Telegram, jamais une tâche que /forge développerait

Décisions humaines du 2026-12-21 : une task BUGFIX par bug confirmé, créée automatiquement, avec une fiche de
conformité générée par le coordinateur quand aucune fiche humaine n'existe (v2.auto_conformity) ; les anomalies
critiques ou majeures probables vont dans questions/ avec une notification ; les mineures côté client (aucun
rejeu client) sont archivées d'office.
"""
import os
import subprocess
import json
import re
from datetime import datetime
from pathlib import Path
from . import business, evidence as e, hunter as h

HEALTH = ('Couloir Ségur', 'Vague Ségur', 'Exigences DSR honorées', 'INS', 'Authentification PS',
          'Habilitations', 'Interop CI-SIS', 'Tracé PGSSI-S', 'Consentement patient', 'Référentiels métier',
          'Hébergement HDS', 'AIPD / impact RGPD', 'MSSanté', 'Sécurité / confidentialité')
# Issues de la publication qui attendent un geste humain : un nouveau plan ne les efface pas.
STICKY = ('WAIT_PO', 'PUBLISH_DISABLED', 'CHECK_DUPLICATE', 'CHECK_GATE')
LABELS = {
    'VALIDATE': 'rejouer le test (2 reproductions indépendantes)', 'VALIDATE_OTHER_VM': 'rejouer sur une autre VM',
    'REINVESTIGATE': 'réinvestiguer pour obtenir une preuve exécutable', 'REVIEW': 'contre-expertise sur une 2e VM',
    'PUBLISH': 'publier la tâche de correction', 'WAIT_PO': 'fiche de conformité /po attendue',
    'PUBLISH_DISABLED': 'publication désactivée (v2.publish_tasks)', 'CHECK_DUPLICATE': 'doublon probable à trancher',
    'CHECK_GATE': 'contrôle de publication refusé', 'HUMAN_ARBITRATION': 'arbitrage humain',
    'CLIENT_REPLAY_UNAVAILABLE': 'rejeu client indisponible, confirmation humaine',
    'CHECK_INFRA': 'vérifier l’infrastructure', 'CHECK_SEVERITY': 'gravité à qualifier', 'RESUME': 'reprendre',
    'KEEP': 'conserver', 'ARCHIVE': 'archiver', 'GROUP': 'regrouper (cosmétique)', 'NONE': 'aucune',
}


def plan(a, c):
    """(opération, prochaine action, décision, priorité) pour l'anomalie `a`. Fonction pure."""
    from .ledger import PENDING, HUMAN, DONE, INFRA

    def out(operation, action, decision, **more):
        return dict(operation=operation, next_action=action, decision=decision, priority=level, **more)

    sev, conf = a.get('severity'), a.get('confidence')
    level = None
    if a.get('known'):
        return out(DONE, 'NONE', 'DUPLICATE')
    if sev not in e.LEVELS:
        return out(HUMAN, 'CHECK_SEVERITY', 'UNCLASSIFIED')
    action, level = e.route(sev, conf)
    if a.get('task'):
        return out(DONE, 'NONE', 'BUGFIX')
    if a.get('repo') not in e.REPLAYABLE and sev in ('MINOR', 'COSMETIC'):
        # Décision humaine du 2026-12-21 : sans rejeu client, une mineure client ne mobilise personne.
        return out(DONE, 'ARCHIVE', 'ARCHIVE', reason='CLIENT_MINOR')
    if a.get('operation') == INFRA:
        return out(INFRA, 'CHECK_INFRA', action)
    if conf == 'REJECTED' or action == 'ARCHIVE':
        return out(DONE, 'ARCHIVE', 'ARCHIVE')
    if conf == 'CONFIRMED':
        if action == 'GROUP':
            return out(DONE, 'GROUP', 'GROUP')
        if a.get('review') == 'REFUSED':
            return out(HUMAN, 'HUMAN_ARBITRATION', action)
        if a.get('review') != 'APPROVED':
            return out(PENDING, 'REVIEW', action, due=0)
        if a.get('next_action') in STICKY:
            return out(HUMAN, a['next_action'], action)
        return out(PENDING, 'PUBLISH', action, due=0)
    exhausted = a.get('visits', 0) >= c['investigations_per_case']
    if a.get('runnable') and a.get('validation') == 'OPEN':
        if exhausted:
            return out(HUMAN, 'HUMAN_ARBITRATION', action, reason='VISIT_LIMIT')
        return out(PENDING, 'VALIDATE', action, due=0)
    if action == 'KEEP':
        return out(DONE, 'KEEP', 'KEEP')
    if a.get('repo') not in e.REPLAYABLE:
        return out(HUMAN, 'CLIENT_REPLAY_UNAVAILABLE', action)
    if not exhausted:
        return out(PENDING, 'REINVESTIGATE', action, due=0)
    return out(HUMAN, 'HUMAN_ARBITRATION', action, reason=a.get('reason') or 'VISIT_LIMIT')


# ---------------------------------------------------------------------------------------------- preuves

def reproductions(db, a, c):
    """Rejeux ASSERTION cohérents : même SHA et même test que l'anomalie, une campagne chacun."""
    rows = db.execute("""select * from bh_attempts where anomaly=? and kind='replay' and category='ASSERTION'
                         and sha=? and test_digest=? order by seq""",
                      (a['id'], a['sha'], h.digest(a['diff']) if a.get('diff') else None)).fetchall()
    seen, keep = set(), []
    for x in rows:
        if x['campaign'] and x['campaign'] not in seen:
            seen.add(x['campaign'])
            keep.append(x)
    return keep


def consistent(db, a, c):
    rows = reproductions(db, a, c)
    if len(rows) < c['reproductions']:
        return False
    return not c['confirm_distinct_vms'] or len({x['vm'] for x in rows}) >= 2


def origin(db, a):
    found = db.execute('select result from history where token=?', (a['origin'],)).fetchone()
    return json.loads(found['result'] or '{}') if found else {}


def proposal(db, a, c, record=None):
    """`record` : le résultat du job en cours, quand l'anomalie vient d'être découverte par lui (history n'est écrit
    qu'à la fin du job ; sans lui, la relecture recevait une fiche vide — BH-1ba1cc24, 2026-12-21)."""
    record = record or origin(db, a)
    p = dict(((record.get('discovery') or {}).get('details') or {}).get('candidate') or {})
    path = re.search(r'^\+\+\+ b/(\S+)', a['diff'] or '', re.M)
    project = path[1].split('/')[1] if path else ''
    p.update(repo=a['repo'], components=[a['repo']], sha=a['sha'], test=a['test'], assertion=a['assertion'],
             token=a['origin'], anomaly=a['id'], diff=(a['diff'] or '').strip(), unit=a['unit'], severity=a['severity'], path=path[1] if path else '',
             date=datetime.fromtimestamp(a['discovered'], h.TZ).date().isoformat(),
             versions=json.dumps(dict(a['versions'], **{a['repo']: a['sha']})), artifact=', '.join(a['proofs']) or 'Tools/bughunter/state/proofs',
             command=f'dotnet test tests/{project} --filter FullyQualifiedName={a["test"]}')
    return p


# ------------------------------------------------------------------------------------------------- doublons
# Constat du 2026-12-22 : task-590 doublait task-587. Deux unités sans rapport (IMailAssignmentRepository,
# MailEventsController) avaient reçu le même parcours (E2E-MAIL-002) ; le chercheur a retrouvé le même défaut, une fois
# par le service (EmailFlagService.cs:194), une fois par la route qui l'appelle (MailController.cs:1407). L'empreinte
# (texte rédigé par le modèle) et la similarité des titres (0,62 contre 0,86 exigé) ne pouvaient pas le voir, le
# chercheur ne connaissait que le registre des audits, et la contre-expertise recevait une liste de titres vide.

SITE = re.compile(r'([\w./-]+\.\w+):(\d+)')
NEAR_LINES = 30  # même méthode, en pratique : la ligne citée bouge d'un rapport à l'autre


def site_of(text):
    found = SITE.search(text or '')
    return (found[1], int(found[2])) if found else None


def relatives(db, repo, exclude=None, limit=40):
    """Anomalies déjà relevées dans `repo`, sauf `exclude`, les doublons déclarés et celles que les rejeux ont réfutées.
    Une ligne chacune (identifiant, task, titre, site, test), expurgée : lue par la découverte (« déjà connu ») et par
    la contre-expertise (doublons). Les publiées et les écartées par l'humain d'abord."""
    from . import ledger as l
    rows = db.execute("""select * from bh_anomalies where repo=? and id is not ? and known=0
        and not (confidence='REJECTED' and coalesce(confidence_reason,'')!='HUMAN_REJECTED')
        order by task is null, discovered""", (repo, exclude)).fetchall()
    out = []
    for found in rows[:limit]:
        a = l.load(found)
        title = proposal(db, a, None).get('title') or '(sans titre)'
        state = a['task'] or ('écartée par l’humain' if a['confidence_reason'] == 'HUMAN_REJECTED' else 'non publiée')
        test = f" · test {a['test']}" if a.get('test') else ''
        out.append(e.redact(f"{a['id']} · {state} · {title} · site {(a['site'] or '').strip('`')}{test}", 400))
    return out


def twin(db, a):
    """Anomalie publiée (ou écartée par l'humain) du même dépôt, citée au même endroit du code : même fichier, à moins
    de NEAR_LINES lignes. Rend « BH-… (task-…) » ou None. Un site différent ne prouve rien : la contre-expertise juge."""
    mine = site_of(a.get('site'))
    if not mine:
        return None
    for other in db.execute("""select id, task, site from bh_anomalies where repo=? and id!=? and known=0
            and (task is not null or confidence_reason='HUMAN_REJECTED')""", (a['repo'], a['id'])):
        theirs = site_of(other['site'])
        if theirs and theirs[0] == mine[0] and abs(theirs[1] - mine[1]) <= NEAR_LINES:
            return f"{other['id']} ({other['task'] or 'écartée par l’humain'})"
    return None


# ---------------------------------------------------------------------------------------------- publication

def existing(folder, fp):
    """Tâche déjà écrite pour cette empreinte, archivées et en attente comprises (reprise après interruption)."""
    for path in Path(folder).rglob('*.md'):
        found = re.search(r'task-\d+', path.name)
        if found and 'Empreinte BugHunter ' + fp in path.read_text('utf8', errors='replace'):
            return found[0]


def conformity(folder, a):
    """Fiche du /po, liée à cette anomalie : la checklist Conformité santé est bloquante. Aucune valeur par défaut."""
    file = Path(folder) / (a['fingerprint'] + '.json')
    if not file.is_file() or file.is_symlink():
        return None
    check = json.loads(file.read_text('utf8'))
    if check.get('approved') is not True or check.get('anomaly') != a['id']:
        return None
    fields = ['Périmètre du dépôt', *HEALTH]
    for k in fields:
        value = check.get(k)
        if not isinstance(value, str) or len(value.strip()) < 8 or '\n' in value or '\r' in value:
            return None
    return check


# Thème du défaut → point de la fiche qu'il touche. Un point touché n'est jamais déclaré « inchangé ».
THEMES = {
    'INS': r'\bINS\b|identito|\bNIR\b|\bpatient', 'Authentification PS': r'authentif|\bPSC\b|e-?CPS|jeton|token|session',
    'Habilitations': r'habilit|\bRPPS\b|délégat|droit d.accès|autoris', 'Interop CI-SIS': r'\bCDA\b|FHIR|HL7|XDM|IHE',
    'Tracé PGSSI-S': r'tra[cç]|journal|audit|imput', 'Consentement patient': r'consentement',
    'Référentiels métier': r'CIM-?10|SNOMED|LOINC|CCAM|NABM|CIS-?CIP', 'MSSanté': r'MSSant|\bIMAP\b|\bSMTP\b|boîte|\bBAL\b',
    'Sécurité / confidentialité': r'fuite|chiffr|secret|confidential|sécurit|masqu',
}


def auto_conformity(p, a):
    """Fiche de conformité d'un correctif BugHunter, sans fiche humaine (décision humaine du 2026-12-21).

    Un correctif rétablit le comportement attendu d'une fonctionnalité existante : il n'ouvre ni donnée, ni flux, ni
    droit nouveaux. Chaque point que le défaut touche (THEMES) est déclaré « concerné », jamais « inchangé ».
    """
    text = ' '.join(str(p.get(k) or '') for k in ('title', 'feature', 'invariant', 'trigger', 'symptom', 'impact', 'analysis'))
    same = 'inchangé — correctif BugHunter limité au défaut décrit, sans nouvelle donnée, nouveau flux ni nouveau droit'
    hit = 'concerné — le défaut porte sur ce point : la correction le rétablit sans l’élargir (voir Analyse technique)'
    check = {'Périmètre du dépôt': f'Correctif limité au dépôt {a["repo"]}, un seul défaut (BugHunter {a["id"]}).',
             'Couloir Ségur': 'hors couloir — correctif de fiabilité d’une fonctionnalité existante',
             'Vague Ségur': 'hors Ségur — aucune exigence nouvelle, comportement existant rétabli',
             'Exigences DSR honorées': 'non applicable — aucune exigence DSR nouvelle, comportement existant rétabli',
             'Hébergement HDS': 'inchangé — aucun nouvel emplacement de données de santé',
             'AIPD / impact RGPD': 'inchangé — aucun nouveau traitement de données personnelles'}
    for key in HEALTH:
        if key not in check:
            check[key] = hit if re.search(THEMES.get(key, r'(?!)'), text, re.I) else same
    check.update(approved='auto', anomaly=a['id'])
    return check


def body(p, a, check):
    from . import qualification as q
    _, rank = e.PRIORITY[a['severity']]
    text = q.render(p).replace('**Type**: fix', f"**Type**: fix\n**Catégorie**: BUGFIX\n**Priorité**: **{rank}**\n"
                                               f"**Origine**: BugHunter {a['id']} ({a['priority']})", 1)
    scope = f"{business.SCOPE}\n\n{check['Périmètre du dépôt']}"
    text = text.replace('\n## Titre\n', f'\n{scope}\n\n## Titre\n', 1)
    text += '\n## Conformité santé / Ségur / ANS\n\n' + '\n'.join(f'- **{k}** : {check[k]}' for k in HEALTH)
    if check.get('approved') == 'auto':
        text += ('\n\nFiche établie automatiquement par BugHunter (décision humaine du 2026-12-21). Si la correction '
                 'doit toucher un point déclaré « inchangé », /develop s’arrête et ouvre questions/{task-id}.md.')
    if any(rx.search(text) for _, rx in e.audit.SENSITIVE):
        raise ValueError('sortie sensible')
    return text


def issue(db, a, c, *, tasks, po, dry=False, inventory=None, name=None, remote=None):
    """Issue de la publication d'une correction confirmée et revue. Rejoue tous les contrôles, même après reprise.

    Rend (action, tâche) ; l'appelant enregistre. En simulation, rien n'est écrit et l'inventaire distant n'est pas lu.
    """
    from . import flow
    f = flow.get(db, a['id'])
    if f and (flow.mode() != 'AUTO' or f['state'] != flow.READY or f['verdict'] != 'ACCEPTED'
              or f['objections'] or f.get('approved_digest') != h.digest([a['sha'], a['diff'], f['proposal']])):
        return 'CHECK_GATE', None
    if a['confidence'] != 'CONFIRMED' or a['review'] != 'APPROVED' or not consistent(db, a, c):
        return 'CHECK_GATE', None
    if a['severity'] == 'COSMETIC':
        return 'GROUP', None
    tid = existing(tasks, a['fingerprint'])
    if tid:
        return 'EXISTING', tid
    if f and not flow.witnesses(db, a, Path(po).parent / 'proofs'):
        return 'CHECK_GATE', None
    other = twin(db, a)
    if other and not (f and f.get('distinct_from') == other.split()[0] and f.get('coverage')):
        # Le jumeau est rendu à la place de la tâche : l'évènement de publication le nomme pour l'humain.
        return 'CHECK_DUPLICATE', other
    p = dict(f['proposal']) if f else proposal(db, a, c)
    if f:
        p['artifact'] = ', '.join(a['proofs'])
    reviewed = db.execute('select story from bh_business where anomaly=? and sha=?',
                          (a['id'], a['sha'])).fetchone()
    if not reviewed:
        return 'REVIEW', None
    p[business.KEY] = json.loads(reviewed[0])
    check = conformity(po, a)
    if not check and c.get('auto_conformity'):
        check = auto_conformity(p, a)
    if not check:
        return 'WAIT_PO', None
    text = body(p, a, check)
    if dry:
        return ('WOULD_PUBLISH' if c['publish_tasks'] else 'PUBLISH_DISABLED'), None
    if not c['publish_tasks']:
        return 'PUBLISH_DISABLED', None
    from . import qualification as q
    with q.LOCK:
        try:
            # Numéros et titres d'origin/develop : le plan de contrôle local n'est jamais modifié, seulement lu.
            taken = remote() if remote else q.remote_tasks()
            before = (inventory or q.inventory)({a['repo']: a['sha']}, remote=taken)
        except ValueError as exc:
            # La preuve appartient à un SHA dépassé : elle se rejoue sur la pointe avant toute publication.
            return ('REVALIDATE' if str(exc) == 'version déplacée' else 'CHECK_GATE'), None
        if q.similar(p['title'], before)[1]:
            return 'CHECK_DUPLICATE', None
        tid = h.write_task(Path(tasks), a['fingerprint'], p['title'], name or q.task_name, text, taken=taken)
    if tid and existing(tasks, a['fingerprint']) != tid:
        return 'CHECK_GATE', None
    if tid and check.get('approved') == 'auto':
        record(po, a, check)
    if tid:
        return 'PUBLISHED', tid
    prior = existing(tasks, a['fingerprint'])
    return ('EXISTING', prior) if prior else ('CHECK_GATE', None)


def record(folder, a, check):
    """Trace de la fiche automatique, à côté des fiches humaines (state/po/)."""
    file = Path(folder) / (a['fingerprint'] + '.json')
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(check, ensure_ascii=False, indent=1), 'utf8')


def notify(text):
    """Telegram par Tools/notify/notify.sh : identifiants et compteurs seulement. Best-effort, jamais bloquant."""
    from . import qualification as q
    try:
        subprocess.run([q.BASH, 'Tools/notify/notify.sh', 'send', text], cwd=q.ROOT, timeout=20,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        pass


MARK = 'Empreinte BugHunter '
AUTHOR = 'BugHunter'
LANE = Path(__file__).resolve().parents[1] / 'lanes' / 'lane.sh'
PUSH_CAUSES = {'PUSH_DEFERRED_BRANCH': 'plan de contrôle hors de develop',
               'PUSH_DEFERRED_LOCAL_COMMITS': 'commits locaux non poussés',
               'PUSH_FAILED': 'push refusé ou réseau'}


def _git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], timeout=120).decode('utf8', 'replace')


def pending(root):
    """Tasks écrites par BugHunter (empreinte en pied) que HEAD ne porte pas encore."""
    names = _git(root, 'ls-files', '--others', '--exclude-standard', '-z', '--', 'tasks').split('\0')
    return sorted(n for n in names if re.fullmatch(r'tasks/todo-task-\d+_[^/]+\.md', n)
                  and MARK in (Path(root) / n).read_text('utf8', 'replace'))


def push(root, *, night='', bash=None):
    """Pousse sur origin/develop les tasks BugHunter restées locales (décision humaine du 2026-12-21), par le
    mécanisme officiel `lane.sh sync`, qui ne commite que les chemins nommés (et le journal de mesure).

    Jamais un commit étranger : le plan de contrôle doit être sur develop, sans autre commit local que ceux de
    BugHunter (un push précédent interrompu se reprend). Rend (statut, [task-id]) ; ne lève jamais."""
    try:
        names = pending(root)
        if _git(root, 'branch', '--show-current').strip() != 'develop':
            return ('PUSH_DEFERRED_BRANCH' if names else 'NONE'), names
        _git(root, 'fetch', '-q', 'origin', 'develop')
        ahead = _git(root, 'log', '--format=%an', 'origin/develop..HEAD').splitlines()
        if any(author != AUTHOR for author in ahead):
            return ('PUSH_DEFERRED_LOCAL_COMMITS' if names else 'NONE'), names
        if ahead:  # commit déjà fait, push interrompu : les mêmes chemins, sans nouveau commit
            names = sorted(set(names) | {n for n in _git(root, 'diff', '--name-only', 'origin/develop...HEAD',
                                                          '--', 'tasks').split() if n.endswith('.md')})
        if not names:
            return 'NONE', []
    except (OSError, ValueError, subprocess.SubprocessError):
        return 'PUSH_FAILED', []
    ids = [re.search(r'task-\d+', n)[0] for n in names]
    message = (f'chore(bughunter): publie {", ".join(ids)}\n\nPublication automatique BugHunter'
               f'{" (" + night + ")" if night else ""} : défauts reproduits deux fois et relus.')
    env = dict(os.environ, FORGE_ROOT=str(root), GIT_TERMINAL_PROMPT='0', GIT_AUTHOR_NAME=AUTHOR)
    try:
        from . import qualification as q
        rc = subprocess.run([bash or q.BASH, LANE.as_posix(), 'sync', message, *names], cwd=root, env=env,
                            timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    except (OSError, subprocess.SubprocessError):
        rc = None
    return ('PUSHED' if rc == 0 else 'PUSH_FAILED'), ids


def pushed(db, now, status, ids, *, session=None):
    """Trace l'issue du push de fin de vague (phase publish), lue par le bilan et le message Telegram."""
    from . import ledger as l
    l.event(db, now, session=session, phase='publish', category=status, action=','.join(ids),
            cause=PUSH_CAUSES.get(status, ''))


def settle(db, c, now, *, tasks, po, drafts, dry=False, inventory=None, name=None, session=None, remote=None):
    """Passe locale de fin de vague, sans VM : publications, propositions de confirmation, regroupements.
    Rend [(anomalie, issue)] pour le bilan et la simulation."""
    from . import ledger as l
    from . import flow
    if flow.mode() in ('SHADOW', 'ASSISTED'):
        return []
    done = []
    rows = db.execute("""select * from bh_anomalies where task is null and (
        (decision='BUGFIX' and confidence='CONFIRMED' and review='APPROVED' and next_action in
         ('PUBLISH','WAIT_PO','PUBLISH_DISABLED','CHECK_GATE','READY_FOR_TASK'))
        or (decision='BUG_CONFIRMATION' and draft is null and confidence in ('PROBABLE','SUSPECTED')))""").fetchall()
    for found in rows:
        a = l.load(found)
        f = flow.get(db, a['id'])
        if f and (flow.mode() != 'AUTO' or f['state'] != flow.READY):
            continue
        if not f and flow.mode() == 'AUTO' and a['decision'] == 'BUGFIX':
            if a['next_action'] == 'PUBLISH':
                flow.enroll(db, a, proposal(db, a, c), flow.REVIEW, [], now, session)
            continue
        if a['decision'] == 'BUG_CONFIRMATION':
            if flow.mode() == 'AUTO' and a['operation'] != l.HUMAN:
                continue
            a['draft'] = draft(drafts, a, db, dry=dry)
            l.event(db, now, session=session, anomaly=a['id'], unit=a['unit'], phase='publish',
                    category='BUG_CONFIRMATION', action='DRAFT_SIMULATED' if dry else 'DRAFT_WRITTEN')
            l.store(db, a, now)
            done.append((a['id'], 'DRAFT'))
            continue
        try:
            outcome, tid = issue(db, a, c, tasks=tasks, po=po, dry=dry, inventory=inventory, name=name, remote=remote)
        except ValueError as exc:
            outcome, tid = 'CHECK_GATE', None
            l.event(db, now, session=session, anomaly=a['id'], phase='publish', category='CHECK_GATE',
                    cause=str(exc) if str(exc) in e.CAUSES else type(exc).__name__)
        if f and not dry:
            target = {'PUBLISHED': flow.TASK, 'EXISTING': flow.LINK, 'CHECK_DUPLICATE': flow.COMPARE,
                      'REVALIDATE': flow.CHECK, 'REVIEW': flow.REVIEW}.get(outcome, flow.HUMAN)
            if target in (flow.TASK, flow.LINK):
                a['task'] = tid
            if target == flow.COMPARE and f.get('compared'):
                target = flow.HUMAN
            if target == flow.COMPARE:
                f['compared'] = True
            flow.move(db, a, f, target, 'publish', now, session, reason=outcome)
            l.event(db, now, session=session, anomaly=a['id'], phase='publish', category=outcome, action=tid or outcome)
            done.append((a['id'], outcome))
            continue
        if outcome in ('PUBLISHED', 'EXISTING'):
            a.update(task=tid, operation=l.DONE, next_action='NONE')
        elif outcome == 'REVIEW':
            # Fiche approuvée avant le protocole métier. Conserver les reproductions.
            a.update(review=None, next_action=None)
            l.decide(db, a, now, session=session)
        elif outcome == 'REVALIDATE':
            a.update(confidence='PROBABLE', confidence_reason='CONFIRMED_ON_OLDER_SHA', review=None,
                     validation='OPEN', reproductions=0, next_action=None)
            l.decide(db, a, now, session=session)
        elif outcome in ('WAIT_PO', 'PUBLISH_DISABLED', 'CHECK_DUPLICATE', 'CHECK_GATE'):
            a.update(operation=l.HUMAN, next_action=outcome)
        l.event(db, now, session=session, anomaly=a['id'], unit=a['unit'], phase='publish', category=outcome,
                action=tid or outcome)
        if outcome != 'REVALIDATE':
            l.store(db, a, now)
        done.append((a['id'], outcome))
    return done


LEVEL_FR = {'CRITICAL': 'critique', 'MAJOR': 'majeure', 'MINOR': 'mineure', 'COSMETIC': 'cosmétique'}


def draft(folder, a, db=None, *, dry=False):
    """Proposition BUG_CONFIRMATION dans questions/ (décision humaine du 2026-12-21) : /forge ne la lit pas.
    Elle ne présente jamais l'hypothèse comme établie."""
    path = Path(folder) / f'bh-{a["id"][3:].lower()}.md'
    if dry or path.exists() or path.is_symlink():
        return str(path)
    candidate = ((origin(db, a).get('discovery') or {}).get('details') or {}).get('candidate') or {} if db else {}
    level, _ = e.PRIORITY.get(a['severity'], (None, None))
    lines = [f'# BugHunter {a["id"]} — anomalie {LEVEL_FR.get(a["severity"], a["severity"])} à confirmer', '',
             '**Étape**: `/bughunter`', '**Catégorie**: BUG_CONFIRMATION', f'**Urgence**: {"urgente" if level == "P0" else "normale"} ({level})',
             f'**Gravité supposée**: {a["severity"]}', f'**Confiance**: {a["confidence"]} ({a["confidence_reason"]})',
             f'**Dépôt**: {a["repo"]}', f'**Anomalie**: {a["id"]} — investigation {a["origin"]}', '',
             business.confirmation(candidate), '', business.REQUEST, '',
             'Hypothèse non confirmée. Ce document n’est pas une tâche de la forge : il ne doit déclencher aucune '
             'correction. Il décrit ce qu’il reste à établir avant toute décision.', '',
             'Pour trancher : confirmer (la tâche passe par /po) ou écarter, puis écrire « Résolu » en tête.', '',
             '## Hypothèse du chercheur (non vérifiée par le coordinateur)', '']
    for key, label in (('title', 'Titre proposé'), ('trigger', 'Déclencheur supposé'), ('symptom', 'Symptôme supposé'),
                       ('expected', 'Comportement attendu selon le contrat cité')):
        if candidate.get(key):
            lines.append(f'- {label} : {e.redact(candidate[key], 600)}')
    lines += ['', '## Ce qui manque pour confirmer', '',
              f'- Deux reproductions indépendantes de l’assertion cible (acquises : {a["reproductions"]}).',
              f'- Motif actuel : {a["reason"] or a["confidence_reason"]}. Prochaine action : '
              f'{LABELS.get(a["next_action"], a["next_action"])}.', '',
              f'Preuves conservées : {", ".join(a["proofs"]) or "aucune"}.', '']
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text('\n'.join(lines), 'utf8')
    tmp.replace(path)
    return str(path)
