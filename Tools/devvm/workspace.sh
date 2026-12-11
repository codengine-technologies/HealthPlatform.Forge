#!/usr/bin/env bash
# Clone le workspace de la forge sur une VM de dev, avec l'arborescence du poste : plan de contrôle
# à la racine, dépôts de code imbriqués (ignorés par le plan de contrôle). Idempotent : un dépôt déjà
# cloné est seulement mis à jour (fetch). Prérequis : provision.sh, puis gh authentifié (GH_TOKEN dans
# ~/.forge-vm.env, lu par les nuget.config via %GH_TOKEN%).
#
#   ssh forge-1 'GIT_NAME="…" GIT_EMAIL="…" bash -s' < Tools/devvm/workspace.sh
#
# client-angular (TFS) n'est pas cloné : décision humaine en attente. Les dépôts exclus de la forge
# (devops, psc-proxy-*) non plus.
#
# Ensuite, depuis le poste : `bash Tools/devvm/e2e-prereqs.sh forge-N` pose ce que /e2e attend et qu'aucun clone
# n'apporte (Postgres `postgres-pgvector`, certificat de dev, jeux de test non versionnés).
set -euo pipefail

ROOT="$HOME/HealthPlatform"
ORG=https://github.com/codengine-technologies

[ -n "${GIT_NAME:-}" ] && git config --global user.name "$GIT_NAME"
[ -n "${GIT_EMAIL:-}" ] && git config --global user.email "$GIT_EMAIL"
git config --global pull.rebase false        # règle 4 : merge, pas rebase
git config --global init.defaultBranch develop
git config --global core.autocrlf input

clone() {  # clone <chemin relatif> <dépôt>
  local path=$1 repo=$2 dest="$ROOT/$1"
  if [ -d "$dest/.git" ]; then
    git -C "$dest" fetch --quiet origin
    echo "fetch   $path ($(git -C "$dest" branch --show-current))"
  else
    mkdir -p "$(dirname "$dest")"
    if [ "$path" = "." ]; then
      # la racine peut déjà exister (vide, ou avec .serena/) : clone dans un dossier temporaire
      git clone --quiet --branch develop "$ORG/$repo.git" "$ROOT.tmp"
      shopt -s dotglob; mv "$ROOT.tmp"/* "$ROOT"/; shopt -u dotglob; rmdir "$ROOT.tmp"
    else
      git clone --quiet --branch develop "$ORG/$repo.git" "$dest"
    fi
    echo "clone   $path"
  fi
}

mkdir -p "$ROOT"
clone .                            HealthPlatform.Forge
clone Api/Mail                     HealthPlatform.Api.Mail
clone Api/Mcp                      HealthPlatform.Api.Mcp
clone Client/Blazor                HealthPlatform.Client
clone Client/Mobile                HealthPlatform.Mobile
clone Dtos                         HealthPlatform.Dtos.Mss
clone Sdk                          HealthPlatform.Host.Sdk
clone interop/interop.cda.parser   interop.cda.parser

# Serena : ses dossiers ne doivent jamais changer l'empreinte des dépôts (mémoire de session).
for d in Api/Mail; do
  ex="$ROOT/$d/.git/info/exclude"; grep -qx '.serena/' "$ex" || echo '.serena/' >> "$ex"
done

echo "WORKSPACE_OK $(du -sh "$ROOT" | cut -f1)"
