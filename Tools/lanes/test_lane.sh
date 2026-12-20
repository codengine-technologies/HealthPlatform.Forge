#!/usr/bin/env bash
# Tests de Tools/lanes/lane.sh — deux couloirs (clones A et B) sur un origin nu jetable.
#   bash Tools/lanes/test_lane.sh
set -u

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t

fail=0
check() {  # check <libellé> <attendu> <obtenu>
  if [ "$2" = "$3" ]; then echo "ok   - $1"; else echo "FAIL - $1 : attendu [$2], obtenu [$3]"; fail=1; fi
}

# Faux plan de contrôle : les vrais outils copiés, des tasks, le .gitattributes du dépôt.
git init -q --bare -b develop "$T/origin.git"
git clone -q "$T/origin.git" "$T/seed" 2>/dev/null
mkdir -p "$T/seed/Tools/lanes" "$T/seed/Tools/tasks" "$T/seed/tasks/archived" "$T/seed/metrics"
cp "$HERE/lane.sh" "$T/seed/Tools/lanes/"; cp "$HERE/../tasks/task-file.sh" "$T/seed/Tools/tasks/"
cp "$HERE/../../.gitattributes" "$T/seed/.gitattributes"
printf '# t\r\n\r\n**Repos**: api-mail\r\n**Epic**: E001\r\n' > "$T/seed/tasks/todo-task-101_simple.md"
printf '# t\r\n\r\n**Repos**: api-mail, dtos-mss\r\n' > "$T/seed/tasks/todo-task-102_contrat_a.md"
printf '# t\r\n\r\n**Repos**: sdk, dtos-mss, client-mobile\r\n' > "$T/seed/tasks/todo-task-103_contrat_b.md"
# Champ Repos sur plusieurs lignes (tasks du plan de contrôle) : le Couloir va après le champ, pas dedans (task-525).
printf '# t\r\n\r\n**Repos**: forge, api-mail *(note\r\nsuite de la note)*\r\n**Dependencies**: aucune\r\n' \
  > "$T/seed/tasks/todo-task-104_repos_multiligne.md"
for id in 105 106; do cp "$T/seed/tasks/todo-task-101_simple.md" "$T/seed/tasks/todo-task-${id}_simple.md"; done
echo '{"n":0}' > "$T/seed/metrics/timings.jsonl"
git -C "$T/seed" checkout -q -b develop
git -C "$T/seed" add -A && git -C "$T/seed" commit -q -m init && git -C "$T/seed" push -q origin develop
for l in A B; do git clone -q -b develop "$T/origin.git" "$T/$l" 2>/dev/null; done
lane() {  # lane <A|B> <args…>
  local l=$1; shift
  FORGE_ROOT="$T/$l" FORGE_LANE="couloir-$l" bash "$T/$l/Tools/lanes/lane.sh" "$@"
}

# --- id
check "id : FORGE_LANE fait foi" "couloir-A" "$(lane A id)"

# --- claim : A prend 101, B arrive après sans avoir fetché -> 3
# Fins de ligne du task file avant la réservation : CRLF sous Windows (autocrlf), LF sous Linux.
crlf_before=$(tr -cd '\r' < "$T/A/tasks/todo-task-101_simple.md" | wc -c)
out=$(lane A claim task-101 2>/dev/null); rc=$?
check "claim : A réserve task-101" "0" "$rc"
check "claim : chemin wip imprimé" "tasks/wip-task-101_simple.md" "$out"
f="$T/A/tasks/wip-task-101_simple.md"
check "claim : champ Couloir écrit juste après Repos" "**Couloir**: couloir-A" \
  "$(sed -n 4p "$f" | tr -d '\r')"
# Fins de ligne conservées : un task file CRLF le reste (une ligne de plus, donc un CR de plus), un
# task file LF le reste. Le $(…) de Git Bash retire les CR, d'où le comptage par tr sur le fichier.
cr=$(tr -cd '\r' < "$f" | wc -c)
if [ "$crlf_before" -gt 0 ]; then expected_cr=$((crlf_before + 1)); else expected_cr=0; fi
check "claim : fins de ligne du task file conservées" "$expected_cr" "$cr"
lane B claim task-101 >/dev/null 2>&1; rc=$?
check "claim : B ne reprend pas une task déjà prise" "3" "$rc"
check "claim : B a récupéré la réservation de A" "yes" \
  "$([ -f "$T/B/tasks/wip-task-101_simple.md" ] && echo yes || echo no)"

# --- claim : course — B a un commit local non poussé quand A pousse ; B doit fusionner puis gagner 102
lane A sync "chore: note A" >/dev/null 2>&1
echo "note B" > "$T/B/tasks/note-b.txt"; git -C "$T/B" add tasks/note-b.txt; git -C "$T/B" commit -q -m "note B"
out=$(lane B claim task-102 2>/dev/null); rc=$?
check "claim : B réserve task-102 malgré un develop distant avancé" "0" "$rc"
check "claim : la réservation de B est sur origin" "yes" \
  "$(git -C "$T/origin.git" ls-tree -r --name-only develop | grep -q 'wip-task-102' && echo yes || echo no)"

# --- porteur de contrat : 103 touche dtos-mss, déjà pris par 102 -> 4, task laissée en todo
lane A claim task-103 >/dev/null 2>&1; rc=$?
check "claim : porteur de contrat occupé -> 4" "4" "$rc"
check "claim : 103 reste en todo" "yes" \
  "$([ -f "$T/A/tasks/todo-task-103_contrat_b.md" ] && echo yes || echo no)"

# --- sync : ajouts concurrents à timings.jsonl, fusion union sans conflit
echo '{"n":"A"}' >> "$T/A/metrics/timings.jsonl"
echo '{"n":"B"}' >> "$T/B/metrics/timings.jsonl"
lane A sync "chore: mesures A" metrics/timings.jsonl >/dev/null 2>&1; rcA=$?
lane B sync "chore: mesures B" metrics/timings.jsonl >/dev/null 2>&1; rcB=$?
check "sync : A pousse" "0" "$rcA"
check "sync : B fusionne (union) et pousse" "0" "$rcB"
check "sync : les deux lignes sont gardées" "2" \
  "$(git -C "$T/origin.git" show develop:metrics/timings.jsonl | grep -cE '"n":"(A|B)"')"

# --- sync : bit d'exécution (2026-12-10 : deux scripts poussés en 100644, « Permission denied » sur les VM)
mode_on_origin() { git -C "$T/origin.git" ls-tree develop -- "$1" | cut -d' ' -f1; }
git -C "$T/A" pull -q --no-rebase origin develop 2>/dev/null
# Sans #! : Git for Windows marque exécutable un fichier qui commence par #!, et masquerait le défaut.
# GitKraken (libgit2) ne le fait pas : c'est ainsi que Tools/repos/ est parti en 100644 (61ffe080).
printf 'echo a\n' > "$T/A/Tools/a.sh"; chmod -x "$T/A/Tools/a.sh"
lane A sync "chore: outil a" Tools/a.sh >/dev/null 2>&1; rc=$?
check "sync chemins : nouveau script poussé" "0" "$rc"
check "sync chemins : script poussé en 100755" "100755" "$(mode_on_origin Tools/a.sh)"
check "sync chemins : index réel réaligné, rien en attente" "" "$(git -C "$T/A" status --porcelain -- Tools/a.sh)"

# Un bit posé à la main dans l'index (update-index --chmod) survit au commit par chemins.
printf '#!/bin/sh\necho b\n' > "$T/A/Tools/b.txt"; git -C "$T/A" add Tools/b.txt
git -C "$T/A" commit -q -m "b" && git -C "$T/A" push -q origin HEAD:develop
git -C "$T/A" update-index --chmod=+x Tools/b.txt; chmod +x "$T/A/Tools/b.txt"
lane A sync "chore: b exécutable" Tools/b.txt >/dev/null 2>&1
check "sync chemins : bit posé dans l'index conservé" "100755" "$(mode_on_origin Tools/b.txt)"

# Le commit par chemins n'emporte pas ce qui est indexé ailleurs.
echo autre > "$T/A/autre.txt"; git -C "$T/A" add autre.txt
echo x > "$T/A/Tools/c.sh"
lane A sync "chore: c" Tools/c.sh >/dev/null 2>&1
check "sync chemins : un fichier indexé hors des chemins n'est pas commité" "" \
  "$(git -C "$T/origin.git" ls-tree --name-only develop -- autre.txt)"
check "sync chemins : il reste indexé" "A  autre.txt" "$(git -C "$T/A" status --porcelain -- autre.txt)"

# Sans chemins : ce qui est indexé part, scripts en 100755.
echo y > "$T/A/Tools/d.sh"; chmod -x "$T/A/Tools/d.sh"; git -C "$T/A" add Tools/d.sh
lane A sync "chore: d et autre" >/dev/null 2>&1
check "sync sans chemins : script indexé poussé en 100755" "100755" "$(mode_on_origin Tools/d.sh)"
check "sync sans chemins : le reste de l'index est poussé" "autre.txt" \
  "$(git -C "$T/origin.git" ls-tree --name-only develop -- autre.txt)"

# --- sync : le journal de mesure part toujours (task-539 : 180 lignes de forge-3 jamais poussées, parce que
# chaque commit du plan de contrôle ne nommait que le task file)
journal_on_origin() { git -C "$T/origin.git" show develop:metrics/timings.jsonl | grep -c "\"n\":\"$1\""; }
echo '{"n":"J1"}' >> "$T/A/metrics/timings.jsonl"
echo e > "$T/A/Tools/e.txt"
lane A sync "chore: e" Tools/e.txt >/dev/null 2>&1
check "sync chemins : le journal modifié part sans être nommé" "1" "$(journal_on_origin J1)"
check "sync chemins : journal réaligné, rien en attente" "" \
  "$(git -C "$T/A" status --porcelain -- metrics/timings.jsonl)"
echo '{"n":"J2"}' >> "$T/A/metrics/timings.jsonl"
lane A sync "chore: mesures seules" >/dev/null 2>&1
check "sync sans chemins : le journal modifié part sans être indexé" "1" "$(journal_on_origin J2)"
# Journal absent du disque (revue task-539) : sa suppression ne part jamais avec un sync sans chemins.
mv "$T/A/metrics/timings.jsonl" "$T/journal.bak"
echo f > "$T/A/Tools/f.txt"; git -C "$T/A" add Tools/f.txt
lane A sync "chore: f" >/dev/null 2>&1
check "sync sans chemins : journal absent du disque, le sync a bien poussé" "Tools/f.txt" \
  "$(git -C "$T/origin.git" ls-tree --name-only develop -- Tools/f.txt)"
check "sync sans chemins : journal absent du disque, pas supprimé sur origin" "1" "$(journal_on_origin J2)"
git -C "$T/A" reset -q -- metrics/timings.jsonl 2>/dev/null; mv "$T/journal.bak" "$T/A/metrics/timings.jsonl"

# --- claim : champ Repos sur plusieurs lignes (task-525) : Couloir après la fin du champ
git -C "$T/A" checkout -q develop
lane A claim task-104 >/dev/null 2>&1; rc=$?
check "claim multiligne : task-104 réservée" "0" "$rc"
f="$T/A/tasks/wip-task-104_repos_multiligne.md"
check "claim multiligne : Repos intact" "suite de la note)*" "$(sed -n 4p "$f" | tr -d '\r')"
check "claim multiligne : Couloir juste après le champ" "**Couloir**: couloir-A" "$(sed -n 5p "$f" | tr -d '\r')"
check "claim multiligne : champ suivant conservé" "**Dependencies**: aucune" "$(sed -n 6p "$f" | tr -d '\r')"

# --- claim (task-575) : /start a écrit une mesure avant que B pousse les siennes.
journal=metrics/timings.jsonl
check_measure() {
  check "claim : mesure $1 présente une fois dans A" 1 "$(tr -d '\r' < "$T/A/$journal" | grep -Fxc "{\"n\":\"$1\"}")"
}
echo '{"n":"locale"}' >> "$T/A/$journal"
printf '%s\n' '{"n":"distante1"}' '{"n":"distante2"}' >> "$T/B/$journal"
lane B sync "chore: mesures concurrentes" "$journal" || exit 1
out=$(lane A claim task-105); rc=$?
check "claim : mesure en attente et journal distant avancé" 0 "$rc"
check "claim : seul le chemin est imprimé" "tasks/wip-task-105_simple.md" "$out"
check "claim : task-105 réservée sur origin" "tasks/wip-task-105_simple.md" \
  "$(git -C "$T/origin.git" ls-tree --name-only develop -- tasks/wip-task-105_simple.md)"
for n in locale distante1 distante2; do check_measure "$n"; done

# Les refus métier conservent les ajouts des deux couloirs.
for pair in 101:3 103:4; do
  echo "{\"n\":\"A$pair\"}" >> "$T/A/$journal"
  echo "{\"n\":\"B$pair\"}" >> "$T/B/$journal"
  lane B sync "chore: mesure $pair" "$journal" || exit 1
  lane A claim "task-${pair%:*}" >/dev/null 2>&1; rc=$?
  check "claim : refus $pair malgré les mesures concurrentes" "${pair#*:}" "$rc"
  check_measure "A$pair"
  check_measure "B$pair"
done

# Le premier push est refusé, le suivant passe. Pas de délai dans le bac à sable.
mkdir "$T/bin"
: > "$T/A/.git/essais"
printf '#!/bin/sh\nexit 0\n' > "$T/bin/sleep"
cat > "$T/A/.git/hooks/pre-push" <<'HOOK'
#!/bin/sh
echo tentative >> .git/essais
[ "$(wc -l < .git/essais)" -gt 1 ]
HOOK
chmod +x "$T/bin/sleep" "$T/A/.git/hooks/pre-push"
echo '{"n":"reessai"}' >> "$T/A/$journal"
PATH="$T/bin:$PATH" lane A claim task-106 >/dev/null 2>&1; rc=$?
check "claim : réservation après refus du premier push" 0 "$rc"
check "claim : deux tentatives" 2 "$(grep -c tentative "$T/A/.git/essais")"
check_measure reessai
rm "$T/A/.git/hooks/pre-push"

# Échec du fetch, puis conflit réel hors journal.
echo '{"n":"reseau"}' >> "$T/A/$journal"
echo local > "$T/A/prive.txt"; git -C "$T/A" add prive.txt
git -C "$T/A" remote set-url origin "$T/introuvable"
lane A claim task-103 >/dev/null 2>&1; rc=$?
check "claim : origine inaccessible" 2 "$rc"
check_measure reseau
check "claim : fichier hors périmètre toujours indexé" "A  prive.txt" "$(git -C "$T/A" status --porcelain -- prive.txt)"
check "claim : fichier hors périmètre absent du commit local" "" "$(git -C "$T/A" ls-tree HEAD -- prive.txt)"
git -C "$T/A" reset -q -- prive.txt
git -C "$T/A" remote set-url origin "$T/origin.git"
echo '{"n":"conflit"}' >> "$T/A/$journal"
echo local > "$T/A/Tools/e.txt"
echo distant > "$T/B/Tools/e.txt"
echo '{"n":"autre"}' >> "$T/B/$journal"
lane B sync "chore: conflit hors journal" Tools/e.txt || exit 1
lane A claim task-103 >"$T/sortie" 2>&1; rc=$?
check "claim : conflit hors journal" 1 "$rc"
check "claim : diagnostic de fusion annulée" "lane.sh : conflit en fusionnant origin/develop dans le plan de contrôle — fusion annulée" "$(cat "$T/sortie")"
check "claim : travail local conservé" local "$(cat "$T/A/Tools/e.txt")"
check "claim : aucune fusion en cours" "" "$(git -C "$T/A" rev-parse -q --verify MERGE_HEAD)"
check_measure conflit


# --- garde : hors develop -> 64
git -C "$T/A" checkout -q -b autre
lane A sync "x" >/dev/null 2>&1; rc=$?
check "garde : plan de contrôle hors develop -> 64" "64" "$rc"

[ "$fail" -eq 0 ] && echo "TOUS LES TESTS PASSENT" || { echo "ÉCHECS"; exit 1; }
