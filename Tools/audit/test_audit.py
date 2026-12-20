import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a  # noqa: E402

# Ce qui tourne sur la VM seulement : socket Unix, fcntl, run.sh, sonde /proc, packs git en lecture seule.
LINUX = unittest.skipUnless(sys.platform.startswith('linux'), 'VM Linux seulement')

SOURCE = '''namespace Mail;

public class DraftService
{
    public void Save(Draft draft)
    {
        if (draft == null) return;
        _cache.Set(draft.Id, draft);
        _repository.Save(draft);
    }
}
'''


def sh(cwd, *args):
    return subprocess.run(['git', '-C', str(cwd), *args], check=True, capture_output=True, text=True).stdout.strip()


def make_repo(tmp: Path, files: dict) -> tuple[Path, str]:
    repo = tmp / 'repo'
    repo.mkdir(parents=True)
    sh(repo, 'init', '-q', '-b', 'develop')
    sh(repo, 'config', 'user.email', 'forge@example.com')
    sh(repo, 'config', 'user.name', 'forge')
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding='utf-8')
    sh(repo, 'add', '-A')
    sh(repo, 'commit', '-q', '-m', 'init')
    return repo, sh(repo, 'rev-parse', 'HEAD')


def finding(fid='CODE-001', verdict='plausible', extract='if (draft == null) return;\n_cache.Set(draft.Id, draft);',
            site='src/DraftService.cs:7', proof='', contre='', repo='api-mail', gravite='majeur', known='non'):
    text = f'''### {fid} — Le brouillon part en cache avant la base

- **Dépôt** : {repo}
- **Site** : `{site}`
- **Gravité** : {gravite}
- **Verdict** : {verdict}
- **Déjà connu** : {known}

**Extrait** :

```csharp
{extract}
```

**Cause** : le cache est écrit avant la base.

**Effet pour le médecin** : un brouillon semble enregistré alors qu'il ne l'est pas.

**Prévention** : test d'intégration sur la reprise du brouillon.
'''
    if proof:
        text += '\n' + proof
    if contre:
        text += f'\n**Contre-vérification** : {contre}\n'
    return text


RED_PROOF = '''**Preuve** : test écrit dans le clone jetable.

```diff
+[Fact] public void Save_RepositoryFails_CacheNotWritten() { }
```

Commande : `dotnet test --filter Save_RepositoryFails`

```text
Failed Save_RepositoryFails_CacheNotWritten
Assert.Null() Failure
```
'''


def report(sha, *findings_, statut='à contre-vérifier', extra=''):
    meta = {'perimetre': 'envoi-brouillons', 'date': '2026-12-20', 'campagne': 'audit-2026-12-20-envoi-brouillons',
            'shas': {'api-mail': sha}, 'statut': statut}
    return (f'<!-- audit-code {json.dumps(meta, ensure_ascii=False)} -->\n# Campagne\n\n## Findings\n\n'
            + '\n'.join(findings_) + extra)


class PerimetreTests(unittest.TestCase):
    def test_reads_repos_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'x.md').write_text('# X\n\n**Dépôts**: api-mail, client-mobile\n', encoding='utf-8')
            self.assertEqual(a.read_perimetre('x', Path(tmp))['repos'], ['api-mail', 'client-mobile'])

    def test_refuses_unknown_repo_and_bad_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'x.md').write_text('**Dépôts**: devops\n', encoding='utf-8')
            with self.assertRaises(a.AuditError):
                a.read_perimetre('x', Path(tmp))
            with self.assertRaises(a.AuditError):
                a.read_perimetre('../x', Path(tmp))

    def test_first_campaign_perimetre_exists(self):
        self.assertEqual(a.read_perimetre('envoi-brouillons')['repos'], ['api-mail'])

    def test_no_repo_branches_from_next_or_master(self):
        self.assertFalse({spec['branch'] for spec in a.REPOS.values()} & a.FORBIDDEN)


class CloneTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.origin = self.tmp / 'origin.git'
        subprocess.run(['git', 'init', '-q', '--bare', '-b', 'develop', str(self.origin)], check=True)
        self.work, self.sha = make_repo(self.tmp / 'lane', {'src/DraftService.cs': SOURCE, '.gitignore': 'bin/\n.env\n'})
        sh(self.work, 'remote', 'add', 'origin', str(self.origin))
        sh(self.work, 'push', '-q', 'origin', 'develop')
        self.root = self.tmp / 'root'
        (self.root / 'Api').mkdir(parents=True)
        self.work.rename(self.root / 'Api' / 'Mail')
        self.ws = self.tmp / 'ws'

    def tearDown(self):
        subprocess.run(['git', 'config', '--global', '--get', 'user.name'], capture_output=True)

    def test_prepare_detaches_on_integration_branch_without_push(self):
        shas = a.prepare(self.root, self.ws, ['api-mail'])
        clone = self.ws / 'Api' / 'Mail'
        self.assertEqual(shas['api-mail']['sha'], self.sha)
        self.assertEqual(sh(clone, 'remote', 'get-url', '--push', 'origin'), a.NO_PUSH)
        self.assertEqual(sh(clone, 'rev-parse', '--abbrev-ref', 'HEAD'), 'HEAD')  # détachée
        self.assertEqual(a.verify_clones(self.ws, ['api-mail']), [])

    def test_verify_refuses_push_url_untracked_and_ignored_secret(self):
        a.prepare(self.root, self.ws, ['api-mail'])
        clone = self.ws / 'Api' / 'Mail'
        sh(clone, 'remote', 'set-url', '--push', 'origin', str(self.origin))
        (clone / '.env').write_text('GH_TOKEN=x\n', encoding='utf-8')
        (clone / 'notes.txt').write_text('x', encoding='utf-8')
        (clone / 'bin').mkdir()
        (clone / 'bin' / 'app.dll').write_text('x', encoding='utf-8')
        problems = '\n'.join(a.verify_clones(self.ws, ['api-mail']))
        self.assertIn('adresse de push active', problems)
        self.assertIn('push à blanc a réussi', problems)
        self.assertIn('ignoré .env', problems)
        self.assertIn('notes.txt', problems)
        self.assertNotIn('bin', problems)

    def test_verify_refuses_dataset(self):
        a.prepare(self.root, self.ws, ['api-mail'])
        (self.ws / 'JEUX_TESTS_FULL').mkdir()
        self.assertIn('jeu de données', '\n'.join(a.verify_clones(self.ws, ['api-mail'])))

    @LINUX
    def test_prepare_is_idempotent_and_cleans(self):
        a.prepare(self.root, self.ws, ['api-mail'])
        (self.ws / 'Api' / 'Mail' / '.env').write_text('x', encoding='utf-8')
        a.prepare(self.root, self.ws, ['api-mail'])
        self.assertFalse((self.ws / 'Api' / 'Mail' / '.env').exists())

    @LINUX
    def test_prepare_never_reuses_a_clone_whose_git_dir_was_written(self):
        # Défaut 1 de la revue : une campagne précédente a pu écrire dans .git ; la suivante ne doit rien en exécuter.
        a.prepare(self.root, self.ws, ['api-mail'])
        clone = self.ws / 'Api' / 'Mail'
        marker = self.tmp / 'execute'
        sh(clone, 'config', 'core.fsmonitor', f'touch {marker}; false')
        hook = clone / '.git' / 'hooks' / 'post-checkout'
        hook.write_text(f'#!/bin/sh\ntouch {marker}\n', encoding='utf-8')
        hook.chmod(0o755)
        a.prepare(self.root, self.ws, ['api-mail'])
        self.assertFalse(marker.exists())
        self.assertNotIn('fsmonitor', (clone / '.git' / 'config').read_text(encoding='utf-8'))

    def test_collect_runs_no_code_written_in_git_dir(self):
        # Défaut 1 : le diff des tests d'après Codex est pris sans exécuter fsmonitor, hook, pager ni diff externe.
        shas = a.prepare(self.root, self.ws, ['api-mail'])
        clone = self.ws / 'Api' / 'Mail'
        marker = self.tmp / 'execute'
        for key in ('core.fsmonitor', 'core.pager', 'diff.external'):
            sh(clone, 'config', key, f'touch {marker}; false')
        (clone / 'tests').mkdir()
        (clone / 'tests' / 'AuditTest.cs').write_text('public class AuditTest { }\n', encoding='utf-8')
        out = self.tmp / 'out'
        out.mkdir()
        a.collect(self.ws, shas, out)
        self.assertFalse(marker.exists())
        self.assertIn('+public class AuditTest { }', (out / 'tests-api-mail.diff').read_text(encoding='utf-8'))

    def test_safe_git_env_carries_no_secret(self):
        env = a.safe_git_env({'GH_TOKEN': 'x', 'AZDO_PAT': 'y', 'PATH': '/usr/bin', 'GIT_DIR': '/x'})
        self.assertNotIn('GH_TOKEN', env)
        self.assertNotIn('AZDO_PAT', env)
        self.assertNotIn('GIT_DIR', env)
        self.assertEqual(env['GIT_CONFIG_GLOBAL'], '/dev/null')


class IgnoredTests(unittest.TestCase):
    def test_only_build_artefacts_pass(self):
        status = '!! bin/\n!! src/obj/\n!! node_modules/\n!! .env\n?? x.txt\n!! Tools/JEUX/\n'
        self.assertEqual(a.ignored_offenders(status), ['ignoré .env', '?? x.txt', 'ignoré Tools/JEUX/'])


class CageTests(unittest.TestCase):
    def argv(self, **kw):
        return a.cage_argv(Path('/home/forge/audit/ws'), Path('/home/forge/audit/codex-home'), ['codex', 'exec'],
                           home=Path('/home/forge'), codex_pkg=Path('/home/forge/.local/lib/node_modules/@openai/codex'),
                           **kw)

    def test_home_masked_env_cleared_network_own(self):
        argv = self.argv()
        joined = ' '.join(argv)
        self.assertIn('--tmpfs /home', joined)
        self.assertIn('--tmpfs /run', joined)
        self.assertIn('--clearenv', argv)
        self.assertNotIn('--share-net', argv)  # défaut 2 : le réseau de la VM n'entre pas dans la cage
        self.assertIn('--unshare-all', argv)
        self.assertNotIn('docker.sock', joined)
        self.assertNotIn('.forge-vm.env', joined)
        self.assertEqual(argv[-2:], ['codex', 'exec'])

    def test_git_dirs_are_read_only_in_the_cage(self):
        # Défaut 1 : Codex ne peut rien écrire dans un .git que des commandes lanceront hors de la cage.
        argv = self.argv(git_dirs=[Path('/home/forge/audit/ws/Api/Mail/.git')])
        i = argv.index('/home/forge/audit/ws/Api/Mail/.git')
        self.assertEqual(argv[i - 1], '--ro-bind')
        self.assertGreater(i, argv.index('/home/forge/audit/ws'))

    def test_proxy_socket_and_relay_wrap_the_command(self):
        argv = self.argv(proxy=Path('/home/forge/audit/proxy.sock'))
        i = argv.index('/home/forge/audit/proxy.sock')
        self.assertEqual(argv[i - 1:i + 2], ['--bind', '/home/forge/audit/proxy.sock', a.CAGE_PROXY_SOCK])
        names = {argv[k + 1]: argv[k + 2] for k, x in enumerate(argv) if x == '--setenv'}
        self.assertEqual(names['HTTPS_PROXY'], f'http://127.0.0.1:{a.CAGE_PROXY_PORT}')
        chdir = argv.index('--chdir')
        self.assertEqual(argv[chdir + 2:chdir + 4], ['python3', '-c'])
        self.assertEqual(argv[-2:], ['codex', 'exec'])

    def test_binds_after_tmpfs_and_at_real_paths(self):
        argv = self.argv(nuget=Path('/home/forge/.nuget/packages'))
        home_tmpfs = argv.index('/home')
        bind = argv.index('/home/forge/audit/ws')
        self.assertLess(home_tmpfs, bind)
        self.assertEqual(argv[bind - 1:bind + 2], ['--bind', '/home/forge/audit/ws', '/home/forge/audit/ws'])
        nuget = argv.index('/home/forge/.nuget/packages')
        self.assertEqual(argv[nuget - 1], '--ro-bind')
        self.assertIn('/home/forge/.codex', argv)  # copie des identifiants de Codex seulement

    def test_only_allowed_variables_are_set(self):
        argv = self.argv(nuget=Path('/n'))
        names = {argv[i + 1] for i, x in enumerate(argv) if x == '--setenv'}
        self.assertTrue(names <= a.CAGE_ENV, names - a.CAGE_ENV)

    def test_probe_checks_secrets_push_and_env(self):
        cmd = a.probe_command(Path('/home/forge'), Path('/home/forge/audit/ws'))
        self.assertEqual(cmd[:2], ['sh', '-c'])
        for needle in ('.forge-vm.env', 'HealthPlatform', 'docker.sock', 'push --dry-run', 'ENV $k'):
            self.assertIn(needle, cmd[2])
        self.assertEqual(cmd[4:6], ['/home/forge', '/home/forge/audit/ws'])


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo, self.sha = make_repo(self.tmp, {'src/DraftService.cs': SOURCE})
        self.clones = {'api-mail': self.repo}

    def errors(self, text, **kw):
        return a.check(text, self.clones, **kw)

    def test_conform_report_passes(self):
        self.assertEqual(self.errors(report(self.sha, finding())), [])

    def test_confirmed_with_red_proof_passes(self):
        self.assertEqual(self.errors(report(self.sha, finding(verdict='confirmé', proof=RED_PROOF))), [])

    def test_extract_not_in_file_is_refused(self):
        errs = self.errors(report(self.sha, finding(extract='_cache.Remove(draft.Id);')))
        self.assertTrue(any("l'extrait ne se trouve pas" in e for e in errs), errs)

    def test_extract_far_from_cited_line_is_refused(self):
        errs = self.errors(report(self.sha, finding(site='src/DraftService.cs:1')))
        self.assertTrue(any("l'extrait ne se trouve pas" in e for e in errs), errs)

    def test_extract_with_gap_passes(self):
        text = report(self.sha, finding(site='src/DraftService.cs:5',
                                        extract='public void Save(Draft draft)\n...\n_repository.Save(draft);'))
        self.assertEqual(self.errors(text), [])

    def test_missing_file_is_refused(self):
        errs = self.errors(report(self.sha, finding(site='src/Absent.cs:3')))
        self.assertTrue(any('introuvable' in e for e in errs), errs)

    def test_confirmed_without_red_output_is_refused(self):
        proof = RED_PROOF.replace('Failed Save_RepositoryFails_CacheNotWritten\nAssert.Null() Failure', 'Passed!')
        errs = self.errors(report(self.sha, finding(verdict='confirmé', proof=proof)))
        self.assertTrue(any('sortie rouge' in e for e in errs), errs)

    def test_confirmed_without_test_diff_is_refused(self):
        proof = RED_PROOF.replace('```diff\n+[Fact] public void Save_RepositoryFails_CacheNotWritten() { }\n```\n', '')
        errs = self.errors(report(self.sha, finding(verdict='confirmé', proof=proof)))
        self.assertTrue(any('diff du test' in e for e in errs), errs)

    def test_duplicate_id_is_refused(self):
        errs = self.errors(report(self.sha, finding(), finding()))
        self.assertTrue(any('en double' in e for e in errs), errs)

    def test_id_already_in_registry_is_refused(self):
        registry = '| CODE-001 | 2026-11-13 | E025 | api-mail | `x` | t | majeur | — | corrigé | task-473 |\n'
        errs = self.errors(report(self.sha, finding()), registry_text=registry,
                           source='Docs/audits/code/audit-2026-12-20-x/rapport.md')
        self.assertTrue(any('déjà attribué' in e for e in errs), errs)

    def test_bad_gravity_verdict_and_repo_are_refused(self):
        errs = self.errors(report(self.sha, finding(gravite='grave', verdict='probable', repo='client-mobile')))
        joined = '\n'.join(errs)
        for needle in ('gravité', 'verdict', 'dépôt'):
            self.assertIn(needle, joined)

    def test_sensitive_data_is_refused(self):
        for leak, name in (('1 84 12 75 123 456 78', 'NIR'), ('dr.martin@hopital.mssante.fr', 'MSSanté'),
                           ('eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.x', 'JWT'),
                           ('ghp_' + 'a1' * 18, 'GitHub'), ('password = "S3cretValue2026"', 'secret')):
            errs = self.errors(report(self.sha, finding(), extra=f'\nNote : {leak}\n'))
            self.assertTrue(any('donnée sensible' in e for e in errs), (name, errs))

    def test_sha_and_timestamps_are_not_sensitive(self):
        self.assertEqual(self.errors(report(self.sha, finding(), extra='\nDurée 20261220 1734700000 ms\n')), [])

    def test_missing_meta_is_refused(self):
        self.assertEqual(len(self.errors('# rien\n')), 1)

    def test_empty_report_needs_explicit_none(self):
        self.assertTrue(self.errors(report(self.sha)))
        self.assertEqual(self.errors(report(self.sha, extra='Aucun finding dans ce périmètre.\n')), [])

    def test_final_requires_counter_verification(self):
        errs = self.errors(report(self.sha, finding(), statut='final'), final=True)
        self.assertTrue(any('contre-vérification' in e for e in errs), errs)
        ok = report(self.sha, finding(contre='maintenu — le test se rejoue rouge'), statut='final')
        self.assertEqual(self.errors(ok, final=True), [])

    def test_final_refuses_unknown_counter_verdict_or_missing_reason(self):
        for contre in ('peut-être — à voir', 'maintenu'):
            errs = self.errors(report(self.sha, finding(contre=contre), statut='final'), final=True)
            self.assertTrue(any('contre-vérification' in e for e in errs), (contre, errs))


class FinalizeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo, self.sha = make_repo(self.tmp, {'src/DraftService.cs': SOURCE})
        self.registry = self.tmp / 'registre.md'
        self.registry.write_text('# Registre\n\n| Id | … |\n|---|\n| CODE-007 | 2026-11-13 | E025 | api-mail | — | x | '
                                 'majeur | — | corrigé | task-473 |\n<!-- campagnes:fin -->\n', encoding='utf-8')
        self.report = self.tmp / 'audit-2026-12-20-envoi-brouillons' / 'rapport.md'
        self.report.parent.mkdir()
        self.rel = 'Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md'

    def run_finalize(self, text, diff=''):
        self.report.write_text(text, encoding='utf-8')
        shas = self.report.parent / 'shas.json'
        shas.write_text(json.dumps({'api-mail': {'sha': self.sha, 'path': 'Api/Mail', 'branch': 'develop'}}),
                        encoding='utf-8')
        if diff:
            (self.report.parent / 'tests-api-mail.diff').write_text(diff, encoding='utf-8')
        return a.main(['finalize', '--report', str(self.report), '--registry', str(self.registry),
                       '--clone', f'api-mail={self.repo}', '--report-rel', self.rel, '--duree', '1 h 12 min',
                       '--shas', str(shas)])

    def test_writes_bilan_status_and_registry_rows(self):
        text = report(self.sha, finding('CODE-008', contre='maintenu — rejoué rouge'),
                      finding('CODE-009', verdict='écarté', contre='réfuté — garde présente plus haut'),
                      finding('CODE-010', known='CODE-007', contre='maintenu — même défaut que CODE-007'))
        self.assertEqual(self.run_finalize(text), 0)
        final = self.report.read_text(encoding='utf-8')
        self.assertEqual(a.parse_meta(final)['statut'], 'final')
        self.assertIn('## Bilan', final)
        self.assertIn('1 maintenu', final.replace('2 maintenu', '1 maintenu'))
        self.assertIn('**Déjà connus** : 1', final)
        reg = self.registry.read_text(encoding='utf-8')
        self.assertIn('| CODE-008 |', reg)
        self.assertIn('| écarté |', reg.split('CODE-009')[1].splitlines()[0])
        # Déjà connu : pas recompté comme nouveau défaut, mais son identifiant reste réservé.
        self.assertIn('| doublon de CODE-007 |', reg.split('| CODE-010 |')[1].splitlines()[0])
        self.assertLess(reg.index('CODE-008'), reg.index('<!-- campagnes:fin -->'))
        self.assertEqual(a.next_id(reg), 'CODE-011')

    def test_refuses_and_writes_nothing_without_counter_verification(self):
        text = report(self.sha, finding('CODE-008'))
        before = self.registry.read_text(encoding='utf-8')
        self.assertEqual(self.run_finalize(text), 1)
        self.assertEqual(self.registry.read_text(encoding='utf-8'), before)
        self.assertEqual(a.parse_meta(self.report.read_text(encoding='utf-8'))['statut'], 'à contre-vérifier')

    def test_finalize_twice_does_not_duplicate_rows(self):
        text = report(self.sha, finding('CODE-008', contre='maintenu — rejoué rouge'))
        self.assertEqual(self.run_finalize(text), 0)
        self.assertEqual(self.run_finalize(self.report.read_text(encoding='utf-8')), 0)
        self.assertEqual(self.registry.read_text(encoding='utf-8').count('| CODE-008 |'), 1)


    def test_finalize_requires_shas(self):
        self.report.write_text(report(self.sha, finding('CODE-008', contre='maintenu — rejoué rouge')), encoding='utf-8')
        self.assertEqual(a.main(['finalize', '--report', str(self.report), '--registry', str(self.registry),
                                 '--clone', f'api-mail={self.repo}', '--report-rel', self.rel]), 64)

    def test_requalified_gravity_reaches_bilan_and_registry(self):
        # Défaut 7 : la requalification de la contre-vérification atteint le bilan et le registre.
        text = report(self.sha, finding('CODE-008', gravite='critique',
                                        contre='requalifié (gravité critique → mineur) — chemin inatteignable'))
        self.assertEqual(self.run_finalize(text), 0)
        final = self.report.read_text(encoding='utf-8')
        self.assertIn('Après contre-vérification', final)
        self.assertRegex(final, r'Après contre-vérification[^\n]*0 critique[^\n]*1 mineur')
        row = self.registry.read_text(encoding='utf-8').split('| CODE-008 |')[1].splitlines()[0]
        self.assertIn('| mineur (critique à l\'audit) |', row)

    def test_registry_escapes_pipes(self):
        # Défaut 9 : un `|` dans un titre ou un site ne décale pas les colonnes du registre.
        text = report(self.sha, finding('CODE-008', contre='maintenu — rejoué rouge')).replace(
            'Le brouillon part en cache avant la base', 'Cache | base')
        self.assertEqual(self.run_finalize(text), 0)
        reg = self.registry.read_text(encoding='utf-8')
        row = next(line for line in reg.splitlines() if line.startswith('| CODE-008 |'))
        self.assertIn('Cache \\| base', row)
        self.assertEqual(a.registry_ids(reg)['CODE-008'], self.rel)

    def test_add_to_registry_refuses_an_id_from_another_source(self):
        # Défaut 6 : un identifiant déjà attribué à une autre campagne n'est pas écarté en silence.
        reg = self.registry.read_text(encoding='utf-8')
        row = '| CODE-007 | 2026-12-20 | x | api-mail | `a:1` | t | mineur | plausible / maintenu | ouvert | autre/rapport.md |'
        with self.assertRaises(a.AuditError):
            a.add_to_registry(reg, [row])
        same = a.add_to_registry(reg, [row.replace('autre/rapport.md', 'task-473')])
        self.assertEqual(same, reg)


class ProofTests(unittest.TestCase):
    """Défauts 3 et 5 de la revue : la sortie rouge et le diff joint doivent être de vraies preuves."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo, self.sha = make_repo(self.tmp, {'src/DraftService.cs': SOURCE})
        self.clones = {'api-mail': self.repo}
        self.shas = {'api-mail': self.sha}
        self.diffs = {'api-mail': 'diff --git a/t.cs b/t.cs\n--- /dev/null\n+++ b/t.cs\n@@ -0,0 +1,3 @@\n'
                                  '+using Xunit;\n+[Fact] public void Save_RepositoryFails_CacheNotWritten() { }\n+// fin\n'}

    def errors(self, proof, **kw):
        kw.setdefault('expected_shas', self.shas)
        kw.setdefault('test_diffs', self.diffs)
        return a.check(report(self.sha, finding(verdict='confirmé', proof=proof)), self.clones, **kw)

    def test_real_red_proof_with_matching_diff_passes(self):
        self.assertEqual(self.errors(RED_PROOF), [])

    def test_green_outputs_are_not_red(self):
        for green in ('Passed!  - Failed:     0, Passed:     1, Skipped:     0, Total:     1, Duration: 12 ms',
                      'Build succeeded.\n    0 Warning(s)\n    0 Error(s)',
                      'Test Run Successful.\nTotal tests: 1\n     Passed: 1',
                      'error CS0246: The type or namespace name \'Foo\' could not be found\nBuild FAILED.'):
            proof = RED_PROOF.replace('Failed Save_RepositoryFails_CacheNotWritten\nAssert.Null() Failure', green)
            errs = self.errors(proof)
            self.assertTrue(any('sortie rouge' in e for e in errs), (green, errs))

    def test_red_summaries_are_red(self):
        for red in ('Failed!  - Failed:     1, Passed:     0, Skipped:     0, Total:     1',
                    '  Failed mss.mail.api.tests.AuditEnvoi.CorpsIllisible [1 s]', '[FAIL] AuditTest',
                    'Tests:       1 failed, 3 passed, 4 total'):
            proof = RED_PROOF.replace('Failed Save_RepositoryFails_CacheNotWritten\nAssert.Null() Failure', red)
            self.assertEqual(self.errors(proof), [], red)

    def test_header_shas_must_match_the_campaign(self):
        errs = self.errors(RED_PROOF, expected_shas={'api-mail': 'f' * 40})
        self.assertTrue(any('SHA' in e for e in errs), errs)
        errs = self.errors(RED_PROOF, expected_shas={'api-mail': self.sha, 'client-mobile': 'a' * 40})
        self.assertTrue(any('client-mobile' in e for e in errs), errs)

    def test_confirmed_diff_must_be_in_the_captured_diff(self):
        errs = self.errors(RED_PROOF, test_diffs={'api-mail': self.diffs['api-mail'].replace('CacheNotWritten', 'X')})
        self.assertTrue(any('tests-api-mail.diff' in e for e in errs), errs)
        errs = self.errors(RED_PROOF, test_diffs={})
        self.assertTrue(any('tests-api-mail.diff' in e for e in errs), errs)

    def test_abridged_diff_is_a_subsequence(self):
        proof = RED_PROOF.replace('+[Fact] public void Save_RepositoryFails_CacheNotWritten() { }',
                                  '+using Xunit;\n...\n+// fin')
        self.assertEqual(self.errors(proof), [])
        proof = RED_PROOF.replace('+[Fact] public void Save_RepositoryFails_CacheNotWritten() { }',
                                  '+// fin\n+using Xunit;')
        self.assertTrue(any('tests-api-mail.diff' in e for e in self.errors(proof)))

    def test_cli_check_reads_shas_and_diffs_beside_them(self):
        out = self.tmp / 'audit-2026-12-20-envoi-brouillons'
        out.mkdir()
        (out / 'RAPPORT.md').write_text(report(self.sha, finding(verdict='confirmé', proof=RED_PROOF)), encoding='utf-8')
        (out / 'shas.json').write_text(json.dumps({'api-mail': {'sha': self.sha, 'path': 'Api/Mail'}}), encoding='utf-8')
        args = ['check', '--report', str(out / 'RAPPORT.md'), '--clone', f'api-mail={self.repo}',
                '--shas', str(out / 'shas.json')]
        self.assertEqual(a.main(args), 1)  # pas de tests-api-mail.diff
        (out / 'tests-api-mail.diff').write_text(self.diffs['api-mail'], encoding='utf-8')
        self.assertEqual(a.main(args), 0)


class RegistryIdTests(unittest.TestCase):
    def test_id_of_a_campaign_whose_name_is_a_prefix_is_refused(self):
        # Défaut 6 : « audit-2026-12-20-envoi » est une sous-chaîne de la source d'une autre campagne.
        tmp = Path(tempfile.mkdtemp())
        repo, sha = make_repo(tmp, {'src/DraftService.cs': SOURCE})
        registry = ('| CODE-001 | 2026-12-20 | x | api-mail | `a:1` | t | mineur | plausible / maintenu | ouvert | '
                    'Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md |\n')
        errs = a.check(report(sha, finding()), {'api-mail': repo}, registry_text=registry,
                       source='Docs/audits/code/audit-2026-12-20-envoi/rapport.md')
        self.assertTrue(any('déjà attribué' in e for e in errs), errs)
        same = a.check(report(sha, finding()), {'api-mail': repo}, registry_text=registry,
                       source='Docs/audits/code/audit-2026-12-20-envoi-brouillons/rapport.md')
        self.assertEqual(same, [])

    def test_final_requalification_must_name_the_change(self):
        tmp = Path(tempfile.mkdtemp())
        repo, sha = make_repo(tmp, {'src/DraftService.cs': SOURCE})
        for contre, ok in (('requalifié — moins grave', False), ('requalifié (gravité critique → mineur) — x', False),
                           ('requalifié (gravité majeur → mineur) — x', True),
                           ('requalifié (verdict plausible → limite de conception ; gravité majeur → mineur) — x', True)):
            errs = a.check(report(sha, finding(contre=contre), statut='final'), {'api-mail': repo}, final=True)
            self.assertEqual(errs == [], ok, (contre, errs))


class SensitiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo, self.sha = make_repo(self.tmp, {'src/DraftService.cs': SOURCE})

    def errors(self, extra):
        return [e for e in a.check(report(self.sha, finding(), extra=extra), {'api-mail': self.repo})
                if 'donnée sensible' in e]

    def test_millisecond_timestamps_are_not_nir(self):
        # Défaut 8 : un horodatage à 13 chiffres n'est pas un NIR.
        self.assertEqual(self.errors('\nHorodatage 1734700000123 et 2734700000123\n'), [])

    def test_nia_and_nir_forms_are_refused(self):
        for leak in ('3 84 12 75 123 456 78', '784127512345678', '284122A12345678', '1 84 12 75 123 456',
                     '184127512345678'):
            self.assertTrue(self.errors(f'\nNote : {leak}\n'), leak)


class TestDiffSensitiveTests(unittest.TestCase):
    """Défaut 4 (revue de clôture de task-577) : les tests-{dépôt}.diff sont publiés ; leurs lignes ajoutées passent le
    contrôle des motifs sensibles. Les lignes de contexte viennent du code versionné et ne sont pas lues."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo, self.sha = make_repo(self.tmp, {'src/DraftService.cs': SOURCE})

    def errors(self, diffs, expected=None):
        return a.check(report(self.sha, finding()), {'api-mail': self.repo},
                       expected_shas=expected or {'api-mail': self.sha}, test_diffs=diffs)

    @staticmethod
    def diff(*lines):
        return ('diff --git a/tests/T.cs b/tests/T.cs\nindex 1111111..2222222 100644\n--- a/tests/T.cs\n'
                '+++ b/tests/T.cs\n@@ -1,2 +1,3 @@\n' + '\n'.join(lines) + '\n')

    def test_sensitive_value_added_by_a_test_is_refused(self):
        for leak in ('    var ins = "184127512345678";', '    var to = "dr.martin@ch.mssante.fr";'):
            errs = self.errors({'api-mail': self.diff(' public class T {', '+' + leak, ' }')})
            self.assertTrue(any('donnée sensible' in e and 'tests-api-mail.diff' in e for e in errs), (leak, errs))

    def test_sensitive_value_in_context_lines_passes(self):
        errs = self.errors({'api-mail': self.diff(' var to = "anne.dupont@ch.mssante.fr";',
                                                  '+    var to = "dr.exemple@exemple.test";', ' }')})
        self.assertEqual([e for e in errs if 'donnée sensible' in e], [])

    def test_diff_of_a_repo_outside_the_campaign_is_refused(self):
        folder = self.tmp / 'campagne'
        folder.mkdir()
        (folder / 'shas.json').write_text(json.dumps({'api-mail': {'sha': self.sha, 'path': 'Api/Mail'}}),
                                          encoding='utf-8')
        (folder / 'tests-api-mail.diff').write_text(self.diff('+ok'), encoding='utf-8')
        (folder / 'tests-client-mobile.diff').write_text(self.diff('+ok'), encoding='utf-8')
        expected, diffs = a.read_campaign(folder / 'shas.json')
        errs = self.errors(diffs, expected)
        self.assertTrue(any('tests-client-mobile.diff' in e and 'hors de la campagne' in e for e in errs), errs)


@LINUX
class NetworkProbeTests(unittest.TestCase):
    """Défaut 2 : la sonde réseau échoue dès qu'un port local répond, et réussit quand il est fermé."""

    def test_probe_fails_on_open_local_port_and_passes_once_closed(self):
        import socket
        srv = socket.socket()
        srv.bind(('127.0.0.1', 0))
        srv.listen()
        port = srv.getsockname()[1]
        cmd = a.net_probe_command(['127.0.0.1'], [port])
        done = subprocess.run(cmd, capture_output=True, text=True)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn(f'PORT 127.0.0.1:{port}', done.stdout)
        srv.close()
        done = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout)

    def test_probe_ports_include_known_services(self):
        ports = a.probe_ports('LISTEN 0 4096 127.0.0.1:12345 0.0.0.0:*\nLISTEN 0 4096 [::]:22 [::]:*\n')
        for p in (5432, 5341, 6379, 8400, 3001, 9090, 12345, 22):
            self.assertIn(p, ports)


@LINUX
class ProxyTests(unittest.TestCase):
    """Défaut 2 : la seule sortie de la cage est un CONNECT vers les hôtes d'OpenAI, jamais vers une adresse locale."""

    def setUp(self):
        import threading
        self.tmp = Path(tempfile.mkdtemp())
        self.sock = self.tmp / 'p.sock'
        self.log = self.tmp / 'proxy.log'
        self.server = a.make_proxy(self.sock, self.log, allow=('chatgpt.com', 'api.openai.com'),
                                   resolve=lambda host: ['127.0.0.1'] if host == 'chatgpt.com' else ['10.0.0.1'])
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def connect(self, target):
        import socket
        c = socket.socket(socket.AF_UNIX)
        c.settimeout(5)
        c.connect(str(self.sock))
        c.sendall(f'CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n'.encode())
        answer = c.recv(200).decode()
        c.close()
        return answer

    def test_refuses_hosts_outside_the_allow_list_and_local_ports(self):
        for target in ('127.0.0.1:5432', 'localhost:443', 'example.com:443', 'api.openai.com:80'):
            self.assertIn(' 403 ', self.connect(target), target)

    def test_refuses_an_allowed_name_resolving_to_a_private_address(self):
        self.assertIn(' 403 ', self.connect('chatgpt.com:443'))
        self.assertIn(' 403 ', self.connect('api.openai.com:443'))
        self.assertIn('refus', self.log.read_text(encoding='utf-8'))


@LINUX
class RunScriptTests(unittest.TestCase):
    """Défauts 4 et 10 : chaque sortie de run.sh laisse un STATUS, et une sonde en panne n'est pas « VM occupée »."""

    RUN = Path(__file__).resolve().parent / 'run.sh'

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.base = self.tmp / 'audit'
        self.lane = self.tmp / 'lane'
        (self.lane / 'Tools' / 'e2e').mkdir(parents=True)
        self.env = {'PATH': '/usr/bin:/bin', 'HOME': str(self.tmp), 'AUDIT_HOME': str(self.base),
                    'AUDIT_LANE_ROOT': str(self.lane)}

    def nightly(self, body):
        (self.lane / 'Tools' / 'e2e' / 'nightly.py').write_text(body, encoding='utf-8')

    def status(self, campagne='c1'):
        path = self.base / 'out' / campagne / 'STATUS'
        return path.read_text(encoding='utf-8') if path.exists() else ''

    def run_sh(self, *args, timeout=60):
        return subprocess.run(['bash', str(self.RUN), *args], env=self.env, capture_output=True, text=True,
                              timeout=timeout)

    def test_usage_error_leaves_a_status(self):
        self.assertEqual(self.run_sh('envoi-brouillons', 'c1', '--inconnu').returncode, 64)
        self.assertIn('code=64', self.status())

    def test_lock_taken_leaves_a_status_without_touching_the_running_campaign(self):
        import fcntl
        self.base.mkdir(parents=True)
        (self.base / 'out' / 'c0').mkdir(parents=True)
        (self.base / 'out' / 'c0' / 'STATUS').write_text('code=running\netape=codex\n', encoding='utf-8')
        (self.base / 'LOCK.owner').write_text('c0\n', encoding='utf-8')
        with open(self.base / 'LOCK', 'w') as held:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertEqual(self.run_sh('envoi-brouillons', 'c1').returncode, 3)
            self.assertIn('code=3', self.status('c1'))
            self.assertEqual(self.run_sh('envoi-brouillons', 'c0').returncode, 3)
            self.assertIn('code=running', self.status('c0'))

    def test_busy_probe_failure_is_tooling_not_busy(self):
        self.nightly('raise SystemExit("panne")\n')
        self.assertEqual(self.run_sh('envoi-brouillons', 'c1').returncode, 2)
        self.assertIn('etape=sonde-occupation', self.status())
        self.nightly('print("VM occupée (task) : task-1")\nraise SystemExit(1)\n')
        self.assertEqual(self.run_sh('envoi-brouillons', 'c1').returncode, 3)
        self.assertIn('code=3', self.status())

    def test_termination_leaves_a_status(self):
        import signal
        import time
        self.nightly('import time\ntime.sleep(30)\n')
        proc = subprocess.Popen(['bash', str(self.RUN), 'envoi-brouillons', 'c1'], env=self.env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(50):
            if 'running' in self.status():
                break
            time.sleep(0.1)
        proc.send_signal(signal.SIGTERM)
        proc.wait(timeout=40)
        self.assertIn('code=2', self.status())
        self.assertIn('interrompu', self.status())

    def test_lane_secrets_are_loaded_only_for_the_restore(self):
        # Défaut 1 : les jetons du couloir ne sont chargés que dans le sous-processus de la restauration.
        code = [line for line in self.RUN.read_text(encoding='utf-8').splitlines() if not line.lstrip().startswith('#')]
        secrets = [line for line in code if 'forge-vm.env' in line]
        self.assertEqual(len(secrets), 1, secrets)
        self.assertTrue(secrets[0].startswith('with_lane_secrets() { ('), secrets[0])
        users = [line for line in code if 'with_lane_secrets' in line and line is not secrets[0]]
        self.assertTrue(users and all('audit.py" prepare' in line for line in users), users)


class BriefTests(unittest.TestCase):
    def test_brief_carries_rules_ids_and_shas(self):
        per = a.read_perimetre('envoi-brouillons')
        shas = {'api-mail': {'sha': 'a' * 40, 'path': 'Api/Mail', 'branch': 'develop'}}
        registry = '| CODE-041 | 2026-11-13 | E025 | api-mail | — | x | majeur | — | corrigé | task-473 |\n'
        text = a.render_brief(per, registry, 'audit-2026-12-20-envoi-brouillons', shas)
        self.assertIn('CODE-042', text)
        self.assertIn('a' * 40, text)
        self.assertNotRegex(text, r'\{(campagne|perimetre|premier-id|depots|shas|meta|perimetre-texte)\}')
        meta = json.loads(text.split('<!-- audit-code ')[1].split(' -->')[0])
        self.assertEqual(meta['date'], '2026-12-20')
        self.assertEqual(meta['statut'], 'à contre-vérifier')
        for rule in ('1b', 'règle 12', 'règle 14', 'donnée de santé', 'RAPPORT.md'):
            self.assertIn(rule, text)

    def test_cli_usage_error_is_64(self):
        self.assertEqual(a.main(['inconnue']), 64)


if __name__ == '__main__':
    unittest.main()
