#!/usr/bin/env bash
# Tools/lanes/lane.sh — couloirs de forge parallèles (VM de dev, depuis le 2026-12-10).
#
# Plusieurs forges travaillent en même temps, chacune sur sa machine (un « couloir ») : le poste
# de l'humain et les VM forge-N appairées à Orca (`orca environment list`). Elles partagent un seul dépôt, le plan de contrôle
# (tasks/, questions/, metrics/), poussé sur develop. Cet outil est le seul passage obligé pour :
#
#   lane.sh id                       nom du couloir : $FORGE_LANE, sinon le nom de la machine
#   lane.sh claim task-NNN           réserve la task (todo -> wip) de façon atomique, le push
#                                    sur origin/develop fait foi ; écrit `**Couloir**:` ; imprime
#                                    le nouveau chemin du task file. Avant la fusion, commite à part
#                                    les mesures en attente dans metrics/timings.jsonl.
#   lane.sh sync "message" [chemin…] commite (les chemins donnés, sinon ce qui est indexé), fusionne
#                                    origin/develop (merge, règle 4) et pousse, avec réessais
#
# Codes de sortie :
#   0  fait
#   1  conflit de fusion non résolu (fusion annulée, rien n'est perdu ; l'humain tranche)
#   2  réseau ou push refusé après 5 essais
#   3  claim : la task n'est plus en todo (un autre couloir l'a prise)
#   4  claim : porteur de contrat occupé (dtos-mss, sdk ou interop-cda touché par une task en cours)
#   64 usage, ou plan de contrôle hors de la branche develop
#
# Porteurs de contrat : deux couloirs qui changent chacun un contrat depuis le même develop
# publieraient chacun un paquet ignorant l'autre. Une task qui liste dtos-mss, sdk ou interop-cda
# dans ses **Repos** n'est donc réservée que si aucune task wip-/review- n'en liste un.
# Limite assumée : dtos-mss a une branche paresseuse (créée par /develop sans être listée) ; une
# task qui touche un contrat sans le lister échappe à ce contrôle, comme avant.
set -u

CARRIERS="dtos-mss sdk interop-cda"
TRIES=5
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TASKFILE="$HERE/../tasks/task-file.sh"

root() {
  if [ -n "${FORGE_ROOT:-}" ]; then printf '%s' "$FORGE_ROOT"; else (cd "$HERE/../.." && pwd); fi
}

lane_id() {
  if [ -n "${FORGE_LANE:-}" ]; then printf '%s' "$FORGE_LANE"; else hostname | tr 'A-Z' 'a-z'; fi
}

git_cp() { git -C "$(root)" "$@"; }

require_develop() {
  local b; b=$(git_cp branch --show-current)
  [ "$b" = "develop" ] || { echo "lane.sh : le plan de contrôle est sur '$b', pas sur develop" >&2; exit 64; }
}

# merge_origin : fetch + merge origin/develop ; 1 si conflit (fusion annulée), 2 si réseau.
merge_origin() {
  git_cp fetch -q origin develop || return 2
  if ! git_cp merge -q --no-edit origin/develop >/dev/null 2>&1; then
    git_cp merge --abort >/dev/null 2>&1 || true
    echo "lane.sh : conflit en fusionnant origin/develop dans le plan de contrôle — fusion annulée" >&2
    return 1
  fi
}

repos_of() {  # repos_of <fichier> -> liste des repos, un par ligne
  grep -m1 -E '^\*\*Repos\*\*:' "$1" | sed -E 's/^\*\*Repos\*\*:[[:space:]]*//' | tr -d '\r' \
    | tr ',' '\n' | sed -E 's/^[[:space:]]+|[[:space:]]+$//g; s/[[:space:]].*$//' | grep -v '^$'
}

carriers_of() {  # carriers_of <fichier> -> porteurs de contrat listés
  local r c
  for r in $(repos_of "$1"); do for c in $CARRIERS; do [ "$r" = "$c" ] && echo "$c"; done; done
}

carrier_busy() {  # carrier_busy <task-id> -> imprime « task-X (repo) » si un porteur est occupé
  local id=$1 f mine
  mine=$(carriers_of "$(root)/$("$TASKFILE" path "$id" todo)")
  [ -z "$mine" ] && return 1
  for f in "$(root)"/tasks/wip-task-*.md "$(root)"/tasks/review-task-*.md; do
    [ -f "$f" ] || continue
    case "$(basename "$f")" in *"$id"_*|*"$id".md) continue ;; esac
    local theirs; theirs=$(carriers_of "$f")
    for c in $mine; do
      if printf '%s\n' "$theirs" | grep -qx "$c"; then
        echo "$(basename "$f" .md | sed -E 's/^(wip|review)-//; s/_.*//') ($c)"; return 0
      fi
    done
  done
  return 1
}

add_lane_field() {  # add_lane_field <fichier> <couloir> : écrit/remplace **Couloir**: après **Repos**:
  local f=$1 lane=$2 tmp
  tmp=$(mktemp)
  # BINMODE=3 : le gawk de Git Bash retire les CR en lecture et écrit en LF, ce qui convertirait
  # tout le task file (CRLF sous Windows). Sans effet sur le awk des VM Linux.
  # Le champ Repos peut s'étendre sur plusieurs lignes (note entre parenthèses des tasks du plan de
  # contrôle) : Couloir s'écrit après sa dernière ligne, avant le champ suivant ou la ligne vide
  # (task-525 : il était écrit après la première ligne et coupait le champ en deux).
  awk -v BINMODE=3 -v lane="$lane" '
    /^\*\*Couloir\*\*:/ { next }
    inrepos && (/^\*\*/ || /^\r?$/) { print "**Couloir**: " lane cr; inrepos = 0; done = 1 }
    { print }
    /^\*\*Repos\*\*:/ && !done { cr = ($0 ~ /\r$/) ? "\r" : ""; inrepos = 1 }
    END { if (inrepos) print "**Couloir**: " lane cr }
  ' "$f" > "$tmp" && cat "$tmp" > "$f"
  rm -f "$tmp"
}

cmd_claim() {
  local id=${1:?usage: lane.sh claim task-NNN} lane todo new busy i rc
  lane=$(lane_id)
  require_develop
  # /start écrit avant la réservation. La fusion union ne protège que les lignes commitées.
  # Ce commit reste local en cas de refus et survit au reset de la réservation lors d'un réessai.
  local journal=metrics/timings.jsonl
  if [ -f "$(root)/$journal" ] && ! git_cp diff --quiet HEAD -- "$journal"; then
    commit_paths "chore($id): mesures avant réservation" "$journal" || return 2
  fi
  for i in $(seq 1 "$TRIES"); do
    merge_origin; rc=$?; [ "$rc" -ne 0 ] && return "$rc"
    todo=$("$TASKFILE" path "$id" todo 2>/dev/null) || {
      echo "lane.sh : $id n'est plus en todo — un autre couloir l'a prise" >&2; return 3; }
    if busy=$(carrier_busy "$id"); then
      echo "lane.sh : $id touche un porteur de contrat déjà pris par $busy — task laissée en todo" >&2
      return 4
    fi
    new=$("$TASKFILE" move "$id" wip) || return 2
    add_lane_field "$(root)/$new" "$lane"
    git_cp add -- "$new"
    git_cp commit -q -m "chore($id): /start — réservée par le couloir $lane" -- "$todo" "$new" || return 2
    if git_cp push -q origin HEAD:develop 2>/dev/null; then
      printf '%s\n' "$new"; return 0
    fi
    # Push refusé : un autre couloir a poussé entre-temps. On défait notre réservation (sans toucher
    # aux modifications non commitées) et on recommence depuis le develop distant.
    git_cp reset -q --keep HEAD~1 || return 2
    sleep $((i * 2))
  done
  echo "lane.sh : push refusé $TRIES fois — réservation abandonnée" >&2
  return 2
}

# exec_bits [chemin…] : tout script .sh de l'index (celui de GIT_INDEX_FILE s'il est posé) passe en
# 100755, et son fichier devient exécutable sur le disque. Sous Windows (core.fileMode=false), git
# enregistre un nouveau script en 100644 : sur les VM Linux, l'appel direct `Tools/….sh` échouait
# alors en « Permission denied ». Constaté deux fois le 2026-12-10 (c18a2bbc, ecd6f489).
exec_bits() {
  local meta path r; r=$(root)
  git_cp ls-files -s -- "$@" | while IFS=$'\t' read -r meta path; do
    case "$path" in
      *.sh) if [ "${meta%% *}" = "100644" ]; then
              git_cp update-index --chmod=+x -- "$path" && chmod +x "$r/$path" 2>/dev/null
            fi ;;
    esac
  done
}

# commit_paths "message" chemin… : commite les seuls chemins donnés, à partir d'un index temporaire
# tiré de HEAD ; le reste de l'index réel n'est pas touché. Remplace `git commit -- chemins`, qui
# relit le mode sur le disque : sous Windows, il perdait un bit d'exécution posé dans l'index.
commit_paths() {
  local msg=$1 idx head tree commit; shift
  idx="$(git_cp rev-parse --absolute-git-dir)/lane-sync.index"
  rm -f "$idx"
  head=$(git_cp rev-parse HEAD) || return 1
  if ! { GIT_INDEX_FILE="$idx" git_cp read-tree HEAD && GIT_INDEX_FILE="$idx" git_cp add -A -- "$@"; }; then
    rm -f "$idx"; return 1
  fi
  # Un bit d'exécution posé dans l'index réel (update-index --chmod=+x) est gardé : sous Windows, le
  # disque l'ignore. On ne retire jamais un bit : sous Linux, le disque fait foi pour le reste.
  local meta path
  git_cp ls-files -s -- "$@" | while IFS=$'\t' read -r meta path; do
    [ "${meta%% *}" = "100755" ] && GIT_INDEX_FILE="$idx" git_cp update-index --chmod=+x -- "$path" 2>/dev/null
  done
  GIT_INDEX_FILE="$idx" exec_bits "$@"
  if GIT_INDEX_FILE="$idx" git_cp diff --cached --quiet HEAD; then rm -f "$idx"; return 0; fi
  tree=$(GIT_INDEX_FILE="$idx" git_cp write-tree) \
    && commit=$(git_cp commit-tree "$tree" -p "$head" -m "$msg") \
    && git_cp update-ref -m "lane.sh sync" HEAD "$commit" "$head"
  local rc=$?
  rm -f "$idx"
  [ "$rc" -eq 0 ] || return 1
  git_cp reset -q -- "$@" 2>/dev/null || true   # l'index réel suit le nouveau HEAD sur ces chemins
}

cmd_sync() {
  local msg=${1:?usage: lane.sh sync \"message\" [chemin…]} i rc
  shift
  require_develop
  # Le journal de mesure part avec chaque sync, nommé ou non (task-539) : un commit qui ne nommait que le
  # task file laissait ses lignes sur la machine (180 lignes de forge-3, jamais poussées). Append-only et
  # fusionné en union : l'embarquer ne crée jamais de conflit.
  local journal=metrics/timings.jsonl
  if [ "$#" -gt 0 ]; then
    if [ -f "$(root)/$journal" ] && ! printf '%s\n' "$@" | grep -qxF "$journal"; then
      set -- "$@" "$journal"
    fi
    commit_paths "$msg" "$@" || return 2
  else
    # Même garde qu'avec chemins : un journal absent du disque n'indexe jamais sa suppression.
    [ -f "$(root)/$journal" ] && { git_cp add -- "$journal" 2>/dev/null || true; }
    exec_bits
    git_cp diff --cached --quiet || git_cp commit -q -m "$msg" || return 2
  fi
  for i in $(seq 1 "$TRIES"); do
    merge_origin; rc=$?; [ "$rc" -ne 0 ] && return "$rc"
    git_cp push -q origin HEAD:develop 2>/dev/null && return 0
    sleep $((i * 2))
  done
  echo "lane.sh : push refusé $TRIES fois" >&2
  return 2
}

case "${1:-}" in
  id)    lane_id; echo ;;
  claim) shift; cmd_claim "$@" ;;
  sync)  shift; cmd_sync "$@" ;;
  *)     sed -n '2,20p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 64 ;;
esac
