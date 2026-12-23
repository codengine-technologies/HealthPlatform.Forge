#!/usr/bin/env bash
# Tools/azdo/pr.sh — PR Azure DevOps de client-angular. Toute la logique est dans pr.py (documentation,
# codes de sortie) ; ce lanceur choisit seulement un Python qui fonctionne vraiment (sous Windows,
# `python3` est souvent le raccourci du Microsoft Store, qui ne lance rien).
#
# Un Python installé hors de WindowsApps est lancé directement, sans sonde : sous Windows, chaque lancement
# de python.exe depuis le Bash de Claude Code ouvre une fenêtre de console qui clignote (signalé par l'humain
# le 2026-12-23). Seuls ceux de WindowsApps, où vit le raccourci du Store, sont sondés, et en dernier.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for py in python3 python py; do
  path=$(command -v "$py" 2>/dev/null) || continue
  case "$path" in *WindowsApps*) continue ;; esac
  exec "$py" "$HERE/pr.py" "$@"
done
for py in python3 python py; do
  command -v "$py" >/dev/null 2>&1 || continue
  if "$py" -c "import sys" >/dev/null 2>&1; then
    exec "$py" "$HERE/pr.py" "$@"
  fi
done
echo "pr.sh : aucun Python utilisable (python3, python, py)" >&2
exit 2
