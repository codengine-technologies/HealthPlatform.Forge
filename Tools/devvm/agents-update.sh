#!/usr/bin/env bash
# Tools/devvm/agents-update.sh — met à jour Claude Code et Codex sur une VM de la forge, quand elle ne travaille pas.
#
# Demande humaine du 2026-12-20 : les six VM étaient restées en Claude Code 2.1.341 depuis leur création (10/12),
# douze versions en retard. La mise à jour intégrée y est coupée (`"autoUpdates": false` dans ~/.claude.json),
# provision.sh n'installe Claude Code que s'il manque, et Codex a été installé à la main (npm, préfixe ~/.local).
#
#   bash Tools/devvm/agents-update.sh run       # sur la VM : saute si elle est occupée, sinon met à jour
#   bash Tools/devvm/agents-update.sh install   # sur la VM : pose le minuteur systemd, idempotent
#   bash Tools/devvm/agents-update.sh status    # versions, minuteur, dernières lignes du journal
#
#   depuis le poste, une fois par VM (provision.sh le fait aussi) :
#   ssh forge-N 'bash ~/HealthPlatform/Tools/devvm/agents-update.sh install'
#
# Minuteur : 05:30, 06:30 et 07:30 (Europe/Paris), après la fenêtre de l'e2e de nuit (00:00 à ~03:00), avec un
# décalage aléatoire de 15 min au plus. Trois essais par matin : une VM occupée à 05:30 est reprise à 06:30. Un
# passage sur une VM déjà à jour ne coûte qu'une vérification.
#
# Occupée = un agent tourne (processus `claude` ou `codex`), ou `nightly.py busy` répond 1 (task du couloir en
# wip-/review-, port e2e pris, montage e2e). On ne coupe jamais un agent : une mise à jour npm de Codex remplace ses
# fichiers sous une session vivante. (Claude Code natif change seulement de lien : une session lancée garde son
# binaire, et le worker suivant prend la nouvelle version.)
#
# La mise à jour intégrée de Claude Code reste coupée : c'est ce minuteur qui choisit le moment, jamais en plein cycle.
# Codex n'est mis à jour que s'il est installé : ce script n'installe rien.
#
# Best-effort, comme Tools/timing/ et Tools/notify/ : `run` sort toujours en 0 ; chaque mise à jour est bornée à
# 10 min. Journal : ${FORGE_AGENTS_LOG:-~/.forge-agents-update.log}, une ligne par passage. Notification Telegram
# (Tools/notify/notify.sh send) seulement quand une version change : le nom de la VM et les numéros de version.
#
# Interrupteur : FORGE_AGENTS_UPDATE=off. Tests : bash Tools/devvm/test_agents_update.sh
set -u

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
LOG=${FORGE_AGENTS_LOG:-$HOME/.forge-agents-update.log}
BUSY_CMD=${FORGE_AGENTS_BUSY_CMD:-python3 "$ROOT/Tools/e2e/nightly.py" busy}   # lu par bash -c
UNIT=forge-agents-update
BOUND=600
# Claude Code et Codex vivent dans ~/.local/bin, absent du PATH d'un `ssh forge-N '…'`. Ajouté en FIN de PATH : ce qui
# le précède garde la main (les faux outils des tests).
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$PATH:$HOME/.local/bin" ;; esac

lane() { printf '%s' "${FORGE_LANE:-$(hostname -s 2>/dev/null || hostname)}"; }
claude_version() { claude --version 2>/dev/null | awk 'NR==1 {print $1}'; }
codex_version() { command -v codex >/dev/null 2>&1 && codex --version 2>/dev/null | awk 'NR==1 {print $NF}'; }
log() { printf '%s %s %s\n' "$(date '+%Y-%m-%dT%H:%M:%S%z')" "$(lane)" "$*" >> "$LOG" 2>/dev/null; printf '%s\n' "$*"; }

# Les agents vivants : `claude` (nom du processus du binaire natif) et `codex` (binaire, ou script node du paquet npm).
# Le motif entre crochets ne se reconnaît pas lui-même dans une ligne de commande (piège de `pkill -f orcad`).
agents_running() {
  { pgrep -x claude; pgrep -x codex; pgrep -f '[n]ode_modules/@openai/cod[e]x'; } 2>/dev/null | tr '\n' ' ' | sed 's/ $//'
}

cmd_run() {
  [ "${FORGE_AGENTS_UPDATE:-on}" = "off" ] && { echo "agents-update : coupé (FORGE_AGENTS_UPDATE=off)"; return 0; }
  local pids reason
  pids=$(agents_running)
  if [ -n "$pids" ]; then
    log "sauté : agent actif (pid $pids)"
    return 0
  fi
  if ! reason=$(cd "$ROOT" && bash -c "$BUSY_CMD" 2>&1); then
    log "sauté : $(printf '%s' "$reason" | tr '\n' ' ' | cut -c1-200)"
    return 0
  fi

  local c0 c1 x0 x1 latest notes=""
  c0=$(claude_version); x0=$(codex_version)
  if command -v claude >/dev/null 2>&1; then
    timeout "$BOUND" claude update >/dev/null 2>&1 || notes="$notes claude update en échec ;"
  else
    notes="$notes claude absent ;"
  fi
  if [ -n "$x0" ]; then
    latest=$(timeout 60 npm view @openai/codex version 2>/dev/null | tail -1)
    if [ -z "$latest" ]; then
      notes="$notes version de Codex introuvable ;"
    elif [ "$latest" != "$x0" ]; then
      timeout "$BOUND" npm install -g --prefix "$HOME/.local" "@openai/codex@$latest" >/dev/null 2>&1 \
        || notes="$notes npm install de Codex en échec ;"
    fi
  fi
  c1=$(claude_version); x1=$(codex_version)

  local changes=""
  [ "$c0" != "$c1" ] && changes="Claude Code ${c0:-?} → ${c1:-?}"
  [ "$x0" != "$x1" ] && changes="${changes:+$changes ; }Codex ${x0:-?} → ${x1:-?}"
  if [ -n "$changes" ]; then
    log "mis à jour : $changes${notes:+ —$notes}"
    bash "$ROOT/Tools/notify/notify.sh" send "🔄 $(lane) : $changes" 2>/dev/null || true
  else
    log "à jour : Claude Code ${c1:-absent}, Codex ${x1:-absent}${notes:+ —$notes}"
  fi
  return 0
}

cmd_install() {
  local user=${USER:-$(id -un)} home=$HOME
  sudo tee "/etc/systemd/system/$UNIT.service" >/dev/null <<EOF
[Unit]
Description=Mise à jour de Claude Code et de Codex (VM de dev de la forge), si la VM est libre
After=network-online.target
Wants=network-online.target

[Service]
Type=oneshot
User=$user
Group=$user
WorkingDirectory=$ROOT
Environment=PATH=$home/.local/bin:/usr/local/bin:/usr/bin:/bin
EnvironmentFile=-$home/.forge-vm.env
ExecStart=/bin/bash $ROOT/Tools/devvm/agents-update.sh run
TimeoutStartSec=30min
EOF
  sudo tee "/etc/systemd/system/$UNIT.timer" >/dev/null <<EOF
[Unit]
Description=Mise à jour quotidienne des agents (05:30, 06:30, 07:30, Europe/Paris)

[Timer]
OnCalendar=*-*-* 05,06,07:30:00 Europe/Paris
RandomizedDelaySec=15min

[Install]
WantedBy=timers.target
EOF
  sudo systemctl daemon-reload
  sudo systemctl enable --now "$UNIT.timer" >/dev/null 2>&1
  systemctl is-active "$UNIT.timer"
}

cmd_status() {
  echo "Claude Code : $(claude_version || true)"
  echo "Codex       : $(codex_version || echo absent)"
  systemctl list-timers "$UNIT.timer" --no-pager 2>/dev/null | sed -n '1,2p'
  [ -f "$LOG" ] && tail -5 "$LOG"
  return 0
}

case "${1:-}" in
  run) cmd_run ;;
  install) cmd_install ;;
  status) cmd_status ;;
  *) sed -n '2,13p' "$0" >&2; exit 64 ;;
esac
