#!/usr/bin/env bash
# Installe le serveur Orca en service systemd sur une VM de dev de la forge, puis affiche le code
# d'appairage. Idempotent. À exécuter SUR la VM, utilisateur `forge`, après provision.sh :
#
#   ssh forge-1 'bash -s' < Tools/devvm/orca-service.sh
#
# Côté poste : orca environment add --name forge-1 --pairing-code 'orca://pair?...'
set -euo pipefail

PORT=6768
IP=$(hostname -I | awk '{print $1}')   # adresse LAN IPv4 (DHCP, réservée dans la box)
WORKSPACE="$HOME/HealthPlatform"
mkdir -p "$WORKSPACE"

sudo tee /etc/systemd/system/orca-serve.service >/dev/null <<EOF
[Unit]
Description=Serveur Orca (VM de dev de la forge)
After=network-online.target docker.service
Wants=network-online.target

[Service]
User=$USER
Group=$USER
WorkingDirectory=$WORKSPACE
Environment=PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
Environment=DOTNET_ROOT=/usr/share/dotnet
EnvironmentFile=-$HOME/.forge-vm.env
ExecStart=/usr/local/bin/orca serve --port $PORT --bind 0.0.0.0 --pairing-address $IP --refuse-public --project-root $WORKSPACE
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now orca-serve.service
since=$(date '+%Y-%m-%d %H:%M:%S')
sudo systemctl restart orca-serve.service

# Le code d'appairage est imprimé au démarrage ; on l'attend dans le journal (60 s au plus), depuis CE redémarrage
# seulement. Avec « --since -2min » (avant le 2026-12-16), le clone forge-5 a rendu le code de l'instance démarrée au
# boot avec l'unité héritée de forge-4 : il annonçait l'adresse de forge-4. Sur un clone, effacer d'abord l'identité
# Orca héritée (~/.config/orca, ~/.orca/orcad-secret-store-*), sinon aucun nouveau code n'est imprimé.
for _ in $(seq 1 30); do
  code=$(sudo journalctl -u orca-serve.service --since "$since" --no-pager -o cat | grep -oE 'orca://pair\?[^[:space:]]+' | tail -1 || true)
  [ -n "$code" ] && break
  sleep 2
done
systemctl is-active orca-serve.service
echo "PAIRING_CODE=${code:-introuvable — voir : sudo journalctl -u orca-serve -n 50}"
