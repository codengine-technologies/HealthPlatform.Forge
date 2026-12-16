#!/usr/bin/env bash
# Tests des hooks de la forge (guard-shared.sh, verify-before-push.sh).
#   bash .claude/hooks/test_hooks.sh
#   Le contrôle des commandes de hook de settings.json : test_settings_hooks.py (task-536), joué en fin de fichier.
#
# Un hook qui bloque sort en 2 et écrit sa raison sur la SORTIE D'ERREUR : c'est elle que Claude Code
# rend à l'agent. Sur la sortie standard, l'agent ne lit que « No stderr output » et ne sait pas
# pourquoi il est bloqué (constaté le 2026-12-10 sur forge-1).
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/tasks"      # guard-shared lit tasks/wip-*.md (autorisation MODIFY_FROZEN), ici aucune

fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   - $1"; else echo "FAIL - $1 : attendu [$2], obtenu [$3]"; fail=1; fi; }

guard() {  # guard <json> -> "code|stdout non vide ?|stderr contient BLOCKED ?"
  local out err rc
  out=$(cd "$T" && printf '%s' "$1" | bash "$H/guard-shared.sh" 2>"$T/err"); rc=$?
  err=$(cat "$T/err")
  echo "$rc|$( [ -n "$out" ] && echo stdout || echo - )|$( echo "$err" | grep -q BLOCKED && echo stderr || echo - )"
}

check "guard : chemin en / bloqué, raison sur stderr" "2|-|stderr" \
  "$(guard '{"tool_input":{"file_path":"/home/forge/x/src/core/a.cs"}}')"
check "guard : chemin Windows en \\ bloqué aussi" "2|-|stderr" \
  "$(guard '{"tool_input":{"file_path":"D:\\TechWatch\\x\\src\\core\\a.cs"}}')"
check "guard : chemin ordinaire laissé passer" "0|-|-" \
  "$(guard '{"tool_input":{"file_path":"/home/forge/x/src/other/a.cs"}}')"

# verify-before-push : hors dépôt git, il bloque ; la raison doit partir sur stderr.
mkdir -p "$T/nogit"
out=$(cd "$T/nogit" && printf '%s' '{"tool_input":{"command":"git push origin develop"}}' \
  | GIT_CEILING_DIRECTORIES="$T" bash "$H/verify-before-push.sh" 2>"$T/err"); rc=$?
check "push : hors dépôt git -> 2, raison sur stderr" "2|stderr" \
  "$rc|$(grep -q BLOCKED "$T/err" && echo stderr || echo -)"

# verify-before-push : client-angular n'est plus exclu (décision humaine du 2026-12-10). Son workspace Nx
# est dans front/ : un build rouge doit bloquer le push, un build vert le laisser passer.
ang="$T/ws/Client/Angular"; mkdir -p "$ang/front"
git -C "$ang" init -q
printf '{"scripts":{"build":"node -e \\"process.exit(%s)\\""}}' 1 > "$ang/front/package.json"
out=$(cd "$ang" && printf '%s' '{"tool_input":{"command":"git push origin feat/task-1-x"}}' \
  | bash "$H/verify-before-push.sh" 2>"$T/err" >/dev/null); rc=$?
check "push : client-angular, build front/ rouge -> 2, raison sur stderr" "2|stderr" \
  "$rc|$(grep -q BLOCKED "$T/err" && echo stderr || echo -)"
printf '{"scripts":{"build":"node -e \\"process.exit(%s)\\""}}' 0 > "$ang/front/package.json"
(cd "$ang" && printf '%s' '{"tool_input":{"command":"git push origin feat/task-1-x"}}' \
  | bash "$H/verify-before-push.sh" >/dev/null 2>&1); rc=$?
check "push : client-angular, build front/ vert -> 0" "0" "$rc"

# --- Règle non négociable (2026-12-10) : jamais next ni master dans client-angular (weda2-frontend).
wf="$T/ws2/Client/Angular"; mkdir -p "$wf"; git -C "$wf" init -q -b feature/nova-mss-weda-integration
git -C "$wf" remote add origin https://dev.azure.com/wedafr/WD/_git/weda2-frontend
api="$T/ws2/Api/Mail"; mkdir -p "$api"; git -C "$api" init -q -b develop
git -C "$api" remote add origin https://github.com/x/HealthPlatform.Api.Mail.git
PY=""; for c in python3 python py; do command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys' >/dev/null 2>&1 && { PY=$c; break; }; done
[ -n "$PY" ] || { echo "FAIL - aucun Python utilisable pour encoder les commandes"; exit 1; }
vbp() {  # vbp <cwd> <commande> -> code|stderr BLOCKED ?
  local rc
  (cd "$1" && printf '{"tool_input":{"command":%s}}' "$(printf '%s' "$2" | "$PY" -c 'import json,sys;print(json.dumps(sys.stdin.read()))')" \
    | bash "$H/verify-before-push.sh" >/dev/null 2>"$T/err"); rc=$?
  echo "$rc|$(grep -q 'BLOCKED' "$T/err" && echo stderr || echo -)"
}
check "angular : push vers next bloqué"            "2|stderr" "$(vbp "$wf" 'git push origin HEAD:next')"
check "angular : merge de origin/master bloqué"    "2|stderr" "$(vbp "$wf" 'git merge origin/master')"
check "angular : checkout next bloqué"             "2|stderr" "$(vbp "$wf" 'git checkout next')"
check "angular : reset sur origin/next bloqué"     "2|stderr" "$(vbp "$wf" 'git reset --hard origin/next')"
check "angular : depuis la racine, git -C bloqué"  "2|stderr" "$(vbp "$T/ws2" 'git -C Client/Angular rebase origin/next')"
check "angular : cd && push master bloqué"         "2|stderr" "$(vbp "$T/ws2" 'cd Client/Angular && git push origin master')"
check "angular : merge de l'intégration permis"    "0|-" "$(vbp "$wf" 'git merge origin/feature/nova-mss-weda-integration')"
check "angular : fetch (lecture) permis"           "0|-" "$(vbp "$wf" 'git fetch origin next')"
check "api-mail : merge origin/master non concerné" "0|-" "$(vbp "$api" 'git merge origin/master')"
git -C "$wf" checkout -q -b next
check "angular : push implicite depuis next bloqué" "2|stderr" "$(vbp "$wf" 'git push')"

# --- task-536 : aucun hook de settings.json n'écrit par un chemin relatif au répertoire courant.
"$PY" "$H/test_settings_hooks.py" >"$T/settings" 2>&1; rc=$?
check "settings.json : aucun hook n'écrit dans le répertoire courant" "0" "$rc"
[ "$rc" -eq 0 ] || grep -A1 FAIL "$T/settings"

[ "$fail" -eq 0 ] && echo "TOUS LES TESTS PASSENT" || { echo "ÉCHECS"; exit 1; }
