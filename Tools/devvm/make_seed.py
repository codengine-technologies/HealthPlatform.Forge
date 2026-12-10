"""Fabrique l'ISO cloud-init (NoCloud, label CIDATA) d'une VM de dev de la forge.

usage : python make_seed.py <hostname> <mac> <out.iso> <pubkey-file>...
"""
import io
import sys
from pathlib import Path

import pycdlib

host, mac, out = sys.argv[1:4]
pubkeys = [Path(p).read_text(encoding="utf-8").strip() for p in sys.argv[4:]]
keys_yaml = "\n".join(f"      - {k}" for k in pubkeys)

user_data = f"""#cloud-config
hostname: {host}
fqdn: {host}
preserve_hostname: false
timezone: Europe/Paris
users:
  - name: forge
    gecos: Forge
    groups: [sudo, adm]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    lock_passwd: true
    ssh_authorized_keys:
{keys_yaml}
ssh_pwauth: false
disable_root: true
growpart:
  mode: auto
  devices: ["/"]
package_update: true
packages:
  - open-vm-tools
"""

meta_data = f"""instance-id: {host}-20261210-b
local-hostname: {host}
"""

network_config = f"""version: 2
ethernets:
  lan:
    match:
      macaddress: "{mac}"
    dhcp4: true
    dhcp-identifier: mac
"""

iso = pycdlib.PyCdlib()
iso.new(interchange_level=3, joliet=3, rock_ridge="1.09", vol_ident="CIDATA")
for name, text in (("user-data", user_data), ("meta-data", meta_data), ("network-config", network_config)):
    data = text.encode("utf-8")
    iso9660 = "/" + name.upper().replace("-", "") + ".;1"
    iso.add_fp(io.BytesIO(data), len(data), iso9660, rr_name=name, joliet_path="/" + name)
iso.write(out)
iso.close()
print(f"{out} : {host} {mac}")
