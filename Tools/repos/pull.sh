#!/usr/bin/env bash
# Met à jour le plan de contrôle et chaque dépôt automatisé sur la dernière version de sa branche
# d'intégration, avant /start et au début d'un run /forge (demande humaine du 2026-12-10).
#
#   Tools/repos/pull.sh            # depuis la racine du workspace
#   FORGE_ROOT=/chemin Tools/repos/pull.sh
#
# Sans branche de tâche, le travail partait du `develop` local, qui datait parfois de plusieurs
# merges. Les branches feat/* sont déjà tirées d'origin/develop, mais le reste n'en profite pas :
# le task file relu dans un plan de contrôle en retard, et le client que /e2e rejoue sans que la
# task le touche, servi depuis un `develop` local périmé.
#
# Ce que fait l'outil, dépôt par dépôt : `git fetch origin {branche}`, puis
# `git merge --ff-only origin/{branche}`. Il ne fait rien d'autre :
#   - jamais de changement de branche : un dépôt sur une autre branche est laissé tel quel (c'est
#     le pré-flight de /start, Tools/repos/preflight.sh, qui le ramène ou le refuse) ;
#   - jamais de commit de fusion ni de rebase : un `develop` local qui porte des commits absents
#     d'origin est signalé « divergé » et laissé tel quel ;
#   - jamais de perte de travail : une modification locale que la mise à jour écraserait fait
#     refuser la fusion par git, et le dépôt est signalé ;
#   - client-angular : uniquement `feature/nova-mss-weda-integration`, jamais next ni master
#     (règle non négociable du 2026-12-10).
#
# Sorties : 0 tout est à jour (un dépôt absent, ou `host` sans .git, n'est pas un échec) ;
#           1 au moins un dépôt n'a pas pu être mis à jour (liste sur la sortie) ; 64 usage.
# Une sortie 1 ne bloque pas la chaîne : les branches de la task partent d'origin de toute façon.
set -u

[ "$#" -eq 0 ] || { echo "usage : Tools/repos/pull.sh   (sans argument ; FORGE_ROOT pour une autre racine)" >&2; exit 64; }

ROOT=${FORGE_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}
INTEGRATION_ANGULAR="feature/nova-mss-weda-integration"

# clé|chemin|branche d'intégration — le plan de contrôle d'abord : c'est lui qui porte le task file.
REPOS="forge|.|develop
api-mail|Api/Mail|develop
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

while IFS='|' read -r key path branch; do
  dir="$ROOT/$path"
  if [ ! -d "$dir" ]; then line "$key" "absent — ignoré"; continue; fi
  # Racine d'un dépôt seulement : sans .git, git répondrait pour le plan de contrôle (Host/Modules).
  prefix=$(git -C "$dir" rev-parse --show-prefix 2>/dev/null) || { line "$key" "pas un dépôt git — ignoré"; continue; }
  if [ -n "$prefix" ]; then line "$key" "pas un dépôt git — ignoré"; continue; fi

  current=$(git -C "$dir" symbolic-ref --quiet --short HEAD 2>/dev/null || echo "(HEAD détachée)")
  if [ "$current" != "$branch" ]; then
    line "$key" "NON MIS À JOUR : sur $current, pas sur $branch (aucune bascule)"; fail=1; continue
  fi

  if ! git -C "$dir" fetch --quiet origin "$branch" 2>/dev/null; then
    line "$key" "NON MIS À JOUR : fetch origin $branch en échec (réseau ou droits)"; fail=1; continue
  fi
  before=$(git -C "$dir" rev-parse HEAD)
  target=$(git -C "$dir" rev-parse "origin/$branch" 2>/dev/null) || {
    line "$key" "NON MIS À JOUR : origin/$branch introuvable après fetch"; fail=1; continue; }

  if [ "$before" = "$target" ]; then line "$key" "à jour (${before:0:8})"; continue; fi
  if git -C "$dir" merge-base --is-ancestor "$target" "$before"; then
    ahead=$(git -C "$dir" rev-list --count "$target..$before")
    line "$key" "à jour, $ahead commit(s) local(aux) non poussé(s) (${before:0:8})"; continue
  fi
  if ! git -C "$dir" merge-base --is-ancestor "$before" "$target"; then
    line "$key" "NON MIS À JOUR : $branch local divergé d'origin/$branch (aucune fusion faite)"; fail=1; continue
  fi
  if git -C "$dir" merge --quiet --ff-only "origin/$branch" >/dev/null 2>&1; then
    n=$(git -C "$dir" rev-list --count "$before..$target")
    line "$key" "mis à jour ${before:0:8} → ${target:0:8} ($n commit(s))"
    if [ "$key" = "forge" ]; then
      # Claude Code charge CLAUDE.md et la configuration des hooks au démarrage de la session : une
      # session en cours garde l'ancienne version malgré le pull (2026-12-10).
      git -C "$dir" diff --name-only "$before" "$target" -- CLAUDE.md .claude/settings.json |
        while IFS= read -r f; do
          line "" "ATTENTION : $f a changé — la session en cours en garde l'ancienne version"
        done
    fi
  else
    line "$key" "NON MIS À JOUR : des modifications locales seraient écrasées (rien n'a bougé)"; fail=1
  fi
done <<EOF
$REPOS
EOF

# Scripts du plan de contrôle sans bit d'exécution dans git : sur une VM Linux, leur appel direct
# échoue en « Permission denied ». lane.sh sync le pose de lui-même ; un commit fait par un autre
# outil (GitKraken : 61ffe080, 2026-12-10) peut encore l'oublier.
if [ -z "$(git -C "$ROOT" rev-parse --show-prefix 2>/dev/null || echo x)" ]; then
  git -C "$ROOT" ls-files -s -- '*.sh' | while IFS=$'\t' read -r meta path; do
    [ "${meta%% *}" = "100644" ] && line "" "ATTENTION : $path n'est pas exécutable dans git — l'appeler par bash, et corriger : Tools/lanes/lane.sh sync \"fix(forge): bit d'exécution\" $path"
  done
fi

exit "$fail"
