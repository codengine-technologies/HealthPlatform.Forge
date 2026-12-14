"""Tests du détecteur de cycle silencieux : python -m unittest Tools/pilot/test_point.py"""
import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

_spec = importlib.util.spec_from_file_location('point', Path(__file__).with_name('point.py'))
point = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(point)

NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def ev(task, minutes_ago, type_='step', step='develop', status='ok', duration_min=None):
    r = {'ts': (NOW - timedelta(minutes=minutes_ago)).isoformat(), 'type': type_, 'task': task, 'step': step}
    if type_ == 'step':
        r['status'] = status
        r['duration_ms'] = int((duration_min or 1) * 60000)
    return json.dumps(r)


def journal(*lines):
    return '\n'.join(lines) + '\n'


class SeuilsTests(unittest.TestCase):
    def test_seuils_P95ParEtape_AvecPlancher(self):
        lines = [ev(f'task-{i}', 0, step='e2e', duration_min=d) for i, d in enumerate(range(10, 110, 5))]
        lines += [ev('task-1', 0, step='lint-mobile', duration_min=1)]
        s = point.seuils(point.lire_journal(journal(*lines)))
        self.assertAlmostEqual(s['e2e'], 100, delta=5)        # p95 de 10..105
        self.assertEqual(s['lint-mobile'], point.PLANCHER_MIN)   # 1 min → plancher

    def test_seuils_EtapesEchoueesOuSautees_Ignorees(self):
        lines = [ev('task-1', 0, step='sonar', status='failed', duration_min=500),
                 ev('task-2', 0, step='sonar', status='skipped', duration_min=400)]
        self.assertNotIn('sonar', point.seuils(point.lire_journal(journal(*lines))))


class DiagnosticTests(unittest.TestCase):
    SEUILS = {'develop': 120, 'review-code': 30, 'sonar': 60, 'e2e': 35}

    def test_diagnostic_EtapeEnCoursDepasseSonSeuil_Silencieux(self):
        events = point.lire_journal(journal(ev('task-9', 50, type_='step_start', step='e2e')))['task-9']
        d = point.diagnostic(events, NOW, self.SEUILS)
        self.assertEqual((d['etape'], d['silence_min'], d['seuil_min']), ('e2e', 50, 35))

    def test_diagnostic_EtapeEnCoursSousSonSeuil_RienASignaler(self):
        events = point.lire_journal(journal(ev('task-9', 20, type_='step_start', step='e2e')))['task-9']
        self.assertIsNone(point.diagnostic(events, NOW, self.SEUILS))

    def test_diagnostic_EtapeFinie_SeuilDeLaSuivanteLaPlusLongue(self):
        # après review-code, la suite est develop (reprise) ou sonar : le seuil est le plus long des deux
        events = point.lire_journal(journal(ev('task-9', 100, step='review-code')))['task-9']
        self.assertIsNone(point.diagnostic(events, NOW, self.SEUILS))
        events = point.lire_journal(journal(ev('task-9', 130, step='review-code')))['task-9']
        self.assertEqual(point.diagnostic(events, NOW, self.SEUILS)['etape'], 'après review-code')

    def test_diagnostic_EtapeEchouee_AttendLHumain_PasUnSilence(self):
        events = point.lire_journal(journal(ev('task-9', 500, step='sonar', status='failed')))['task-9']
        self.assertIsNone(point.diagnostic(events, NOW, self.SEUILS))

    def test_diagnostic_FinDeChaine_RienASignaler(self):
        events = point.lire_journal(journal(ev('task-9', 900, step='tech-writer')))['task-9']
        self.assertIsNone(point.diagnostic(events, NOW, self.SEUILS))

    def test_diagnostic_SeuilInconnu_Plancher(self):
        events = point.lire_journal(journal(ev('task-9', point.PLANCHER_MIN + 5, type_='step_start', step='inconnue')))
        self.assertEqual(point.diagnostic(events['task-9'], NOW, {})['seuil_min'], point.PLANCHER_MIN)


class SuiviTests(unittest.TestCase):
    def test_suivies_SeulementWipReviewDesCouloirsVm(self):
        fichiers = {
            'tasks/wip-task-1_a.md': '**Repos**: api-mail\n**Couloir**: forge-1\n',
            'tasks/review-task-2_b.md': '**Couloir**: forge-2 \n',
            'tasks/wip-task-3_c.md': '**Couloir**: desktop-dev-x2c\n',
            'tasks/done-task-4_d.md': '**Couloir**: forge-3\n',
            'tasks/todo-task-5_e.md': '',
        }
        self.assertEqual(point.suivies(fichiers), {'task-1': 'forge-1', 'task-2': 'forge-2'})

    def test_question_ouverte_ResoluEnTete_Fermee(self):
        self.assertTrue(point.question_ouverte('# Question task-1\nfaut-il …'))
        self.assertFalse(point.question_ouverte('Résolu le 2026-12-14 : …\n# Question'))
        self.assertFalse(point.question_ouverte(None))


class PrecheckTests(unittest.TestCase):
    def _etat(self, silences):
        return {'fichiers': {'tasks/wip-task-9_x.md': '**Couloir**: forge-1\n'},
                'journal': journal(*[ev('task-9', m, type_='step_start', step='e2e') for m in silences]),
                'questions': {}}

    def test_precheck_SilenceNouveau_Rend0PuisSeTaitAuPassageSuivant(self):
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(point, 'lire_origin', return_value=self._etat([200])):
            etat = Path(d) / 'point.json'
            self.assertEqual(point.precheck(NOW, etat), 0)
            self.assertEqual(point.precheck(NOW, etat), 1)   # même silence : un seul réveil

    def test_precheck_QuestionOuverte_PasDeReveil(self):
        etat_origin = self._etat([200])
        etat_origin['questions'] = {'task-9': '# Question\n'}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(point, 'lire_origin', return_value=etat_origin):
            self.assertEqual(point.precheck(NOW, Path(d) / 'point.json'), 1)

    def test_precheck_RienDeSilencieux_Rend1(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(point, 'lire_origin', return_value=self._etat([5])):
            self.assertEqual(point.precheck(NOW, Path(d) / 'point.json'), 1)

    def test_precheck_GitEnPanne_Rend2(self):
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(point, 'lire_origin', side_effect=point.OrigineIllisible('fetch')):
            self.assertEqual(point.precheck(NOW, Path(d) / 'point.json'), 2)


if __name__ == '__main__':
    unittest.main()
