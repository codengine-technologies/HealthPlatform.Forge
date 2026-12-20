#!/usr/bin/env bash
# Tests de Tools/devvm/agents-update.sh (sous-commande run), avec de faux claude, codex, npm et pgrep :
# aucun appel réseau, aucune installation, aucun minuteur.
#   bash Tools/devvm/test_agents_update.sh
set -u

HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
S="$HERE/agents-update.sh"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/home"
# HOME jetable : le script ajoute ~/.local/bin au PATH, et celui d'une VM porte le vrai Codex.
export HOME="$T/home"

# Faux outils : l'état vit dans $T/state, chaque appel est consigné dans $T/calls.
cat > "$T/bin/claude" <<'EOF'
#!/usr/bin/env bash
st=$STATE
echo "claude $*" >> "$st/calls"
case "$1" in
  --version) echo "$(cat "$st/claude_v") (Claude Code)" ;;
  update) [ -f "$st/claude_fail" ] && exit 1; [ -f "$st/claude_new" ] && cp "$st/claude_new" "$st/claude_v"; exit 0 ;;
esac
EOF
cat > "$T/bin/codex" <<'EOF'
#!/usr/bin/env bash
echo "codex $*" >> "$STATE/calls"
[ "$1" = "--version" ] && echo "codex-cli $(cat "$STATE/codex_v")"
EOF
cat > "$T/bin/npm" <<'EOF'
#!/usr/bin/env bash
echo "npm $*" >> "$STATE/calls"
case "$1" in
  view) cat "$STATE/codex_latest" ;;
  install) v=${*##*@}; echo "$v" > "$STATE/codex_v" ;;
esac
EOF
cat > "$T/bin/pgrep" <<'EOF'
#!/usr/bin/env bash
[ -f "$STATE/agents" ] || exit 1
[ "$1" = "-x" ] && [ "$2" = "claude" ] && { cat "$STATE/agents"; exit 0; }
exit 1
EOF
chmod +x "$T/bin/"*

fails=0
check() {  # check <nom> <condition…>
  local name=$1; shift
  if "$@"; then echo "ok   - $name"; else echo "FAIL - $name"; fails=$((fails + 1)); fi
}
has() { grep -q -- "$2" "$1" 2>/dev/null; }
hasnt() { ! grep -q -- "$2" "$1" 2>/dev/null; }

setup() {  # setup <claude_v> <claude_new|-> <codex_v> <codex_latest>
  rm -rf "$T/state"; mkdir -p "$T/state"
  echo "$1" > "$T/state/claude_v"; [ "$2" != "-" ] && echo "$2" > "$T/state/claude_new"
  echo "$3" > "$T/state/codex_v"; echo "$4" > "$T/state/codex_latest"
  : > "$T/state/calls"; rm -f "$T/log"
}
run() {  # run [busy_exit]
  STATE="$T/state" PATH="$T/bin:$PATH" FORGE_LANE=forge-9 FORGE_AGENTS_LOG="$T/log" \
    FORGE_AGENTS_BUSY_CMD="echo 'VM occupée (port) : 5052'; exit ${1:-0}" FORGE_NOTIFY_DRY_RUN=1 \
    bash "$S" run > "$T/out" 2>&1
  echo $? > "$T/rc"
}

# 1. Interrupteur : rien n'est appelé.
setup 2.1.341 2.1.353 0.179.0 0.180.0
STATE="$T/state" PATH="$T/bin:$PATH" FORGE_AGENTS_UPDATE=off FORGE_AGENTS_LOG="$T/log" bash "$S" run > "$T/out" 2>&1
check "off : sort en 0" [ $? -eq 0 ]
check "off : aucun appel" [ ! -s "$T/state/calls" ]

# 2. Un agent tourne : sauté, sans mise à jour.
setup 2.1.341 2.1.353 0.179.0 0.180.0; echo 4242 > "$T/state/agents"; run
check "agent actif : sort en 0" [ "$(cat "$T/rc")" = 0 ]
check "agent actif : journal « sauté »" has "$T/log" "sauté : agent actif (pid 4242)"
check "agent actif : pas de claude update" hasnt "$T/state/calls" "claude update"
check "agent actif : pas de npm install" hasnt "$T/state/calls" "npm install"

# 3. nightly.py busy répond 1 : sauté, avec la raison.
setup 2.1.341 2.1.353 0.179.0 0.180.0; run 1
check "VM occupée : journal avec la raison" has "$T/log" "sauté : VM occupée (port) : 5052"
check "VM occupée : pas de claude update" hasnt "$T/state/calls" "claude update"

# 4. VM libre, deux versions en retard : les deux mises à jour, une notification.
setup 2.1.341 2.1.353 0.179.0 0.180.0; run
check "libre : claude update" has "$T/state/calls" "claude update"
check "libre : npm install de la dernière version, préfixe ~/.local" has "$T/state/calls" "npm install -g --prefix $HOME/.local @openai/codex@0.180.0"
check "libre : journal des deux changements" has "$T/log" "mis à jour : Claude Code 2.1.341 → 2.1.353 ; Codex 0.179.0 → 0.180.0"
check "libre : notification (nom de la VM, versions)" has "$T/out" "🔄 forge-9 : Claude Code 2.1.341 → 2.1.353 ; Codex 0.179.0 → 0.180.0"

# 5. Déjà à jour : aucune installation npm, aucune notification.
setup 2.1.353 - 0.180.0 0.180.0; run
check "à jour : pas de npm install" hasnt "$T/state/calls" "npm install"
check "à jour : journal « à jour »" has "$T/log" "à jour : Claude Code 2.1.353, Codex 0.180.0"
check "à jour : pas de notification" hasnt "$T/out" "🔄"

# 6. claude update échoue : Codex est quand même mis à jour, sortie 0, échec noté.
setup 2.1.341 - 0.179.0 0.180.0; touch "$T/state/claude_fail"; run
check "échec claude : sort en 0" [ "$(cat "$T/rc")" = 0 ]
check "échec claude : Codex mis à jour" has "$T/log" "Codex 0.179.0 → 0.180.0"
check "échec claude : échec noté" has "$T/log" "claude update en échec"

# 7. Codex absent : jamais installé par ce script.
setup 2.1.341 2.1.353 0.179.0 0.180.0; mv "$T/bin/codex" "$T/codex.off"; run; mv "$T/codex.off" "$T/bin/codex"
check "codex absent : pas de npm" hasnt "$T/state/calls" "npm "
check "codex absent : Claude mis à jour" has "$T/log" "Claude Code 2.1.341 → 2.1.353"

# 8. Usage : sans sous-commande, code 64.
bash "$S" > /dev/null 2>&1
check "usage : code 64" [ $? -eq 64 ]

echo
[ "$fails" -eq 0 ] && echo "agents-update : tous les tests passent" || echo "agents-update : $fails échec(s)"
exit "$fails"
