#!/usr/bin/env bash
# Tools/azdo/pr.sh — PR Azure DevOps de client-angular. Toute la logique est dans pr.py (documentation,
# codes de sortie) ; ce lanceur choisit seulement un Python qui fonctionne vraiment (sous Windows,
# `python3` est souvent le raccourci du Microsoft Store, qui ne lance rien).
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
for py in python3 python py; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c "import sys" >/dev/null 2>&1; then
    exec "$py" "$HERE/pr.py" "$@"
  fi
done
echo "pr.sh : aucun Python utilisable (python3, python, py)" >&2
exit 2
