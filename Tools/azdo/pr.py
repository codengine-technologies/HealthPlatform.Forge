"""Tools/azdo/pr.py — PR Azure DevOps de client-angular (weda2-frontend), par l'API REST.

Décision humaine du 2026-12-10 : client-angular quitte le mode code-only. Chaque task y crée
`feat/{task-id}-{slug}` depuis la branche d'intégration et ouvre une PR vers elle, comme les dépôts
GitHub. `gh` ne parle pas à Azure DevOps : cet outil le remplace pour ce dépôt.

    pr.sh create --source feat/task-1-x --title "…" --body-file f.md [--label awaiting-human-merge]
    pr.sh find   --source feat/task-1-x
    pr.sh show   {id}
    pr.sh label  {id} {nom}
    pr.sh unlabel {id} {nom}
    pr.sh complete {id}            # /merge seulement (HAG) : squash + suppression de la branche

`create` est idempotent : une PR active de la même source vers la même cible est mise à jour (titre,
description, label) au lieu d'être recréée. Il imprime `{id} {url}`.

Codes : 0 fait ; 1 erreur d'API ; 2 PAT ou configuration absents ; 3 PR introuvable ;
5 refus de garde (complete sans `awaiting-human-merge`, ou avec `awaiting-us-completion`) ; 64 usage.

    pr.sh preflight [--repo Client/Angular]   # 0 si le dépôt est sur la branche d'intégration, 6 sinon

RÈGLE NON NÉGOCIABLE (décision humaine du 2026-12-10) : la forge ne touche jamais `next` ni `master`
de client-angular. La seule branche racine est INTEGRATION ci-dessous, et toute PR la cible, elle et
elle seule. La cible est une constante, pas une option : `--target` vers une autre branche donne 5,
et `complete` refuse une PR qui vise autre chose. `preflight` est le contrôle de démarrage de
`/start` et `/forge`.

Codes supplémentaires : 6 (preflight) dépôt hors de la branche d'intégration ; 7 (complete) merge
demandé mais encore en file chez Azure au bout de COMPLETE_TIMEOUT secondes : pas encore mergé, à
relire par `show`. `complete` ne rend 0 que sur une PR relue `completed`.

Configuration (variables d'environnement, valeurs par défaut entre crochets) :
  AZDO_ORG [wedafr]  AZDO_PROJECT [WD]  AZDO_REPO [weda2-frontend]
  AZDO_PAT — sinon lu dans ~/.forge-vm.env ou ~/.forge-azdo.env (ligne AZDO_PAT=…)
  AZDO_API [https://dev.azure.com] — remplacé par les tests (faux serveur local)
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_VERSION = "7.1"
DESC_MAX = 4000  # limite d'Azure DevOps sur la description d'une PR
TRUNC_NOTE = ("\n\n… *(tronqué : limite de 4 000 caractères d'Azure DevOps — le détail complet "
              "est dans le task file de la forge)*")
HUMAN_MERGE = "awaiting-human-merge"
US_COMPLETION = "awaiting-us-completion"
# Branche racine de client-angular : constante, jamais surchargée (ni option, ni variable d'environnement).
INTEGRATION = "feature/nova-mss-weda-integration"
FORBIDDEN = ("next", "master")
# Azure met le merge en file : le PATCH de `complete` répond avant que la PR soit mergée.
COMPLETE_TIMEOUT = 90.0
COMPLETE_POLL = 2.0
MERGE_REFUSED = ("conflicts", "failure", "rejectedByPolicy")


class Fail(Exception):
    def __init__(self, code: int, msg: str):
        super().__init__(msg)
        self.code = code


def cfg(name: str, default: str) -> str:
    return os.environ.get(name) or default


def pat() -> str:
    if os.environ.get("AZDO_PAT"):
        return os.environ["AZDO_PAT"]
    for f in ("~/.forge-vm.env", "~/.forge-azdo.env"):
        p = Path(f).expanduser()
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.startswith("AZDO_PAT=") and line[9:].strip():
                    return line[9:].strip()
    raise Fail(2, "AZDO_PAT introuvable (environnement, ~/.forge-vm.env ou ~/.forge-azdo.env)")


def repo_api() -> str:
    org, proj, repo = cfg("AZDO_ORG", "wedafr"), cfg("AZDO_PROJECT", "WD"), cfg("AZDO_REPO", "weda2-frontend")
    return f"{cfg('AZDO_API', 'https://dev.azure.com')}/{org}/{proj}/_apis/git/repositories/{repo}"


def web_url(pr_id: int) -> str:
    org, proj, repo = cfg("AZDO_ORG", "wedafr"), cfg("AZDO_PROJECT", "WD"), cfg("AZDO_REPO", "weda2-frontend")
    return f"https://dev.azure.com/{org}/{proj}/_git/{repo}/pullrequest/{pr_id}"


def call(method: str, path: str, body: dict | None = None, query: dict | None = None) -> dict:
    q = dict(query or {})
    q["api-version"] = API_VERSION
    url = f"{repo_api()}{path}?{urllib.parse.urlencode(q)}"
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(f":{pat()}".encode()).decode())
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:300]
        if e.code == 404:
            raise Fail(3, f"introuvable ({method} {path}) : {detail}")
        raise Fail(1, f"API Azure DevOps {e.code} sur {method} {path} : {detail}")
    except urllib.error.URLError as e:
        raise Fail(1, f"API Azure DevOps injoignable : {e.reason}")
    # Une redirection vers la page de connexion rend du HTML en 200 : PAT refusé ou expiré.
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        raise Fail(2, "réponse non JSON (PAT refusé ou expiré ?)")


def ref(branch: str) -> str:
    return branch if branch.startswith("refs/") else f"refs/heads/{branch}"


def short(branch: str) -> str:
    return branch[len("refs/heads/"):] if branch.startswith("refs/heads/") else branch


def locked_target(requested: str | None) -> str:
    """La seule cible permise est INTEGRATION. Toute autre valeur est un refus (5)."""
    if requested is not None and short(requested) != INTEGRATION:
        raise Fail(5, f"cible refusée : {requested}. Toute PR client-angular vise {INTEGRATION}, "
                      f"et elle seule (jamais {' ni '.join(FORBIDDEN)}).")
    return INTEGRATION


def check_source(source: str) -> None:
    if short(source) in FORBIDDEN + (INTEGRATION,):
        raise Fail(5, f"source refusée : {source}. Une PR part d'une branche feat/*, jamais de "
                      f"{INTEGRATION}, {' ni '.join(FORBIDDEN)}.")


def _utf16_len(text: str) -> int:
    # Azure DevOps compte en unités UTF-16 (.NET) : un caractère hors BMP (émoji) en vaut deux (task-543).
    return len(text.encode("utf-16-le")) // 2


def truncate(text: str) -> str:
    if _utf16_len(text) <= DESC_MAX:
        return text
    budget = DESC_MAX - _utf16_len(TRUNC_NOTE)
    kept = []
    for char in text:
        budget -= _utf16_len(char)
        if budget < 0:
            break
        kept.append(char)
    return "".join(kept) + TRUNC_NOTE


def labels_of(pr_id: int) -> list[str]:
    """Les labels actifs d'une PR. Azure DevOps ne les rend pas dans le GET d'une PR : seul `/labels` fait foi
    (task-519 : lus dans la PR, ils étaient toujours vides, et `complete` refusait toute PR)."""
    res = call("GET", f"/pullRequests/{pr_id}/labels")
    return [lab["name"] for lab in res.get("value") or [] if lab.get("active", True)]


def find_active(source: str, target: str) -> dict | None:
    res = call("GET", "/pullrequests", query={
        "searchCriteria.sourceRefName": ref(source),
        "searchCriteria.targetRefName": ref(target),
        "searchCriteria.status": "active",
    })
    prs = res.get("value", [])
    return prs[0] if prs else None


def add_label(pr_id: int, name: str) -> None:
    call("POST", f"/pullRequests/{pr_id}/labels", {"name": name})


def cmd_create(a) -> int:
    target = locked_target(a.target)
    check_source(a.source)
    desc = truncate(Path(a.body_file).read_text(encoding="utf-8"))
    pr = find_active(a.source, target)
    if pr:
        pr_id = pr["pullRequestId"]
        call("PATCH", f"/pullrequests/{pr_id}", {"title": a.title, "description": desc})
        have = labels_of(pr_id)
    else:
        body = {"sourceRefName": ref(a.source), "targetRefName": ref(target),
                "title": a.title, "description": desc}
        pr = call("POST", "/pullrequests", body)
        pr_id = pr["pullRequestId"]
        have = []
    for name in a.label or []:
        if name not in have:
            add_label(pr_id, name)
    print(f"{pr_id} {web_url(pr_id)}")
    return 0


def cmd_find(a) -> int:
    pr = find_active(a.source, locked_target(a.target))
    if not pr:
        raise Fail(3, f"aucune PR active depuis {a.source}")
    print(pr["pullRequestId"])
    return 0


def get_pr(pr_id: int) -> dict:
    return call("GET", f"/pullrequests/{pr_id}")


def cmd_show(a) -> int:
    pr = get_pr(a.id)
    print(f"status={pr.get('status')} mergeStatus={pr.get('mergeStatus')} "
          f"labels={','.join(labels_of(a.id)) or '-'} url={web_url(a.id)}")
    return 0


def cmd_label(a) -> int:
    add_label(a.id, a.name)
    return 0


def cmd_unlabel(a) -> int:
    call("DELETE", f"/pullRequests/{a.id}/labels/{urllib.parse.quote(a.name)}")
    return 0


def wait_completed(pr_id: int) -> None:
    """Attend qu'Azure ait réellement mergé la PR. Une lecture en échec est retentée jusqu'au délai."""
    deadline = time.monotonic() + COMPLETE_TIMEOUT
    while True:
        try:
            pr, last = get_pr(pr_id), ""
        except Fail as e:
            pr, last = {}, str(e)
        status, merge = pr.get("status"), pr.get("mergeStatus")
        if status == "completed":
            return
        if status == "abandoned" or merge in MERGE_REFUSED:
            raise Fail(1, f"PR {pr_id} non mergée (status={status} mergeStatus={merge}) : "
                          f"{pr.get('mergeFailureMessage') or 'sans détail'}")
        last = last or f"status={status} mergeStatus={merge}"
        if time.monotonic() >= deadline:
            raise Fail(7, f"PR {pr_id} : merge demandé, pas encore fait après {COMPLETE_TIMEOUT:g} s ({last}). "
                          f"Relire par `pr.sh show {pr_id}` avant toute suppression de branche.")
        time.sleep(COMPLETE_POLL)


def cmd_complete(a) -> int:
    pr = get_pr(a.id)
    labels = labels_of(a.id)
    if pr.get("status") != "active":
        raise Fail(5, f"PR {a.id} pas active (status={pr.get('status')})")
    if short(pr.get("targetRefName", "")) != INTEGRATION:
        raise Fail(5, f"PR {a.id} vise {pr.get('targetRefName')} : la forge ne complète que des PR "
                      f"vers {INTEGRATION} (jamais {' ni '.join(FORBIDDEN)}).")
    if HUMAN_MERGE not in labels:
        raise Fail(5, f"PR {a.id} sans le label {HUMAN_MERGE} : pas prête pour le merge humain")
    if US_COMPLETION in labels:
        raise Fail(5, f"PR {a.id} porte {US_COMPLETION} : la US n'est pas complète (règle 11)")
    call("PATCH", f"/pullrequests/{a.id}", {
        "status": "completed",
        "lastMergeSourceCommit": pr["lastMergeSourceCommit"],
        "completionOptions": {"mergeStrategy": "squash", "deleteSourceBranch": True,
                              "mergeCommitMessage": pr.get("title", "")},
    })
    wait_completed(a.id)
    print(f"{a.id} completed {web_url(a.id)}")
    return 0


def cmd_preflight(a) -> int:
    """Contrôle de démarrage de /start et /forge : Client/Angular doit être sur INTEGRATION."""
    import subprocess
    repo = Path(a.repo) if a.repo else Path(__file__).resolve().parents[2] / "Client" / "Angular"
    if not (repo / ".git").exists():
        raise Fail(6, f"{repo} n'est pas un dépôt git : client-angular absent, démarrage refusé")
    try:
        branch = subprocess.run(["git", "-C", str(repo), "branch", "--show-current"],
                                capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        raise Fail(6, f"branche de {repo} illisible ({e}) : démarrage refusé")
    if branch != INTEGRATION:
        raise Fail(6, f"client-angular ({repo}) est sur '{branch or 'HEAD détachée'}', pas sur "
                      f"{INTEGRATION} : démarrage refusé. La forge ne change jamais de branche "
                      f"à la place de l'humain.")
    print(f"client-angular sur {INTEGRATION} : ok")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="pr.sh", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("create"); c.add_argument("--source", required=True); c.add_argument("--target")
    c.add_argument("--title", required=True); c.add_argument("--body-file", required=True)
    c.add_argument("--label", action="append"); c.set_defaults(fn=cmd_create)
    f = sub.add_parser("find"); f.add_argument("--source", required=True); f.add_argument("--target")
    f.set_defaults(fn=cmd_find)
    for name, fn in (("show", cmd_show), ("complete", cmd_complete)):
        s = sub.add_parser(name); s.add_argument("id", type=int); s.set_defaults(fn=fn)
    pf = sub.add_parser("preflight"); pf.add_argument("--repo"); pf.set_defaults(fn=cmd_preflight)
    for name, fn in (("label", cmd_label), ("unlabel", cmd_unlabel)):
        s = sub.add_parser(name); s.add_argument("id", type=int); s.add_argument("name"); s.set_defaults(fn=fn)
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 64
    try:
        return a.fn(a)
    except Fail as e:
        print(f"pr.sh : {e}", file=sys.stderr)
        return e.code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
