#!/usr/bin/env bash
# pull-all.sh — met à jour d'un coup tous les dépôts du workspace HealthPlatform.
#
# Usage (depuis n'importe où) :
#   bash Tools/repos/pull-all.sh                # fetch + pull --ff-only de la branche courante
#   bash Tools/repos/pull-all.sh --fetch-only   # fetch seulement, rien ne bouge dans les arbres
#   bash Tools/repos/pull-all.sh --forge-only   # seulement les dépôts automatisés par la forge
#
# Garanties :
#   - ne change JAMAIS de branche (règle forge : l'humain choisit ses branches) ;
#   - pull en --ff-only : jamais de rebase, jamais de commit de merge implicite ;
#     une branche divergente est signalée, pas réconciliée (règle 4 : merge à la main) ;
#   - un dépôt avec des modifications locales est fetché mais pas pullé ;
#   - garde --show-prefix : un dossier sans .git propre (Host/Modules) est ignoré,
#     sinon git répondrait pour le plan de contrôle.
#
# Identifiants : pour les remotes https GitHub, le helper `gh auth git-credential`
# remplace Git Credential Manager (dont l'invite GUI bloque les shells non interactifs).
# Les remotes SSH et Azure DevOps gardent la config git habituelle.

set -u

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export GIT_TERMINAL_PROMPT=0

FETCH_ONLY=0
FORGE_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --fetch-only) FETCH_ONLY=1 ;;
    --forge-only) FORGE_ONLY=1 ;;
    -h|--help) sed -n '2,20p' "${BASH_SOURCE[0]}"; exit 0 ;;
    *) echo "option inconnue : $arg" >&2; exit 64 ;;
  esac
done

# chemin | clé | automatisé par la forge (1) ou manuel (0)
REPOS=(
  ".|forge|1"
  "Api/Mail|api-mail|1"
  "Client/Blazor|client-blazor|1"
  "Client/Mobile|client-mobile|1"
  "Dtos|dtos-mss|1"
  "Sdk|sdk|1"
  "interop|interop-cda|1"
  "Client/Angular|client-angular|0"
  "DevOps|devops|0"
)

git_for() {
  # $1 = chemin du dépôt, puis la commande git
  local dir="$1"; shift
  local url
  url="$(git -C "$dir" remote get-url origin 2>/dev/null)"
  if [[ "$url" == https://github.com/* ]]; then
    git -C "$dir" -c credential.helper= -c credential.helper='!gh auth git-credential' "$@"
  else
    git -C "$dir" "$@"
  fi
}

ok=0; warn=0; ko=0
printf '%-18s %-36s %s\n' "REPO" "BRANCHE" "RESULTAT"
printf '%-18s %-36s %s\n' "----" "-------" "--------"

for entry in "${REPOS[@]}"; do
  IFS='|' read -r rel key forge <<<"$entry"
  [[ $FORGE_ONLY -eq 1 && $forge -eq 0 ]] && continue
  dir="$ROOT/$rel"

  if [[ ! -d "$dir" ]]; then
    printf '%-18s %-36s %s\n' "$key" "-" "absent, ignoré"; continue
  fi
  if [[ -n "$(git -C "$dir" rev-parse --show-prefix 2>/dev/null)" ]] \
     || ! git -C "$dir" rev-parse --git-dir >/dev/null 2>&1; then
    printf '%-18s %-36s %s\n' "$key" "-" "pas un dépôt, ignoré"; continue
  fi

  branch="$(git -C "$dir" branch --show-current)"
  [[ -z "$branch" ]] && branch="(HEAD détachée)"

  if ! out="$(git_for "$dir" fetch --prune --quiet origin 2>&1)"; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "ÉCHEC fetch : ${out%%$'\n'*}"; ko=$((ko+1)); continue
  fi

  if ! git -C "$dir" rev-parse --abbrev-ref '@{u}' >/dev/null 2>&1; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "fetché (pas d'upstream)"; warn=$((warn+1)); continue
  fi

  behind="$(git -C "$dir" rev-list --count 'HEAD..@{u}')"
  ahead="$(git -C "$dir" rev-list --count '@{u}..HEAD')"

  if [[ $FETCH_ONLY -eq 1 ]]; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "fetché (retard $behind, avance $ahead)"; ok=$((ok+1)); continue
  fi
  if [[ $behind -eq 0 ]]; then
    msg="à jour"; [[ $ahead -gt 0 ]] && msg="à jour (avance $ahead, non poussé)"
    printf '%-18s %-36s %s\n' "$key" "$branch" "$msg"; ok=$((ok+1)); continue
  fi
  if [[ -n "$(git -C "$dir" status --porcelain)" ]]; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "modifs locales : pas de pull (retard $behind)"; warn=$((warn+1)); continue
  fi
  if [[ $ahead -gt 0 ]]; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "DIVERGENT (retard $behind, avance $ahead) : merge à la main"; warn=$((warn+1)); continue
  fi

  if out="$(git_for "$dir" merge --ff-only --quiet '@{u}' 2>&1)"; then
    printf '%-18s %-36s %s\n' "$key" "$branch" "mis à jour (+$behind commits)"; ok=$((ok+1))
  else
    printf '%-18s %-36s %s\n' "$key" "$branch" "ÉCHEC ff : ${out%%$'\n'*}"; ko=$((ko+1))
  fi
done

echo
echo "Bilan : $ok ok, $warn à regarder, $ko en échec."
[[ $ko -eq 0 ]]
