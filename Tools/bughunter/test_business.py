"""Essais locaux, sans campagne, avec la base temporaire du coordinateur."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from Tools.e2e import nightly
from . import backfill as m
from . import test_v2 as v, business as b


class Business(v.Base):
    def test_v1_uses_reviewed_story(self):
        job = dict(versions={'api-mail': v.SHA}, token='simulation', id='demo')
        discovery = v.discovery(level='majeur', verdict='confirmé')
        remote = v.Remote(replay=[dict(runs=[v.ASSERTION]*2, command='test', path=v.PATH, added=True)],
                          review=[dict(details=dict(approved=True, business_approved=True, reason='ok'),
                                       report='', diffs={})])
        with patch.object(m.q, 'inventory', return_value=[]), patch.object(m.q, 'publish', return_value='task-001') as publish:
            state = m.q.qualify(job, 'a', 'b', discovery, remote, lambda *_: None)
        self.assertEqual(state, 'TASK_CREATED')
        self.assertIn(v.STORY['problem'], publish.call_args.args[-1])

    def test_word_limit_ignores_step_numbers(self):
        # BH-d285080752cc8529 : 166 mots écrits, sept étapes sans numéros comme le demande le brief, refusé à 173.
        base = len(' '.join(v for k, v in v.STORY.items() if k != b.STEPS).split())

        def story(words):
            sizes = [(words - base) // 7 + (i < (words - base) % 7) for i in range(7)]
            return dict(v.STORY, **{b.STEPS: [' '.join(['Vérifiez'] + ['encore'] * (n - 1)) + '.' for n in sizes]})

        self.assertIn('7. Vérifiez', b.section(story(170)))
        with self.assertRaises(ValueError):
            b.section(story(171))

    def test_confirmed(self):
        for level in ('critique', 'majeur', 'mineur'):
            with self.subTest(level=level):
                text = v.r.body(dict(v.candidate(), severity=v.e.SEVERITY[level], repo='api-mail',
                                     anomaly='BH-demo', token='test', unit='unit', date='date', sha=v.SHA,
                                     artifact='test', versions='test', path=v.PATH, diff=v.diff(), command='test'),
                                dict(id='BH-demo', severity=v.e.SEVERITY[level], priority='P1'), v.HEALTH)
                self.assertEqual(text.count(b.HEADER), 1)
                self.assertLess(text.index('**Origine**'), text.index(b.HEADER))
                self.assertLess(text.index(b.HEADER), text.index('## Titre'))
                self.assertIn(b.SCOPE, text)
                self.assertNotIn('api-mail', text.split(b.HEADER)[1].split(b.SCOPE)[0])
                self.assertIn('Fictif criteria', text)
                self.assertIn('à l’écran reste à vérifier', text)
                self.assertIn('## Conformité santé', text)
        self.assertEqual(v.e.route('COSMETIC', 'CONFIRMED')[0], 'GROUP')

    def test_reject_unsafe_or_incomplete(self):
        for field in (None, {}, dict(v.STORY, user_verification_steps=[]),
                      dict(v.STORY, problem='Le DTO contient un UID.'),
                      dict(v.STORY, user_risk='Votre patient est décédé.'),
                      dict(v.STORY, user_risk='Vous pourriez provoquer une erreur médicale.'),
                      dict(v.STORY, user_risk='Vous avez raté un diagnostic.'),
                      dict(v.STORY, problem='## Definition of Done'),
                      dict(v.STORY, evidence_summary='Vérifié à l’écran.')):
            with self.assertRaises(ValueError):
                b.section(field)

    def test_review_can_repair_prose_without_replay(self):
        revised = dict(v.STORY, problem='Le compteur indique encore un courrier non lu.')
        remote = v.Remote(discover=[v.discovery(cand=v.candidate(business_explanation={}))],
                          replay=[v.replay(v.ASSERTION)] * 2,
                          review=[dict(details=dict(approved=True, reason='Corrigé', business_approved=True,
                                                   business_explanation=revised), report='', diffs={})])
        self.investigate(remote)
        with patch.dict(v.h.CFG['v2'], publish_tasks=True, auto_conformity=True):
            self.assertEqual(self.settle()[0][1], 'PUBLISHED')
        task, = (self.root / 'tasks').iterdir()
        self.assertIn(revised['problem'], task.read_text('utf8'))
        self.assertEqual(len(self.attempts('replay')), 2)

    def test_missing_business_verdict_preserves_proofs(self):
        remote = v.Remote(discover=[v.discovery()], replay=[v.replay(v.ASSERTION)] * 2,
                          review=[dict(details=dict(approved=True, reason='incomplet'), report='', diffs={})])
        self.investigate(remote)
        a, = self.anomalies()
        self.assertEqual((a['review'], a['reproductions']), ('REFUSED', 2))

    def test_probable_is_not_confirmed(self):
        text = b.section(v.STORY, confirmed=False)
        self.assertIn('Hypothèse', text)
        self.assertNotIn('deux essais', text)
        self.assertIn('compléter', b.confirmation({}))

    def test_old_approval_needs_only_a_review(self):
        self.confirmed()
        with v.h.tx(self.db) as db:
            db.execute('delete from bh_business')
        self.assertEqual(self.settle()[0][1], 'REVIEW')
        a, = self.anomalies()
        self.assertEqual((a['next_action'], a['reproductions']), ('REVIEW', 2))


class Backfill(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.folder = self.root/'tasks'
        self.folder.mkdir()
        self.path = self.folder/'todo-task-001_fictif.md'
        self.aid = 'BH-'+'a'*16
        original = ('# task-001 — Test\n\n**Repos**: api-mail\n**Catégorie**: BUGFIX\n'
                    f'**Origine**: BugHunter {self.aid} (P2)\n\nNote humaine.\n\n'
                    '## Definition of Done\n- [ ] Test\n## Manual Test Plan\nEssai\n\nEmpreinte BugHunter '+'a'*64+'\n')
        self.raw = original.replace('\n', '\r\n').encode('utf-8-sig')
        self.path.write_bytes(self.raw)
        self.catalog = {self.aid: dict(source_sha256=m.digest(self.raw.replace(b'\r\n', b'\n')),
                                       business_explanation=v.STORY)}

    def process(self, apply=True, undo=False):
        with patch.object(m, 'resolve', return_value=True), patch.object(m.subprocess, 'check_output', return_value=b''):
            return m.process(self.root, self.path, self.catalog, apply, undo)

    def test_simulation_idempotence_and_rollback(self):
        self.assertIn('simulation', self.process(False))
        self.assertEqual(self.path.read_bytes(), self.raw)
        self.assertEqual(self.process(), 'insérer')
        after = self.path.read_bytes()
        self.assertTrue(after.endswith(self.raw[self.raw.index(b'Note humaine'):]))
        self.assertEqual(self.process(), 'déjà présente')
        self.assertEqual(self.path.read_bytes(), after)
        self.assertEqual(self.process(undo=True), 'retirer')
        self.assertEqual(self.path.read_bytes(), self.raw)

    def test_night_and_task_parsing_are_unchanged(self):
        self.process()
        text = self.path.read_text('utf-8-sig')
        date = '2026-12-01'
        self.assertIsNone(nightly.fixes_night(text, [date]))
        self.assertEqual(nightly.fixes_night(text+'**Corrige la nuit**: '+date, [date]), date)
        self.assertEqual(v.r.existing(self.folder, 'a'*64), 'task-001')

    def test_wip_and_review_are_reserved(self):
        for state in ('wip', 'review'):
            self.assertFalse(m.resolve(self.root, self.folder/(state+'-task-001_test.md')))

    def test_human_edit_blocks_rollback(self):
        self.process()
        edited = self.path.read_bytes()+b'Commentaire'
        self.path.write_bytes(edited)
        self.assertIn('modifiée', self.process(undo=True))
        self.assertEqual(self.path.read_bytes(), edited)

    def test_archive_and_foreign(self):
        archive = self.folder/'archived'
        archive.mkdir()
        path = archive/self.path.name
        path.write_bytes(self.raw)
        self.assertIsNone(m.process(self.root, path, self.catalog, True, False))
        self.assertEqual(path.read_bytes(), self.raw)
        self.path.write_text('# Autre tâche\n\n**Origine**: humaine\n\nBugHunter', 'utf8')
        self.assertIsNone(self.process())

    def test_frozen_dirty_missing_and_changed(self):
        self.assertIn('gel', m.change(b'**Gel**: oui\n'+self.raw, {}, False, False)[0])
        self.assertIn('compléter', m.change(self.raw, None, False, False)[0])
        with patch.object(m, 'resolve', return_value=True), patch.object(m.subprocess, 'check_output', return_value=b' M task'):
            self.assertEqual(m.process(self.root, self.path, self.catalog, True, False), 'modifications locales')
        self.path.write_bytes(self.raw+b'Ajout')
        self.assertIn('modifiée', self.process())
