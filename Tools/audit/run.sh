#!/usr/bin/env bash
# Campagne d'audit de code par Codex, côté VM (task-577). Lancé par le poste (/audit-code), par ssh, détaché.
#
#   run.sh {perimetre} {campagne} [--timeout-min N] [--model M] [--effort E] [--verify-only]
#
# --verify-only : s'arrête après la preuve d'isolement (clones, restauration, sonde dans la cage), sans lancer Codex.
#
# Ce script ne pousse rien et ne touche ni le workspace du couloir ni ses clones : il prépare des clones dédiés, neufs à
# chaque campagne (~/audit/ws), restaure les paquets HORS de la cage (les jetons du couloir ne sont chargés que dans ce
# sous-processus), prouve l'isolement, puis lance Codex DANS la cage bubblewrap : sans ~/.forge-vm.env, sans le
# workspace, sans Docker, environnement vidé, .git en lecture seule, réseau propre dont la seule sortie est le
# mandataire HTTPS vers OpenAI. Après Codex, git ne tourne sur les clones que désarmé (`audit.py collect`). Le poste
# récupère ~/audit/out/{campagne}/ par scp, contrôle le rapport, le fait contre-vérifier et le publie.
#
# Sorties : 0 rapport produit et conforme ; 1 rapport refusé par le contrôle ; 2 isolement non prouvé, outillage ou
# interruption ; 3 VM occupée ou verrou pris ; 4 Codex en échec ou hors délai ; 64 usage. Chaque sortie écrit le code et
# l'étape dans out/{campagne}/STATUS, sauf celle qui trouverait la même campagne déjà en cours (son STATUS est le sien).
set -uo pipefail

base=${AUDIT_HOME:-$HOME/audit}
campagne=${2:-}
out=
[[ $campagne =~ ^[a-z0-9-]+$ ]] && out=$base/out/$campagne

status() { printf 'code=%s\netape=%s\nfin=%s\n' "$1" "$2" "$(date -Is)" > "$out/STATUS"; }
# Avant le verrou : ne jamais écraser le STATUS d'une campagne du même nom en cours.
early_exit() {
  if [ -n "$out" ] && ! grep -qs '^code=running' "$out/STATUS"; then mkdir -p "$out" && status "$1" "$2"; fi
  exit "$1"
}
usage() { echo "usage : run.sh {perimetre} {campagne} [--timeout-min N] [--model M] [--effort E] [--verify-only]" >&2; early_exit 64 usage; }
[ $# -ge 2 ] || usage
perimetre=$1; shift 2
timeout_min=${AUDIT_TIMEOUT_MIN:-120}; model=${AUDIT_MODEL:-gpt-6.3-astra}; effort=${AUDIT_EFFORT:-high}; verify_only=0
while [ $# -gt 0 ]; do
  case $1 in
    --timeout-min) [ $# -ge 2 ] || usage; timeout_min=$2; shift 2 ;;
    --model) [ $# -ge 2 ] || usage; model=$2; shift 2 ;;
    --effort) [ $# -ge 2 ] || usage; effort=$2; shift 2 ;;
    --verify-only) verify_only=1; shift ;;
    *) usage ;;
  esac
done
[[ $perimetre =~ ^[a-z0-9-]+$ && -n $out && $timeout_min =~ ^[0-9]+$ ]] || usage

here=$(cd "$(dirname "$0")" && pwd)          # instantané des outils (git archive d'origin/develop), jamais le couloir
lane_root=${AUDIT_LANE_ROOT:-$HOME/HealthPlatform}
ws=$base/ws; codex_home=$base/codex-home; proxy_sock=$base/proxy.sock
nuget=${NUGET_PACKAGES:-$HOME/.nuget/packages}

mkdir -p "$base"
exec 9>> "$base/LOCK"
if ! flock -n 9; then
  owner=$(cat "$base/LOCK.owner" 2>/dev/null)
  echo "une campagne tourne déjà sur cette VM (${owner:-inconnue})" >&2
  [ "$owner" = "$campagne" ] && exit 3       # la même campagne : son STATUS reste le sien
  mkdir -p "$out"; status 3 verrou; exit 3
fi
echo "$campagne" > "$base/LOCK.owner"
mkdir -p "$out"
log=$out/run.log
say() { echo "[$(date +%T)] $*" | tee -a "$log"; }

child=; proxy_pid=; done_=0
cleanup() {
  [ -n "$child" ] && kill -TERM "$child" 2>/dev/null
  [ -n "$proxy_pid" ] && kill "$proxy_pid" 2>/dev/null
  rm -rf "$codex_home" "$proxy_sock"
}
finish() { done_=1; cleanup; status "$1" "$2"; echo "[$(date +%T)] fin : $2 (code $1)" >> "$log"; exit "$1"; }
trap 'finish 2 interrompu-TERM' TERM
trap 'finish 2 interrompu-INT' INT
trap 'finish 2 interrompu-HUP' HUP
trap '[ $done_ -eq 1 ] || { cleanup; status 2 interrompu-sortie; }' EXIT
# Les commandes longues tournent en arrière-plan, attendues par `wait` : un signal reçu est traité aussitôt, pas à la
# fin de la commande (2 h pour Codex).
run_child() { "$@" & child=$!; wait "$child"; local rc=$?; child=; return $rc; }
# Les jetons du couloir (paquets privés de la restauration) : chargés dans CE sous-processus seulement, jamais dans run.sh.
with_lane_secrets() { ( f=$HOME/.forge-vm.env; if [ -f "$f" ]; then set -a; . "$f"; set +a; fi; exec "$@" ) }
copy_regular() { [ -f "$1" ] && [ ! -L "$1" ] && cp -- "$1" "$2"; }

status running depart
export PATH=$HOME/.local/bin:$HOME/.dotnet:$PATH

run_child python3 "$lane_root/Tools/e2e/nightly.py" busy > "$out/occupation.txt" 2>&1
rc=$?; cat "$out/occupation.txt" >> "$log"
if [ $rc -eq 1 ] && grep -q '^VM occupée' "$out/occupation.txt"; then say "VM occupée : campagne non lancée"; finish 3 occupee; fi
[ $rc -eq 0 ] || { say "sonde d'occupation en panne (code $rc)"; finish 2 sonde-occupation; }

# Jamais de clone réutilisé : Codex a pu écrire dans la campagne précédente (le .git y est en lecture seule, mais
# l'arbre ne l'est pas).
chmod -R u+rwX "$ws" 2>/dev/null; rm -rf "$ws"
[ ! -e "$ws" ] || finish 2 nettoyage
say "préparation des clones dédiés ($perimetre)"
run_child with_lane_secrets python3 "$here/audit.py" prepare --root "$lane_root" --workdir "$ws" --perimetre "$perimetre" \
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

# Le mandataire, hors de la cage : seule sortie réseau de Codex (CONNECT 443 vers OpenAI, rien d'autre).
python3 "$here/audit.py" proxy --socket "$proxy_sock" --log "$out/proxy.log" >> "$log" 2>&1 &
proxy_pid=$!
for _ in $(seq 50); do [ -S "$proxy_sock" ] && break; sleep 0.1; done
[ -S "$proxy_sock" ] || finish 2 mandataire

say "preuve d'isolement"
run_child python3 "$here/audit.py" verify --workdir "$ws" --codex-home "$codex_home" --perimetre "$perimetre" \
    --nuget "$nuget" --proxy "$proxy_sock" > "$out/isolement.txt" 2>&1
rc=$?; cat "$out/isolement.txt" >> "$log"
[ $rc -eq 0 ] || finish 2 isolement
[ $verify_only -eq 0 ] || finish 0 isolement-prouve

say "Codex ($model, effort $effort, ${timeout_min} min au plus)"
start=$(date +%s)
run_child timeout --kill-after=60 "${timeout_min}m" python3 "$here/audit.py" cage --workdir "$ws" \
    --codex-home "$codex_home" --nuget "$nuget" --proxy "$proxy_sock" -- node /opt/codex/bin/codex.js exec \
    --skip-git-repo-check --ephemeral --ignore-user-config --dangerously-bypass-approvals-and-sandbox -m "$model" \
    -c "model_reasoning_effort=\"$effort\"" -o "$ws/derniere-reponse.txt" "$(cat "$ws/BRIEF.md")" > "$out/codex.log" 2>&1
rc=$?
echo "duree_s=$(( $(date +%s) - start ))" > "$out/duree"
say "Codex terminé (code $rc, $(( ($(date +%s) - start) / 60 )) min)"
kill "$proxy_pid" 2>/dev/null; proxy_pid=

copy_regular "$ws/derniere-reponse.txt" "$out/derniere-reponse.txt"
# Pour chaque dépôt audité : le diff des tests que Codex a écrits pour prouver (joint au rapport, jamais poussé), pris
# par un git désarmé, et le clone à donner au contrôle.
clones=()
while IFS= read -r line; do clones+=(--clone "$line"); done < <(
  python3 "$here/audit.py" collect --workdir "$ws" --shas "$out/shas.json" --out "$out" 2>> "$log")

copy_regular "$ws/RAPPORT.md" "$out/RAPPORT.md" || finish 4 "codex-sans-rapport-$rc"
[ -s "$out/RAPPORT.md" ] || finish 4 "codex-sans-rapport-$rc"
python3 "$here/audit.py" check --report "$out/RAPPORT.md" --registry "$ws/connus/registre.md" \
    --shas "$out/shas.json" "${clones[@]}" > "$out/check.txt" 2>&1
rc=$?; cat "$out/check.txt" >> "$log"
[ $rc -eq 0 ] && finish 0 rapport-conforme
finish 1 rapport-refuse
