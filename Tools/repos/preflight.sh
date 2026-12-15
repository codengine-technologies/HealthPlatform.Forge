#!/usr/bin/env bash
# Pré-flight de /start et de /forge : chaque dépôt automatisé doit être sur sa branche d'intégration.
# Un dépôt resté sur la branche d'une task FINIE y est ramené par l'outil, quand rien ne peut s'y
# perdre (task-533, décision humaine du 2026-12-15).
#
#   Tools/repos/preflight.sh                    # depuis la racine du workspace
#   Tools/repos/preflight.sh --repos api-mail,client-mobile
#                                               # `**Pré-flight**: limité aux Repos` : seuls ces dépôts,
#                                               # et client-angular dans tous les cas
#   FORGE_ROOT=/chemin Tools/repos/preflight.sh
#
# Constat du 2026-12-15 : /pilote 530 532 470 a vu ses trois /start refusés au pré-flight. Les VM
# étaient restées sur la branche de leur task précédente, déjà en done-, avec un arbre propre :
# /review finit sur la branche de la task, et c'est /merge, joué sur le poste, qui ramène les clones.
#
# Bascule permise seulement si TOUT tient, sinon refus avec la raison :
#   - arbre propre : ni modification suivie, ni fichier indexé, ni fichier non suivi (les fichiers
#     ignorés par git ne comptent pas, .serena/ compris) ;
#   - branche d'une task reconnue : {feat|fix|chore}/task-NNN-… ou {feat|fix|chore}/hpf-task-NNN-… ;
#   - task finie : done- ou archived-, dans le plan de contrôle local ET sur origin/develop (un état
#     vivant d'un côté l'emporte : une recette ko poussée d'un autre poste rend la task à wip-) ;
#   - rien de non poussé : chaque commit est sur une branche distante. Exception : une task archivée,
#     dont /merge a squashé la PR et supprimé la branche distante.
# Une task todo-, wip-, review- ou sans task file, une branche manuelle ou staging : refus.
#
# Cible : la branche d'intégration seule, develop ou feature/nova-mss-weda-integration pour
# client-angular. Jamais next ni master. Après la bascule : fetch et avance rapide, comme pull.sh.
# La branche quittée n'est pas supprimée (travail de /merge). Rien n'est forcé : ni checkout -f, ni
# reset, ni stash, ni clean ; si git refuse, le dépôt est refusé avec son message.
#
# Une ligne par dépôt. Une bascule s'écrit « basculé : {branche} ({task} en {état}-) → {cible} @{sha} » ;
# /start recopie ces lignes dans la note de tête de `## Branches` du task file réservé.
#
# Sorties : 0 chaque dépôt contrôlé est sur sa branche d'intégration (après bascule éventuelle) ;
#           1 au moins un refus (liste sur la sortie) ; 64 usage.
set -u

usage() { echo "usage : Tools/repos/preflight.sh [--repos clé,clé…]   (FORGE_ROOT pour une autre racine)" >&2; exit 64; }
only=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --repos) [ "$#" -ge 2 ] || usage; only=$(printf '%s' "$2" | tr ', ' '\n\n' | sed '/^$/d'); shift 2 ;;
    *) usage ;;
  esac
done

H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=${FORGE_ROOT:-$(cd "$H/../.." && pwd)}
TASKFILE="$H/../tasks/task-file.sh"
INTEGRATION_ANGULAR="feature/nova-mss-weda-integration"

# clé|chemin|branche d'intégration — même liste que pull.sh, sans le plan de contrôle.
REPOS="api-mail|Api/Mail|develop
api-mcp|Api/Mcp|develop
client-blazor|Client/Blazor|develop
client-mobile|Client/Mobile|develop
dtos-mss|Dtos|develop
sdk|Sdk|develop
host|Host/Modules|develop
interop-cda|interop/interop.cda.parser|develop
client-angular|Client/Angular|$INTEGRATION_ANGULAR"

fail=0
line() { printf '%-15s %s\n' "$1" "$2"; }
refuse() { line "$1" "REFUS : $2"; fail=1; }

# État d'une task sur origin/develop du plan de contrôle (vide si introuvable ou hors ligne).
git -C "$ROOT" fetch --quiet origin develop 2>/dev/null
remote_state() {
  git -C "$ROOT" ls-tree --name-only origin/develop tasks/ tasks/archived/ 2>/dev/null \
    | sed 's#.*/##' | grep -E "^(todo|wip|review|done|archived)-$1(_.*)?\.md$" | head -1 | cut -d- -f1
}

# Verdict sur la branche courante : « OK {task} {état} » si la bascule est permise, sinon la raison.
verdict() {
  local dir=$1 br=$2 id st path rs dirty n
  case "$br" in
    feat/*|fix/*|chore/*) ;;
    *) echo "branche non reconnue ($br : branche manuelle ou staging, la forge ne la rattache à aucune task)"; return ;;
  esac
  id=$(printf '%s' "$br" | sed -nE 's#^(feat|fix|chore)/(hpf-)?(task-[0-9]+)-.+$#\3#p')
  [ -n "$id" ] || { echo "branche non reconnue ($br)"; return; }
  path=$(FORGE_ROOT="$ROOT" bash "$TASKFILE" path "$id" 2>/dev/null); case $? in
    0) ;; 2) echo "$id : plusieurs task files"; return ;; *) echo "$id : aucun task file"; return ;;
  esac
  st=${path##*/}; st=${st%%-*}
  rs=$(remote_state "$id")
  case "$rs" in todo|wip|review) st=$rs ;; esac
  case "$st" in done|archived) ;; *) echo "$id en $st- : cycle en cours"; return ;; esac
  dirty=$(git -C "$dir" status --porcelain 2>/dev/null)
  if [ -n "$dirty" ]; then
    echo "arbre sale : $(printf '%s\n' "$dirty" | head -5 | sed 's/^ *//' | paste -sd ',' - | sed 's/,/, /g')"; return
  fi
  if [ "$st" != archived ]; then
    n=$(git -C "$dir" rev-list --count HEAD --not --remotes 2>/dev/null || echo "?")
    [ "$n" = 0 ] || { echo "$n commit(s) non poussé(s) sur $br ($id en $st-)"; return; }
  fi
  echo "OK $id $st"
}

while IFS='|' read -r key path target; do
  if [ -n "$only" ] && [ "$key" != client-angular ] && ! printf '%s\n' "$only" | grep -qx -- "$key"; then continue; fi
  dir="$ROOT/$path"
  if [ ! -d "$dir" ]; then line "$key" "absent — ignoré"; continue; fi
  # Racine d'un dépôt seulement : sans .git, git répondrait pour le plan de contrôle (Host/Modules).
  prefix=$(git -C "$dir" rev-parse --show-prefix 2>/dev/null) || { line "$key" "pas un dépôt git — ignoré"; continue; }
  [ -z "$prefix" ] || { line "$key" "pas un dépôt git — ignoré"; continue; }
  case "$target" in next|master) refuse "$key" "cible interdite ($target)"; continue ;; esac

  current=$(git -C "$dir" symbolic-ref --quiet --short HEAD 2>/dev/null) || { refuse "$key" "HEAD détachée"; continue; }
  if [ "$current" = "$target" ]; then line "$key" "sur $target"; continue; fi

  v=$(verdict "$dir" "$current")
  case "$v" in OK\ *) ;; *) refuse "$key" "sur $current — $v"; continue ;; esac
  read -r _ id st <<<"$v"

  if ! msg=$(git -C "$dir" fetch --quiet origin "$target" 2>&1); then
    refuse "$key" "sur $current — fetch origin $target en échec : $msg"; continue
  fi
  if git -C "$dir" rev-parse -q --verify "refs/heads/$target" >/dev/null; then
    msg=$(git -C "$dir" checkout -q "$target" 2>&1)
  else
    msg=$(git -C "$dir" checkout -q -b "$target" --track "origin/$target" 2>&1)
  fi
  [ $? -eq 0 ] || { refuse "$key" "sur $current — git refuse la bascule : $msg"; continue; }
  note=""
  git -C "$dir" merge --quiet --ff-only "origin/$target" >/dev/null 2>&1 \
    || note=" (NON MIS À JOUR : $target local divergé d'origin, pull.sh le signalera)"
  line "$key" "basculé : $current ($id en $st-) → $target @$(git -C "$dir" rev-parse --short=8 HEAD)$note"
done <<EOF
$REPOS
EOF

exit "$fail"
