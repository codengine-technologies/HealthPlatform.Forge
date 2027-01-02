import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import epreuve as ep  # noqa: E402
import rejeu  # noqa: E402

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


def bucket(checks, **kinds):
    return {'verifications': checks, 'ecarts': sum(kinds.values()), 'genres': dict.fromkeys(kinds, {})}


class Sabotage(unittest.TestCase):
    def test_un_tir_plus_court_reste_vu_au_taux(self):
        # Rédaction, R2 : 222 écarts sur 841 au tir normal ; 120 sur 200 sous sabotage. Au total, « pas vu » à tort.
        self.assertTrue(ep.judge(bucket(841, signature=222), bucket(200, signature=120))[0])

    def test_un_genre_nouveau_suffit(self):
        seen, why = ep.judge(bucket(900, connu=90), bucket(900, connu=80, autre=1))
        self.assertTrue(seen)
        self.assertIn('autre', why)

    def test_le_meme_taux_n_est_pas_vu(self):
        self.assertFalse(ep.judge(bucket(900, connu=90), bucket(1000, connu=104))[0])
        self.assertFalse(ep.judge({}, bucket(50))[0])

    def test_deux_durees_differentes_refusees(self):
        with tempfile.TemporaryDirectory() as d:
            args = SimpleNamespace(filtre='T', secondes=20, graines=3)
            with self.assertRaisesRegex(ep.ToolError, 'aucun tir normal'):
                ep.same_shot(Path(d), args)
            (Path(d) / 'resultats.json').write_text(json.dumps({'T': {'regles': {}, 'secondes': 40, 'graines': 3}}), encoding='utf-8')
            with self.assertRaisesRegex(ep.ToolError, 'durées différentes'):
                ep.same_shot(Path(d), args)
            args.secondes = 40
            self.assertEqual(ep.same_shot(Path(d), args)['secondes'], 40)


class Livrables(unittest.TestCase):
    MUTANTS = '# M\nScore 62,5 %\n## Liste par méthode\n## Tri\n- Mérite un test : 1\n- À vérifier en intégration : aucun\n- Équivalents : 3\n'
    RED = '    [Fact]\n    public async Task Constat_E1_le_dernier_patient() {}\n\n    public void Aide() {}\n'

    def errors(self, report=FINDING, **change):
        files = {'regles.md': RULES, 'rapport.md': report, 'mutants.md': self.MUTANTS, 'mutation.json': '{}', 'EpreuveX.cs.txt': 'x',
                 'XTestsVerts.cs.txt': '[Fact]\npublic void Garde() {}\n', 'XTestsRouges.cs.txt': self.RED}
        files |= {k.replace('__', '.'): v for k, v in change.items()}
        return ep.check_deliverables({k: v for k, v in files.items() if v is not None}, report)

    def test_conforme(self):
        self.assertEqual(self.errors(), [])

    def test_sans_tests_verts_ni_explication(self):
        absent = {'XTestsVerts__cs__txt': None}
        self.assertIn('TestsVerts', self.errors(**absent)[0])
        self.assertEqual(self.errors('- **Tests verts** : aucun : tout est déjà gardé\n\n' + FINDING, **absent), [])

    def test_rouge_sans_constat(self):
        for name in ('Constat_E7_x', 'SansNumero'):
            red = self.RED + f'    [Theory]\n    [InlineData(1)]\n    public async Task {name}(int n) {{}}\n'
            self.assertIn(name, self.errors(XTestsRouges__cs__txt=red)[0])

    def test_constat_ni_teste_ni_justifie(self):
        absent = {'XTestsRouges__cs__txt': None}
        self.assertIn('E1 : ni test rouge', self.errors(**absent)[0])
        self.assertIn('E1 : ni test rouge', self.errors(FINDING + '- **Test rouge** : aucun\n', **absent)[0])
        self.assertEqual(self.errors(FINDING + '- **Test rouge** : aucun : course entre deux personnes\n', **absent), [])
        self.assertEqual(self.errors(FINDING.replace(': défaut', ': voulu'), **absent), [])

    def test_mutants_sans_tri(self):
        self.assertIn('tri absent', self.errors(mutants__md='Score 62 %, liste par méthode\n')[0])
        prose = self.MUTANTS.split('## Tri')[0] + 'Rien ne mérite un test, rien à vérifier en intégration, rien d\'équivalent.\n'
        self.assertEqual(len(self.errors(mutants__md=prose)), 3)
        self.assertIn('mutants.md absent', self.errors(mutants__md=None)[0])

    def test_fichier_vert_sans_test(self):
        self.assertIn('aucun test', self.errors(XTestsVerts__cs__txt='// à faire\n')[0])

    def test_mutants_non_juges_dits(self):
        row = {'counts': {'Killed': 3, 'Pending': 2}, 'static': 0, 'unjudged': 2, 'survivors': []}
        text = ep.mutation_text({'version': '5', 'secondes': 1, 'fichiers': {'src/A.cs': row}})
        self.assertIn('non jugés, échec de Stryker : `src/A.cs` (2)', text)


class FiletEtapes(unittest.TestCase):
    """Du moins cher au plus cher, et la suite entière une seule fois."""
    PLANS = [('unit', None), (ep.INTEGRATION, 'Proche')]

    def play(self, sees):
        calls, verdicts = [], {}

        def play(name, posed, plans):
            calls.append((tuple(posed), tuple(plans)))
            return {t: p for t, p, defect in sees for project, classes in plans
                    if p == project and defect in posed and (classes is None or any(c in t for c in classes.split('|')))}
        ep.sift({'R1': 'a', 'R2': 'b', 'R3': 'c', 'R4': 'd'}, self.PLANS, play, lambda n, red, stage: verdicts.update({n: (sorted(red), stage)}))
        return calls, verdicts

    def test_chaque_defaut_s_arrete_a_la_premiere_etape_qui_le_voit(self):
        calls, verdicts = self.play([('U', 'unit', 'R1'), ('Proche.T', ep.INTEGRATION, 'R2'), ('Loin.T', ep.INTEGRATION, 'R3')])
        self.assertEqual(verdicts, {'R1': (['U'], 'unitaires'), 'R2': (['Proche.T'], 'intégration ciblée'),
                                    'R3': (['Loin.T'], 'suite entière'), 'R4': ([], 'suite entière')})
        whole = [c for c in calls if (ep.INTEGRATION, None) in c[1]]
        self.assertEqual([c[0] for c in whole], [('R3', 'R4')])

    def test_rouge_sans_defaut_ne_garde_rien(self):
        def play(name, posed, plans):
            return {'Casse': 'unit'}
        verdicts = {}
        ep.sift({'R1': 'a'}, self.PLANS, play, lambda n, red, stage: verdicts.update({n: bool(red)}))
        self.assertEqual(verdicts, {'R1': False})

    def test_defaut_non_pose_est_une_erreur(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for cmd in (['init', '-q'], ['config', 'user.email', 't@t'], ['config', 'user.name', 't'], ['config', 'core.autocrlf', 'false']):
                ep.git(root, *cmd)
            (root / 'src').mkdir()
            (root / 'src/A.cs').write_bytes(b'un\ndeux\n')
            ep.git(root, 'add', '-A')
            ep.git(root, 'commit', '-qm', 'x')
            diffs = {}
            for name, text in (('R1', b'UN\ndeux\n'), ('R2', b'Un\ndeux\n')):
                (root / 'src/A.cs').write_bytes(text)
                diffs[name] = ep.git(root, 'diff', '--', 'src')
                ep.git(root, 'checkout', '--', 'src')
            self.assertEqual(ep.groups(root, diffs), [['R1'], ['R2']])  # mêmes lignes : deux passages
            self.assertEqual(ep.git(root, 'status', '--porcelain'), '')
            with self.assertRaisesRegex(ep.ToolError, 'non applicable : R9'):
                ep.groups(root, {**diffs, 'R9': diffs['R1'].replace('-un', '-absent')})


class CopieDurable(unittest.TestCase):
    def test_hors_du_dossier_temporaire(self):
        with patch.dict(os.environ):
            os.environ.pop('FORGE_EPREUVES', None)
            self.assertFalse(ep.copy_dir('essai').is_relative_to(tempfile.gettempdir()))

    def test_copies_de_plus_de_14_jours_signalees(self):
        with tempfile.TemporaryDirectory() as d:
            for name, days in (('vieille', 15), ('fraiche', 13)):
                (Path(d) / name).mkdir()
                (Path(d) / name / ep.MARK).touch()
                os.utime(Path(d) / name / ep.MARK, (1e9 - days * 86400,) * 2)
            self.assertEqual(ep.old_copies(Path(d), 1e9), ['vieille (15 jours)'])


class Rejeu(unittest.TestCase):
    """La suite de nuit : ce qui est nouveau, ce qui est connu, ce qui a disparu."""
    SUITE = {'generateurs': [{'nom': 'g', 'campagne': 'c', 'projet': 'p', 'test': 'T', 'cas': 10}],
             'connus': [{'generateur': 'g', 'regle': 'R1', 'genre': 'perdu : *', 'constat': 'E1', 'fixe': True}]}

    def compare(self, fixe, neuf=None, rule='R1', status='validée'):
        def found(kinds):
            return {rule: {'verifications': 9, 'ecarts': len(kinds), 'genres': {
                k: {'nombre': 1, 'graine': n, 'exemple': 'x' * n} for n, k in enumerate(kinds, 1)}}}
        results = {('g', 'fixe'): found(fixe)} | ({('g', 'neuf'): found(neuf)} if neuf is not None else {})
        return rejeu.compare(self.SUITE, results, {'g': {rule: status}})

    def test_connu_compte_jamais_signale(self):
        r = self.compare(['perdu : a', 'perdu : b'])
        self.assertEqual((r['nouveaux'], r['connus'], r['disparus']), ([], 2, []))

    def test_nouveau_constat_ou_question(self):
        r = self.compare(['perdu : a', 'autre'], ['autre'])
        self.assertEqual([(e['genre'], e['nature'], e['graine'], e['nombre'], e['tirs']) for e in r['nouveaux']],
                         [('autre', 'constat', 1, 2, ['fixe', 'neuf'])])
        self.assertEqual(self.compare(['perdu : a', 'autre'], status='proposée')['nouveaux'][0]['nature'], 'question')

    def test_une_exception_est_un_constat(self):
        self.assertEqual(self.compare(['boum'], rule='R0', status='écrite')['nouveaux'][0]['nature'], 'constat')

    def play(self, shoot, suite=None):
        with tempfile.TemporaryDirectory() as d, patch.object(rejeu, 'build'), patch.object(rejeu, 'shoot', shoot):
            return rejeu.replay(self.folder(d, suite or {**self.SUITE, 'connus': []}), Path(d), Path(d) / 'o', '2027-01-02')

    def test_nuit_incomplete_garde_ses_ecarts_et_n_est_pas_une_reference(self):
        """Revue de task-645, B2 : une panne effaçait les écarts, et un tir manquant laissait l'état « ok »."""
        found = ('fait', {'cas': 1, 'regles': {'R1': {'verifications': 1, 'ecarts': 1, 'genres': {
            'x': {'nombre': 1, 'graine': 1, 'exemple': 'e'}}}}})
        r = self.play(lambda depot, out, g, shot, *_: found if shot == 'fixe' else ('panne', None))
        self.assertEqual((r['etat'], len(r['nouveaux'])), ('partiel', 1))
        self.assertIn('1 écart(s) nouveau(x), 0 connus, 1 en panne', rejeu.counters(r))
        self.assertIn('### Constat — R1, x', '\n'.join(rejeu.render(r)))
        self.assertEqual(self.play(lambda *_: ('panne', None))['etat'], 'outillage')

    def test_regle_attendue_jamais_verifiee(self):
        """Un générateur qui ne vérifie plus sa règle ne rend pas « corrigé ? », ni une nuit sans reproche."""
        suite = {**self.SUITE, 'generateurs': [{**self.SUITE['generateurs'][0], 'regles': ['R1']}]}
        r = self.play(lambda *_: ('fait', {'cas': 1, 'regles': {}}), suite)
        self.assertEqual((r['etat'], r['muettes'], r['disparus']), ('partiel', ['g R1'], []))

    def test_arret_demande_arrete_les_tirs_en_cours(self):
        """Sans cela, la nuit arrêtée attend la fin des tests, ou laisse leurs conteneurs derrière elle."""
        codes = []

        def shoot(depot, out, g, shot, variables, deadline, running):
            codes.append(rejeu.launch([sys.executable, '-c', 'import time; time.sleep(40)'], out, out / shot, 60, None, running))
            return 'panne', None

        def stop(job):
            time.sleep(1)  # les deux tirs sont lancés
            raise SystemExit(143)
        started = time.monotonic()
        with self.assertRaises(SystemExit), patch.object(rejeu.concurrent.futures.Future, 'result', stop):
            self.play(shoot)
        self.assertLess(time.monotonic() - started, 15)
        self.assertEqual(len(codes), 2)
        self.assertNotIn(0, codes)

    def test_resultat_illisible_est_une_panne_de_ce_tir(self):
        def launch(args, cwd, log, timeout, env, running):
            (Path(env['EPREUVE_SORTIE']) / 'g-1.json').write_text('{"cas": 1', encoding='utf-8')
            return 0
        with tempfile.TemporaryDirectory() as d, patch.object(rejeu, 'launch', launch):
            self.assertEqual(rejeu.shoot(Path(d), Path(d), self.SUITE['generateurs'][0], 'fixe', {}, time.monotonic() + 60, set()),
                             ('panne', None))

    def test_temoins_d_un_motif_trop_large_ou_mort(self):
        """Revue de task-645 : « tout ce qui contient lu » cachait un déplacement mal tracé, et un motif ne visait plus rien."""
        def witness(kind, finding):
            return {**self.SUITE, 'temoins': [{'generateur': 'g', 'regle': 'R1', 'genre': kind, 'constat': finding}]}
        for kind, finding, expected in (('perdu : voisin', None, 'aucun constat attendu, E1 trouvé'), ('égaré', 'E1', 'E1 attendu, aucun trouvé')):
            with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(rejeu.ReplayError, expected):
                rejeu.load(self.folder(d, witness(kind, finding)), Path(d))
        with tempfile.TemporaryDirectory() as d:
            rejeu.load(self.folder(d, witness('perdu : a', 'E1')), Path(d))

    def test_un_ecart_connu_porte_la_regle_de_son_constat(self):
        finding = '### E1 — perdu\n- **Règle** : R2\n'
        with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(rejeu.ReplayError, 'E1 porte sur R2'):
            rejeu.load(self.folder(d, self.SUITE, finding), Path(d))
        noted = {**self.SUITE, 'connus': [{**self.SUITE['connus'][0], 'note': 'même cause, autre règle'}]}
        with tempfile.TemporaryDirectory() as d:
            rejeu.load(self.folder(d, noted, finding), Path(d))
        unknown = {**self.SUITE, 'connus': [{**self.SUITE['connus'][0], 'regle': 'R9'}]}
        with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(rejeu.ReplayError, 'règle inconnue'):
            rejeu.load(self.folder(d, unknown), Path(d))

    def test_disparu_des_cas_fixes_seulement(self):
        self.assertEqual(self.compare([], ['perdu : a'])['disparus'][0]['constat'], 'E1')
        self.assertEqual(self.compare(['perdu : a'], [])['disparus'], [])

    def test_motif_litteral_hors_etoile(self):
        self.assertTrue(rejeu.matches('a (b) [c] *', 'a (b) [c] d'))
        self.assertFalse(rejeu.matches('a.c', 'abc'))

    def test_graines_neuves_tirees_de_la_date(self):
        a, b = rejeu.fresh_start('2027-01-02'), rejeu.fresh_start('2027-01-03')
        self.assertEqual(b - a, rejeu.PAR_JOUR)
        self.assertLess(rejeu.fresh_start('2050-12-31') + rejeu.PAR_JOUR, 2 ** 31)

    def folder(self, d, suite, finding='### E1 — perdu\n- **Règle** : R1\n'):
        depot = Path(d) / 'api'
        (depot / 'tests').mkdir(parents=True)
        (depot / rejeu.MANIFEST).write_text(json.dumps(suite), encoding='utf-8')
        campaign = Path(d) / rejeu.CAMPAGNES / 'c'
        campaign.mkdir(parents=True)
        (campaign / 'regles.md').write_text(RULES, encoding='utf-8')
        (campaign / 'rapport.md').write_text(finding, encoding='utf-8')
        return depot

    def test_chaque_genre_declare_renvoie_a_un_constat(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(rejeu.load(self.folder(d, self.SUITE), Path(d)), self.SUITE)
        with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(rejeu.ReplayError, 'constat E1 introuvable'):
            rejeu.load(self.folder(d, self.SUITE, '### E2 — autre\n'), Path(d))
        star = {**self.SUITE, 'connus': [{**self.SUITE['connus'][0], 'genre': '*'}]}
        with tempfile.TemporaryDirectory() as d, self.assertRaisesRegex(rejeu.ReplayError, 'cacherait tout'):
            rejeu.load(self.folder(d, star), Path(d))
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(rejeu.replay(Path(d), Path(d), Path(d) / 'o', '2027-01-02'), {'etat': 'absente'})

    def test_borne_atteinte_dit_ce_qui_n_a_pas_ete_joue(self):
        def shoot(depot, out, g, shot, *_):
            return ('fait', {'cas': 10, 'regles': {}}) if shot == 'fixe' else ('non joué', None)
        suite = {**self.SUITE, 'connus': []}
        with tempfile.TemporaryDirectory() as d, patch.object(rejeu, 'build'), patch.object(rejeu, 'shoot', shoot):
            r = rejeu.replay(self.folder(d, suite), Path(d), Path(d) / 'o', '2027-01-02')
        self.assertEqual((r['etat'], r['non_joues']), ('partiel', ['g (neuf)']))
        self.assertIn('Non joués, borne de durée atteinte : g (neuf)', '\n'.join(rejeu.render(r)))

    def test_telegram_ne_porte_que_des_compteurs(self):
        r = self.compare(['secret du patient']) | {'etat': 'ecarts', 'non_joues': [], 'pannes': []}
        self.assertEqual(rejeu.counters(r), 'épreuves : 1 écart(s) nouveau(x), 0 connus, 1 à retirer')
        self.assertNotIn('secret', rejeu.counters(r))

    def test_exemple_sensible_non_publie(self):
        self.assertIn('non publié', rejeu.safe('dr@chu.mssante.fr'))


if __name__ == '__main__':
    unittest.main()
