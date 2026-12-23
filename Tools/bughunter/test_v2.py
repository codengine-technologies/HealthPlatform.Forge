"""BugHunter V2. Données fictives, base et backlog temporaires : aucune VM, aucun push, aucune tâche réelle.

Les rejeux sont simulés par un faux transport qui rend des issues *scriptées* : chaque test dit ce que la VM aurait
répondu, et vérifie la décision du coordinateur. Aucun test ne fabrique une validation qu'il présenterait comme réelle.
"""
import hashlib
import json
import sqlite3
import tempfile
import threading
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from unittest.mock import patch
from . import evidence as e, hunter as h, ledger as l, night, observe, routing as r, validation as v

NIGHT = 'manuel-2026-12-21'
A, B = 'forge-1', 'forge-2'
SHA, SHA2 = 'a' * 40, 'b' * 40
TEST = 'Demo.Tests.BugHunterTests.Compteur'
ASSERT = 'Assert.Equal() Failure: Values differ\nExpected: 0\nActual:   1'
SETUP_MSG = 'Assert.NotNull() Failure: Value is null'
PATH = 'tests/Demo.Tests/BugHunterTests.cs'
FIVE = 'db.StringSetAsync(Arg.Any<RedisKey>(), Arg.Any<RedisValue>(), Arg.Any<TimeSpan?>(), Arg.Any<When>(), Arg.Any<CommandFlags>());'
SIX = FIVE.replace('Arg.Any<TimeSpan?>(), ', 'Arg.Any<TimeSpan?>(), Arg.Any<bool>(), ')
CFG = dict(enabled=False, publish_tasks=False, confirm_distinct_vms=True, reproductions=2, infra_retries=2, repairs=2,
           backoff_seconds=120, new_share=30, investigations_per_case=4, auto_conformity=False, push_tasks=False)
HEALTH = {k: 'Sans objet pour ce défaut fictif' for k in ('Périmètre du dépôt', *r.HEALTH)}


def diff(setup=FIVE, path=PATH):
    code = ['[Fact]', 'public void Compteur() {', setup, 'Assert.NotNull(avant);', 'Assert.Equal(0, apres); }']
    return (f'diff --git a/{path} b/{path}\nnew file mode 100644\nindex 000..123\n--- /dev/null\n+++ b/{path}\n'
            f'@@ -0,0 +1,{len(code)} @@\n' + ''.join('+' + s + '\n' for s in code))


STORY = dict(situation='Vous consultez vos courriers non lus.',
             problem='Un courrier lu reste compté parmi les non lus.',
             user_risk='Vous pourriez relire ce courrier.',
             expected_behavior='Le compteur doit revenir à zéro.',
             user_verification_steps=['Ouvrez le dernier courrier de test.', 'Vérifiez que le compteur revient à zéro.'],
             evidence_summary='Le compteur reste à un pendant le test.')


def candidate(**more):
    p = {k: 'Fictif ' + k for k in ('feature', 'invariant', 'source', 'trigger', 'symptom', 'title', 'impact',
                                    'prerequisites', 'expected', 'criteria', 'analysis', 'suggestions',
                                    'acceptance', 'launch')}
    p.update(test=TEST, assertion=ASSERT, steps='1. Ouvrir la boîte fictive.\n2. Compter.', cause='index sans échéance')
    p.update(business_explanation=STORY)
    p.update(more)
    return p


def report(repo='api-mail', level='mineur', verdict='plausible', known='non', body='', code='CODE-001',
           site='src/Fictif.cs:12'):
    return (f'<!-- audit-code {{"perimetre": "bughunter"}} -->\n# Campagne fictive\n\n## Findings\n\n'
            f'### {code} — Compteur fictif\n\n- **Dépôt** : {repo}\n- **Site** : `{site}`\n'
            f'- **Gravité** : {level}\n- **Verdict** : {verdict}\n- **Déjà connu** : {known}\n\n{body}\n\n'
            '## Zones examinées et jugées saines\n\nBH_RESULT {}\n')


def discovery(repo='api-mail', level='mineur', verdict='plausible', body='', d=None, cand=None, **more):
    diffs = {} if d is False else {repo: d or diff()}
    return dict(report=report(repo, level, verdict, body=body, **more), diffs=diffs,
                details=dict(state='UNVERIFIED', inspected=['x'], candidate=cand or candidate()))


def run(line=5, message=ASSERT, outcome='Failed', exit=1, test=TEST):
    return dict(exit=exit, output=f'Failed {test}\n{message}', test=test, outcome=outcome, message=message,
                file='BugHunterTests.cs', line=line)


ASSERTION, PASSED, SETUP = run(), run(outcome='Passed', exit=0, message=''), run(line=4, message=SETUP_MSG)


def replay(result, sha=SHA, repo='api-mail'):
    return dict(runs=[result], path=PATH, added=True, command='dotnet test', shas={repo: sha}, moved=False)


class Remote:
    """Faux transport : rend les réponses scriptées par mode et trace chaque appel (VM, mode, données)."""
    def __init__(self, **script):
        self.script = {k: list(x) for k, x in script.items()}
        self.calls = []
        self.lock = threading.Lock()

    def __call__(self, vm, mode, data):
        with self.lock:
            self.calls.append((vm, mode, data))
            answer = self.script[mode].pop(0)
        if isinstance(answer, Exception):
            raise answer
        return dict(answer, campaign=uuid.uuid4().hex)


def v3_off(case):
    """Le mode V3 réel de config.json (ASSISTED depuis le 2026-12-23) ne fuit pas dans les tests : V2 seule par défaut,
    les tests V3 posent leur mode eux-mêmes. Sans cela, 48 tests tombaient au changement de configuration."""
    pin = patch.dict(h.CFG, v3=dict(h.CFG.get('v3', {}), mode='OFF'))
    pin.start()
    case.addCleanup(pin.stop)


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'memory.sqlite'
        for folder in ('tasks', 'po', 'drafts', 'proofs'):
            (self.root / folder).mkdir()
        self.cfg = patch.dict(h.CFG['v2'], CFG)
        self.cfg.start()
        self.addCleanup(self.cfg.stop)
        v3_off(self)
        # Aucun Telegram pendant les tests ; la publication elle-même n'en envoie jamais (seul le bilan de vague).
        self.origin = []
        guard = patch.object(r, 'notify', side_effect=AssertionError('notification réelle'))
        guard.start()
        self.addCleanup(guard.stop)
        self.units = [dict(component='api-mail', feature='brouillons', axis='annulation', anchor=f'a{i}',
                           scenario=f'E2E-{i}', dependencies=[f'a{i}'], score=10 - i, bucket='new', peers=[],
                           community=1) for i in range(4)]  # une fonctionnalité (communauté), quatre unités
        h.refresh(self.db, self.units, {f'a{i}': 'v' for i in range(4)}, {'api-mail': SHA})
        with h.tx(self.db) as db:
            l.migrate(db)

    def claim(self, now=None, night_=NIGHT, budget=20):
        return h.claim(self.db, night_, now or time.time(), 3600, budget, policy=l.select)

    def ctx(self, job, remote, vm=A, spare=B):
        return v.Context(path=self.db, session=NIGHT, job=job, vm=vm, remote=remote, deadline=time.time() + 3600,
                         proofs=self.root / 'proofs', spare=spare, spare_lock=threading.Lock())

    def anomalies(self):
        with h.tx(self.db) as db:
            return [l.load(x) for x in db.execute('select * from bh_anomalies order by discovered')]

    def attempts(self, kind=None):
        with h.tx(self.db) as db:
            rows = db.execute('select * from bh_attempts order by seq').fetchall()
        return [dict(x) for x in rows if kind is None or x['kind'] == kind]

    def investigate(self, remote, **kw):
        job = self.claim()
        state = v.investigate(self.ctx(job, remote, **kw))
        return job, state

    def settle(self, **more):
        with h.tx(self.db) as db:
            return r.settle(db, l.cfg(), time.time(), tasks=self.root / 'tasks', po=self.root / 'po',
                            drafts=self.root / 'drafts', inventory=lambda versions, remote=None: list(remote or []),
                            name=lambda tid, title: f'todo-{tid}_bug_compteur_fictif.md',
                            remote=lambda: list(self.origin), **more)

    def sheet(self, a):
        (self.root / 'po' / (a['fingerprint'] + '.json')).write_text(
            json.dumps(dict(HEALTH, approved=True, anomaly=a['id']), ensure_ascii=False), 'utf8')

    def confirmed(self, level='mineur', approved=True, reason='réfutation impossible'):
        """Découverte puis deux rejeux ASSERTION sur deux VM, revue favorable (ou non)."""
        remote = Remote(discover=[discovery(level=level)], replay=[replay(ASSERTION), replay(ASSERTION)],
                        review=[dict(details=dict(business_approved=True, approved=approved, reason=reason), report='Aucun finding.',
                                     diffs={})])
        job, state = self.investigate(remote)
        return remote, state, self.anomalies()[0]


# --------------------------------------------------------------------------------------------- politique

class Policy(Base):
    def test_matrix_priorities(self):
        self.assertEqual(e.route('CRITICAL', 'CONFIRMED'), ('BUGFIX', 'P0'))
        self.assertEqual(e.route('MAJOR', 'CONFIRMED'), ('BUGFIX', 'P1'))
        self.assertEqual(e.route('MINOR', 'CONFIRMED'), ('BUGFIX', 'P2'))
        self.assertEqual(e.route('CRITICAL', 'PROBABLE'), ('BUG_CONFIRMATION', 'P0'))
        self.assertEqual(e.route('MAJOR', 'PROBABLE'), ('BUG_CONFIRMATION', 'P1'))
        self.assertEqual(e.route('MINOR', 'PROBABLE')[0], 'REINVESTIGATE')
        self.assertEqual(e.route('MINOR', 'SUSPECTED')[0], 'KEEP')
        self.assertEqual(e.route('COSMETIC', 'CONFIRMED')[0], 'GROUP')
        self.assertEqual(e.route('COSMETIC', 'SUSPECTED')[0], 'ARCHIVE')
        self.assertEqual(e.route('MAJOR', 'REJECTED')[0], 'ARCHIVE')

    def test_minor_confirmed_gives_bugfix_task(self):
        remote, state, a = self.confirmed('mineur')
        self.assertEqual((a['confidence'], a['severity'], a['review']), ('CONFIRMED', 'MINOR', 'APPROVED'))
        self.assertEqual(state, 'CONFIRMED_MINOR')
        self.assertEqual({x['vm'] for x in self.attempts('replay')}, {A, B})
        # Sans fiche de conformité du /po : rien n'est écrit, l'attente est explicite.
        self.assertEqual(self.settle(), [(a['id'], 'WAIT_PO')])
        self.sheet(a)
        self.assertEqual(self.settle(), [(a['id'], 'PUBLISH_DISABLED')])
        self.assertEqual(list((self.root / 'tasks').iterdir()), [])
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.assertEqual(self.settle(), [(a['id'], 'PUBLISHED')])
        task, = (self.root / 'tasks').iterdir()
        text = task.read_text('utf8')
        self.assertIn('**Catégorie**: BUGFIX', text)
        self.assertIn('**Priorité**: **3**', text)
        self.assertIn('## Conformité santé / Ségur / ANS', text)
        self.assertIn('Empreinte BugHunter ' + a['fingerprint'], text)
        self.assertEqual(self.anomalies()[0]['task'], 'task-001')

    def test_published_task_is_self_sufficient(self):
        # Constat du 2026-12-21 (task-582) : le test n'existait que dans state/proofs du poste, la traçabilité citait
        # le jeton d'investigation au lieu de l'anomalie, et des étapes rendues sur une seule ligne.
        remote = Remote(discover=[discovery(cand=candidate(steps='1. Ouvrir la boîte, UID 42. Lire. 2. Compter.',
                                                           source='Fictif.cs:12 (contrat).'))],
                        replay=[replay(ASSERTION), replay(ASSERTION)],
                        review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='Aucun finding.', diffs={})])
        self.investigate(remote)
        a = self.anomalies()[0]
        self.sheet(a)
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.settle()
        task, = (self.root / 'tasks').iterdir()
        text = task.read_text('utf8')
        self.assertIn('```diff\n' + a['diff'].strip() + '\n```', text)
        self.assertIn('Finding ' + a['id'] + ',', text)
        self.assertIn('1. Ouvrir la boîte, UID 42. Lire.\n2. Compter.', text)
        self.assertIn('Contrat vérifié dans Fictif.cs:12 (contrat). Invariant', text)

    def test_major_confirmed(self):
        _, state, a = self.confirmed('majeur')
        self.assertEqual((state, a['priority']), ('CONFIRMED_MAJOR', 'P1'))
        self.sheet(a)
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.settle()
        task, = (self.root / 'tasks').iterdir()
        self.assertIn('**Priorité**: **2**', task.read_text('utf8'))

    def test_critical_probable_gives_confirmation_proposal_only(self):
        body = 'Un essai en mémoire a reproduit le symptôme avec une réponse simulée.'
        remote = Remote(discover=[discovery(level='critique', body=body, d=False)])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['severity'], a['decision']), ('PROBABLE', 'CRITICAL', 'BUG_CONFIRMATION'))
        self.assertEqual(a['next_action'], 'REINVESTIGATE')
        self.assertEqual(l.tier(a), 0)
        self.assertEqual(self.settle(), [(a['id'], 'DRAFT')])
        self.assertEqual(list((self.root / 'tasks').iterdir()), [])
        draft, = (self.root / 'drafts').iterdir()
        text = draft.read_text('utf8')
        self.assertEqual(draft.name, f'bh-{a["id"][3:].lower()}.md')
        self.assertTrue(text.startswith(f'# BugHunter {a["id"]} — anomalie critique à confirmer'))
        self.assertIn('**Catégorie**: BUG_CONFIRMATION', text)
        self.assertIn('Hypothèse non confirmée', text)
        self.assertIn(STORY['situation'], text)
        self.assertIn('La reproduction indépendante reste à faire.', text)
        self.assertIn('ne doit déclencher aucune correction', text)
        self.assertIn('urgente', text)
        self.assertNotIn('todo-', draft.name)
        self.assertEqual(self.settle(), [])  # idempotent

    def test_auto_conformity_publishes_one_task_per_bug(self):
        # Décision humaine du 2026-12-21 : sans fiche humaine, la fiche est établie par le coordinateur.
        _, _, a = self.confirmed('mineur')
        self.origin = ['todo-task-583_autre.md', 'archived-task-590_ancienne.md']
        with patch.dict(h.CFG['v2'], publish_tasks=True, auto_conformity=True):
            self.assertEqual(self.settle(), [(a['id'], 'PUBLISHED')])
            self.assertEqual(self.settle(), [])  # une task par bug, jamais deux
        task, = (self.root / 'tasks').iterdir()
        self.assertEqual(task.name, 'todo-task-591_bug_compteur_fictif.md')  # numéro libre sur origin/develop
        text = task.read_text('utf8')
        self.assertIn('Fiche établie automatiquement par BugHunter', text)
        self.assertIn('- **Couloir Ségur** : hors couloir', text)
        self.assertEqual(text.count('Empreinte BugHunter'), 1)
        sheet = json.loads((self.root / 'po' / (a['fingerprint'] + '.json')).read_text('utf8'))
        self.assertEqual((sheet['approved'], sheet['anomaly']), ('auto', a['id']))

    def test_auto_conformity_never_says_unchanged_on_touched_point(self):
        a = dict(id='BH-0123456789abcdef', repo='api-mail')
        check = r.auto_conformity(candidate(title='Un acte de suppression sort du journal sans auteur'), a)
        self.assertTrue(check['Tracé PGSSI-S'].startswith('concerné'))
        self.assertTrue(check['Consentement patient'].startswith('inchangé'))
        self.assertTrue(all(len(check[k]) >= 8 for k in ('Périmètre du dépôt', *r.HEALTH)))

    def test_human_sheet_wins_over_auto(self):
        _, _, a = self.confirmed('mineur')
        self.sheet(a)
        with patch.dict(h.CFG['v2'], publish_tasks=True, auto_conformity=True):
            self.settle()
        text, = [t.read_text('utf8') for t in (self.root / 'tasks').iterdir()]
        self.assertIn('Sans objet pour ce défaut fictif', text)
        self.assertNotIn('établie automatiquement', text)

    def test_client_minor_archived_client_major_signalled(self):
        body = 'Un essai en mémoire a reproduit le symptôme avec une réponse simulée.'
        self.investigate(Remote(discover=[discovery(repo='client-angular', level='mineur', body=body, d=False)]))
        a, = self.anomalies()
        self.assertEqual((a['operation'], a['decision'], a['reason']), (l.DONE, 'ARCHIVE', 'CLIENT_MINOR'))
        self.assertEqual(self.settle(), [])
        self.investigate(Remote(discover=[discovery(repo='client-mobile', level='majeur', body=body, d=False,
                                                    cand=candidate(cause='autre cause'))]))
        b = [x for x in self.anomalies() if x['repo'] == 'client-mobile'][0]
        self.assertEqual(b['decision'], 'BUG_CONFIRMATION')
        self.assertEqual(self.settle(), [(b['id'], 'DRAFT')])

    def test_review_receives_what_each_replay_observed(self):
        # Constat du 2026-12-21 : la contre-expertise refusait faute de savoir quelle assertion avait échoué.
        remote, _, a = self.confirmed('mineur')
        (_, _, data), = [c for c in remote.calls if c[1] == 'review']
        self.assertEqual(len(data['runs']), 2)
        for run in data['runs']:
            self.assertEqual((run['test'], run['outcome'], run['line'], run['message']), (TEST, 'Failed', 5, e.redact(ASSERT, 600)))
            self.assertIn('Failed ' + TEST, run['output'])

    def test_review_of_a_fresh_discovery_receives_its_sheet(self):
        # Constat du 2026-12-21 (BH-1ba1cc24) : découverte et relecture dans le même job, la fiche lue dans history
        # était vide (résultat écrit seulement à la fin du job) ; la contre-expertise refusait « fiche vide ».
        remote, _, a = self.confirmed('mineur')
        (_, _, data), = [c for c in remote.calls if c[1] == 'review']
        for text in ('Fictif title', 'Fictif invariant', 'Fictif impact'):
            self.assertIn(text, data['draft'])

    def test_review_refusal_reason_is_kept_and_requeue_asks_a_new_review(self):
        _, _, a = self.confirmed('mineur', approved=False, reason='Aucun contrôle négatif avant l’assertion métier.')
        self.assertEqual((a['review'], a['next_action']), ('REFUSED', 'HUMAN_ARBITRATION'))
        with h.tx(self.db) as db:
            text = observe.line(a, db)
        self.assertIn('refus de la contre-expertise : Aucun contrôle négatif', text)
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root):
            self.assertEqual(night.admin(['requeue', a['id']]), 0)
        b = self.anomalies()[0]
        self.assertEqual((b['review'], b['operation'], b['next_action']), (None, l.PENDING, 'REVIEW'))
        self.assertEqual(b['confidence'], 'CONFIRMED')  # les reproductions restent acquises

    def test_review_only_job_reviews_on_its_own_vm(self):
        # Constat du 2026-12-21 : un job de seule relecture réservait forge-1, qui restait inactive, et relisait sur
        # forge-3, déjà prise par les rejeux et relectures des autres jobs.
        _, _, a = self.confirmed('mineur', approved=False, reason='Fiche à reprendre.')
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root):
            night.admin(['requeue', a['id']])
        remote = Remote(review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='Aucun finding.', diffs={})])
        job = self.claim()
        self.assertEqual(job['kind'], 'validate')
        v.investigate(self.ctx(job, remote, vm='forge-3', spare=B))
        self.assertEqual([(c[0], c[1]) for c in remote.calls], [('forge-3', 'review')])
        self.assertEqual(self.anomalies()[0]['review'], 'APPROVED')

    def test_human_reject_is_final(self):
        _, _, a = self.confirmed('mineur', approved=False, reason='Comportement voulu par le contrat.')
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root):
            self.assertEqual(night.admin(['reject', a['id']]), 0)
        b = self.anomalies()[0]
        self.assertEqual((b['confidence'], b['confidence_reason'], b['operation'], b['decision']),
                         ('REJECTED', 'HUMAN_REJECTED', l.DONE, 'ARCHIVE'))
        self.assertEqual(self.settle(), [])  # aucune task
        body = 'Un essai en mémoire a reproduit le symptôme avec une réponse simulée.'
        self.investigate(Remote(discover=[discovery(level='mineur', body=body)], replay=[]))
        c = self.anomalies()[0]
        self.assertEqual((c['confidence'], c['operation']), ('REJECTED', l.DONE))  # jamais rouverte seule

    def test_task_traceability_cites_validated_sha(self):
        _, _, a = self.confirmed('mineur')
        a = dict(a, sha='b' * 40)
        with h.tx(self.db) as db:
            p = r.proposal(db, a, l.cfg())
        self.assertEqual(json.loads(p['versions'])['api-mail'], 'b' * 40)

    def test_suspected_without_proof(self):
        self.investigate(Remote(discover=[discovery(level='mineur', d=False)]))
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['confidence_reason'], a['operation'], a['decision']),
                         ('SUSPECTED', 'UNPROVEN', l.DONE, 'KEEP'))
        self.investigate(Remote(discover=[discovery(level='majeur', d=False, cand=candidate(cause='autre cause'))]))
        b = [x for x in self.anomalies() if x['severity'] == 'MAJOR'][0]
        self.assertEqual((b['confidence'], b['next_action'], b['operation']), ('SUSPECTED', 'REINVESTIGATE', l.PENDING))


# --------------------------------------------------------------------------------------------- reproduction

class Reproduction(Base):
    def test_setup_error_repaired_then_confirmed(self):
        remote = Remote(discover=[discovery()], replay=[replay(SETUP), replay(ASSERTION), replay(ASSERTION)],
                        review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='', diffs={})])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['repairs'], a['repairs_done']), ('CONFIRMED', 1, ['redis-stringset-6']))
        self.assertIn('Arg.Any<bool>()', a['diff'])
        self.assertEqual(e.assertions(e.new_test(a['diff'])[1]), e.assertions(e.new_test(diff())[1]))
        sent = [d['diff'] for _, mode, d in remote.calls if mode == 'replay']
        self.assertEqual((sent[0], sent[1]), (diff(), a['diff']))
        self.assertEqual(len(self.attempts('repair')), 1)

    def test_repair_never_weakens_assertion(self):
        weakened = diff().replace('Assert.Equal(0, apres); }', 'Assert.True(true); }')
        self.assertFalse(e.preserves(diff(), weakened))
        skipped = diff().replace(FIVE, FIVE + ' return;')
        self.assertFalse(e.preserves(diff(), skipped))
        self.assertIsNone(e.repair(diff(SIX), 'SETUP'))
        self.assertIsNone(e.repair(diff(), 'ASSERTION'))
        self.assertIsNone(e.repair(diff(), 'SETUP', done=['redis-stringset-6']))

    def test_assertion_not_reached(self):
        not_reached = run(line=3, message='System.NullReferenceException')
        remote = Remote(discover=[discovery(verdict='confirmé', body='```text\n' + ASSERT + '\n```')],
                        replay=[replay(not_reached)])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['validation'], a['reason']), ('PROBABLE', 'EXHAUSTED', 'ASSERTION_NOT_REACHED'))
        self.assertEqual(a['next_action'], 'REINVESTIGATE')
        for bad in (run(test='Autre'), run(line=4), run(outcome='Skipped'), run(message='Assert.Equal() Failure: autre')):
            self.assertNotEqual(e.verdict(bad, TEST, ASSERT, diff()), 'ASSERTION')
        self.assertEqual(e.verdict(dict(ASSERTION, output='error CS1002'), TEST, ASSERT, diff()), 'COMPILE')

    def test_business_assertion_is_the_last_of_the_fact_not_of_the_file(self):
        # Constat du 2026-12-21 (BH-2532aa98) : un rejeu reproduisait exactement le constat, mais un assistant placé
        # après le Fact contenait des assertions, et un message personnalisé n'a pas le préfixe « Assert.X() Failure » :
        # le coordinateur classait SETUP et renvoyait une vraie reproduction en réinvestigation.
        custom = 'Corbeille : 1 exemplaire attendu, 2 observés.'
        code = ['[Fact]', 'public void Compteur() {', 'var x = Aide(false);', 'Assert.Equal(1, x);',
                'var y = Aide(true);', 'Assert.True(y == 1,', '    $"Corbeille : 1 exemplaire attendu, {y} observés.");', '}',
                'private static int Aide(bool c) {', 'Assert.NotNull(Source());', 'return c ? 2 : 1;', '}']
        d = (f'diff --git a/{PATH} b/{PATH}\nnew file mode 100644\nindex 000..123\n--- /dev/null\n+++ b/{PATH}\n'
             f'@@ -0,0 +1,{len(code)} @@\n' + ''.join('+' + x + '\n' for x in code))
        self.assertEqual(e.verdict(run(line=6, message=custom), TEST, custom, d), 'ASSERTION')
        std = ['[Fact]', 'public void Compteur() {', 'Assert.NotNull(avant);', 'Assert.Equal(0, apres);', '}',
               'private static void Aide() {', 'Assert.True(true);', '}']
        d2 = (f'diff --git a/{PATH} b/{PATH}\nnew file mode 100644\nindex 000..123\n--- /dev/null\n+++ b/{PATH}\n'
              f'@@ -0,0 +1,{len(std)} @@\n' + ''.join('+' + x + '\n' for x in std))
        self.assertEqual(e.verdict(run(line=4), TEST, ASSERT, d2), 'ASSERTION')
        # Garde-fous inchangés : autre message, autre ligne, échec dans l'assistant, précondition du Fact.
        self.assertNotEqual(e.verdict(run(line=6, message='Corbeille : autre'), TEST, custom, d), 'ASSERTION')
        self.assertNotEqual(e.verdict(run(line=10, message=custom), TEST, custom, d), 'ASSERTION')
        self.assertEqual(e.verdict(run(line=4, message='Assert.Equal() Failure: Values differ'), TEST, custom, d),
                         'SETUP')
        self.assertNotEqual(e.verdict(run(line=7, message=ASSERT), TEST, ASSERT, d2), 'ASSERTION')

    def test_two_independent_reproductions_required(self):
        # Une seule VM : une reproduction, puis attente d'une VM indépendante. Jamais CONFIRMED sur la même.
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION)])
        self.investigate(remote, spare=None)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['reproductions'], a['next_action']), ('PROBABLE', 1, 'VALIDATE_OTHER_VM'))
        # Reprise avec une seconde VM : la reproduction acquise compte, la seconde vient d'ailleurs.
        remote = Remote(replay=[replay(ASSERTION)], review=[dict(details=dict(business_approved=True, approved=True, reason='ok'),
                                                                   report='', diffs={})])
        job = self.claim()
        self.assertEqual((job['kind'], job['anomaly']), ('validate', a['id']))
        v.investigate(self.ctx(job, remote))
        a, = self.anomalies()
        self.assertEqual(a['confidence'], 'CONFIRMED')
        rows = self.attempts('replay')
        self.assertEqual(len({x['campaign'] for x in rows}), 2)
        self.assertEqual({x['vm'] for x in rows}, {A, B})
        self.assertEqual(remote.calls[0][0], B)

    def test_non_deterministic(self):
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION), replay(PASSED)])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['reason']), ('PROBABLE', 'NON_DETERMINISTIC'))
        self.assertNotEqual(a['decision'], 'BUGFIX')

    def test_two_passes_reject(self):
        remote = Remote(discover=[discovery()], replay=[replay(PASSED), replay(PASSED)])
        _, state = self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['decision'], state), ('REJECTED', 'ARCHIVE', 'NOT_REPRODUCED'))

    def test_version_moved_replays_on_tip(self):
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION, SHA2), replay(ASSERTION, SHA2)],
                        review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='', diffs={})])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['sha'], a['confidence']), (SHA2, 'CONFIRMED'))
        with h.tx(self.db) as db:
            self.assertTrue(db.execute("select 1 from bh_events where category='VERSION_MOVED'").fetchone())


# --------------------------------------------------------------------------------------------- incidents

class Incidents(Base):
    def test_infra_after_positive_proof_keeps_evidence(self):
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION),
                                                        dict(error='VM_UNAVAILABLE', rc=255, cause='ssh')])
        self.investigate(remote, spare=B)
        a, = self.anomalies()
        self.assertEqual((a['confidence'], a['reproductions'], a['operation']), ('PROBABLE', 1, l.RETRY))
        self.assertEqual((a['error_category'], a['retries']), ('VM_UNAVAILABLE', 1))
        proof = json.loads((self.root / 'proofs' / (a['origin'] + '.json')).read_text('utf8'))
        self.assertEqual([s['kind'] for s in proof['steps']], ['discover', 'replay', 'replay'])
        self.assertEqual(proof['steps'][1]['run']['outcome'], 'Failed')
        self.assertIn('discovery', proof)

    def test_retry_on_other_vm(self):
        remote = Remote(discover=[discovery()], replay=[dict(error='LOCKED', rc=3, cause='verrou'), replay(ASSERTION),
                                                        replay(ASSERTION)],
                        review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='', diffs={})])
        self.investigate(remote)
        vms = [vm for vm, mode, _ in remote.calls if mode == 'replay']
        self.assertEqual(vms[0], A)
        self.assertEqual(vms[1], B)
        self.assertEqual(self.anomalies()[0]['confidence'], 'CONFIRMED')

    def test_retry_budget_exhausted(self):
        # Deux nouvelles tentatives au plus, sur l'autre VM, puis blocage : la preuve de découverte reste.
        err = dict(error='DEPENDENCY', rc=1, cause='NU1301')
        remote = Remote(discover=[discovery()], replay=[err, err, err])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual([vm for vm, mode, _ in remote.calls if mode == 'replay'], [A, B, A])
        self.assertEqual((a['operation'], a['next_action'], a['reason'], a['retries']),
                         (l.INFRA, 'CHECK_INFRA', 'RETRY_LIMIT', 2))
        self.assertEqual(a['confidence'], 'SUSPECTED')
        self.assertTrue(self.attempts('discover'))
        later = self.claim(now=time.time() + 100_000)
        self.assertNotEqual(later.get('anomaly'), a['id'])

    def test_progressive_backoff(self):
        remote = Remote(discover=[discovery()], replay=[dict(error='TIMEOUT', rc=124, cause='délai')])
        self.investigate(remote, spare=None)
        a, = self.anomalies()
        self.assertEqual((a['operation'], a['retries']), (l.RETRY, 1))
        self.assertAlmostEqual(a['due'] - a['updated'], 120, delta=1)
        self.assertIsNone(self.claim(now=a['due'] - 10)['anomaly'])
        self.assertEqual(self.claim(now=a['due'] + 1)['anomaly'], a['id'])
        with h.tx(self.db) as db:
            b = l.retry(db, l.row(db, a['id']), 'TIMEOUT', 1000.0)
        self.assertEqual((b['retries'], b['due']), (2, 1000.0 + 240))

    def test_blocking_category_never_retried(self):
        remote = Remote(discover=[discovery()], replay=[dict(error='ISOLATION', rc=2, cause='étape isolement')])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['operation'], a['retries'], a['reason']), (l.INFRA, 0, 'ISOLATION'))
        self.assertEqual(len([c for c in remote.calls if c[1] == 'replay']), 1)

    def test_no_vm_available(self):
        before = self.anomalies()
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root), \
                patch.object(night, 'index'), patch.object(night, 'workers', return_value=[]), \
                patch.object(night, 'committed'), patch.object(night, 'dispatch') as dispatch:
            with self.assertRaises(RuntimeError):
                night.wave2(NIGHT, time.time() + 3600)
            dispatch.assert_not_called()
        with h.tx(self.db) as db:
            self.assertEqual(db.execute("select category from bh_events where phase='workers'").fetchone()[0],
                             'VM_UNAVAILABLE')
            self.assertEqual(db.execute("select count(*) from history").fetchone()[0], 0)
        self.assertEqual(before, self.anomalies())

    def test_deadline_is_not_an_infra_retry(self):
        remote = Remote(discover=[discovery()], replay=[TimeoutError()])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['operation'], a['retries'], a['error_category']), (l.RETRY, 0, 'DEADLINE'))


# --------------------------------------------------------------------------------------------- mémoire

class Memory(Base):
    def test_deduplication(self):
        self.investigate(Remote(discover=[discovery(d=False)]))
        self.investigate(Remote(discover=[discovery(d=False)]))
        a, = self.anomalies()
        self.assertEqual(a['visits'], 2)
        self.investigate(Remote(discover=[discovery(d=False, known='oui', cand=candidate(cause='connu'))]))
        known = [x for x in self.anomalies() if x['known']][0]
        self.assertEqual((known['decision'], known['operation']), ('DUPLICATE', l.DONE))

    def published(self):
        """Une anomalie confirmée, relue et publiée (task-001)."""
        _, _, a = self.confirmed()
        self.sheet(a)
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.assertEqual(self.settle(), [(a['id'], 'PUBLISHED')])
        return self.anomalies()[0]

    def second(self, site='src/Fictif.cs:12', cause='même défaut, décrit autrement'):
        """Une seconde découverte, d'empreinte différente (cause rédigée autrement), confirmée et relue."""
        remote = Remote(discover=[discovery(site=site, cand=candidate(cause=cause, title='Autre titre fictif'))],
                        replay=[replay(ASSERTION), replay(ASSERTION)],
                        review=[dict(details=dict(business_approved=True, approved=True, reason='ok'), report='Aucun finding.', diffs={})])
        self.investigate(remote)
        b = self.anomalies()[-1]
        self.sheet(b)
        return remote, b

    def test_known_anomalies_reach_discovery_and_review(self):
        # Constat du 2026-12-22 : task-590 doublait task-587. Le chercheur ne connaissait que le registre des audits,
        # et la contre-expertise recevait une liste de titres vide.
        a = self.published()
        remote, b = self.second()
        self.assertNotEqual(a['fingerprint'], b['fingerprint'])
        (_, _, found), = [c for c in remote.calls if c[1] == 'discover']
        (_, _, reviewed), = [c for c in remote.calls if c[1] == 'review']
        for listing in (found['known'], reviewed['titles']):
            self.assertTrue(listing[0].startswith(a['id'] + ' · task-001 · Fictif title · site src/Fictif.cs:12'))
        self.assertNotIn(b['id'], ' '.join(reviewed['titles']))

    def test_same_site_as_a_published_task_waits_for_the_human(self):
        a = self.published()
        _, b = self.second(site='src/Fictif.cs:30')
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.assertEqual(self.settle(), [(b['id'], 'CHECK_DUPLICATE')])
        self.assertEqual(len(list((self.root / 'tasks').iterdir())), 1)
        with h.tx(self.db) as db:
            action, = db.execute("select action from bh_events where anomaly=? and phase='publish'", (b['id'],)).fetchone()
        self.assertEqual(action, f"{a['id']} (task-001)")
        self.assertEqual(self.anomalies()[-1]['next_action'], 'CHECK_DUPLICATE')

    def test_another_site_is_published(self):
        self.published()
        _, b = self.second(site='src/Fictif.cs:43', cause='autre défaut')
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            self.assertEqual(self.settle(), [(b['id'], 'PUBLISHED')])

    def test_existing_task_and_interrupted_publication(self):
        _, _, a = self.confirmed()
        self.sheet(a)
        with patch.dict(h.CFG['v2'], publish_tasks=True):
            text = 'tâche écrite avant une interruption\n\nEmpreinte BugHunter ' + a['fingerprint']
            (self.root / 'tasks' / 'todo-task-007_bug_existant.md').write_text(text, 'utf8')
            self.assertEqual(self.settle(), [(a['id'], 'EXISTING')])
        self.assertEqual(len(list((self.root / 'tasks').iterdir())), 1)
        self.assertEqual(self.anomalies()[0]['task'], 'task-007')

    def test_interruption_and_resume(self):
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION)])
        self.investigate(remote, spare=None)
        a, = self.anomalies()
        job = self.claim()
        self.assertEqual(job['anomaly'], a['id'])
        # Le coordinateur meurt : ni finish, ni décision. Le bail (3 600 s) expire.
        later = time.time() + 3601
        self.assertIsNone(self.claim(now=later)['anomaly'])
        a, = self.anomalies()
        self.assertEqual((a['operation'], a['error_category'], a['retries'], a['reproductions']),
                         (l.RETRY, 'INTERRUPTED', 1, 1))
        with h.tx(self.db) as db:
            self.assertEqual(db.execute("select outcome from bh_jobs where token=?", (job['token'],)).fetchone()[0],
                             'INTERRUPTED')
        again = self.claim(now=later + 200)
        self.assertEqual((again['anomaly'], again['kind']), (a['id'], 'validate'))
        # Une anomalie close ne revient jamais en file.
        with h.tx(self.db) as db:
            db.execute("update bh_anomalies set operation='COMPLETED', next_action='KEEP'")
        for i in range(3):
            job = self.claim(now=later + 10_000 + i)
            self.assertIsNone(job and job['anomaly'])

    def test_concurrent_claims(self):
        self.investigate(Remote(discover=[discovery(d=False, level='majeur')]))
        now = time.time()
        with ThreadPoolExecutor(8) as pool:
            jobs = [j for j in pool.map(lambda i: self.claim(now=now + 1), range(8)) if j]
        self.assertEqual(len({j['id'] for j in jobs}), len(jobs))
        self.assertEqual(sum(j['anomaly'] is not None for j in jobs), 1)


class Numbering(unittest.TestCase):
    def test_deleted_task_numbers_are_never_reused(self):
        # Constat du 2026-12-21 : BugHunter a repris task-582, supprimée le jour même sur décision humaine.
        import subprocess
        from . import qualification as q
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base, work = Path(tmp.name) / 'origin.git', Path(tmp.name) / 'work'
        g = lambda *a, cwd=work: subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True)
        g('init', '-q', '--bare', '-b', 'develop', str(base), cwd=tmp.name)
        g('clone', '-q', str(base), str(work), cwd=tmp.name)
        g('checkout', '-q', '-b', 'develop')
        (work / 'tasks').mkdir()
        for name in ('todo-task-581_garde.md', 'todo-task-582_abandon.md'):
            (work / 'tasks' / name).write_text('x', 'utf8')
        g('add', '.')
        g('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'a')
        g('rm', '-q', 'tasks/todo-task-582_abandon.md')
        g('-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'b')
        g('push', '-q', 'origin', 'develop')
        with patch.object(q, 'ROOT', work):
            taken = q.remote_tasks()
        self.assertIn('todo-task-582_abandon.md', taken)
        folder = Path(tmp.name) / 'local'
        folder.mkdir()
        self.assertEqual(h.write_task(folder, 'f' * 64, 'Titre', lambda tid, t: f'todo-{tid}_x.md', 'x', taken=taken),
                         'task-583')


class Push(unittest.TestCase):
    """Publication automatique des tasks (décision humaine du 2026-12-21) : dépôt jetable, vrai lane.sh, aucun push réel."""

    def setUp(self):
        import subprocess
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base, self.work = Path(tmp.name) / 'origin.git', Path(tmp.name) / 'work'
        self.g = lambda *a, cwd=self.work: subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True,
                                                          encoding='utf8').stdout
        self.g('init', '-q', '--bare', '-b', 'develop', str(self.base), cwd=tmp.name)
        self.g('clone', '-q', str(self.base), str(self.work), cwd=tmp.name)
        self.g('checkout', '-q', '-b', 'develop')
        self.g('config', 'user.name', 'Humain')
        self.g('config', 'user.email', 'h@h')
        (self.work / 'tasks').mkdir()
        (self.work / 'notes.md').write_text('v1', 'utf8')
        (self.work / 'tasks' / 'todo-task-583_ancienne.md').write_text('x', 'utf8')
        self.g('add', '.')
        self.g('commit', '-qm', 'socle')
        self.g('push', '-q', 'origin', 'develop')

    def task(self, name, mark=True):
        (self.work / 'tasks' / name).write_text('# [BUG] x\n' + (r.MARK + 'f' * 64 if mark else 'à la main') + '\n', 'utf8')
        return 'tasks/' + name

    def published(self):
        return self.g('ls-tree', '-r', '--name-only', 'develop', '--', 'tasks', cwd=self.base).split()

    def test_only_bughunter_tasks_are_pushed_and_human_work_stays_local(self):
        mine = self.task('todo-task-584_bug_a.md')
        theirs = self.task('todo-task-585_brouillon_humain.md', mark=False)
        (self.work / 'notes.md').write_text('v2 en cours', 'utf8')
        self.g('add', 'notes.md')  # travail indexé de l'humain : jamais embarqué
        self.assertEqual(r.push(self.work, night=NIGHT), ('PUSHED', ['task-584']))
        self.assertIn(mine, self.published())
        self.assertNotIn(theirs, self.published())
        self.assertEqual(self.g('show', 'develop:notes.md', cwd=self.base), 'v1')
        self.assertEqual(self.g('log', '-1', '--format=%an', 'develop', cwd=self.base).strip(), r.AUTHOR)
        status = self.g('status', '--porcelain')
        self.assertIn('M  notes.md', status)
        self.assertIn('?? ' + theirs, status)
        self.assertNotIn('task-584', status)
        self.assertEqual(r.push(self.work), ('NONE', []))  # idempotent

    def test_local_human_commit_is_never_pushed(self):
        (self.work / 'notes.md').write_text('relecture humaine en attente', 'utf8')
        self.g('commit', '-qam', 'humain')
        self.task('todo-task-584_bug_a.md')
        self.assertEqual(r.push(self.work)[0], 'PUSH_DEFERRED_LOCAL_COMMITS')
        self.assertEqual(self.published(), ['tasks/todo-task-583_ancienne.md'])

    def test_interrupted_push_is_resumed_next_wave(self):
        mine = self.task('todo-task-584_bug_a.md')
        self.g('add', mine)
        self.g('-c', 'user.name=' + r.AUTHOR, 'commit', '-qm', 'publication interrompue avant le push')
        self.assertEqual(r.push(self.work), ('PUSHED', ['task-584']))
        self.assertIn(mine, self.published())

    def test_off_develop_is_deferred(self):
        self.g('checkout', '-q', '-b', 'autre')
        self.task('todo-task-584_bug_a.md')
        self.assertEqual(r.push(self.work)[0], 'PUSH_DEFERRED_BRANCH')
        self.assertEqual(self.published(), ['tasks/todo-task-583_ancienne.md'])


class Migration(unittest.TestCase):
    """Base V1 fictive reprenant la forme des trois investigations du 21 décembre 2026."""

    def setUp(self):
        v3_off(self)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'memory.sqlite'
        self.cfg = patch.dict(h.CFG['v2'], CFG)
        self.cfg.start()
        self.addCleanup(self.cfg.stop)
        units = [dict(component=c, feature=f, axis='x', anchor=c, scenario='s', dependencies=[c], score=1,
                      bucket='new', peers=[], community=1) for c, f in
                 (('client-angular', 'messages'), ('api-mail', 'brouillons'), ('client-mobile', 'envoi'))]
        h.refresh(self.db, units, {u['anchor']: 'v' for u in units}, {'api-mail': SHA, 'api-mcp': SHA2})
        for i, (state, d, extra) in enumerate(LEGACY):
            with h.tx(self.db) as db:
                row = db.execute("select * from frontier where json_extract(unit,'$.component')=?",
                                 (units[i]['component'],)).fetchone()
                job = h.reserve(db, row, NIGHT, 100 + i, 3000)
            h.finish(self.db, job, state, dict(job=job, vm=A, started=100 + i, discovery=d, end=200 + i, **extra))

    def dump(self, path):
        with closing(sqlite3.connect(path)) as db:
            return [list(db.execute(f'select * from {t} order by 1')) for t in ('frontier', 'history')]

    def test_migration_on_copy(self):
        digest = hashlib.sha256(self.db.read_bytes()).hexdigest()
        with l.preview(self.db) as copy:
            self.assertEqual(copy.execute('select count(*) from bh_anomalies').fetchone()[0], 3)
        self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), digest)
        before = self.dump(self.db)
        target = self.root / 'backup.sqlite'
        l.backup(self.db, target)
        for _ in range(2):
            with h.tx(target) as db:
                l.migrate(db)
        self.assertEqual(self.dump(target), before)
        with closing(sqlite3.connect(target)) as db:
            self.assertEqual(db.execute('select count(*) from bh_anomalies').fetchone()[0], 3)
            self.assertEqual(db.execute('select count(*) from bh_jobs').fetchone()[0], 3)
            self.assertEqual(db.execute("select value from bh_meta where key='schema'").fetchone()[0], '2')

    def test_regression_angular_isolated_simulation(self):
        a = self.imported('client-angular')
        self.assertEqual((a['severity'], a['confidence'], a['confidence_reason']), ('MINOR', 'PROBABLE', 'ISOLATED'))
        # Décision humaine du 2026-12-21 : une mineure client, sans rejeu possible, est archivée d'office.
        self.assertEqual((a['operation'], a['next_action'], a['reason']), (l.DONE, 'ARCHIVE', 'CLIENT_MINOR'))
        self.assertFalse(a['runnable'])
        self.assertIsNone(a['task'])

    def test_policy_change_reapplied_to_waiting_anomalies(self):
        a = self.imported('client-angular')
        with h.tx(self.db) as db:
            db.execute("update bh_anomalies set operation=?, next_action='CLIENT_REPLAY_UNAVAILABLE' where id=?",
                       (l.HUMAN, a['id']))
            l.migrate(db)
            b = l.row(db, a['id'])
        self.assertEqual((b['operation'], b['next_action'], b['reason']), (l.DONE, 'ARCHIVE', 'CLIENT_MINOR'))

    def test_regression_redis_setup_not_promoted(self):
        a = self.imported('api-mail')
        self.assertEqual((a['severity'], a['confidence'], a['confidence_reason']), ('MINOR', 'SUSPECTED', 'SETUP'))
        self.assertEqual((a['runnable'], a['next_action']), (1, 'VALIDATE'))
        self.assertIsNone(e.repair(a['diff'], 'SETUP'))      # le montage déjà ajusté n'est pas re-réparé
        self.assertEqual(e.repair(diff(), 'SETUP')[0], 'redis-stringset-6')

    def test_regression_mobile_infra_keeps_proof(self):
        a = self.imported('api-mcp')
        self.assertEqual((a['component'], a['severity'], a['confidence']), ('client-mobile', 'MINOR', 'PROBABLE'))
        self.assertEqual((a['operation'], a['error_category'], a['retries']), (l.RETRY, 'REPLAY_FAILED', 1))
        self.assertEqual(a['next_action'], 'VALIDATE')
        # Rejeu V2 : seul le dépôt du test est épinglé ; une pointe déplacée n'est plus une panne.
        with h.tx(self.db) as db:
            l.migrate(db)
        job = h.claim(self.db, 'suivante', time.time(), 3600, 20, policy=l.select)
        self.assertEqual(job['anomaly'], a['id'])
        remote = Remote(replay=[dict(runs=[run()], shas={'api-mcp': SHA2}, moved=True)])
        ctx = v.Context(path=self.db, session='suivante', job=job, vm=B, remote=remote, deadline=time.time() + 3600,
                        proofs=self.root / 'proofs', spare=None)
        v.investigate(ctx)
        _, mode, data = remote.calls[0]
        self.assertEqual(data['versions'], {'api-mcp': SHA2})
        self.assertEqual(night.remote_category(1, 'replay', 'Traceback\nValueError: version déplacée'),
                         ('VERSION_MOVED', 'version déplacée'))

    def imported(self, repo):
        with h.tx(self.db) as db:
            l.migrate(db)
            return l.load(db.execute('select * from bh_anomalies where repo=?', (repo,)).fetchone())


LEGACY = [
    ('UNVERIFIED', discovery('client-angular', 'mineur', 'plausible', d=False,
                             body='**Prévention** : Un essai en mémoire a reproduit le libellé avec une réponse simulée.',
                             cand=candidate(test='', assertion='', cause='zéro et un partagent la branche')), {}),
    ('UNVERIFIED', discovery('api-mail', 'mineur', 'plausible', d=diff(SIX),
                             body="L'unique exécution a échoué avant la mesure avec `Assert.NotNull() Failure: Value "
                                  "is null` : le double interceptait une autre surcharge."), {}),
    ('INFRASTRUCTURE_ERROR', discovery('api-mcp', 'mineur', 'confirmé', d=diff(SIX),
                                       body='```text\nFailed ' + TEST + '\n' + ASSERT + '\n```',
                                       cand=candidate(cause='refus classé comme incertain')),
     dict(incident='CalledProcessError 1')),
]
LEGACY[2][1]['details']['candidate']['test'] = TEST


# --------------------------------------------------------------------------------------------- exploitation

class Operations(Base):
    def test_dry_run_has_no_side_effect(self):
        self.investigate(Remote(discover=[discovery(level='critique', d=False,
                                                    body='Un essai isolé a reproduit le défaut.')]))
        # Une lecture seule d'une base WAL peut créer ses fichiers annexes ; le contenu, lui, ne doit pas bouger.
        def files():
            return sorted(p.name for p in self.root.rglob('*') if not p.name.endswith(('-wal', '-shm')))

        def content():
            with closing(sqlite3.connect(self.db)) as db:
                return list(db.iterdump())
        before, dump = files(), content()
        digest = hashlib.sha256(self.db.read_bytes()).hexdigest()
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root), \
                patch.object(night, 'dispatch', side_effect=AssertionError('VM')), \
                patch.object(night, 'workers', side_effect=AssertionError('VM')), \
                patch.object(night, 'index', side_effect=AssertionError('index')), \
                patch.object(night.subprocess, 'run', side_effect=AssertionError('processus')), \
                patch('builtins.print') as output:
            self.assertEqual(night.main(['manual', '--dry-run']), 0)
            self.assertEqual(night.main(['status']), 0)
            self.assertEqual(night.main(['migrate', '--dry-run']), 0)
        text = output.call_args_list[0].args[0]
        self.assertIn('SIMULATION', text)
        self.assertIn('DRAFT', text)
        self.assertEqual(hashlib.sha256(self.db.read_bytes()).hexdigest(), digest)
        self.assertEqual(files(), before)
        self.assertEqual(content(), dump)

    def test_locks_respected(self):
        with patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root), \
                patch('builtins.print'):
            with night.lock():
                self.assertEqual(night.main(['migrate']), 1)
                self.assertEqual(night.main(['requeue', 'BH-' + '0' * 16]), 1)
            self.assertEqual(night.main(['requeue', 'pas-un-identifiant']), 64)

    def test_status_reports_campaign(self):
        remote = Remote(discover=[discovery()], replay=[replay(ASSERTION), dict(error='LOCKED', rc=3, cause='v')])
        self.investigate(remote, spare=None)
        with patch.object(night, 'STATE', self.root):
            beat = night.Heartbeat(NIGHT, [A], B)
            beat.job('t' * 32, vm=A, phase='replay')
        text = observe.status(self.db, self.root)
        for part in ('Campagne active : ' + NIGHT, 'VM occupées par BugHunter : forge-1, forge-2',
                     'Anomalies détectées (1)', 'Dernière activité connue'):
            self.assertIn(part, text)
        with h.tx(self.db) as db:
            text = observe.bilan(db, NIGHT)
        for part in ('Unités explorées 1', 'Session : unités investiguées', 'probables 1', '## À reprendre'):
            self.assertIn(part, text)

    def test_no_secret_in_diagnostics(self):
        secrets = ['eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.sig', 'ghp_' + 'A' * 36,
                   'Bearer abcdefghijklmnop', 'dr.exemple@exemple.mssante.fr', '1 84 12 75 123 456 78',
                   '/home/forge/.forge-vm.env', 'password="Sup3rSecret12345"']
        for s in secrets:
            cleaned = e.redact('erreur ' + s)
            self.assertNotIn(s, cleaned)
        category, rc, cause = e.diagnose(ValueError('jeton eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.x'), 'replay')
        self.assertEqual((category, cause), ('CONFIGURATION', 'ValueError'))
        self.assertEqual(night.remote_category(1, 'replay', 'RuntimeError: Bearer abcdefghijkl')[1], 'RuntimeError')
        with h.tx(self.db) as db:
            l.event(db, time.time(), phase='test', category='X', cause='Bearer abcdefghijklmnop ghp_' + 'B' * 36)
            stored = db.execute("select cause from bh_events where phase='test'").fetchone()[0]
        self.assertNotIn('abcdefghijklmnop', stored)
        self.assertNotIn('ghp_', stored)

    def test_v1_path_unchanged_when_v2_disabled(self):
        self.assertFalse(h.CFG['v2']['enabled'])
        with patch.object(night, 'wave2', side_effect=AssertionError('V2')) as wave2, \
                patch.object(night, 'index'), patch.object(night, 'workers', side_effect=RuntimeError('aucune VM libre')), \
                patch.object(night, 'DB', self.db), patch.object(night, 'STATE', self.root):
            with self.assertRaises(RuntimeError):
                night.wave(NIGHT, time.time() + 3600)
            wave2.assert_not_called()

    def test_wave_summary_counts_only(self):
        _, _, a = self.confirmed('mineur')
        with patch.dict(h.CFG['v2'], publish_tasks=True, auto_conformity=True):
            self.settle(session=NIGHT)
        with h.tx(self.db) as db:
            note = observe.summary(db, NIGHT, 0)
            self.assertIsNone(observe.summary(db, NIGHT, time.time() + 60))  # vague sans travail : silence
        self.assertTrue(note.startswith('📦 BugHunter — vague terminée'))
        self.assertIn('tasks créées 1 : task-001', note)
        self.assertNotIn('Fictif', note)
        # Une seule fonctionnalité (brouillons) sur 4 unités : explorer une unité la couvre entièrement.
        self.assertIn('Couverture : fonctionnalités 1/1 (100,0 %) · unités 1/4 (25,0 %)', note)
        self.assertIn('fonctionnalités par dépôt : api-mail 100,0 %', note)

    def test_wave_summary_lists_anomalies_awaiting_the_human(self):
        # Constat du 2026-12-21 : « tasks 0 · questions 0 » alors que trois anomalies confirmées attendaient l'humain.
        _, _, a = self.confirmed('mineur', approved=False, reason='Fiche à reprendre.')
        with h.tx(self.db) as db:
            note = observe.summary(db, NIGHT, 0)
        self.assertIn('à arbitrer 1 : ' + a['id'] + ' (night requeue / reject)', note)
        self.assertNotIn('Fiche à reprendre', note)

    def test_wave_summary_tells_where_the_tasks_are(self):
        # Une task restée sur le poste est invisible des VM et de /pilote : le message de vague le dit.
        self.confirmed('mineur', approved=False, reason='x')
        with h.tx(self.db) as db:
            r.pushed(db, time.time(), 'PUSH_DEFERRED_LOCAL_COMMITS', ['task-590'], session=NIGHT)
            self.assertIn('⚠️ tasks restées sur le poste : task-590 (commits locaux non poussés)',
                          observe.summary(db, NIGHT, 0))
            r.pushed(db, time.time() + 1, 'PUSHED', ['task-590'], session=NIGHT)
            note = observe.summary(db, NIGHT, 0)
        self.assertIn('poussées sur develop : task-590', note)
        self.assertNotIn('restées sur le poste', note)

    def test_feature_is_graph_community(self):
        # Deux unités de noms différents mais d'une même communauté graphify : une seule fonctionnalité.
        units = [dict(component='api-mail', feature=f, axis='annulation', anchor=f, scenario='s', dependencies=[f],
                      score=1, bucket='new', peers=[], community=c) for f, c in (('A', 7), ('B', 7), ('C', None))]
        h.refresh(self.db, units, {u['anchor']: 'v' for u in units}, {'api-mail': SHA})
        with h.tx(self.db) as db:
            self.assertEqual(observe.progress(db)[0], (0, 2))  # communauté 7, et C rattaché à son nom faute de communauté

    def test_excluded_files_are_not_units(self):
        from . import territories as t
        for path in ('api-mail/src/Infrastructure/Migrations/20261029140000_AddActorColumns.cs',
                     'api-mail/src/Application/Ressources/Promt.Designer.cs', 'client-mobile/src/main.ts',
                     'client-angular/front/libs/mss/src/index.ts', 'client-mobile/src/environments/environment.ts'):
            self.assertTrue(t.EXCLUDED.search(path), path)
        for path in ('api-mail/src/Application/Services/Implementation/ConnectionModeService.cs',
                     'client-mobile/src/app/features/mail/services/mail-event.service.ts',
                     'api-mail/src/Application/Services/MigrationService.cs'):
            self.assertFalse(t.EXCLUDED.search(path), path)

    def test_progress_ignores_infrastructure_errors(self):
        with h.tx(self.db) as db:
            db.execute("update frontier set state='INFRASTRUCTURE_ERROR' where id=(select min(id) from frontier)")
            self.assertEqual(observe.progress(db)[:2], ((0, 1), (0, 4)))
            db.execute("update frontier set state='NO_DEFECT_CONFIRMED' where id=(select max(id) from frontier)")
            self.assertEqual(observe.progress(db)[:2], ((1, 1), (1, 4)))
        self.assertEqual(observe.pct(1, 16681), '0,01 %')

    def test_confirmed_waiting_publication_takes_no_vm(self):
        _, _, a = self.confirmed('mineur')
        self.assertEqual(a['next_action'], 'PUBLISH')
        job = self.claim()
        self.assertEqual(job['kind'], 'discover')  # jamais une investigation vide pour publier

    def test_one_message_per_wave(self):
        sent = []
        body = 'Un essai en mémoire a reproduit le symptôme avec une réponse simulée.'

        def wave2(night_, stop):
            _, _, a = self.confirmed('mineur')
            self.investigate(Remote(discover=[discovery(level='critique', body=body, d=False,
                                                        cand=candidate(cause='autre cause'))]))
            with patch.dict(h.CFG['v2'], publish_tasks=True, auto_conformity=True):
                self.settle(session=NIGHT)

        with patch.dict(h.CFG['v2'], enabled=True), patch.object(night, 'DB', self.db), \
                patch.object(night, 'STATE', self.root), patch.object(r, 'notify', sent.append), \
                patch.object(night, 'wave2', side_effect=wave2):
            night.wave(NIGHT, time.time() + 3600)
        note, = sent  # une task créée et une question écrite : un seul message, en fin de vague
        question, = [x for x in self.anomalies() if x['decision'] == 'BUG_CONFIRMATION']
        self.assertTrue(note.startswith('📦 BugHunter — vague terminée'))
        self.assertIn('tasks créées 1 : task-001', note)
        self.assertIn(f'questions à trancher 1 : questions/bh-{question["id"][3:].lower()}.md', note)
        self.assertIn('Couverture : fonctionnalités', note)
        self.assertNotIn('Fictif', note)

    def test_wave_failure_is_notified(self):
        sent = []
        with patch.dict(h.CFG['v2'], enabled=True), patch.object(night, 'DB', self.db), \
                patch.object(night, 'STATE', self.root), patch.object(r, 'notify', sent.append), \
                patch.object(night, 'wave2', side_effect=RuntimeError('aucune VM libre')):
            with self.assertRaises(RuntimeError):
                night.wave(NIGHT, time.time() + 3600)
        note, = sent
        self.assertIn('vague interrompue (aucune VM libre)', note)

    def test_uncommitted_tooling_stops_the_wave(self):
        # Le coordinateur importe ses fichiers de travail, les VM ceux d'origin/develop : la nuit du 2026-12-23,
        # un flow.py non commité a classé un dossier. Une modification suivie ou un fichier nouveau arrête la vague.
        import subprocess
        repo = self.root / 'repo'
        g = lambda *a: subprocess.run(['git', '-C', str(repo), *a], check=True, capture_output=True)
        (repo / 'Tools/bughunter').mkdir(parents=True)
        (repo / 'Tools/bughunter/flow.py').write_text('A = 1\n', 'utf8')
        (repo / 'autre.txt').write_text('x', 'utf8')
        g('init', '-q'); g('config', 'user.name', 'H'); g('config', 'user.email', 'h@h')
        g('add', '-A'); g('commit', '-qm', 'base')
        night.committed(repo)
        (repo / 'autre.txt').write_text('y', 'utf8')  # hors outillage : sans effet
        night.committed(repo)
        (repo / 'Tools/bughunter/flow.py').write_text('A = 2\n', 'utf8')
        with self.assertRaisesRegex(ValueError, 'outillage local non commité'):
            night.committed(repo)
        g('checkout', '-q', '--', 'Tools/bughunter/flow.py')
        (repo / 'Tools/bughunter/nouveau.py').write_text('', 'utf8')
        with self.assertRaisesRegex(ValueError, 'outillage local non commité'):
            night.committed(repo)
        sent = []
        with patch.dict(h.CFG['v2'], enabled=True), patch.object(night, 'DB', self.db), \
                patch.object(night, 'STATE', self.root), patch.object(r, 'notify', sent.append), \
                patch.object(night, 'ROOT', repo), patch.object(night, 'index') as index:
            with self.assertRaises(ValueError):
                night.wave(NIGHT, time.time() + 3600)
            index.assert_not_called()
        note, = sent
        self.assertIn('vague interrompue (outillage local non commité)', note)

    def test_unseen_feature_before_new_axis(self):
        units = [dict(component='api-mail', feature=f, axis=x, anchor=f'{f}-{x}', scenario='s', dependencies=[f'{f}-{x}'],
                      score=s, bucket='new', peers=[], community=c)
                 for f, x, s, c in (('brouillons', 'annulation', 30, 1), ('brouillons', 'idempotence', 29, 1),
                                    ('dossiers', 'annulation', 5, 2))]
        h.refresh(self.db, units, {u['anchor']: 'v' for u in units}, {'api-mail': SHA})
        first = self.claim()
        self.assertEqual(json.loads(first['unit'])['feature'] if isinstance(first.get('unit'), str)
                         else first['unit']['feature'], 'brouillons')
        second = self.claim()
        unit = json.loads(second['unit']) if isinstance(second.get('unit'), str) else second['unit']
        self.assertEqual((unit['feature'], unit['axis']), ('dossiers', 'annulation'))

    def test_configuration_bounds(self):
        for key, bad in (('infra_retries', 3), ('repairs', 3), ('reproductions', 1), ('new_share', 5),
                         ('publish_tasks', 'oui'), ('auto_conformity', None)):
            with self.assertRaises(ValueError):
                l.validate(dict(CFG, **{key: bad}))
        l.validate(CFG)


if __name__ == '__main__':
    unittest.main()
