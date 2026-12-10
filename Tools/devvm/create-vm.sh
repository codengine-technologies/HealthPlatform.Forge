#!/bin/sh
# Exécuté SUR l'ESXi (busybox sh). Crée et démarre une VM de dev de la forge depuis l'image cloud.
# usage : create-vm.sh <datastore> <nom> <mac> <seed.iso>
set -e
DS=$1; NAME=$2; MAC=$3; SEED=$4
BASE=/vmfs/volumes/datastore3/forge-img/noble-base.vmdk
D=/vmfs/volumes/$DS/$NAME

if vim-cmd vmsvc/getallvms | grep -q " $NAME "; then echo "$NAME existe déjà, rien à faire"; exit 0; fi
[ -e "$D" ] && { echo "le dossier $D existe déjà : arrêt"; exit 1; }
mkdir "$D"

vmkload_mod multiextent >/dev/null 2>&1 || true
vmkfstools -i "$BASE" -d thin "$D/$NAME.vmdk"
vmkfstools -X 150G "$D/$NAME.vmdk"
cp "$SEED" "$D/seed.iso"

cat > "$D/$NAME.vmx" <<EOF
.encoding = "UTF-8"
config.version = "8"
virtualHW.version = "20"
displayName = "$NAME"
guestOS = "ubuntu-64"
firmware = "efi"
numvcpus = "8"
cpuid.coresPerSocket = "8"
memSize = "24576"
pciBridge0.present = "TRUE"
pciBridge4.present = "TRUE"
pciBridge4.virtualDev = "pcieRootPort"
pciBridge4.functions = "8"
pciBridge5.present = "TRUE"
pciBridge5.virtualDev = "pcieRootPort"
pciBridge5.functions = "8"
pciBridge6.present = "TRUE"
pciBridge6.virtualDev = "pcieRootPort"
pciBridge6.functions = "8"
pciBridge7.present = "TRUE"
pciBridge7.virtualDev = "pcieRootPort"
pciBridge7.functions = "8"
nvme0.present = "TRUE"
nvme0:0.present = "TRUE"
nvme0:0.fileName = "$NAME.vmdk"
sata0.present = "TRUE"
sata0:0.present = "TRUE"
sata0:0.deviceType = "cdrom-image"
sata0:0.fileName = "seed.iso"
sata0:0.startConnected = "TRUE"
ethernet0.present = "TRUE"
ethernet0.virtualDev = "vmxnet3"
ethernet0.networkName = "VM Network"
ethernet0.addressType = "static"
ethernet0.address = "$MAC"
ethernet0.startConnected = "TRUE"
tools.syncTime = "TRUE"
annotation = "VM de dev de la forge HealthPlatform, pilotée par Orca (créée le 2026-12-10)"
EOF

ID=$(vim-cmd solo/registervm "$D/$NAME.vmx")
echo "$NAME enregistrée, id $ID"
vim-cmd vmsvc/power.on "$ID"
