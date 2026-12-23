"""Tests de la porte de contre-analyse : python -m unittest Tools/contre-analyse/test_gate.py"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate  # noqa: E402

HEAD = '# task-999 — [BUG] Essai\n\n**Repos**: api-mail\n**Dependencies**: aucune\n'
BH = HEAD + '**Origine**: BugHunter BH-0123456789abcdef (P2)\n'


class CheckTests(unittest.TestCase):
    def test_hors_bughunter_passe(self):
        self.assertEqual(gate.check(HEAD)[0], 0)

    def test_origine_citee_dans_la_prose_ne_compte_pas(self):
        text = HEAD + '\nVoir **Origine**: BugHunter BH-0123456789abcdef dans une autre task.\n'
        self.assertEqual(gate.check(text)[0], 0)

    def test_bughunter_sans_contre_analyse_rend_3(self):
        self.assertEqual(gate.check(BH)[0], 3)

    def test_developper_passe(self):
        self.assertEqual(gate.check(BH + '**Contre-analyse**: développer — 2026-12-23\n')[0], 0)

    def test_elargie_passe(self):
        self.assertEqual(gate.check(BH + '**Contre-analyse**: élargie — 2026-12-23 (fiche réécrite)\n')[0], 0)

    def test_registre_retient(self):
        self.assertEqual(gate.check(BH + '**Contre-analyse**: registre — 2026-12-23 (mineur, rare)\n')[0], 4)

    def test_doublon_ecarter_a_trancher_retiennent(self):
        for verdict in ('doublon de task-587', 'écarter', 'à trancher'):
            with self.subTest(verdict=verdict):
                self.assertEqual(gate.check(BH + f'**Contre-analyse**: {verdict} — 2026-12-23\n')[0], 4)

    def test_decision_humaine_developper_leve_le_registre(self):
        text = BH + ('**Contre-analyse**: registre — 2026-12-23 (mineur, rare) ; '
                     'décision humaine du 2026-12-24 : développer\n')
        self.assertEqual(gate.check(text)[0], 0)

    def test_decision_humaine_registre_retient_meme_sur_verdict_developper(self):
        text = BH + ('**Contre-analyse**: développer — 2026-12-23 ; '
                     'décision humaine du 2026-12-24 : registre\n')
        self.assertEqual(gate.check(text)[0], 4)

    def test_verdict_inconnu_est_une_erreur(self):
        self.assertEqual(gate.check(BH + '**Contre-analyse**: peut-être\n')[0], 2)

    def test_champ_en_double_est_une_erreur(self):
        text = BH + '**Contre-analyse**: développer\n**Contre-analyse**: registre\n'
        self.assertEqual(gate.check(text)[0], 2)


class MatrixTests(unittest.TestCase):
    def test_issues(self):
        cases = [('critique', 'rare', 'task'), ('critique', 'théorique', 'humain'),
                 ('majeur', 'occasionnel', 'task'), ('majeur', 'rare', 'humain'),
                 ('majeur', 'théorique', 'registre'), ('mineur', 'occasionnel', 'task'),
                 ('mineur', 'rare', 'registre'), ('cosmétique', 'courant', 'task'),
                 ('cosmétique', 'occasionnel', 'registre')]
        for severity, frequency, expected in cases:
            with self.subTest(severity=severity, frequency=frequency):
                self.assertEqual(gate.matrix(severity, frequency), expected)

    def test_alias_de_la_gravite_bughunter(self):
        self.assertEqual(gate.matrix('MINOR', 'theorique'), 'registre')
        self.assertEqual(gate.matrix('MAJOR', 'courant'), 'task')

    def test_valeur_inconnue(self):
        with self.assertRaises(ValueError):
            gate.matrix('grave', 'souvent')


class MainTests(unittest.TestCase):
    def test_check_lit_le_fichier(self):
        with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8') as fh:
            fh.write(BH)
        try:
            self.assertEqual(gate.main(['gate.py', 'check', fh.name]), 3)
        finally:
            os.unlink(fh.name)

    def test_fichier_absent(self):
        self.assertEqual(gate.main(['gate.py', 'check', 'introuvable.md']), 2)


if __name__ == '__main__':
    unittest.main()
