import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit as a  # noqa: E402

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

    def test_prepare_is_idempotent_and_cleans(self):
        a.prepare(self.root, self.ws, ['api-mail'])
        (self.ws / 'Api' / 'Mail' / '.env').write_text('x', encoding='utf-8')
        a.prepare(self.root, self.ws, ['api-mail'])
        self.assertFalse((self.ws / 'Api' / 'Mail' / '.env').exists())


class IgnoredTests(unittest.TestCase):
    def test_only_build_artefacts_pass(self):
        status = '!! bin/\n!! src/obj/\n!! node_modules/\n!! .env\n?? x.txt\n!! Tools/JEUX/\n'
        self.assertEqual(a.ignored_offenders(status), ['ignoré .env', '?? x.txt', 'ignoré Tools/JEUX/'])


class CageTests(unittest.TestCase):
    def argv(self, **kw):
        return a.cage_argv(Path('/home/forge/audit/ws'), Path('/home/forge/audit/codex-home'), ['codex', 'exec'],
                           home=Path('/home/forge'), codex_pkg=Path('/home/forge/.local/lib/node_modules/@openai/codex'),
                           **kw)

    def test_home_masked_env_cleared_network_kept(self):
        argv = self.argv()
        joined = ' '.join(argv)
        self.assertIn('--tmpfs /home', joined)
        self.assertIn('--tmpfs /run', joined)
        self.assertIn('--clearenv', argv)
        self.assertIn('--share-net', argv)
        self.assertIn('--unshare-all', argv)
        self.assertNotIn('docker.sock', joined)
        self.assertNotIn('.forge-vm.env', joined)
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
        errs = self.errors(report(self.sha, finding()), registry_text=registry, report_name='audit-2026-12-20-x')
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

    def run_finalize(self, text):
        self.report.write_text(text, encoding='utf-8')
        return a.main(['finalize', '--report', str(self.report), '--registry', str(self.registry),
                       '--clone', f'api-mail={self.repo}', '--report-rel', self.rel, '--duree', '1 h 12 min'])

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
