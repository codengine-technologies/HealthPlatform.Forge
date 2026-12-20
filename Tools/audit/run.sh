#!/usr/bin/env bash
# Campagne d'audit de code par Codex, côté VM (task-577). Lancé par le poste (/audit-code), par ssh, détaché.
#
#   run.sh {perimetre} {campagne} [--timeout-min N] [--model M] [--effort E] [--verify-only]
#
# --verify-only : s'arrête après la preuve d'isolement (clones, restauration, sonde dans la cage), sans lancer Codex.
#
# Ce script ne pousse rien et ne touche ni le workspace du couloir ni ses clones : il prépare des clones dédiés
# (~/audit/ws), restaure les paquets HORS de la cage (le jeton reste dehors), prouve l'isolement, puis lance Codex DANS
# la cage bubblewrap (sans ~/.forge-vm.env, sans le workspace, sans Docker, environnement vidé). Le poste récupère
# ~/audit/out/{campagne}/ par scp, contrôle le rapport, le fait contre-vérifier et le publie.
#
# Sorties : 0 rapport produit et conforme ; 1 rapport refusé par le contrôle ; 2 isolement non prouvé ou outillage ;
# 3 VM occupée ; 4 Codex en échec ou hors délai ; 64 usage. Le code et l'étape sont écrits dans out/{campagne}/STATUS.
set -uo pipefail

usage() { echo "usage : run.sh {perimetre} {campagne} [--timeout-min N] [--model M] [--effort E] [--verify-only]" >&2; exit 64; }
[ $# -ge 2 ] || usage
perimetre=$1; campagne=$2; shift 2
timeout_min=${AUDIT_TIMEOUT_MIN:-120}; model=${AUDIT_MODEL:-gpt-6.3-astra}; effort=${AUDIT_EFFORT:-high}; verify_only=0
while [ $# -gt 0 ]; do
  case $1 in
    --timeout-min) timeout_min=$2; shift 2 ;;
    --model) model=$2; shift 2 ;;
    --effort) effort=$2; shift 2 ;;
    --verify-only) verify_only=1; shift ;;
    *) usage ;;
  esac
done
[[ $perimetre =~ ^[a-z0-9-]+$ && $campagne =~ ^[a-z0-9-]+$ ]] || usage

here=$(cd "$(dirname "$0")" && pwd)          # instantané des outils (git archive d'origin/develop), jamais le couloir
lane_root=${AUDIT_LANE_ROOT:-$HOME/HealthPlatform}
base=${AUDIT_HOME:-$HOME/audit}
ws=$base/ws; out=$base/out/$campagne; codex_home=$base/codex-home
nuget=${NUGET_PACKAGES:-$HOME/.nuget/packages}
mkdir -p "$out"
log=$out/run.log
status() { printf 'code=%s\netape=%s\nfin=%s\n' "$1" "$2" "$(date -Is)" > "$out/STATUS"; }
finish() { rm -rf "$codex_home"; status "$1" "$2"; echo "[$(date +%T)] fin : $2 (code $1)" >> "$log"; exit "$1"; }
say() { echo "[$(date +%T)] $*" | tee -a "$log"; }

exec 9> "$base/LOCK"
flock -n 9 || { echo "une campagne tourne déjà sur cette VM" >&2; exit 3; }
status running depart

# Secrets du couloir : chargés dans CE processus seulement, pour la restauration des paquets privés. La cage vide
# l'environnement (--clearenv) et cache le fichier.
if [ -f "$HOME/.forge-vm.env" ]; then set -a; . "$HOME/.forge-vm.env"; set +a; fi
export PATH=$HOME/.local/bin:$HOME/.dotnet:$PATH

if ! python3 "$lane_root/Tools/e2e/nightly.py" busy >> "$log" 2>&1; then
  say "VM occupée : campagne non lancée"; finish 3 occupee
fi

say "préparation des clones dédiés ($perimetre)"
python3 "$here/audit.py" prepare --root "$lane_root" --workdir "$ws" --perimetre "$perimetre" \
    --out "$out/shas.json" --restore >> "$log" 2>&1 || finish 2 preparation

# Les identifiants de Codex : une COPIE, seule chose du home réel qui entre dans la cage, effacée en fin de campagne.
rm -rf "$codex_home"; mkdir -p "$codex_home"; chmod 700 "$codex_home"
cp "$HOME/.codex/auth.json" "$codex_home/auth.json" || finish 2 identifiants-codex

# Ce que Codex lit : le brief et la liste des déjà connus. Rien d'autre que les clones.
mkdir -p "$ws/connus"
cp "$here/../../Docs/audits/code/registre.md" "$ws/connus/registre.md" 2>/dev/null || : > "$ws/connus/registre.md"
python3 "$here/audit.py" brief --perimetre "$perimetre" --registry "$ws/connus/registre.md" --campagne "$campagne" \
    --shas "$out/shas.json" > "$ws/BRIEF.md" || finish 2 brief
rm -f "$ws/RAPPORT.md"

say "preuve d'isolement"
python3 "$here/audit.py" verify --workdir "$ws" --codex-home "$codex_home" --perimetre "$perimetre" --nuget "$nuget" \
    > "$out/isolement.txt" 2>&1
rc=$?; cat "$out/isolement.txt" >> "$log"
[ $rc -eq 0 ] || finish 2 isolement
[ $verify_only -eq 0 ] || finish 0 isolement-prouve

say "Codex ($model, effort $effort, ${timeout_min} min au plus)"
start=$(date +%s)
timeout --kill-after=60 "${timeout_min}m" python3 "$here/audit.py" cage --workdir "$ws" --codex-home "$codex_home" \
    --nuget "$nuget" -- node /opt/codex/bin/codex.js exec --skip-git-repo-check --ephemeral --ignore-user-config \
    --dangerously-bypass-approvals-and-sandbox -m "$model" -c "model_reasoning_effort=\"$effort\"" \
    -o "$ws/derniere-reponse.txt" "$(cat "$ws/BRIEF.md")" > "$out/codex.log" 2>&1
rc=$?
echo "duree_s=$(( $(date +%s) - start ))" > "$out/duree"
say "Codex terminé (code $rc, $(( ($(date +%s) - start) / 60 )) min)"

cp "$ws/derniere-reponse.txt" "$out/" 2>/dev/null || :
# Pour chaque dépôt audité : le diff des tests que Codex a écrits pour prouver (joint au rapport, jamais poussé), et le
# clone à donner au contrôle.
clones=()
while read -r repo path; do
  git -C "$ws/$path" add -A -N . 2>/dev/null
  git -C "$ws/$path" diff > "$out/tests-$repo.diff" 2>/dev/null
  [ -s "$out/tests-$repo.diff" ] || rm -f "$out/tests-$repo.diff"
  clones+=(--clone "$repo=$ws/$path")
done < <(python3 -c 'import json,sys; [print(r, v["path"]) for r, v in json.load(open(sys.argv[1])).items()]' "$out/shas.json")

[ -s "$ws/RAPPORT.md" ] || finish 4 "codex-sans-rapport-$rc"
cp "$ws/RAPPORT.md" "$out/RAPPORT.md"
python3 "$here/audit.py" check --report "$out/RAPPORT.md" --registry "$ws/connus/registre.md" "${clones[@]}" \
    > "$out/check.txt" 2>&1
rc=$?; cat "$out/check.txt" >> "$log"
[ $rc -eq 0 ] && finish 0 rapport-conforme
finish 1 rapport-refuse
