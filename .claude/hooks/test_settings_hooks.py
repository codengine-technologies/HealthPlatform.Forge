#!/usr/bin/env python3
"""Aucun hook de .claude/settings.json n'écrit par un chemin relatif au répertoire courant (task-536).

    python3 .claude/hooks/test_settings_hooks.py [chemin/vers/settings.json]

Pourquoi : le hook PostCompact écrivait « >> .claude/compact-log.txt », relatif au répertoire où la session
compactait. Dans Client/Angular/front, qui a son propre .claude/, la ligne salissait un fichier suivi et faisait
refuser le pré-flight (task-375, 401, 488, 532, 534, 535). Un hook s'exécute dans le répertoire courant de la
session, qui peut être n'importe quel dépôt de travail : il ne doit jamais y écrire.

Deux contrôles, sur chaque commande de hook :
  1. comportement : la commande est jouée, sortie standard et entrée vide, depuis un répertoire jetable qui
     possède un .claude/ ; aucun fichier ne doit y être créé, modifié ni supprimé ;
  2. lecture : aucune redirection (> , >>, tee) vers un chemin relatif (ni / , ni $VAR, ni /dev/…).
Sans argument, lit le settings.json du plan de contrôle (deux dossiers au-dessus de ce script).
"""
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SETTINGS = os.path.join(os.path.dirname(HERE), "settings.json")

# Une redirection d'écriture et sa cible : « > x », « >> x », « 2> x », « &> x », « tee [-a] x ».
REDIRECT = re.compile(r"(?:[0-9&]?>>?|\btee\b(?:\s+-a)?)\s*(\"[^\"]*\"|'[^']*'|[^\s;|&)]+)")


def hook_commands(settings):
    """(événement, commande) pour chaque hook de type command."""
    for event, groups in (settings.get("hooks") or {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                if hook.get("type") == "command" and hook.get("command"):
                    yield event, hook["command"]


def inner_scripts(command):
    """La commande, plus le script passé à « bash -c '…' » s'il y en a un (c'est là que sont les redirections)."""
    yield command
    try:
        words = shlex.split(command)
    except ValueError:
        return
    for i, w in enumerate(words[:-1]):
        if w == "-c":
            yield words[i + 1]


def relative_targets(command):
    found = []
    for script in inner_scripts(command):
        for m in REDIRECT.finditer(script):
            target = m.group(1).strip("\"'")
            if target.startswith(("/", "$", "&")) or target in ("-",):
                continue
            if target not in found:
                found.append(target)
    return found


def snapshot(root):
    state = {}
    for d, dirs, files in os.walk(root):
        for name in dirs + files:
            p = os.path.join(d, name)
            rel = os.path.relpath(p, root)
            if os.path.isdir(p):
                state[rel] = "dir"
            else:
                with open(p, "rb") as f:
                    state[rel] = hashlib.sha256(f.read()).hexdigest()
    return state


def run_in_scratch(command):
    """Joue la commande dans un dépôt jetable doté d'un .claude/ ; rend la liste des chemins touchés."""
    with tempfile.TemporaryDirectory() as root:
        work = os.path.join(root, "depot")
        plan = os.path.join(root, "plan")   # le plan de contrôle, distinct du répertoire courant
        os.makedirs(os.path.join(work, ".claude", "hooks"))
        os.makedirs(os.path.join(plan, ".claude"))
        with open(os.path.join(work, ".claude", "settings.json"), "w") as f:
            f.write("{}\n")
        before = snapshot(work)
        env = dict(os.environ, FORGE_NOTIFY="off", FORGE_KEEPAWAKE="off", GIT_CEILING_DIRECTORIES=root,
                   CLAUDE_PROJECT_DIR=plan)
        try:
            subprocess.run(command, shell=True, cwd=work, env=env, input=b"{}",
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
        except subprocess.TimeoutExpired:
            pass
        after = snapshot(work)
        return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


def main(argv):
    path = argv[1] if len(argv) > 1 else DEFAULT_SETTINGS
    with open(path, encoding="utf-8") as f:
        settings = json.load(f)
    fail = 0
    commands = list(hook_commands(settings))
    for event, command in commands:
        label = f"{event} : {command[:70]}…" if len(command) > 70 else f"{event} : {command}"
        touched = run_in_scratch(command)
        if touched:
            print(f"FAIL - {label}\n       écrit dans le répertoire courant : {', '.join(touched)}")
            fail = 1
        else:
            print(f"ok   - {label} : rien écrit dans le répertoire courant")
        rel = relative_targets(command)
        if rel:
            print(f"FAIL - {label}\n       redirection vers un chemin relatif : {', '.join(rel)}")
            fail = 1
        else:
            print(f"ok   - {label} : aucune redirection relative")
    if not commands:
        print("ok   - aucun hook de type command")
    print("TOUS LES TESTS PASSENT" if not fail else "ÉCHECS")
    return fail


if __name__ == "__main__":
    sys.exit(main(sys.argv))
