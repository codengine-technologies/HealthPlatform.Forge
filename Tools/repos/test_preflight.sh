#!/usr/bin/env bash
# Tests de Tools/repos/preflight.sh contre des dépôts jetables (origines nues locales, aucun réseau).
#   bash Tools/repos/test_preflight.sh
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
G() { git -c init.defaultBranch=develop -c core.autocrlf=false "$@"; }
ANG=feature/nova-mss-weda-integration

fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   - $1"; else echo "FAIL - $1 : attendu [$2], obtenu [$3]"; fail=1; fi; }
has()   { if printf '%s' "$3" | grep -qF -- "$2"; then echo "ok   - $1"; else echo "FAIL - $1 : [$2] absent de :"; printf '%s\n' "$3" | sed 's/^/       /'; fail=1; fi; }

# mk <chemin dans le workspace> <branche> : origine nue + clone sur <branche> ; un commit « base ».
mk() {
  local rel=$1 br=$2 o="$T/origins/$1.git" w="$T/ws/$1"
  mkdir -p "$o" "$(dirname "$w")"
  G init -q --bare "$o"
  G clone -q "$o" "$T/seed" 2>/dev/null
  ( cd "$T/seed" && G checkout -q -b "$br" && echo base > f.txt && G add f.txt && G commit -qm base && G push -q origin "$br" )
  rm -rf "$T/seed"
  if [ "$rel" = "." ]; then G clone -q -b "$br" "$o" "$T/ws.tmp" && cp -r "$T/ws.tmp/.git" "$T/ws/" && rm -rf "$T/ws.tmp" && G -C "$T/ws" checkout -q -- .
  else G clone -q -b "$br" "$o" "$w"; fi
}
# upstream <chemin> <branche> <contenu> : un commit poussé sur origin par quelqu'un d'autre.
upstream() {
  local c="$T/up-$RANDOM"
  G clone -q -b "$2" "$T/origins/$1.git" "$c" && ( cd "$c" && echo "$3" > f.txt && G commit -qam "$3" && G push -q origin "$2" ); rm -rf "$c"
}
# task <état> <id> : le task file de <id> passe à <état>, commité et poussé sur le plan de contrôle.
task() {
  local st=$1 id=$2 dir=tasks
  ( cd "$T/ws" && for f in tasks/*-"$id"_*.md tasks/archived/*-"$id"_*.md; do [ -e "$f" ] && G rm -q "$f"; done
    [ "$st" = archived ] && dir=tasks/archived; mkdir -p "$dir"
    echo "# $id" > "$dir/$st-${id}_titre.md" && G add "$dir" && G commit -qm "$id $st" && G push -q origin develop )
}
# local_task <état> <id> : comme task, mais commité sans push (le plan local diverge d'origin).
local_task() {
  local st=$1 id=$2
  ( cd "$T/ws" && for f in tasks/*-"$id"_*.md; do [ -e "$f" ] && G mv "$f" "tasks/$st-${id}_titre.md"; done; G commit -qm "local $id $st" )
}
# onbranch <chemin> <branche> [nopush] : le clone passe sur <branche> avec un commit, poussé sauf nopush.
onbranch() {
  ( cd "$T/ws/$1" && G checkout -q -b "$2" && echo "travail $2" > t.txt && G add t.txt && G commit -qm "travail" \
    && { [ "${3:-}" = nopush ] || G push -q origin "$2"; } )
}
# home : chaque clone revient sur sa branche d'intégration (remise à zéro des tests, jamais l'outil).
home() {
  for r in Api/Mail Client/Mobile; do G -C "$T/ws/$r" checkout -q -f develop; G -C "$T/ws/$r" clean -qfd; done
  G -C "$T/ws/Client/Angular" checkout -q -f "$ANG"; G -C "$T/ws/Client/Angular" clean -qfd
}
run() { FORGE_ROOT="$T/ws" bash "$H/preflight.sh" "$@" 2>&1; }
cur() { G -C "$T/ws/$1" symbolic-ref --short HEAD; }
head_of() { G -C "$T/ws/$1" rev-parse HEAD; }
origin_of() { G --git-dir="$T/origins/$1.git" rev-parse "$2"; }

mkdir -p "$T/ws/tasks/archived" "$T/ws/Tools/tasks"
mk . develop
cp "$H/../tasks/task-file.sh" "$T/ws/Tools/tasks/"
for r in Api/Mail Api/Mcp Client/Blazor Client/Mobile Dtos Sdk interop/interop.cda.parser; do mk "$r" develop; done
mk Client/Angular "$ANG"
for b in next master; do upstream Client/Angular "$ANG" "$b"; ( c="$T/nm"; G clone -q -b "$ANG" "$T/origins/Client/Angular.git" "$c" && G -C "$c" push -q origin "$ANG:$b"; rm -rf "$c" ); done
mkdir -p "$T/ws/Host/Modules"     # comme sur le poste : pas de .git

# 1. Tout est déjà sur sa branche d'intégration.
out=$(run); rc=$?
check "tout sur l'intégration -> 0" 0 "$rc"
has   "host sans .git ignoré" "pas un dépôt git — ignoré" "$out"
check "aucune bascule" 0 "$(printf '%s\n' "$out" | grep -c 'basculé')"

# 2. Branche d'une task done-, arbre propre, commits poussés -> bascule, intégration à jour, branche gardée.
task done task-467; onbranch Api/Mail fix/hpf-task-467-biologie; upstream Api/Mail develop v2
out=$(run); rc=$?
check "done propre -> 0" 0 "$rc"
check "api-mail basculé sur develop" develop "$(cur Api/Mail)"
check "develop mis à jour sur origin/develop" "$(origin_of Api/Mail develop)" "$(head_of Api/Mail)"
check "la branche quittée existe encore" 0 "$(G -C "$T/ws/Api/Mail" rev-parse -q --verify refs/heads/fix/hpf-task-467-biologie >/dev/null; echo $?)"
has   "trace : branche quittée, task, état, arrivée" "basculé : fix/hpf-task-467-biologie (task-467 en done-) → develop @" "$out"
home

# 3. Arbre sale : un refus par motif, sans changement de branche ni de fichier.
onbranch Api/Mail fix/hpf-task-467-sale
echo modifié > "$T/ws/Api/Mail/f.txt"
out=$(run); rc=$?
check "modification suivie -> 1" 1 "$rc"
has   "modification suivie : raison" "arbre sale" "$out"
has   "modification suivie : le fichier est cité" "f.txt" "$out"
check "modification suivie : pas de bascule" fix/hpf-task-467-sale "$(cur Api/Mail)"
check "modification suivie : fichier intact" modifié "$(cat "$T/ws/Api/Mail/f.txt")"
G -C "$T/ws/Api/Mail" checkout -q -- f.txt
echo indexé > "$T/ws/Api/Mail/i.txt"; G -C "$T/ws/Api/Mail" add i.txt
out=$(run); rc=$?
check "fichier indexé -> 1" 1 "$rc"
check "fichier indexé : pas de bascule" fix/hpf-task-467-sale "$(cur Api/Mail)"
G -C "$T/ws/Api/Mail" rm -q --cached i.txt
out=$(run); rc=$?
check "fichier non suivi -> 1" 1 "$rc"
has   "fichier non suivi : cité" "i.txt" "$out"
check "fichier non suivi : toujours là" indexé "$(cat "$T/ws/Api/Mail/i.txt")"
rm "$T/ws/Api/Mail/i.txt"
mkdir -p "$T/ws/Api/Mail/.serena"; echo cache > "$T/ws/Api/Mail/.serena/c"; echo .serena/ >> "$T/ws/Api/Mail/.git/info/exclude"
out=$(run); rc=$?
check "fichier ignoré (.serena/) -> bascule, 0" 0 "$rc"
check "fichier ignoré : basculé" develop "$(cur Api/Mail)"
home

# 3b. Commit non poussé sur la branche d'une task done-.
onbranch Api/Mail fix/hpf-task-467-local nopush
out=$(run); rc=$?
check "commit non poussé -> 1" 1 "$rc"
has   "commit non poussé : raison" "non poussé" "$out"
check "commit non poussé : pas de bascule" fix/hpf-task-467-local "$(cur Api/Mail)"
home

# 4. Task vivante : refus qui nomme la task et son état, arbre propre.
task wip task-468; onbranch Client/Mobile fix/hpf-task-468-vivante
out=$(run); rc=$?
check "task wip -> 1" 1 "$rc"
has   "task wip nommée" "task-468 en wip-" "$out"
check "task wip : pas de bascule" fix/hpf-task-468-vivante "$(cur Client/Mobile)"
task review task-468
out=$(run); rc=$?
check "task review -> 1" 1 "$rc"
has   "task review nommée" "task-468 en review-" "$out"
# 4b. Le plan local dit done-, origin dit wip- (recette ko poussée d'un autre poste) : l'état vivant l'emporte.
task wip task-468; local_task done task-468   # commit local non poussé : origin reste en wip-
check "fixture : plan local en done-" 1 "$(ls "$T/ws/tasks" | grep -c '^done-task-468_')"
out=$(run); rc=$?
check "local done-, origin wip- -> 1" 1 "$rc"
has   "l'état d'origin est cité" "task-468 en wip-" "$out"
G -C "$T/ws" reset -q --hard origin/develop
home

# 5. Task archivée dont la branche distante a été supprimée (squash par /merge) -> bascule.
task archived task-469; onbranch Client/Mobile fix/hpf-task-469-archivee
G -C "$T/ws/Client/Mobile" push -q origin --delete fix/hpf-task-469-archivee; G -C "$T/ws/Client/Mobile" fetch -q --prune origin
out=$(run); rc=$?
check "archivée, distante supprimée -> 0" 0 "$rc"
check "archivée : basculé" develop "$(cur Client/Mobile)"
has   "archivée : trace" "(task-469 en archived-)" "$out"
home

# 6. Branches non reconnues : manuelle, staging, et task-52 n'est pas task-529.
( cd "$T/ws/Api/Mail" && G checkout -q -b ma-branche )
out=$(run); rc=$?
check "branche manuelle -> 1" 1 "$rc"
has   "branche manuelle : raison" "branche non reconnue" "$out"
home
( cd "$T/ws/Api/Mail" && G checkout -q -b forge/hpf-staging-task-467-469-20261215-forge-1 && G push -q origin HEAD )
out=$(run); rc=$?
check "branche staging -> 1" 1 "$rc"
check "branche staging : pas de bascule" forge/hpf-staging-task-467-469-20261215-forge-1 "$(cur Api/Mail)"
home
task done task-529; onbranch Api/Mail feat/hpf-task-52-court
out=$(run); rc=$?
check "task-52 (absente) n'est pas task-529 -> 1" 1 "$rc"
has   "task-52 : aucun task file" "task-52 : aucun task file" "$out"
home
onbranch Api/Mail feat/task-529-ancien-nom
out=$(run); rc=$?
check "ancien nom feat/task-529-… reconnu -> 0" 0 "$rc"
home

# 7. client-angular : cible feature/nova-mss-weda-integration, jamais next ni master.
task done task-470; onbranch Client/Angular fix/hpf-task-470-angular; upstream Client/Angular "$ANG" a2
out=$(run); rc=$?
check "client-angular done -> 0" 0 "$rc"
check "client-angular sur sa branche d'intégration" "$ANG" "$(cur Client/Angular)"
check "client-angular à jour" "$(origin_of Client/Angular "$ANG")" "$(head_of Client/Angular)"
check "aucune branche locale next ni master" 0 "$(G -C "$T/ws/Client/Angular" branch --list next master | grep -c .)"
home

# 8. --repos : seuls les repos de la task, et client-angular toujours.
onbranch Client/Mobile fix/hpf-task-468-hors-perimetre
onbranch Client/Angular fix/hpf-task-470-toujours
out=$(run --repos api-mail,forge); rc=$?
check "--repos : client-mobile non contrôlé, angular basculé -> 0" 0 "$rc"
check "--repos : client-mobile laissé" fix/hpf-task-468-hors-perimetre "$(cur Client/Mobile)"
check "--repos : client-angular contrôlé et basculé" "$ANG" "$(cur Client/Angular)"
home

# 9. Usage.
FORGE_ROOT="$T/ws" bash "$H/preflight.sh" --inconnu >/dev/null 2>&1; rc=$?
check "option inconnue -> 64" 64 "$rc"

exit "$fail"
