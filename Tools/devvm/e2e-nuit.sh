#!/usr/bin/env bash
# e2e de nuit (task-527) : installe, sur chaque VM de la forge, l'automation Orca qui rejoue les deux suites e2e
# complètes sur les branches de référence. Exécuté DEPUIS LE POSTE, idempotent :
#
#   bash Tools/devvm/e2e-nuit.sh forge-1 forge-2 forge-3 forge-4 forge-5 forge-6  # heures décalées : 00:00, 00:20, … 01:40
#   (l'heure suit le RANG dans la liste : ajouter une VM = repasser toute la liste, la nouvelle en dernier, sans --force)
#   bash Tools/devvm/e2e-nuit.sh --force forge-2                        # recrée l'automation (prompt, heure changés)
#   bash Tools/devvm/e2e-nuit.sh --check forge-1 forge-2                # n'écrit rien : dit ce qui manque
#
# Par VM, dans l'ordre :
#   1. le serveur Orca est appairé (`orca environment list`) ; sinon : `ssh {vm} 'bash -s' < Tools/devvm/orca-service.sh`
#      puis `orca environment add --name {vm} --pairing-code …` (le code ne se devine pas : le script s'arrête) ;
#   2. le projet du plan de contrôle est installé sur la VM (`orca project setups`) ; sinon il est importé depuis le
#      dossier existant /home/forge/HealthPlatform ;
#   3. l'espace `develop-{vm}` existe (`orca worktree list`) : l'automation y tourne ;
#   4. l'automation `e2e-nuit` existe ; sinon elle est créée : cron quotidien à l'heure de la VM (fuseau Europe/Paris),
#      agent claude, precheck `nightly.py precheck` (une VM occupée ou une nuit déjà prise saute : skipped_precheck).
#      Déjà présente : gardée telle quelle, sauf --force (supprimée, avec son historique, puis recréée).
#
# Le bot constate et ne corrige rien (règle 5 de task-527) : son prompt le lui interdit, et `nightly.py` ne touche ni
# aux clones de travail du couloir ni à aucun code.
set -euo pipefail
export PYTHONIOENCODING=utf-8   # accents des messages sous Windows
export MSYS_NO_PATHCONV=1   # Git Bash : sinon /home/forge/… devient C:/Program Files/Git/home/forge/…

NAME=e2e-nuit
PROJECT=github:codengine-technologies/healthplatform.forge
WORKSPACE=/home/forge/HealthPlatform
START_MIN=0      # première VM à 00:00
STEP_MIN=20      # puis toutes les 20 min
FORCE=0
CHECK=0
while [ $# -gt 0 ]; do
  case "$1" in
    --force) FORCE=1; shift ;;
    --check) CHECK=1; shift ;;
    --) shift; break ;;
    -*) echo "option inconnue : $1" >&2; exit 64 ;;
    *) break ;;
  esac
done
[ $# -gt 0 ] || { echo "usage : $0 [--force|--check] forge-1 [forge-2 …]" >&2; exit 64; }

# Le premier Python qui fonctionne (sous Windows, « python3 » peut être l'alias du Store).
PY=""; for c in python3 python; do "$c" -c pass >/dev/null 2>&1 && { PY=$c; break; }; done
[ -n "$PY" ] || { echo "python introuvable sur le poste" >&2; exit 2; }
PYID='import json,sys; d=json.load(sys.stdin)["result"]["automations"]; print(next((a["id"] for a in d if a.get("name")==sys.argv[1]), ""))'

PRECHECK="cd $WORKSPACE && git pull --ff-only -q origin develop >/dev/null 2>&1; python3 Tools/e2e/nightly.py precheck"
read -r -d '' PROMPT <<'EOF' || true
Tu es le bot e2e de nuit de la forge (task-527). Dans /home/forge/HealthPlatform, lance
`python3 Tools/e2e/nightly.py run` en arrière-plan (il dure d'ordinaire 1 h 30 à
2 h 20, épreuves comprises ; prévois 3 h d'attente), puis attends sa fin sans le relancer. Le verdict e2e est publié
avant les épreuves ; la fin du script republie le même compte rendu avec leur section.
Le script prend la nuit, prépare ses clones dédiés aux branches de référence, joue les deux voies e2e et la porte,
publie le compte rendu metrics/e2e-nuit/{date}.md et envoie le message Telegram. Lis ensuite ce compte rendu.
Interdits : modifier du code ou un fichier suivi, poser une quarantaine ou une divergence, ouvrir une task ou une PR,
merger, relancer la nuit, toucher aux dépôts de travail du couloir (Api/Mail, Client/…).
Termine par une seule ligne : le code de sortie du script (0 vert, 1 rouge, 2 outillage, 3 nuit déjà prise,
4 VM occupée), le verdict et le chemin du compte rendu.
EOF

i=0
for vm in "$@"; do
  minutes=$((START_MIN + i * STEP_MIN)); i=$((i + 1))
  hh=$((minutes / 60)); mm=$((minutes % 60))
  cron="$mm $hh * * *"
  echo "== $vm (tous les jours à $(printf '%02d:%02d' "$hh" "$mm"), Europe/Paris)"

  if ! orca environment list 2>/dev/null | awk '{print $2}' | grep -qx "$vm"; then
    echo "   serveur Orca non appairé : ssh $vm 'bash -s' < Tools/devvm/orca-service.sh, puis"
    echo "   orca environment add --name $vm --pairing-code '<code imprimé>' ; relancer ce script"
    [ "$CHECK" = 1 ] && continue || exit 3
  fi
  echo "   serveur Orca : appairé"

  if orca project setups --environment "$vm" 2>/dev/null | grep -q "project:$PROJECT .*ready .*$WORKSPACE"; then
    echo "   projet : prêt ($WORKSPACE)"
  elif [ "$CHECK" = 1 ]; then
    echo "   projet : ABSENT"
  else
    orca project setup-existing-folder --environment "$vm" --project "$PROJECT" --host local --path "$WORKSPACE" >/dev/null
    echo "   projet : importé depuis $WORKSPACE"
  fi

  if ! orca worktree list --environment "$vm" 2>/dev/null | grep -qx "displayName: develop-$vm"; then
    echo "   espace develop-$vm introuvable : voir Tools/devvm/orca-service.sh (--project-root)"
    [ "$CHECK" = 1 ] && continue || exit 3
  fi

  id=$(orca automations list --environment "$vm" --json | "$PY" -c "$PYID" "$NAME")
  if [ -n "$id" ] && [ "$FORCE" = 0 ]; then
    echo "   automation $NAME : présente ($id) — gardée (--force pour la recréer)"
    continue
  fi
  if [ "$CHECK" = 1 ]; then
    echo "   automation $NAME : ${id:+à recréer}${id:-ABSENTE}"
    continue
  fi
  if [ -n "$id" ]; then
    orca automations remove "$id" --environment "$vm" >/dev/null
    echo "   automation $NAME : supprimée ($id)"
  fi
  orca automations create --environment "$vm" --name "$NAME" \
    --trigger "$cron" --timezone Europe/Paris \
    --provider claude --workspace "name:develop-$vm" --fresh-session \
    --prompt "$PROMPT" --precheck "$PRECHECK" --precheck-timeout 180 --enabled --json \
    | "$PY" -c "import json,sys; r=json.load(sys.stdin)['result']; a=r.get('automation', r); print('   automation e2e-nuit : créée', a.get('id', '?'))"
done
