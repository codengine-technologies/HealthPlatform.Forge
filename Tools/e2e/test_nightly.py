"""Tests de Tools/e2e/nightly.py — e2e de nuit (task-527).

    python -m unittest Tools/e2e/test_nightly.py

Le verrou et les comptes rendus sont éprouvés sur des dépôts git temporaires (un « origin » nu et deux couloirs).
"""
from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path, PurePosixPath

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / name) for name in ('e2e', 'epreuve', 'mutation')]
import nightly  # noqa: E402

ENV = {'GIT_AUTHOR_NAME': 't', 'GIT_AUTHOR_EMAIL': 't@t', 'GIT_COMMITTER_NAME': 't', 'GIT_COMMITTER_EMAIL': 't@t'}
os.environ.update(ENV)


def sh(cwd: Path, *args: str) -> str:
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def control_plane(base: Path) -> tuple[Path, Path, Path]:
    """Un origin nu et deux clones du plan de contrôle (couloirs A et B), sur develop."""
    origin = base / 'origin.git'
    sh(base, 'git', 'init', '-q', '--bare', '-b', 'develop', str(origin))
    seed = base / 'seed'
    sh(base, 'git', 'clone', '-q', str(origin), str(seed))
    (seed / 'tasks').mkdir()
    (seed / 'tasks' / 'todo-task-1_x.md').write_text('# t\n\n**Repos**: api-mail\n', encoding='utf-8')
    sh(seed, 'git', 'checkout', '-q', '-b', 'develop')
    sh(seed, 'git', 'add', '-A')
    sh(seed, 'git', 'commit', '-q', '-m', 'init')
    sh(seed, 'git', 'push', '-q', 'origin', 'develop')
    clones = []
    for name in ('A', 'B'):
        sh(base, 'git', 'clone', '-q', '-b', 'develop', str(origin), str(base / name))
        clones.append(base / name)
    return origin, clones[0], clones[1]


def night(date: str, verdict: str | None, red=(), state='fini') -> dict:
    meta = {'date': date, 'lane': 'forge-1', 'state': state, 'red': list(red)}
    if verdict:
        meta['verdict'] = verdict
    return meta


def playwright(*tests: tuple[str, str, list[str]]) -> dict:
    """Un rapport Playwright minimal : (identifiant, statut, tags supplémentaires)."""
    specs = [{'title': f'parcours {sid}', 'tags': [sid, *extra], 'tests': [{'status': status, 'results': []}]}
             for sid, status, extra in tests]
    return {'suites': [{'title': 'f', 'specs': [], 'suites': [{'title': 's', 'specs': specs}]}]}


class BusyTests(unittest.TestCase):
    """Règle 2 : les quatre cas qui font sauter la nuit (le verrou est éprouvé plus bas)."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        _, self.a, _ = control_plane(self.base)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def free(self, **over):
        probes = {'tasks': None, 'ports': [], 'containers': [], 'processes': []}
        probes.update(over)
        return nightly.busy_reasons(self.a, 'forge-1', **probes)

    def test_vm_libre(self) -> None:
        self.assertEqual(self.free(), [])

    def test_task_du_couloir_en_cours_locale(self) -> None:
        (self.a / 'tasks' / 'wip-task-7_y.md').write_text('# t\n**Repos**: api-mail\n**Couloir**: forge-1\n',
                                                          encoding='utf-8')
        self.assertEqual([c for c, _ in self.free()], ['task'])

    def test_task_du_couloir_en_cours_sur_origin(self) -> None:
        b = self.base / 'B'
        (b / 'tasks' / 'review-task-8_z.md').write_text('**Couloir**: forge-1\r\n', encoding='utf-8')
        sh(b, 'git', 'add', '-A')
        sh(b, 'git', 'commit', '-q', '-m', 'claim')
        sh(b, 'git', 'push', '-q', 'origin', 'develop')
        sh(self.a, 'git', 'fetch', '-q', 'origin', 'develop')
        self.assertEqual(nightly.lane_tasks(self.a, 'forge-1'), ['task-8'])

    def test_task_d_un_autre_couloir_ne_bloque_pas(self) -> None:
        (self.a / 'tasks' / 'wip-task-7_y.md').write_text('**Couloir**: forge-10\n', encoding='utf-8')
        (self.a / 'tasks' / 'done-task-6_y.md').write_text('**Couloir**: forge-1\n', encoding='utf-8')
        self.assertEqual(self.free(), [])

    def test_port_pris(self) -> None:
        self.assertEqual([c for c, _ in self.free(ports=[5052])], ['port'])

    def test_montage_docker(self) -> None:
        self.assertEqual([c for c, _ in self.free(containers=['postgres-pgvector', 'e2e-dovecot-abcd'])], ['docker'])

    def test_conteneurs_hors_montage_ne_bloquent_pas(self) -> None:
        self.assertEqual(self.free(containers=['postgres-pgvector', 'mss-mail-redis-x', 'seq']), [])

    def test_orchestrateur_vivant(self) -> None:
        self.assertEqual([c for c, _ in self.free(processes=['123 node e2e/headless/run.mjs'])], ['docker'])

    def test_busy_cli_libre_puis_occupee(self) -> None:
        with patch.object(nightly, 'git'), patch.object(nightly, 'busy_reasons', return_value=[]):
            self.assertEqual(nightly.cmd_busy(self.a, 'forge-1'), 0)
        with patch.object(nightly, 'git'), patch.object(nightly, 'busy_reasons', return_value=[('port', 'port pris')]):
            self.assertEqual(nightly.cmd_busy(self.a, 'forge-1'), 1)

    def test_port_reellement_ecoute(self) -> None:
        import socket
        with socket.socket() as server:
            server.bind(('127.0.0.1', 0))
            server.listen(1)
            self.assertTrue(nightly.port_taken(server.getsockname()[1]))


class LockTests(unittest.TestCase):
    """Règle 1 : une nuit, une VM — le premier push du verrou gagne, sans toucher l'arbre de travail."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.origin, self.a, self.b = control_plane(self.base)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_premier_gagne_second_saute(self) -> None:
        self.assertEqual(nightly.claim_night(self.a, '2026-12-14', 'forge-1'), (True, 'forge-1'))
        self.assertEqual(nightly.claim_night(self.b, '2026-12-14', 'forge-2'), (False, 'forge-1'))

    def test_verrou_deja_a_moi(self) -> None:
        nightly.claim_night(self.a, '2026-12-14', 'forge-1')
        self.assertEqual(nightly.claim_night(self.a, '2026-12-14', 'forge-1'), (True, 'forge-1'))

    def test_nuits_differentes_independantes(self) -> None:
        nightly.claim_night(self.a, '2026-12-14', 'forge-1')
        self.assertEqual(nightly.claim_night(self.b, '2026-12-15', 'forge-2'), (True, 'forge-2'))

    def test_deux_vm_en_meme_temps_un_seul_gagnant(self) -> None:
        for day in range(1, 5):
            date = f'2026-12-0{day}'
            results = {}

            def go(root, lane):
                results[lane] = nightly.claim_night(root, date, lane)[0]
            threads = [threading.Thread(target=go, args=(self.a, 'forge-1')),
                       threading.Thread(target=go, args=(self.b, 'forge-2'))]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            self.assertEqual(sorted(results.values()), [False, True], date)

    def test_arbre_de_travail_index_et_branche_intacts(self) -> None:
        (self.a / 'brouillon.txt').write_text('travail local\n', encoding='utf-8')
        # origin a avancé depuis le dernier pull du couloir A : sa tête n'est pas celle de A.
        (self.b / 'y.txt').write_text('y', encoding='utf-8')
        sh(self.b, 'git', 'add', 'y.txt')
        sh(self.b, 'git', 'commit', '-q', '-m', 'y')
        sh(self.b, 'git', 'push', '-q', 'origin', 'develop')
        before = (sh(self.a, 'git', 'status', '--porcelain'), sh(self.a, 'git', 'rev-parse', 'HEAD'),
                  sh(self.a, 'git', 'branch', '--show-current'))
        nightly.claim_night(self.a, '2026-12-14', 'forge-1')
        after = (sh(self.a, 'git', 'status', '--porcelain'), sh(self.a, 'git', 'rev-parse', 'HEAD'),
                 sh(self.a, 'git', 'branch', '--show-current'))
        self.assertEqual(before, after)
        self.assertIn('en-cours', sh(self.a, 'git', 'show', 'origin/develop:metrics/e2e-nuit/2026-12-14.md'))

    def test_push_retente_apres_un_autre_couloir(self) -> None:
        # B pousse un commit sans rapport entre-temps : A publie quand même, par-dessus.
        (self.b / 'x.txt').write_text('x', encoding='utf-8')
        sh(self.b, 'git', 'add', 'x.txt')
        sh(self.b, 'git', 'commit', '-q', '-m', 'x')
        sh(self.b, 'git', 'push', '-q', 'origin', 'develop')
        self.assertEqual(nightly.commit_file(self.a, 'metrics/e2e-nuit/a.md', 'a\n', 'm'), 'pushed')
        files = sh(self.a, 'git', 'ls-tree', '-r', '--name-only', 'origin/develop')
        self.assertIn('x.txt', files)
        self.assertIn('metrics/e2e-nuit/a.md', files)

    def test_publication_compte_rendu_et_mesures_en_un_commit_sans_salir_le_couloir(self) -> None:
        nightly.commit_file(self.b, 'metrics/timings.jsonl', '{"n":1}\n', 'journal existant')
        n = nightly.Night(self.a, self.base / 'nuit' / 'ws', '2026-12-14', 'forge-1', {}, push=True)
        n.out.mkdir(parents=True)
        n.journal().parent.mkdir(parents=True)
        n.journal().write_text('{"task":"e2e-nuit-2026-12-14"}\n', encoding='utf-8')
        before = sh(self.a, 'git', 'status', '--porcelain'), sh(self.a, 'git', 'rev-parse', 'HEAD')
        rel = n.publish('<!-- e2e-nuit {} -->\n# x\n')
        self.assertEqual(rel, 'metrics/e2e-nuit/2026-12-14.md')
        self.assertEqual((sh(self.a, 'git', 'status', '--porcelain'), sh(self.a, 'git', 'rev-parse', 'HEAD')), before)
        self.assertEqual(sh(self.a, 'git', 'show', 'origin/develop:metrics/timings.jsonl').splitlines(),
                         ['{"n":1}', '{"task":"e2e-nuit-2026-12-14"}'])
        self.assertEqual(sh(self.a, 'git', 'show', '--stat', '--format=', 'origin/develop').count('|'), 2)
        self.assertFalse(n.journal().exists())  # publié, donc retiré : jamais publié deux fois

    def test_essai_publie_sous_essai(self) -> None:
        n = nightly.Night(self.a, self.base / 'nuit' / 'ws', '2026-12-14', 'forge-3',
                          {'client-mobile': 'origin/essai/x'}, push=True)
        n.out.mkdir(parents=True)
        self.assertEqual(n.publish('<!-- e2e-nuit {} -->\n'), 'metrics/e2e-nuit/essai/2026-12-14-forge-3.md')

    def test_comptes_rendus_lus_sur_origin_hors_essais(self) -> None:
        meta = {'date': '2026-12-14', 'lane': 'forge-1', 'state': 'fini', 'verdict': 'rouge', 'red': ['E2E-X-001']}
        text = f'<!-- e2e-nuit {json.dumps(meta)} -->\n# x\n'
        nightly.commit_file(self.a, 'metrics/e2e-nuit/2026-12-14.md', text, 'm')
        nightly.commit_file(self.a, 'metrics/e2e-nuit/essai/2026-12-15-forge-1.md', text.replace('14', '15'), 'm')
        sh(self.b, 'git', 'fetch', '-q', 'origin', 'develop')  # comme la CLI, avant toute lecture
        nights = nightly.night_reports(self.b)
        self.assertEqual([(n['date'], n['verdict']) for n in nights], [('2026-12-14', 'rouge')])


class VerdictTests(unittest.TestCase):
    """Règle 7 : vert, rouge, outillage."""

    def test_vert(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 0, 'angular': 0}, 0, []), 'vert')

    def test_test_rouge(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 1, 'angular': 0}, 1, ['E2E-MAIL-001']), 'rouge')

    def test_ecart_de_parite_seul(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 1, 'angular': 0}, 1, []), 'rouge')

    def test_voie_en_code_2(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 0, 'angular': 2}, None, []), 'outillage')

    def test_porte_muette(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 0, 'angular': 0}, None, []), 'outillage')

    def test_rouge_rapporte_prime_sur_l_outillage(self) -> None:
        self.assertEqual(nightly.classify({'mobile': 1, 'angular': 2}, None, ['E2E-MAIL-001']), 'rouge')

    def test_verdict_d_une_voie(self) -> None:
        self.assertEqual(nightly.lane_verdict({'exitCode': 1}), 1)
        self.assertEqual(nightly.lane_verdict({'exitCode': 0}), 0)
        self.assertEqual(nightly.lane_verdict({}), 2)  # summary absent : jamais vert

    def test_nuit_ignore_le_filtre_de_la_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2026-12-14', 'forge-1', {}, push=False)
            with patch.dict(os.environ, {'E2E_SCOPE': 'socle'}), patch.object(subprocess, 'run') as run:
                n.measure('client-mobile', 'e2e', 'mobile', n.ws, ['npm', 'run', 'e2e:headless'])
                self.assertFalse('E2E_SCOPE' in run.call_args.kwargs['env'])

    def test_voies_l_une_apres_l_autre_code_2_rejoue_une_fois(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2026-12-14', 'forge-1', {}, push=False)
            n.out.mkdir(parents=True)
            played, outcomes = [], {'mobile': [2, 0], 'angular': [1]}

            def measure(repo, kind, label, cwd, command, env=None):
                played.append(label)
                spec = nightly.LANES[label]
                summary = n.ws / spec['summary']
                summary.parent.mkdir(parents=True, exist_ok=True)
                code = outcomes[label].pop(0)
                summary.write_text(json.dumps({'exitCode': code, 'phases': {'suite': 1000}}), encoding='utf-8')
                return code
            n.measure = measure
            codes, phases = n.play()
            self.assertEqual(played, ['mobile', 'mobile', 'angular'])  # jamais ensemble, mobile rejouée une fois
            self.assertEqual(codes, {'mobile': 0, 'angular': 1})
            self.assertEqual(phases, {'mobile.suite': 1000, 'angular.suite': 1000})

    def test_lecture_du_rapport(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'r.json'
            path.write_text(json.dumps(playwright(
                ('E2E-INBOX-001', 'expected', []), ('E2E-MAIL-001', 'unexpected', []),
                ('E2E-MAIL-002', 'flaky', []), ('E2E-COMPOSE-002', 'unexpected', ['quarantaine']))), encoding='utf-8')
            self.assertEqual(nightly.read_report(path), {'red': ['E2E-MAIL-001'], 'flaky': ['E2E-MAIL-002'],
                                                         'quarantine': ['E2E-COMPOSE-002']})


class MergeRuleTests(unittest.TestCase):
    """Règle 8 : la dernière nuit complète rouge bloque /merge, sauf la PR qui la corrige."""

    def test_aucune_nuit(self) -> None:
        self.assertEqual(nightly.merge_verdict([], None)[0], 0)

    def test_nuit_verte(self) -> None:
        self.assertEqual(nightly.merge_verdict([night('2026-12-14', 'vert')], None)[0], 0)

    def test_nuit_rouge_refuse_et_nomme_les_rouges(self) -> None:
        code, msg = nightly.merge_verdict([night('2026-12-14', 'rouge', ['E2E-MAIL-001'])], '# t\n')
        self.assertEqual(code, 1)
        self.assertIn('E2E-MAIL-001', msg)
        self.assertIn('2026-12-14', msg)

    def test_pr_corrective_passe(self) -> None:
        text = '# t\n**Repos**: api-mail\n**Corrige la nuit**: 2026-12-14\n'
        self.assertEqual(nightly.merge_verdict([night('2026-12-14', 'rouge', ['E2E-MAIL-001'])], text)[0], 0)

    def test_pr_corrective_d_une_nuit_plus_ancienne_de_la_serie_passe(self) -> None:
        nights = [night('2026-12-13', 'vert'), night('2026-12-14', 'rouge'), night('2026-12-15', 'rouge')]
        self.assertEqual(nightly.merge_verdict(nights, '**Corrige la nuit**: 2026-12-14\n')[0], 0)

    def test_champ_d_une_serie_rouge_close_ne_passe_pas(self) -> None:
        nights = [night('2026-12-10', 'rouge'), night('2026-12-11', 'vert'), night('2026-12-14', 'rouge')]
        self.assertEqual(nightly.merge_verdict(nights, '**Corrige la nuit**: 2026-12-10\n')[0], 1)

    def test_nuit_outillage_signalee_sans_refus(self) -> None:
        code, msg = nightly.merge_verdict([night('2026-12-14', 'vert'), night('2026-12-15', 'outillage')], None)
        self.assertEqual(code, 0)
        self.assertIn('outillage', msg)

    def test_outillage_ne_leve_pas_un_blocage(self) -> None:
        nights = [night('2026-12-14', 'rouge'), night('2026-12-15', 'outillage')]
        self.assertEqual(nightly.merge_verdict(nights, None)[0], 1)

    def test_nuit_en_cours_ignoree(self) -> None:
        nights = [night('2026-12-14', 'rouge'), night('2026-12-15', None, state='en-cours')]
        self.assertEqual(nightly.merge_verdict(nights, None)[0], 1)

    def test_nuit_verte_suivante_leve_le_blocage(self) -> None:
        nights = [night('2026-12-14', 'rouge'), night('2026-12-15', 'vert')]
        self.assertEqual(nightly.merge_verdict(nights, None)[0], 0)


    def test_essai_sur_comptes_rendus_donnes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            red = Path(tmp) / '2026-12-14-forge-3.md'
            red.write_text('<!-- e2e-nuit ' + json.dumps(night('2026-12-14', 'rouge', red=['E2E-MAIL-003'])) + ' -->\n# x\n',
                           encoding='utf-8')
            nights = nightly.reports_from([red])
            self.assertEqual(nightly.merge_verdict(nights, '# t\n')[0], 1)
            self.assertEqual(nightly.merge_verdict(nights, '**Corrige la nuit**: 2026-12-14\n')[0], 0)
            self.assertEqual(nightly.merge_verdict(nightly.reports_from([]), '# t\n')[0], 0)


class ReportTests(unittest.TestCase):
    """Règle 6 : un compte rendu court — verdict, SHA, identifiants, commits en cause."""

    META = {'date': '2026-12-14', 'lane': 'forge-2', 'state': 'fini', 'verdict': 'rouge', 'essai': False,
            'duration_min': 21, 'lanes': {'mobile': 1, 'angular': 0}, 'gate': 1, 'since': '2026-12-13',
            'shas': {'api-mail': {'ref': 'origin/develop', 'sha': 'a' * 40}}, 'red': ['E2E-MAIL-001'],
            'flaky': [], 'quarantine': ['E2E-COMPOSE-002']}

    def test_rouge_nomme_scenarios_et_commits(self) -> None:
        commits = {'api-mail': ['abc1234 feat(mail): x']}
        text = nightly.render(self.META, '', commits, {'suite': 600000})
        self.assertTrue(text.startswith('<!-- e2e-nuit {'))
        self.assertEqual(nightly.meta_of(text)['verdict'], 'rouge')
        for expected in ('E2E-MAIL-001', 'E2E-COMPOSE-002', 'aaaaaaaaaaaa', 'abc1234 feat(mail): x', '2026-12-13'):
            self.assertIn(expected, text)
        msg = nightly.message(self.META, '', 'https://x/y.md', commits)
        self.assertTrue(msg.startswith('🛑'))
        self.assertIn('E2E-MAIL-001', msg)
        self.assertIn('api-mail 1', msg)

    def test_essai_rouge_nomme_les_commits_de_la_branche(self) -> None:
        meta = {**self.META, 'essai': True, 'red': ['E2E-MAIL-003']}
        commits = {'client-mobile': ['09ea159 essai(task-527): casse le unflag']}
        text = nightly.render(meta, '', commits, {})
        self.assertIn('Commits en cause', text)
        self.assertIn('09ea159', text)
        msg = nightly.message(meta, '', 'u', commits)
        self.assertIn('E2E-MAIL-003', msg)
        self.assertIn('09ea159', msg)
        self.assertNotIn('/merge bloqué', msg)

    def test_documentation_constatee_sans_changer_le_verdict(self) -> None:
        vert = {**self.META, 'verdict': 'vert', 'red': [], 'help': {'perimees': 2, 'couverts': 9, 'ecartes': 1, 'manquants': 40}}
        text = nightly.render(vert, '', {}, {})
        self.assertIn('2 contenu(s) périmé(s), 40 manque(s)', text)
        self.assertEqual(nightly.merge_verdict([nightly.meta_of(text)], None)[0], 0)
        self.assertIn('non mesurée', nightly.render({**vert, 'help': None}, '', {}, {}))

    def test_documentation_illisible_ne_casse_pas_la_nuit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(nightly.help_state(nightly.ROOT, Path(tmp), {'api-mail': {'sha': 'a' * 40}}))

    def test_vert_et_outillage(self) -> None:
        vert = {**self.META, 'verdict': 'vert', 'red': []}
        self.assertTrue(nightly.message(vert, '', 'u', {}).startswith('✅'))
        out = {**self.META, 'verdict': 'outillage', 'red': []}
        self.assertIn('non bloquant', nightly.message(out, 'npm ci en échec', 'u', {}))
        self.assertIn('pas une régression', nightly.render(out, 'npm ci en échec', {}, {}))

    def test_date_de_nuit_a_l_heure_de_paris(self) -> None:
        paris = datetime.timezone(datetime.timedelta(hours=1))
        self.assertEqual(nightly.night_date(datetime.datetime(2026, 12, 14, 0, 5, tzinfo=paris)), '2026-12-14')

    def test_refs_interdites_et_inconnues(self) -> None:
        for bad in (['client-angular=next'], ['client-angular=origin/master'], ['inconnu=develop'], ['api-mail=']):
            with self.assertRaises(nightly.NightError, msg=bad):
                nightly.parse_refs(bad)
        self.assertEqual(nightly.parse_refs(['api-mail=essai/x']), {'api-mail': 'origin/essai/x'})


class EpreuvesTests(unittest.TestCase):
    """task-645, règle 13 : les épreuves sont un constat, jamais le verdict e2e."""
    ECART = {'etat': 'ecarts', 'connus': 4, 'disparus': [], 'muettes': [], 'non_joues': [], 'pannes': [], 'depart_neuf': 1_036_600_000, 'minutes': 9,
             'tirs': [{'generateur': 'fils', 'tir': 'fixe', 'cas': 19, 'verifications': 200}],
             'nouveaux': [{'generateur': 'fils', 'campagne': 'c', 'regle': 'R2', 'genre': 'nombre faux', 'nombre': 3, 'tirs': ['fixe'],
                           'graine': 10000004, 'exemple': 'objet du message', 'nature': 'constat', 'simultane': False}]}

    def night(self, tmp: Path, replay, publish=None) -> tuple[int, dict, str, str]:
        """Une nuit verte entière, outils simulés, avec ces épreuves."""
        n = nightly.Night(tmp, tmp / 'ws', '2027-01-02', 'forge-1', {}, push=False)
        self.reports = reports = []
        self.sent = []

        def notify(args, **kwargs):
            self.sent.append(args[-1])
        with patch.object(n, 'prepare', return_value={'api-mail': {'ref': 'origin/develop', 'sha': 'a' * 40}}), \
                patch.object(n, 'measure', return_value=0), patch.object(n, 'step'), patch.object(n, 'set_aside'), \
                patch.object(n, 'restore'), patch.object(n, 'play', return_value=({'mobile': 0, 'angular': 0}, {})), \
                patch.object(n, 'gate', return_value=0), patch.object(nightly, 'help_state', return_value=None), \
                patch.object(n, 'commits_since', return_value=('2027-01-01', {'api-mail': ['abc fix: x']})), \
                patch.object(n, 'publish', side_effect=publish or (lambda text: reports.append(text) or 'r.md')), \
                patch.object(n, 'url', return_value='u'), patch.object(nightly.subprocess, 'run', side_effect=notify), \
                patch('mutation.stop_on_signal'), patch('rejeu.replay', side_effect=replay), \
                contextlib.redirect_stdout(io.StringIO()):  # l'émoji du message casse une console cp1252
            code = n.run()
        return code, nightly.meta_of(reports[-1]), reports[-1], self.sent[-1]

    def test_verdict_e2e_publie_et_annonce_avant_les_epreuves(self) -> None:
        """Revue de task-645, B1 : un arrêt pendant les épreuves perdait le compte rendu, donc une nuit rouge."""
        for stop in (SystemExit(143), KeyboardInterrupt()):
            with tempfile.TemporaryDirectory() as tmp, self.assertRaises(type(stop)):
                self.night(Path(tmp), stop)
            meta = nightly.meta_of(self.reports[0])
            self.assertEqual((meta['verdict'], meta['epreuves']['etat'], len(self.sent)), ('vert', 'en cours', 1))
            self.assertEqual(nightly.merge_verdict([meta], None)[0], 0)

    def test_seconde_publication_en_echec_garde_le_code_de_la_nuit(self) -> None:
        def publish(text):
            self.reports.append(text)
            if len(self.reports) == 2:
                raise nightly.NightError('push refusé')
            return 'r.md'
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.night(Path(tmp), lambda *a, **k: self.ECART, publish)[0], 0)

    def test_rien_de_neuf_un_seul_message(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.night(Path(tmp), lambda *a, **k: {**self.ECART, 'etat': 'ok', 'nouveaux': []})
        self.assertEqual(len(self.sent), 1)

    def test_module_d_epreuves_casse_sans_effet(self) -> None:
        """Revue de task-645, B4 : `import rejeu` en tête de nightly.py arrêtait aussi `merge-check`."""
        self.assertNotIn('rejeu', vars(nightly))
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, {'rejeu': None}):
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2027-01-02', 'forge-1', {}, push=False)
            state, section = n.epreuves({'api-mail': {}})
        self.assertEqual(state['etat'], 'outillage')
        self.assertIn('ModuleNotFoundError', '\n'.join(section))

    def test_preparation_en_echec_ne_rejoue_pas_le_clone_de_la_veille(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch('rejeu.replay', side_effect=AssertionError('joué')):
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2027-01-02', 'forge-1', {}, push=False)
            self.assertEqual(n.epreuves({})[0]['compteurs'], 'épreuves : non jouées')

    def test_ecart_dans_sa_section_sans_changer_verdict_ni_merge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code, meta, text, telegram = self.night(Path(tmp), lambda *a, **k: self.ECART)
        self.assertEqual((code, meta['verdict'], meta['epreuves']['etat']), (0, 'vert', 'ecarts'))
        self.assertEqual(nightly.merge_verdict([meta], None)[0], 0)
        for expected in ('## Épreuves', 'R2, nombre faux', '10000004', 'objet du message', 'abc fix: x', '2027-01-01'):
            self.assertIn(expected, text)
        self.assertIn('épreuves : 1 écart(s) nouveau(x), 4 connus', telegram)
        self.assertNotIn('objet du message', telegram)
        self.assertNotIn('nombre faux', telegram)

    def test_panne_d_une_epreuve_sans_effet_sur_le_verdict(self) -> None:
        def broken(*args, **kwargs):
            raise RuntimeError('docker arrêté')
        with tempfile.TemporaryDirectory() as tmp:
            code, meta, text, telegram = self.night(Path(tmp), broken)
        self.assertEqual((code, meta['verdict'], meta['epreuves']['etat']), (0, 'vert', 'outillage'))
        self.assertIn('docker arrêté', text)
        self.assertIn('épreuves : outillage', telegram)

    def test_borne_et_genre_disparu_dits_au_compte_rendu(self) -> None:
        result = {**self.ECART, 'etat': 'partiel', 'nouveaux': [], 'non_joues': ['pannes (neuf)'],
                  'disparus': [{'generateur': 'fils', 'regle': 'R1', 'genre': 'perdu', 'constat': 'E3'}]}
        with tempfile.TemporaryDirectory() as tmp:
            code, _, text, telegram = self.night(Path(tmp), lambda *a, **k: result)
        self.assertEqual(code, 0)
        self.assertIn('borne de durée atteinte : pannes (neuf)', text)
        self.assertIn('Corrigé ?', text)
        self.assertIn('E3', text)
        self.assertIn('1 à retirer', telegram)


class PrepareTests(unittest.TestCase):
    """Règle 3 : la nuit joue dans ses propres clones ; les clones de travail du couloir restent intacts."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.root = self.base / 'ws'
        self.saved = (nightly.REFERENCE, nightly.SHARED)
        nightly.REFERENCE = {'api-mail': ('Api/Mail', 'develop'), 'client-angular': ('Client/Angular', 'integ')}
        nightly.SHARED = ['.env']
        for repo, (path, branch) in nightly.REFERENCE.items():
            origin = self.base / f'{repo}.git'
            sh(self.base, 'git', 'init', '-q', '--bare', '-b', branch, str(origin))
            work = self.root / path
            sh(self.base, 'git', 'clone', '-q', str(origin), str(work))
            sh(work, 'git', 'checkout', '-q', '-b', branch)
            (work / 'f.txt').write_text(repo, encoding='utf-8')
            sh(work, 'git', 'add', 'f.txt')
            sh(work, 'git', 'commit', '-q', '-m', 'init')
            sh(work, 'git', 'push', '-q', 'origin', branch)
            sh(work, 'git', 'checkout', '-q', '-b', 'feat/task-9-travail')  # le couloir travaille ailleurs
            (work / 'f.txt').write_text('en cours', encoding='utf-8')
            (work / 'g.txt').write_text('non suivi', encoding='utf-8')
        (self.root / '.env').write_text('K=V\n', encoding='utf-8')

    def tearDown(self) -> None:
        nightly.REFERENCE, nightly.SHARED = self.saved
        self.tmp.cleanup()

    def state(self) -> list:
        return [(sh(self.root / p, 'git', 'status', '--porcelain'), sh(self.root / p, 'git', 'branch', '--show-current'),
                 sh(self.root / p, 'git', 'rev-parse', 'HEAD')) for p, _ in nightly.REFERENCE.values()]

    def test_clones_dedies_sur_la_reference(self) -> None:
        before = self.state()
        n = nightly.Night(self.root, self.base / 'nuit' / 'ws', '2026-12-14', 'forge-1', {}, push=False)
        shas = n.prepare()
        self.assertEqual(self.state(), before)
        for repo, (path, branch) in nightly.REFERENCE.items():
            dest = self.base / 'nuit' / 'ws' / path
            self.assertEqual(shas[repo]['sha'], sh(self.root / path, 'git', 'rev-parse', f'origin/{branch}'))
            self.assertEqual(sh(dest, 'git', 'branch', '--show-current'), '')  # HEAD détachée
            self.assertEqual((dest / 'f.txt').read_text(encoding='utf-8'), repo)
        self.assertEqual((self.base / 'nuit' / 'ws' / '.env').read_text(encoding='utf-8'), 'K=V\n')
        # Une seconde nuit réutilise les clones : même résultat, toujours sans toucher au couloir.
        n.prepare()
        self.assertEqual(self.state(), before)

    def test_reference_interdite_refusee_avant_tout_clone(self) -> None:
        n = nightly.Night(self.root, self.base / 'nuit' / 'ws', '2026-12-14', 'forge-1',
                          {'client-angular': 'origin/master'}, push=False)
        with self.assertRaises(nightly.NightError):
            n.prepare()


class PersistentContainerTests(unittest.TestCase):
    """Les conteneurs persistants du couloir libèrent leurs ports : retirés, volumes gardés, recréés par le couloir."""

    LANE = ['mss-mail-seq-08c25257', 'mss-mail-flagsmith-db-08c25257', 'mss-mail-prometheus-08c25257']

    def test_suffixe_d_aspire(self) -> None:
        # Valeurs relevées sur forge-1 : jeu du couloir et jeu du clone de nuit.
        self.assertEqual(nightly.aspire_suffix(
            PurePosixPath('/home/forge/HealthPlatform/Api/Mail/src/AppHost/mss.mail.AppHost.csproj')), '08c25257')
        self.assertEqual(nightly.aspire_suffix(
            PurePosixPath('/home/forge/e2e-nuit/ws/Api/Mail/src/AppHost/mss.mail.AppHost.csproj')), 'c9de1e0c')

    def test_tri_couloir_et_nuit(self) -> None:
        names = [*self.LANE, 'mss-mail-seq-c9de1e0c', 'e2e-dovecot-1', 'mss-mail-redis-abc', 'autre']
        self.assertEqual(nightly.persistent(names, 'c9de1e0c', mine=False),
                         ['mss-mail-flagsmith-db-08c25257', 'mss-mail-prometheus-08c25257', 'mss-mail-seq-08c25257'])
        self.assertEqual(nightly.persistent(names, 'c9de1e0c', mine=True), ['mss-mail-seq-c9de1e0c'])

    def fake(self, existing: list[str]):
        calls, state = [], {'all': list(existing)}

        def docker(*args: str):
            calls.append(args)
            if args[0] == 'ps':
                return '\n'.join(state['all'])
            if args[0] == 'rm':
                state['all'] = [n for n in state['all'] if n not in args[2:]]
            return ''
        return docker, calls, state

    def test_couloir_retire_volumes_gardes_puis_nuit_retiree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2026-12-14', 'forge-1', {}, push=False)
            own = nightly.aspire_suffix(Path(tmp) / 'ws' / nightly.APPHOST)
            n.docker, calls, state = self.fake([*self.LANE, 'mss-mail-redis-session'])
            self.assertEqual(sorted(n.set_aside()), sorted(self.LANE))
            self.assertEqual(state['all'], ['mss-mail-redis-session'])
            self.assertFalse([c for c in calls if c[0] in ('stop', 'start')])  # jamais arrêtés puis relancés
            self.assertFalse([c for c in calls if c[0] == 'rm' and '-v' in c])  # volumes gardés
            state['all'] += [f'mss-mail-seq-{own}', f'mss-mail-flagsmith-db-{own}']  # créés par le montage de la nuit
            n.restore()
            self.assertEqual(state['all'], ['mss-mail-redis-session'])

    def test_echec_du_retrait_arrete_la_nuit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2026-12-14', 'forge-1', {}, push=False)
            docker, _, _ = self.fake(self.LANE)
            n.docker = lambda *a: None if a[0] == 'rm' else docker(*a)
            with self.assertRaises(nightly.NightError):
                n.set_aside()

    def test_docker_absent_rien_a_mettre_de_cote(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            n = nightly.Night(Path(tmp), Path(tmp) / 'ws', '2026-12-14', 'forge-1', {}, push=False)
            n.docker = lambda *a: None
            self.assertEqual(n.set_aside(), [])
            n.restore()


if __name__ == '__main__':
    unittest.main()
