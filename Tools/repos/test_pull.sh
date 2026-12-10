#!/usr/bin/env bash
# Tests de Tools/repos/pull.sh contre des dépôts jetables (origines nues locales, aucun réseau).
#   bash Tools/repos/test_pull.sh
set -u
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
G() { git -c init.defaultBranch=develop -c core.autocrlf=false "$@"; }

fail=0
check() { if [ "$2" = "$3" ]; then echo "ok   - $1"; else echo "FAIL - $1 : attendu [$2], obtenu [$3]"; fail=1; fi; }
has()   { if printf '%s' "$3" | grep -qF -- "$2"; then echo "ok   - $1"; else echo "FAIL - $1 : [$2] absent de :"; printf '%s\n' "$3" | sed 's/^/       /'; fail=1; fi; }

# mk <chemin dans le workspace> <branche> : origine nue + clone sur <branche> ; un commit « base ».
mk() {
  local rel=$1 br=$2 o="$T/origins/$1.git" w="$T/ws/$1"
  mkdir -p "$o" "$(dirname "$w")"
  G init -q --bare "$o"
  G clone -q "$o" "$T/seed-$$" 2>/dev/null
  ( cd "$T/seed-$$" && G checkout -q -b "$br" && echo base > f.txt && G add f.txt && G commit -qm base && G push -q origin "$br" )
  rm -rf "$T/seed-$$"
  if [ "$rel" = "." ]; then G clone -q -b "$br" "$o" "$T/ws.tmp" && cp -r "$T/ws.tmp/.git" "$T/ws/" && rm -rf "$T/ws.tmp" && G -C "$T/ws" checkout -q -- .
  else G clone -q -b "$br" "$o" "$w"; fi
}
# upstream <chemin> <branche> <contenu> : un commit poussé sur origin par quelqu'un d'autre.
upstream() {
  local c="$T/up-$RANDOM"
  G clone -q -b "$2" "$T/origins/$1.git" "$c" && ( cd "$c" && echo "$3" > f.txt && G commit -qam "$3" && G push -q origin "$2" ); rm -rf "$c"
}
run() { FORGE_ROOT="$T/ws" bash "$H/pull.sh" 2>&1; }
head_of() { G -C "$T/ws/$1" rev-parse HEAD; }
origin_of() { G --git-dir="$T/origins/$1.git" rev-parse "$2"; }

mkdir -p "$T/ws"
mk . develop
for r in Api/Mail Api/Mcp Client/Blazor Client/Mobile Dtos Sdk interop/interop.cda.parser; do mk "$r" develop; done
mk Client/Angular feature/nova-mss-weda-integration
mkdir -p "$T/ws/Host/Modules"     # comme sur le poste : pas de .git

# 1. Tout à jour.
out=$(run); rc=$?
check "tout à jour -> 0" 0 "$rc"
has   "host sans .git ignoré, pas un échec" "pas un dépôt git — ignoré" "$out"

# 2. En retard : avance rapide, sur chaque dépôt et sur le plan de contrôle.
upstream Api/Mail develop v2; upstream . develop cp2
out=$(run); rc=$?
check "en retard -> 0" 0 "$rc"
check "api-mail avancé sur origin/develop" "$(origin_of Api/Mail develop)" "$(head_of Api/Mail)"
check "plan de contrôle avancé sur origin/develop" "$(origin_of . develop)" "$(head_of .)"
has   "le rapport dit « mis à jour »" "mis à jour" "$out"
check "plan de contrôle avancé sans CLAUDE.md : aucun avertissement" "0" "$(printf '%s\n' "$out" | grep -c ATTENTION)"

# 2c. CLAUDE.md ou la config des hooks change : une session en cours garde l'ancienne version.
cp_commit() {  # cp_commit <fichier> <contenu> [mode] : commit poussé sur le plan de contrôle par un tiers
  local c="$T/cp-$RANDOM"; G clone -q -b develop "$T/origins/..git" "$c"
  mkdir -p "$c/$(dirname "$1")"; printf '%s\n' "$2" > "$c/$1"
  ( cd "$c" && G add "$1" && { [ "${3:-}" = "-x" ] && G update-index --chmod=-x "$1" || true; } \
    && G commit -qm "maj $1" && G push -q origin develop ); rm -rf "$c"
}
cp_commit CLAUDE.md "règles v2"; cp_commit .claude/settings.json '{}'
out=$(run); rc=$?
check "CLAUDE.md changé -> 0 (un avertissement, pas un échec)" 0 "$rc"
has   "CLAUDE.md changé : signalé" "ATTENTION : CLAUDE.md a changé" "$out"
has   "settings.json changé : signalé" "ATTENTION : .claude/settings.json a changé" "$out"

# 2d. Un script du plan de contrôle sans bit d'exécution dans git est signalé.
cp_commit Tools/x/outil.sh "echo x" -x
out=$(run); rc=$?
check "script en 100644 -> 0 (avertissement)" 0 "$rc"
has   "script en 100644 : signalé" "ATTENTION : Tools/x/outil.sh n'est pas exécutable dans git" "$out"
( c="$T/cpx"; G clone -q -b develop "$T/origins/..git" "$c" && cd "$c" && G update-index --chmod=+x Tools/x/outil.sh \
  && G commit -qm "+x" && G push -q origin develop; rm -rf "$c" )
out=$(run)
check "script en 100755 : plus d'avertissement" "0" "$(printf '%s\n' "$out" | grep -c "outil.sh n'est pas")"

# 2b. Un `merge.ff = false` dans la config git ne doit jamais produire de commit de fusion.
G -C "$T/ws/Api/Mail" config merge.ff false
upstream Api/Mail develop v3
out=$(run); rc=$?
check "merge.ff=false : HEAD = origin/develop, aucun commit de fusion" "$(origin_of Api/Mail develop)" "$(head_of Api/Mail)"
G -C "$T/ws/Api/Mail" config --unset merge.ff

# 3. Client/Angular : uniquement la branche d'intégration, jamais next ni master.
( c="$T/ang-next"; G clone -q -b feature/nova-mss-weda-integration "$T/origins/Client/Angular.git" "$c" \
  && cd "$c" && G checkout -q -b next && echo n > f.txt && G commit -qam n && G push -q origin next \
  && G checkout -q -b master && G push -q origin master; rm -rf "$c" )
upstream Client/Angular feature/nova-mss-weda-integration a2
out=$(run); rc=$?
check "angular : avancé sur origin/feature/nova-mss-weda-integration" \
  "$(origin_of Client/Angular feature/nova-mss-weda-integration)" "$(head_of Client/Angular)"
check "angular : toujours sur la branche d'intégration" "feature/nova-mss-weda-integration" \
  "$(G -C "$T/ws/Client/Angular" symbolic-ref --short HEAD)"
check "angular : next et master jamais récupérés" "" \
  "$(G -C "$T/ws/Client/Angular" for-each-ref --format='%(refname)' 'refs/remotes/origin/next' 'refs/remotes/origin/master' 'refs/heads/next' 'refs/heads/master')"

# 4. Sur une autre branche : laissé tel quel, signalé, sortie 1.
G -C "$T/ws/Api/Mcp" checkout -q -b feat/task-1-x
upstream Api/Mcp develop m2
out=$(run); rc=$?
check "autre branche -> 1" 1 "$rc"
check "autre branche : aucune bascule" "feat/task-1-x" "$(G -C "$T/ws/Api/Mcp" symbolic-ref --short HEAD)"
has   "autre branche : signalé" "api-mcp         NON MIS À JOUR : sur feat/task-1-x" "$out"
G -C "$T/ws/Api/Mcp" checkout -q develop

# 5. Divergé : develop local avec un commit absent d'origin, et origin a avancé. Aucune fusion.
( cd "$T/ws/Dtos" && echo local > g.txt && G add g.txt && G commit -qm local )
upstream Dtos develop d2
before=$(head_of Dtos)
out=$(run); rc=$?
check "divergé -> 1" 1 "$rc"
check "divergé : HEAD inchangée" "$before" "$(head_of Dtos)"
has   "divergé : signalé" "dtos-mss        NON MIS À JOUR : develop local divergé" "$out"
G -C "$T/ws/Dtos" reset -q --hard origin/develop

# 6. Modification locale qui serait écrasée : rien ne bouge, signalé.
upstream Sdk develop s2
echo "travail en cours" > "$T/ws/Sdk/f.txt"
before=$(head_of Sdk)
out=$(run); rc=$?
check "modif. locale en conflit -> 1" 1 "$rc"
check "modif. locale : HEAD inchangée" "$before" "$(head_of Sdk)"
check "modif. locale : travail conservé" "travail en cours" "$(cat "$T/ws/Sdk/f.txt")"
G -C "$T/ws/Sdk" checkout -q -- f.txt

# 7. Modification locale sans rapport : avance rapide, travail conservé.
echo "note" > "$T/ws/Sdk/autre.txt"
out=$(run); rc=$?
check "modif. locale sans rapport -> 0" 0 "$rc"
check "modif. locale sans rapport : avancé" "$(origin_of Sdk develop)" "$(head_of Sdk)"
check "modif. locale sans rapport : conservée" "note" "$(cat "$T/ws/Sdk/autre.txt")"

# 8. Commit local non poussé, origin sans nouveauté : rien à faire, pas un échec.
( cd "$T/ws/Client/Blazor" && echo l > h.txt && G add h.txt && G commit -qm l )
out=$(run); rc=$?
check "en avance seulement -> 0" 0 "$rc"
has   "en avance : signalé" "non poussé" "$out"

# 9. Origine injoignable : signalé, sortie 1.
G -C "$T/ws/Client/Mobile" remote set-url origin "$T/absente.git"
out=$(run); rc=$?
check "origine injoignable -> 1" 1 "$rc"
has   "origine injoignable : signalé" "client-mobile   NON MIS À JOUR : fetch origin develop en échec" "$out"
G -C "$T/ws/Client/Mobile" remote set-url origin "$T/origins/Client/Mobile.git"

# 10. Dépôt absent (VM sans ce clone) : ignoré, pas un échec.
rm -rf "$T/ws/interop"
out=$(run); rc=$?
check "dépôt absent -> 0" 0 "$rc"
has   "dépôt absent : signalé" "interop-cda     absent — ignoré" "$out"

# 11. Usage.
FORGE_ROOT="$T/ws" bash "$H/pull.sh" x >/dev/null 2>&1; check "argument inattendu -> 64" 64 "$?"

[ "$fail" -eq 0 ] && echo "TOUS LES TESTS PASSENT" || { echo "ÉCHECS"; exit 1; }
