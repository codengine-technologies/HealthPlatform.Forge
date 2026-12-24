"""Tests de Tools/azdo/pr.py contre un faux serveur Azure DevOps local (aucun appel réseau réel).

    python -m unittest Tools/azdo/test_pr.py
"""
import base64
import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pr  # noqa: E402


class FakeAzdo:
    """Serveur jetable : `routes[(méthode, chemin)]` -> (code, corps) ; `calls` garde chaque requête.

    Une liste de (code, corps) est servie dans l'ordre, la dernière réponse restant servie ensuite."""

    def __init__(self):
        self.routes, self.calls = {}, []
        outer = self

        class H(BaseHTTPRequestHandler):
            def _do(self):
                u = urlparse(self.path)
                n = int(self.headers.get("Content-Length") or 0)
                body = json.loads(self.rfile.read(n)) if n else None
                outer.calls.append({"method": self.command, "path": u.path, "query": parse_qs(u.query),
                                    "body": body, "auth": self.headers.get("Authorization")})
                route = outer.routes.get((self.command, u.path), (404, {"message": "absent"}))
                if isinstance(route, list):
                    route = route.pop(0) if len(route) > 1 else route[0]
                code, payload = route
                raw = payload.encode() if isinstance(payload, str) else json.dumps(payload).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(raw)

            do_GET = do_POST = do_PATCH = do_DELETE = _do

            def log_message(self, *a):
                pass

        self.srv = HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_port}"

    def close(self):
        self.srv.shutdown()


REPO = "/wedafr/WD/_apis/git/repositories/weda2-frontend"


class PrTests(unittest.TestCase):
    def setUp(self):
        self.az = FakeAzdo()
        self.tmp = tempfile.TemporaryDirectory()
        self.env = mock_env = {"AZDO_API": self.az.base, "AZDO_PAT": "secret-pat", "HOME": self.tmp.name,
                               "USERPROFILE": self.tmp.name}
        self._old = {k: os.environ.get(k) for k in list(mock_env) + ["AZDO_TARGET"]}
        os.environ.update(mock_env)
        os.environ.pop("AZDO_TARGET", None)
        for name, value in (("COMPLETE_POLL", 0.01), ("COMPLETE_TIMEOUT", 0.3)):
            patcher = mock.patch.object(pr, name, value, create=True)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.body = Path(self.tmp.name) / "body.md"
        self.body.write_text("Corps de PR", encoding="utf-8")

    def tearDown(self):
        self.az.close()
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def run_pr(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = pr.main(list(args))
        return code, out.getvalue().strip(), err.getvalue().strip()

    def calls(self, method, suffix):
        return [c for c in self.az.calls if c["method"] == method and c["path"] == REPO + suffix]

    # --- create
    def test_create_accepte_une_source_hpf(self):
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.az.routes[("POST", REPO + "/pullrequests")] = (201, {"pullRequestId": 42})
        source = "feat/hpf-task-529-trigramme"
        code, _, err = self.run_pr("create", "--source", source, "--title", "T", "--body-file", str(self.body))
        self.assertEqual(0, code, err)
        post = self.calls("POST", "/pullrequests")[0]["body"]
        self.assertEqual("refs/heads/" + source, post["sourceRefName"])
        self.assertEqual("refs/heads/feature/nova-mss-weda-integration", post["targetRefName"])

    def test_create_ouvre_une_pr_vers_la_branche_integration_et_pose_le_label(self):
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.az.routes[("POST", REPO + "/pullrequests")] = (201, {"pullRequestId": 42})
        self.az.routes[("POST", REPO + "/pullRequests/42/labels")] = (200, {"name": "awaiting-human-merge"})
        code, out, _ = self.run_pr("create", "--source", "feat/task-1-x", "--title", "T",
                                   "--body-file", str(self.body), "--label", "awaiting-human-merge")
        self.assertEqual(0, code)
        self.assertEqual("42 https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/42", out)
        post = self.calls("POST", "/pullrequests")[0]["body"]
        self.assertEqual("refs/heads/feat/task-1-x", post["sourceRefName"])
        self.assertEqual("refs/heads/feature/nova-mss-weda-integration", post["targetRefName"])
        self.assertEqual([{"name": "awaiting-human-merge"}], [c["body"] for c in self.calls("POST", "/pullRequests/42/labels")])
        auth = self.az.calls[0]["auth"]
        self.assertEqual("Basic " + base64.b64encode(b":secret-pat").decode(), auth)

    def test_create_est_idempotent_sur_une_pr_active(self):
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": [{"pullRequestId": 7}]})
        self.az.routes[("GET", REPO + "/pullRequests/7/labels")] = (200, {"count": 1, "value": [
            {"name": "awaiting-human-merge", "active": True}]})
        self.az.routes[("PATCH", REPO + "/pullrequests/7")] = (200, {"pullRequestId": 7})
        code, out, _ = self.run_pr("create", "--source", "feat/task-1-x", "--title", "T2",
                                   "--body-file", str(self.body), "--label", "awaiting-human-merge")
        self.assertEqual(0, code)
        self.assertTrue(out.startswith("7 "))
        self.assertEqual([], self.calls("POST", "/pullrequests"), "aucune seconde PR")
        self.assertEqual([], self.calls("POST", "/pullRequests/7/labels"), "label déjà présent : pas reposé")
        self.assertEqual("T2", self.calls("PATCH", "/pullrequests/7")[0]["body"]["title"])

    def test_create_tronque_la_description_a_4000_caracteres(self):
        self.body.write_text("x" * 9000, encoding="utf-8")
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.az.routes[("POST", REPO + "/pullrequests")] = (201, {"pullRequestId": 1})
        self.run_pr("create", "--source", "feat/a", "--title", "T", "--body-file", str(self.body))
        desc = self.calls("POST", "/pullrequests")[0]["body"]["description"]
        self.assertLessEqual(len(desc), 4000)
        self.assertIn("task file", desc)

    def test_create_tronque_en_unites_utf16_comme_azure(self):
        # task-543 (2026-12-19) : Azure DevOps compte la description en unités UTF-16 (.NET). Un émoji hors BMP
        # (🔄, 🧑) en vaut deux : tronquée à 4 000 points de code, la description en faisait 4 002 et la PR était
        # refusée en 400.
        self.body.write_text("🔄 " + "x" * 9000, encoding="utf-8")
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.az.routes[("POST", REPO + "/pullrequests")] = (201, {"pullRequestId": 1})
        self.run_pr("create", "--source", "feat/a", "--title", "T", "--body-file", str(self.body))
        desc = self.calls("POST", "/pullrequests")[0]["body"]["description"]
        self.assertLessEqual(len(desc.encode("utf-16-le")) // 2, 4000)
        self.assertIn("task file", desc)

    # --- complete (HAG)
    def _pr(self, labels, status="active", target="refs/heads/feature/nova-mss-weda-integration", pr_id=9):
        # Comme Azure DevOps : le GET d'une PR ne porte pas ses labels, servis par /labels (task-519 : le faux
        # les mettait dans la PR, et `complete` refusait en vrai toute PR, label posé ou non).
        self.az.routes[("GET", REPO + f"/pullRequests/{pr_id}/labels")] = (
            200, {"count": len(labels), "value": [{"name": n, "active": True} for n in labels]})
        return {"pullRequestId": pr_id, "status": status, "title": "T", "targetRefName": target,
                "lastMergeSourceCommit": {"commitId": "abc"}}

    # --- règle non négociable : jamais next ni master, cible unique = branche d'intégration
    def test_create_refuse_une_cible_next_ou_master_sans_appeler_l_api(self):
        for target in ("next", "master", "refs/heads/next", "develop"):
            code, _, err = self.run_pr("create", "--source", "feat/a", "--target", target,
                                       "--title", "T", "--body-file", str(self.body))
            self.assertEqual(5, code, target)
            self.assertIn("feature/nova-mss-weda-integration", err)
        self.assertEqual([], self.az.calls, "aucun appel à Azure DevOps")

    def test_create_refuse_une_source_next_master_ou_integration(self):
        for source in ("next", "master", "feature/nova-mss-weda-integration"):
            code, _, _ = self.run_pr("create", "--source", source, "--title", "T", "--body-file", str(self.body))
            self.assertEqual(5, code, source)
        self.assertEqual([], self.az.calls)

    def test_azdo_target_ne_peut_pas_detourner_la_cible(self):
        os.environ["AZDO_TARGET"] = "next"
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.az.routes[("POST", REPO + "/pullrequests")] = (201, {"pullRequestId": 3})
        self.assertEqual(0, self.run_pr("create", "--source", "feat/a", "--title", "T", "--body-file", str(self.body))[0])
        self.assertEqual("refs/heads/feature/nova-mss-weda-integration",
                         self.calls("POST", "/pullrequests")[0]["body"]["targetRefName"])

    def test_complete_refuse_une_pr_qui_ne_vise_pas_la_branche_integration(self):
        self.az.routes[("GET", REPO + "/pullrequests/9")] = (200, self._pr(["awaiting-human-merge"], target="refs/heads/next"))
        code, _, err = self.run_pr("complete", "9")
        self.assertEqual(5, code)
        self.assertIn("refs/heads/next", err)
        self.assertEqual([], self.calls("PATCH", "/pullrequests/9"))

    def _repo_on(self, branch):
        import subprocess
        d = Path(self.tmp.name) / f"ang-{branch.replace('/', '-')}"
        subprocess.run(["git", "init", "-q", "-b", branch, str(d)], check=True)
        return d

    def test_preflight_accepte_la_branche_integration(self):
        d = self._repo_on("feature/nova-mss-weda-integration")
        self.assertEqual(0, self.run_pr("preflight", "--repo", str(d))[0])

    def test_preflight_refuse_next_et_toute_autre_branche(self):
        for b in ("next", "master", "feat/task-1-x"):
            code, _, err = self.run_pr("preflight", "--repo", str(self._repo_on(b)))
            self.assertEqual(6, code, b)
            self.assertIn("démarrage refusé", err)

    def test_preflight_refuse_un_depot_absent(self):
        self.assertEqual(6, self.run_pr("preflight", "--repo", str(Path(self.tmp.name) / "absent"))[0])

    def test_complete_refuse_sans_awaiting_human_merge(self):
        self.az.routes[("GET", REPO + "/pullrequests/9")] = (200, self._pr([]))
        code, _, err = self.run_pr("complete", "9")
        self.assertEqual(5, code)
        self.assertIn("awaiting-human-merge", err)
        self.assertEqual([], self.calls("PATCH", "/pullrequests/9"))

    def test_complete_refuse_une_us_incomplete(self):
        self.az.routes[("GET", REPO + "/pullrequests/9")] = (200, self._pr(["awaiting-human-merge", "awaiting-us-completion"]))
        code, _, _ = self.run_pr("complete", "9")
        self.assertEqual(5, code)
        self.assertEqual([], self.calls("PATCH", "/pullrequests/9"))

    def _etat(self, status, merge_status, **extra):
        return 200, {**self._pr(["awaiting-human-merge"], status=status), "mergeStatus": merge_status, **extra}

    def _complete_routes(self, *apres, labels=("awaiting-human-merge",)):
        """Première lecture : PR active. PATCH accepté. Lectures suivantes : `apres`, dans l'ordre."""
        self.az.routes[("GET", REPO + "/pullrequests/9")] = [(200, self._pr(list(labels))), *apres]
        self.az.routes[("PATCH", REPO + "/pullrequests/9")] = (200, {"status": "completed"})

    def test_complete_ignore_un_label_historique_avec_validation_humaine(self):
        labels = ["awaiting-human-merge", "historique"]
        self._complete_routes((200, self._pr(labels, status="completed")), labels=labels)
        self.assertEqual(0, self.run_pr("complete", "9")[0])

    def test_complete_squash_et_supprime_la_branche(self):
        self._complete_routes(self._etat("completed", "succeeded"))
        code, out, _ = self.run_pr("complete", "9")
        self.assertEqual(0, code)
        body = self.calls("PATCH", "/pullrequests/9")[0]["body"]
        self.assertEqual("completed", body["status"])
        self.assertEqual({"commitId": "abc"}, body["lastMergeSourceCommit"])
        self.assertEqual("squash", body["completionOptions"]["mergeStrategy"])
        self.assertTrue(body["completionOptions"]["deleteSourceBranch"])

    # Constaté le 2026-12-24 (/merge task-605) : « completed » affiché, alors qu'Azure n'avait que mis le merge en file.
    def test_complete_attend_la_fin_de_la_file_avant_d_annoncer_le_merge(self):
        self._complete_routes(self._etat("active", "queued"), self._etat("active", "queued"),
                              self._etat("completed", "succeeded"))
        code, out, _ = self.run_pr("complete", "9")
        self.assertEqual(0, code)
        self.assertIn("9 completed", out)
        self.assertEqual(4, len(self.calls("GET", "/pullrequests/9")))
        self.assertEqual(1, len(self.calls("PATCH", "/pullrequests/9")))

    def test_complete_encore_en_file_au_delai_sort_en_7_sans_annoncer_le_merge(self):
        self._complete_routes(self._etat("active", "queued"))
        code, out, err = self.run_pr("complete", "9")
        self.assertEqual(7, code)
        self.assertNotIn("completed", out)
        self.assertIn("queued", err)

    def test_complete_merge_refuse_par_azure_sort_en_1_avec_la_raison(self):
        for merge_status in ("conflicts", "failure", "rejectedByPolicy"):
            with self.subTest(merge_status):
                self._complete_routes(self._etat("active", merge_status, mergeFailureMessage="raison Azure"))
                code, out, err = self.run_pr("complete", "9")
                self.assertEqual(1, code)
                self.assertNotIn("completed", out)
                self.assertIn(merge_status, err)
                self.assertIn("raison Azure", err)

    def test_complete_survit_a_une_lecture_en_echec_pendant_l_attente(self):
        self._complete_routes((500, {"message": "passager"}), self._etat("completed", "succeeded"))
        self.assertEqual(0, self.run_pr("complete", "9")[0])

    # --- erreurs
    def test_find_sans_pr_active_sort_en_3(self):
        self.az.routes[("GET", REPO + "/pullrequests")] = (200, {"value": []})
        self.assertEqual(3, self.run_pr("find", "--source", "feat/a")[0])

    def test_pat_absent_sort_en_2(self):
        os.environ.pop("AZDO_PAT")
        self.assertEqual(2, self.run_pr("show", "1")[0])

    def test_pat_lu_dans_forge_vm_env(self):
        os.environ.pop("AZDO_PAT")
        Path(self.tmp.name, ".forge-vm.env").write_text("GH_TOKEN=x\nAZDO_PAT=depuis-fichier\n", encoding="utf-8")
        self.az.routes[("GET", REPO + "/pullrequests/1")] = (200, self._pr([], pr_id=1))
        self.assertEqual(0, self.run_pr("show", "1")[0])
        self.assertEqual("Basic " + base64.b64encode(b":depuis-fichier").decode(), self.az.calls[0]["auth"])

    def test_reponse_html_pat_refuse_sort_en_2(self):
        self.az.routes[("GET", REPO + "/pullrequests/1")] = (200, "<html>Sign in</html>")
        code, _, err = self.run_pr("show", "1")
        self.assertEqual(2, code)
        self.assertIn("PAT", err)

    def test_erreur_api_sort_en_1(self):
        self.az.routes[("GET", REPO + "/pullrequests/1")] = (500, {"message": "boom"})
        self.assertEqual(1, self.run_pr("show", "1")[0])


if __name__ == "__main__":
    unittest.main()
