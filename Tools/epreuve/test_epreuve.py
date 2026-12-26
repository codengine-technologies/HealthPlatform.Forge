import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import epreuve as ep  # noqa: E402

RULES = '| Règle | Énoncé | Source | Statut |\n|---|---|---|---|\n| R1 | Aucun patient perdu | humain | validée |\n'
FINDING = '''### E1 — Le dernier patient manque
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/A.cs:3`
- **Cause** : la dernière ligne n'est pas lue
- **Effet pour le médecin** : un résultat absent
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000002
'''


def results(**rules):
    return {'T': {'regles': {'R0': {'verifications': 9, 'ecarts': 0}, **{
        k: {'verifications': v, 'ecarts': e} for k, (v, e) in rules.items()}}}}


def check(report=FINDING, rules=RULES, res=None, sab=None):
    return ep.check_text(rules, report, res or results(R1=(9, 2)), sab or {}, lambda p, n: p == 'src/A.cs' and n < 10)


class Check(unittest.TestCase):
    def test_conforme(self):
        self.assertEqual(check(), [])

    def test_ecart_sans_constat(self):
        self.assertIn('aucun constat', check(report='')[0])

    def test_regle_jamais_verifiee(self):
        self.assertTrue(any('jamais vérifiée' in e for e in check(report='', res=results())))

    def test_regle_tenue_exige_un_sabotage_vu(self):
        held = results(R1=(9, 0))
        self.assertIn('vert non prouvé', check(report='', res=held)[0])
        self.assertIn('vert non prouvé', check(report='', res=held, sab={'R1': {'vu': False}})[0])
        self.assertEqual(check(report='', res=held, sab={'R1': {'vu': True}}), [])

    def test_defaut_sur_regle_proposee_refuse(self):
        self.assertIn("c'est une question", check(rules=RULES.replace('validée', 'proposée'))[0])

    def test_constat_sans_ecart_mesure(self):
        self.assertTrue(any('aucun écart' in e for e in check(res=results(R1=(9, 0)), sab={'R1': {'vu': True}})))

    def test_issue_hors_matrice_site_et_champ(self):
        self.assertIn('la matrice dit', check(FINDING.replace('occasionnel', 'théorique'))[0])
        self.assertIn('site introuvable', check(FINDING.replace(':3`', ':99`'))[0])
        self.assertIn('champs absents : Cause', check(FINDING.replace('**Cause**', '**Raison**'))[0])

    def test_donnee_sensible(self):
        self.assertIn('donnée sensible', check(FINDING + 'dr@chu.mssante.fr\n')[0])


class Merge(unittest.TestCase):
    def test_garde_le_plus_petit_exemple(self):
        with tempfile.TemporaryDirectory() as d:
            files = []
            for n, ex in ((1, 'long exemple'), (2, 'court')):
                f = Path(d) / f'{n}.json'
                f.write_text(json.dumps({'cas': 5, 'regles': {'R1': {'Verifications': 5, 'Ecarts': 1, 'Genres': {
                    'g': {'Nombre': 1, 'Graine': n, 'Exemple': ex}}}}}), encoding='utf-8')
                files.append(f)
            r = ep.merge(files)
        self.assertEqual((r['cas'], r['regles']['R1']['ecarts']), (10, 2))
        self.assertEqual(r['regles']['R1']['genres']['g'], {'nombre': 2, 'graine': 2, 'exemple': 'court'})


class Carte(unittest.TestCase):
    def setUp(self):
        def n(i, label, f):
            return {'id': i, 'label': label + '()', 'source_file': f, 'source_location': 'L1'}

        def e(s, t, r='calls'):
            return {'source': s, 'target': t, 'relation': r}
        repo = 'src/Infrastructure/Repositories/R.cs'
        self.g = ep.Graph({'nodes': [
            n('c1', 'MailController.Move', 'src/Api/C.cs'), n('c2', 'BulkController.Move', 'src/Api/B.cs'), n('c3', 'UndoController.Undo', 'src/Api/U.cs'),
            n('i', 'ISvc.Move', 'src/Application/I.cs'), n('s', 'Svc.Move', 'src/Application/S.cs'),
            n('ir', 'IRepo.SetState', 'src/Application/IR.cs'), n('r', 'Repo.SetState', repo),
            n('ir2', 'IRepo.Clear', 'src/Application/IR.cs'), n('r2', 'Repo.Clear', repo), n('p', 'Repo.Key', repo),
            n('t', 'SvcTests.Move_X', 'tests/T.cs')],
            'links': [e('c1', 'i'), e('c2', 'i'), e('i', 's', 'dispatches_to'), e('t', 's'), e('s', 'ir'), e('ir', 'r', 'dispatches_to'),
                      e('c3', 'ir2'), e('ir2', 'r2', 'dispatches_to'), e('r', 'p')]})

    def test_portes_a_travers_l_interface_et_tests_directs(self):
        self.assertEqual(sorted(self.g.label(d) for d in self.g.doors('s')), ['BulkController.Move', 'MailController.Move'])
        self.assertEqual((self.g.tests('s'), self.g.tests('r2')), (1, 0))

    def test_autre_porte_sur_la_meme_donnee_sans_la_plomberie(self):
        text = ep.carte_text(self.g, ['Svc'])
        self.assertIn('| `Repo.SetState` ←', text)
        self.assertIn('| `Repo.Clear` | `UndoController.Undo` | 0 |', text)
        self.assertNotIn('Repo.Key', text)

    def test_ni_fichier_ni_constructeur(self):
        for i, label in (('f', 'Svc.cs'), ('k', 'Svc.Svc()')):
            self.g.nodes[i] = {'id': i, 'label': label, 'source_file': 'src/Application/S.cs', 'source_location': 'L1'}
        self.assertEqual(self.g.find('Svc'), ['s'])

    def test_cible_inconnue(self):
        with self.assertRaises(ep.ToolError):
            ep.carte_text(self.g, ['Absent'])


class Copie(unittest.TestCase):
    def test_n_efface_jamais_un_dossier_sans_marque(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ep.ToolError):
                ep.remove(Path(d))
            self.assertTrue(Path(d).exists())

    def test_nom_de_perimetre_ferme(self):
        for bad in ('..', 'a/b', 'A', ''):
            with self.assertRaises(ep.ToolError):
                ep.copy_dir(bad)


class Mutation(unittest.TestCase):
    def test_cible_fichier_ou_lignes(self):
        self.assertEqual(ep.parse_target('src/Domain/A.cs'), ('src/Domain/A.cs', None, None))
        self.assertEqual(ep.parse_target('src/Domain/A.cs:3-9'), ('src/Domain/A.cs', 3, 9))
        for bad in ('tests/A.cs', 'src/Domain/A.cs:9-3', 'src/Domain/A.cs:3', '../A.cs', 'src/AppHost/A.cs'):
            with self.assertRaises(ep.ToolError):
                ep.parse_target(bad)

    def test_lignes_en_positions_fins_de_ligne_windows_comprises(self):
        source = 'aa\r\nbbb\r\nc'
        start, end = map(int, ep.span(source, 2, 2)[1:-1].split('..'))
        self.assertEqual(source[start:end], 'bbb\r\n')
        self.assertEqual(ep.span(source, None, None), '')
        with self.assertRaises(ep.ToolError):
            ep.span(source, 2, 4)


class Filet(unittest.TestCase):
    RULES = {'R1': 'validée', 'R2': 'validée'}

    def net(self, report, measured=True, net=None):
        return ep.check_net(self.RULES, {'R2'}, report, measured, {'R1': {'garde': False}} if net is None else net)

    def test_un_defaut_que_rien_ne_voit_est_nomme_dans_le_rapport(self):
        self.assertEqual(self.net('## Tests à ajouter\n- R1 : …\n'), [])
        self.assertIn('R1', self.net('## Tests à ajouter\nAucun\n\n## Limites\nR1\n')[0])
        self.assertIn('absente', self.net('rien')[0])

    def test_stryker_et_filet_obligatoires(self):
        report = '## Tests à ajouter\nAucun\n'
        self.assertIn('Stryker', self.net(report, measured=False, net={'R1': {'garde': True}})[0])
        self.assertIn('filet', self.net(report, net={})[0])

    def test_lit_les_tests_rouges(self):
        text = ('[xUnit.net 00:00:01.20]     Ns.A.Casse [FAIL]\n  Failed Ns.A.Casse [12 ms]\n'
                '  Failed Ns.B.Theorie(ins: "2 A", ok: True) [< 1 ms]\n  Passed Ns.C.Vert [3 ms]\n'
                'Failed!  - Failed:     2, Passed:     1, Skipped:     0, Total:     3\n')
        self.assertEqual(ep.failures(text), ['Ns.A.Casse', 'Ns.B.Theorie'])
        self.assertEqual(ep.failures('Passed!  - Failed:     0, Passed:     1\n'), [])


class MutationTextTests(unittest.TestCase):
    def test_static_mutants_are_told_apart_from_the_score(self):
        text = ep.mutation_text({'version': '5.2.0', 'secondes': 1, 'fichiers': {
            'src/Domain/D.cs': {'counts': {'Killed': 1}, 'static': 5, 'uncompiled': 0, 'survivors': []}}})
        self.assertIn('| 100,0 % |', text)
        self.assertRegex(text, r'Mutants statiques, hors score.*`src/Domain/D\.cs` \(5\)')


if __name__ == '__main__':
    unittest.main()
