"""python -m unittest Tools/aide/test_aide.py — chaque test part d'un petit espace de travail factice : trois dépôts git."""
from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import aide  # noqa: E402

SHEET = """---
titre: Traiter un message
resume: Marquer un message comme traité.
applications: [web, mobile]
scenarios:
  E2E-MAIL-001: 1
---

# Traiter un message

Ouvrez le message, puis choisissez « Marquer comme traité ». Le badge « Hors norme · 3 » reste affiché.

Sur le mobile, c'est « Traiter ». Sur le web, « Tout traiter ».
"""

CATALOGUE = 'schema: 1\nscenarios:\n  - id: E2E-MAIL-001\n    version: {}\n'

MAIL_HTML = """<h2>Courrier</h2>
<button data-testid="handle" (click)="handle()">Marquer comme traité</button>
<span class="badge">Hors norme · {{ count }}</span>
"""
WEB_EXTRA = '<button (click)="all()">Tout traiter</button>\n'
MOBILE_EXTRA = '<ion-button (click)="one()">Traiter</ion-button>\n'
SETTINGS_HTML = '<label>Densité <select [(ngModel)]="d"><option>Compact</option></select></label>\n'

COMPONENT = """import {{ Component }} from '@angular/core';
@Component({{ selector: 'app-{0}', templateUrl: './{0}.component.html' }})
export class {1}Component {{
{2}}}
"""
ROUTES = """import { MailComponent } from './features/mail/mail.component';
import { SettingsComponent } from './features/settings/settings.component';
export const routes = [{ path: '', component: MailComponent }, { path: 's', component: SettingsComponent }];
"""
RULES = {'domaines': {'Courrier': ['*mail*', 'E2E-MAIL-*'], 'Réglages': ['*settings*']},
         'fiches': {'traiter': ['*mail*'], }, 'ecartes': [], 'scenarios_ecartes': {}}


class Workspace(unittest.TestCase):
    model = None

    def setUp(self):
        folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.rules = json.loads(json.dumps(RULES))
        if Workspace.model is None:  # les trois dépôts se construisent une fois, puis se copient
            model = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
            Workspace.model, root = model, self.root
            self.root = Path(model.name)
            self.build()
            self.root = root
        shutil.copytree(Workspace.model.name, self.root, dirs_exist_ok=True)

    def build(self):
        self.write('api-mail', 'docs/aide/traiter.md', SHEET)
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(1))
        self.write('api-mail', 'src/Api/Errors.cs', 'class Errors { }')
        for app, extra in (('web', WEB_EXTRA), ('mobile', MOBILE_EXTRA)):
            code = aide.CODE[app]
            self.write(app, f'{code}/routes.ts', ROUTES)
            for name, title, html in (('mail', 'Mail', MAIL_HTML + extra), ('settings', 'Settings', SETTINGS_HTML)):
                self.write(app, f'{code}/features/{name}/{name}.component.ts', COMPONENT.format(name, title, ''))
                self.write(app, f'{code}/features/{name}/{name}.component.html', html)
            self.write(app, f'{aide.E2E[app]}/mail.spec.ts', "await page.getByTestId('handle').click();\n")
        self.write('web', f'{aide.HOST}/app.component.html', '<router-outlet></router-outlet>')
        for key, path in aide.REPOS.items():
            self.git(key, 'init', '-q', '-b', 'develop')
            self.git(key, 'config', 'core.autocrlf', 'false')
            self.commit(key)
            self.git(key, 'update-ref', f'refs/remotes/{aide.INTEGRATION[key]}', 'HEAD')

    # -- outils

    def git(self, key: str, *args: str) -> None:
        subprocess.run(['git', '-C', str(self.root / aide.REPOS[key]), '-c', 'user.name=t', '-c', 'user.email=t@t', *args],
                       check=True, capture_output=True)

    def commit(self, key: str) -> None:
        self.git(key, 'add', '-A')
        self.git(key, 'commit', '-qm', 'x')

    def publish(self, key: str) -> None:
        """Ce changement est déjà sur la branche d'intégration."""
        self.commit(key)
        self.git(key, 'update-ref', f'refs/remotes/{aide.INTEGRATION[key]}', 'HEAD')

    def write(self, key: str, name: str, text: str) -> None:
        path = self.root / aide.REPOS[key] / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')

    def replace(self, key: str, name: str, old: str, new: str) -> None:
        path = self.root / aide.REPOS[key] / name
        text = path.read_text(encoding='utf-8')
        self.assertIn(old, text)
        self.write(key, name, text.replace(old, new))

    def branch(self, *keys: str) -> None:
        for key in keys:
            self.git(key, 'checkout', '-q', '-b', 'feat/hpf-task-900-essai')

    def run_tool(self, *args: str) -> tuple[int, str]:
        rules = self.root / 'couverture.json'
        rules.write_text(json.dumps(self.rules), encoding='utf-8')
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = aide.main(['--workspace', str(self.root), '--regles', str(rules), *args])
        return code, out.getvalue()

    def missing(self) -> str:
        code, out = self.run_tool('couverture', '--detail')
        self.assertEqual(0, code, out)
        return out.partition('\n## ')[2]


MAIL = {a: f'{aide.CODE[a]}/features/mail/mail.component.html' for a in aide.APPS}
SETTINGS = {a: f'{aide.CODE[a]}/features/settings/settings.component.html' for a in aide.APPS}


class Perimee(Workspace):
    def test_a_jour_y_compris_un_libelle_calcule(self):
        code, out = self.run_tool('check')
        self.assertEqual(0, code, out)

    def test_version_de_scenario_changee(self):
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(2))
        self.publish('api-mail')
        code, out = self.run_tool('check')
        self.assertEqual(1, code)
        self.assertIn('E2E-MAIL-001 est en version 2', out)

    def test_scenario_retire_du_catalogue(self):
        self.replace('api-mail', 'e2e/scenarios.yml', 'E2E-MAIL-001', 'E2E-MAIL-002')
        self.publish('api-mail')
        code, out = self.run_tool('check')
        self.assertEqual(1, code)
        self.assertIn("E2E-MAIL-001 n'existe plus", out)

    def test_libelle_disparu_d_une_seule_application(self):
        self.replace('web', MAIL['web'], 'Marquer comme traité', 'Clore')
        self.publish('web')
        code, out = self.run_tool('check')
        self.assertEqual(1, code)
        self.assertIn("« Marquer comme traité » n'existe pas sur le web", out)
        self.assertNotIn('sur le mobile', out)

    def test_libelle_attribue_a_l_application_que_la_phrase_nomme(self):
        self.replace('api-mail', 'docs/aide/traiter.md', 'Sur le web, « Tout traiter »', 'Sur le mobile, « Bouton inventé »')
        self.publish('api-mail')
        code, out = self.run_tool('check')
        self.assertEqual(1, code)
        self.assertIn("« Bouton inventé » n'existe pas sur le mobile", out)
        self.assertNotIn('sur le web', out)

    def test_libelle_dans_une_liste_annoncee_pour_une_application(self):
        self.replace('api-mail', 'docs/aide/traiter.md', 'Sur le web, « Tout traiter ».', 'Et sur le web :\n\n- le bouton « Tout traiter ».')
        self.publish('api-mail')
        code, out = self.run_tool('check')
        self.assertEqual(0, code, out)


class Task(Workspace):
    def test_monter_un_scenario_sans_la_fiche_est_refuse_avec_elle_passe(self):
        self.branch('api-mail')
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(2))
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(1, code)
        self.assertIn('version 2', out)
        self.replace('api-mail', 'docs/aide/traiter.md', 'E2E-MAIL-001: 1', 'E2E-MAIL-001: 2')
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(0, code, out)

    def test_changer_un_libelle_cite_est_refuse(self):
        self.branch('mobile')
        self.replace('mobile', MAIL['mobile'], '>Traiter<', '>Classer<')
        code, out = self.run_tool('check', '--task', '900')
        self.assertEqual(1, code)
        self.assertIn("« Traiter » n'existe pas sur le mobile", out)

    def test_ajouter_un_scenario_sans_fiche_est_refuse_sauf_ecarte(self):
        self.branch('api-mail')
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(1) + '  - id: E2E-MAIL-009\n    version: 1\n')
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(1, code)
        self.assertIn('E2E-MAIL-009', out)
        self.rules['scenarios_ecartes'] = {'E2E-MAIL-009': 'Contrôle interne, rien à expliquer.'}
        self.assertEqual(0, self.run_tool('check', '--task', 'task-900')[0])

    def test_un_retard_plus_ancien_est_liste_sans_bloquer(self):
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(2))
        self.publish('api-mail')
        self.branch('web')
        self.replace('web', MAIL['web'], 'Courrier', 'Messages')
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(0, code, out)
        self.assertIn('Déjà en retard', out)

    def test_une_action_nouvelle_est_signalee_sans_bloquer(self):
        self.branch('web')
        self.replace('web', MAIL['web'], WEB_EXTRA, WEB_EXTRA + '<button (click)="p()">Imprimer</button>')
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(0, code, out)
        self.assertIn('« Imprimer »', out)

    def test_aucun_depot_sur_la_branche_est_une_erreur_d_outil(self):
        code, out = self.run_tool('check', '--task', 'task-900')
        self.assertEqual(2, code, out)


class Complete(Workspace):
    def test_ce_que_la_fiche_explique_est_couvert(self):
        self.assertNotIn('Marquer comme traité', self.missing())

    def test_action_sans_fiche(self):
        self.replace('web', MAIL['web'], WEB_EXTRA, WEB_EXTRA + '<button (click)="p()">Imprimer</button>')
        self.publish('web')
        self.assertIn('« Imprimer »', self.missing())

    def test_reglage_sans_fiche(self):
        self.assertIn('- reglage · web · features/settings/settings', self.missing())

    def test_ecran_sans_fiche(self):
        code, out = self.run_tool('couverture', '--domaine', 'Réglages')
        self.assertIn('| écrans | 0 | 0 | 2 |', out)

    def test_scenario_sans_fiche(self):
        self.write('api-mail', 'e2e/scenarios.yml', CATALOGUE.format(1) + '  - id: E2E-MAIL-009\n    version: 1\n')
        self.publish('api-mail')
        self.assertIn('- scénario E2E-MAIL-009', self.missing())

    def test_message_d_erreur_sans_fiche_client_et_serveur(self):
        self.write('web', f'{aide.CODE["web"]}/features/mail/mail.component.ts',
                   COMPONENT.format('mail', 'Mail', "  fail() { this.toast.error('Le message ne peut pas être imprimé.'); }\n"))
        self.publish('web')
        self.write('api-mail', 'src/Api/Errors.cs',
                   'class Errors { void F() { throw new ConflictException("La date ne peut pas être dans le futur."); } }')
        self.publish('api-mail')
        out = self.missing()
        self.assertIn('« Le message ne peut pas être imprimé. »', out)
        self.assertIn('« La date ne peut pas être dans le futur. »', out)

    def test_ecarte_avec_sa_raison(self):
        self.rules['ecartes'] = [{'composant': '*settings*', 'raison': 'Démonstration.'}]
        self.assertNotIn('reglage', self.missing())

    def test_ecarte_sans_raison_est_une_erreur_d_outil(self):
        for entry in ({'composant': '*settings*'}, {'composant': '*settings*', 'raison': ' '}):
            self.rules['ecartes'] = [entry]
            code, out = self.run_tool('couverture')
            self.assertEqual(2, code)
            self.assertIn('sans raison', out)

    def test_strict_refuse_un_manque(self):
        self.assertEqual(1, self.run_tool('couverture', '--domaine', 'Réglages', '--strict')[0])

    def test_action_sans_scenario_e2e(self):
        code, out = self.run_tool('sans-scenario')
        self.assertEqual(0, code)
        self.assertIn('« Tout traiter »', out)
        self.assertNotIn('Marquer comme traité', out)


class SourceIntrouvable(Workspace):
    def test_jamais_un_feu_vert(self):
        for key, ref in (('api-mail', 'absent'), ('web', 'absent'), ('mobile', 'absent')):
            code, out = self.run_tool('--ref', f'{key}={ref}', 'check')
            self.assertEqual(2, code, out)

    def test_dossier_deplace(self):
        self.git('mobile', 'mv', 'src/app', 'src/moved')
        self.publish('mobile')
        self.assertEqual(2, self.run_tool('check')[0])

    def test_catalogue_illisible(self):
        self.write('api-mail', 'e2e/scenarios.yml', 'autre: 1\n')
        self.publish('api-mail')
        self.assertEqual(2, self.run_tool('check')[0])


if __name__ == '__main__':
    unittest.main()
