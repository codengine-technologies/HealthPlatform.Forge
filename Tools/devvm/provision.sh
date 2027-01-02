#!/usr/bin/env bash
# Provisionnement d'une VM de dev de la forge (Ubuntu 24.04), pilotée par Orca.
# Idempotent : relançable sans dommage. À exécuter SUR la VM, en tant que l'utilisateur `forge`
# (sudo sans mot de passe, posé par cloud-init). Ne touche à aucun secret ni à aucun dépôt :
# le clonage du workspace et les identifiants sont une étape séparée (workspace.sh).
#
#   ssh forge-1 'bash -s' < Tools/devvm/provision.sh
#
# Versions alignées sur le poste de dev au 2026-12-10 : .NET SDK 10.0, Node 24, Playwright 1.61.1,
# Orca 1.4.304.
set -euo pipefail

ORCA_VERSION=1.4.304
NODE_MAJOR=24
PLAYWRIGHT_VERSION=1.61.1
DOTNET_CHANNELS="10.0"
STRYKER_VERSION=5.2.0   # épinglé : STRYKER_VERSION de Tools/mutation/mutation.py (task-592)
GRAPHIFY_VERSION="0.9.123"
SWAP_GB=8

log() { printf '\n==> %s\n' "$*"; }
export DEBIAN_FRONTEND=noninteractive
APT="sudo -E apt-get -y -q -o Dpkg::Options::=--force-confold"

log "Paquets de base"
# python-is-python3 : les playbooks et CLAUDE.md appellent `python Tools/...` ; sans lui, la commande
# est introuvable sur Ubuntu (constaté le 2026-12-18 sur forge-1 à forge-4, task-474).
sudo apt-get update -q
$APT install ca-certificates curl gnupg git jq unzip zip xz-utils build-essential \
  python3 python3-venv python3-pip python3-yaml python-is-python3 tmux rsync htop open-vm-tools bubblewrap

log "AppArmor pour le bac à sable de Codex"
# Le 2026-12-19, Ubuntu 24.04 refusait à bwrap la création d'espaces de noms utilisateur.
# Garder kernel.apparmor_restrict_unprivileged_userns=1 et autoriser uniquement /usr/bin/bwrap.
sudo tee /etc/apparmor.d/bwrap >/dev/null <<'EOF'
abi <abi/4.0>,
include <tunables/global>

profile bwrap /usr/bin/bwrap flags=(unconfined) {
  userns,

  include if exists <local/bwrap>
}
EOF
sudo apparmor_parser -r /etc/apparmor.d/bwrap

log "Swap de ${SWAP_GB} Go (absorbe les pics build + e2e sur 24 Go)"
if ! swapon --show | grep -q /swapfile; then
  sudo fallocate -l "${SWAP_GB}G" /swapfile && sudo chmod 600 /swapfile
  sudo mkswap /swapfile >/dev/null && sudo swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab >/dev/null
fi

log "Limites noyau : inotify (Nx, Roslyn, watchers) et max_map_count (SonarQube)"
sudo tee /etc/sysctl.d/90-forge.conf >/dev/null <<'EOF'
fs.inotify.max_user_watches = 524288
fs.inotify.max_user_instances = 1024
vm.max_map_count = 262144
EOF
sudo sysctl --system >/dev/null

log "Mises à jour automatiques : sécurité oui, redémarrage automatique non"
echo 'Unattended-Upgrade::Automatic-Reboot "false";' | sudo tee /etc/apt/apt.conf.d/52forge-no-reboot >/dev/null

log "Docker Engine + compose"
if ! command -v docker >/dev/null; then
  sudo install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor --yes -o /etc/apt/keyrings/docker.gpg
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
    | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
  sudo apt-get update -q
  $APT install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi
sudo usermod -aG docker "$USER"

log "GitHub CLI"
if ! command -v gh >/dev/null; then
  curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli.gpg >/dev/null
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli.gpg] https://cli.github.com/packages stable main" \
    | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
  sudo apt-get update -q
  $APT install gh
fi

log "Node ${NODE_MAJOR}"
if ! node -v 2>/dev/null | grep -q "^v${NODE_MAJOR}\."; then
  curl -fsSL "https://deb.nodesource.com/setup_${NODE_MAJOR}.x" | sudo -E bash - >/dev/null
  $APT install nodejs
fi

log ".NET SDK ${DOTNET_CHANNELS}"
sudo mkdir -p /usr/share/dotnet
curl -fsSL https://dot.net/v1/dotnet-install.sh -o /tmp/dotnet-install.sh
for ch in $DOTNET_CHANNELS; do
  sudo bash /tmp/dotnet-install.sh --channel "$ch" --install-dir /usr/share/dotnet --no-path >/dev/null
done
sudo ln -sf /usr/share/dotnet/dotnet /usr/local/bin/dotnet
sudo tee /etc/profile.d/forge-dotnet.sh >/dev/null <<'EOF'
export DOTNET_ROOT=/usr/share/dotnet
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export PATH="$PATH:$HOME/.dotnet/tools"
EOF

log "Stryker.NET ${STRYKER_VERSION} (/mutation, task-592)"
# Outil .NET global de l'utilisateur forge, dans ~/.dotnet/tools (là où Tools/mutation/ le cherche).
if ! DOTNET_ROOT=/usr/share/dotnet dotnet tool list -g | grep -Eq "^dotnet-stryker +${STRYKER_VERSION} "; then
  DOTNET_ROOT=/usr/share/dotnet dotnet tool update -g dotnet-stryker --version "$STRYKER_VERSION" >/dev/null
fi

log "uv (uvx : Serena, outils Python)"
command -v uv >/dev/null || [ -x "$HOME/.local/bin/uv" ] || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null

log "graphify ${GRAPHIFY_VERSION} (carte de /epreuve, task-645)"
# Analyse locale, sans IA. Même version que le poste : le format du graphe change d'une version à l'autre.
export PATH="$HOME/.local/bin:$PATH"
[ "$(graphify --version 2>/dev/null)" = "graphify ${GRAPHIFY_VERSION}" ] || uv tool install -q --force "graphifyy==${GRAPHIFY_VERSION}"

log "Playwright ${PLAYWRIGHT_VERSION} : Chromium et ses dépendances système"
# sudo -H : root utilise son propre cache npm. Avec sudo -E, il écrivait dans ~/.npm de `forge`
# des fichiers root, et le npx suivant échouait en EACCES (constaté au premier provisionnement).
sudo -H npx -y "playwright@${PLAYWRIGHT_VERSION}" install-deps chromium >/dev/null
[ -d "$HOME/.npm" ] && sudo chown -R "$USER:$USER" "$HOME/.npm"
npx -y "playwright@${PLAYWRIGHT_VERSION}" install chromium >/dev/null

log "Claude Code"
command -v claude >/dev/null || [ -x "$HOME/.local/bin/claude" ] || curl -fsSL https://claude.ai/install.sh | bash >/dev/null
# Premier lancement sans écran : un worker Orca de /pilote ouvre une session Claude Code neuve, et l'écran de thème
# d'un premier lancement le bloquait en « agent-interactive-prompt » jusqu'à un geste humain (forge-2 et forge-3,
# 2026-12-12). On pose ce que cet écran, l'onboarding, la confiance du dossier et le mode bypass écriraient. Les
# fichiers sont complétés, jamais écrasés : Orca y ajoute sa propre statusLine.
python3 - "$HOME" <<'PY'
import json, os, sys
home = sys.argv[1]
def merge(path, update):
    data = json.load(open(path)) if os.path.exists(path) else {}
    update(data)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(data, open(path, "w"), indent=2)
def settings(d):
    d.setdefault("theme", "auto")
    d["skipDangerousModePermissionPrompt"] = True
def state(d):
    d["hasCompletedOnboarding"] = True
    d.setdefault("projects", {}).setdefault(os.path.join(home, "HealthPlatform"), {})["hasTrustDialogAccepted"] = True
merge(os.path.join(home, ".claude", "settings.json"), settings)
merge(os.path.join(home, ".claude.json"), state)
PY

log "Serveur Orca ${ORCA_VERSION}"
ORCA_DIR="/opt/orca-server-${ORCA_VERSION}"
if [ ! -x "$ORCA_DIR/bin/orca-ide" ]; then
  curl -fsSL -o /tmp/orca-server.tar.gz \
    "https://github.com/stablyai/orca/releases/download/v${ORCA_VERSION}/orca-server-linux-x64.tar.gz"
  sudo mkdir -p "$ORCA_DIR"
  sudo tar xzf /tmp/orca-server.tar.gz -C "$ORCA_DIR" --strip-components=1
  rm -f /tmp/orca-server.tar.gz
fi
sudo ln -sfn "$ORCA_DIR" /opt/orca-server
sudo ln -sf /opt/orca-server/bin/orca-ide /usr/local/bin/orca

grep -q 'forge-path' "$HOME/.bashrc" || echo 'export PATH="$HOME/.local/bin:$PATH"  # forge-path' >> "$HOME/.bashrc"

log "Mise à jour programmée de Claude Code et de Codex"
# Le minuteur forge-agents-update (Tools/devvm/agents-update.sh, demande humaine du 2026-12-20) vit dans le plan de
# contrôle, que workspace.sh clone APRÈS ce script : au premier provisionnement, le poser une fois le clone fait,
# par `ssh forge-N 'bash ~/HealthPlatform/Tools/devvm/agents-update.sh install'`. Relancé, provision.sh le repose.
AGENTS_UPDATE="$HOME/HealthPlatform/Tools/devvm/agents-update.sh"
[ -f "$AGENTS_UPDATE" ] && bash "$AGENTS_UPDATE" install >/dev/null

log "Bilan"
export PATH="$HOME/.local/bin:$PATH"
printf '%-10s %s\n' \
  dotnet "$(dotnet --list-sdks | tail -1)" \
  node   "$(node -v)" \
  npm    "$(npm -v)" \
  docker "$(docker --version | cut -d, -f1)" \
  compose "$(docker compose version --short)" \
  gh     "$(gh --version | head -1)" \
  uv     "$(uv --version)" \
  graphify "$(graphify --version 2>/dev/null || echo KO)" \
  claude "$(claude --version 2>/dev/null)" \
  orca   "$(cat /opt/orca-server/VERSION 2>/dev/null)" \
  bwrap  "$(bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true && echo ok || echo KO)" \
  swap   "$(swapon --show=SIZE --noheadings | head -1)"
echo "PROVISION_OK"
