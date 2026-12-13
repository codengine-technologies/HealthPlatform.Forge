#!/usr/bin/env bash
# Tests de Tools/timing/measure.sh — une commande = une ligne au journal, même quand des mesures
# s'imbriquent (task-527 : lane_cache.py mesure ses voies, et un appelant l'enveloppait encore).
#   bash Tools/timing/test_measure.sh
# MEASURE=… désigne un autre measure.sh à éprouver (preuve rouge sur l'ancienne version).
set -u

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
MEASURE=${MEASURE:-$HERE/measure.sh}
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/tasks" "$T/metrics"
export FORGE_ROOT="$T" FORGE_KEEPAWAKE=off FORGE_NOTIFY=off
unset FORGE_MEASURE_NESTED
LEDGER="$T/metrics/timings.jsonl"

fail=0
check() {  # check <libellé> <attendu> <obtenu>
  if [ "$2" = "$3" ]; then echo "ok   - $1"; else echo "FAIL - $1 : attendu [$2], obtenu [$3]"; fail=1; fi
}
count() { [ -f "$LEDGER" ] && grep -c -- "$1" "$LEDGER"; [ -f "$LEDGER" ] || echo 0; }  # grep -c écrit 0 et sort en 1
lines() { count .; }
reset() { rm -f "$LEDGER"; }
m() { bash "$MEASURE" --task task-t --step e2e --kind e2e "$@"; }
export -f m 2>/dev/null
export MEASURE

# --- une mesure seule : une ligne, code retour propagé
reset; m --label seule -- bash -c 'exit 3'; rc=$?
check "mesure seule : code retour propagé" 3 "$rc"
check "mesure seule : une ligne" 1 "$(lines)"

# --- deux mesures imbriquées : une ligne, celle de l'intérieure
reset; m --label externe -- bash "$MEASURE" --task task-t --step e2e --kind e2e --label interne -- true
check "imbriquées : une seule ligne" 1 "$(lines)"
check "imbriquées : la ligne de la mesure intérieure" 1 "$(count '"label":"interne"')"

# --- imbriquées à travers un autre programme (le cas réel : python lane_cache.py → measure.sh)
# Le premier interpréteur qui fonctionne (sous Windows, « python3 » peut être l'alias du Store).
PY=""; for c in python3 python; do "$c" -c pass >/dev/null 2>&1 && { PY=$(command -v "$c"); break; }; done
if [ -n "$PY" ]; then
  BASH_BIN=$(command -v bash)
  reset
  m --label externe -- "$PY" -c "import subprocess,sys; sys.exit(subprocess.run([sys.argv[1], sys.argv[2], '--task', 'task-t', '--step', 'e2e', '--kind', 'e2e', '--label', 'voie', '--', 'true']).returncode)" "$BASH_BIN" "$MEASURE"
  check "imbriquées par python : une seule ligne" 1 "$(lines)"
  check "imbriquées par python : la ligne de la voie" 1 "$(count '"label":"voie"')"
fi

# --- deux mesures successives sous une englobante : deux lignes, l'englobante n'écrit rien
reset
m --label externe -- bash -c 'bash "$MEASURE" --task task-t --step e2e --kind e2e --label a -- true; bash "$MEASURE" --task task-t --step e2e --kind e2e --label b -- true'
check "deux intérieures : deux lignes" 2 "$(lines)"
check "deux intérieures : l'englobante n'écrit rien" 0 "$(count '"label":"externe"')"

# --- l'échec de l'intérieure remonte par l'englobante
reset; m --label externe -- bash "$MEASURE" --task task-t --step e2e --kind e2e --label interne -- bash -c 'exit 1'; rc=$?
check "imbriquées : code retour de l'intérieure propagé" 1 "$rc"

# --- après une imbrication, une mesure suivante (même shell) écrit de nouveau sa ligne
reset; m --label un -- true; m --label deux -- true
check "mesures successives indépendantes : deux lignes" 2 "$(lines)"

[ "$fail" = 0 ] && echo "TOUS LES TESTS PASSENT" || { echo "ÉCHECS"; exit 1; }
