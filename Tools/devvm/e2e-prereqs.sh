#!/usr/bin/env bash
# Prérequis du filet /e2e qu'un clone du workspace n'apporte pas, posés sur une ou plusieurs VM de dev. Exécuté
# DEPUIS LE POSTE (il copie des fichiers que seul le poste possède). Idempotent : relançable sans dommage.
#
#   bash Tools/devvm/e2e-prereqs.sh forge-1 forge-2 forge-3
#
# Trois manques, constatés le 2026-12-11 sur forge-2 (/e2e bloqué) puis sur forge-1 et forge-3 :
#   1. le Postgres du poste, `postgres-pgvector` (port 5432, postgres/postgres). Son compose vit dans le dépôt devops,
#      que les VM ne clonent pas (dépôt exclu de la forge). Même nom, mêmes identifiants et même port ; image publique
#      `pgvector/pgvector:pg16` au lieu de l'image construite par le compose, et dimensionnement par défaut : celui du
#      poste (48 Go, shared_buffers 12 Go) sert le banc de charge, pas l'e2e, et une VM a 23 Go ;
#   2. le certificat de dev `~/.aspnet/https/localhost.pem` + `.key`, que la voie Angular sert pour l'hôte Weda factice :
#      généré sur la VM par `dotnet dev-certs` (auto-signé, propre à la VM) ;
#   3. les jeux de test `Tools/EmailSender.Console/JEUX_TESTS_FULL` (kit de test ANS, données synthétiques), non
#      versionnés : le seed e2e lit `BIO-CR-BIO_2024.01_TSH_1/IHE_XDM.ZIP`, et les scénarios lisent ses valeurs. Copiés
#      depuis le poste.
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
SRC="$ROOT/Tools/EmailSender.Console"
XDM="JEUX_TESTS_FULL/BIO-CR-BIO_2024.01_TSH_1/IHE_XDM.ZIP"
[ $# -gt 0 ] || { echo "usage : $0 <vm>…" >&2; exit 64; }
[ -f "$SRC/$XDM" ] || { echo "jeux de test introuvables sur le poste : $SRC/$XDM" >&2; exit 2; }

for host in "$@"; do
  echo "== $host"
  tar -C "$SRC" -cf - JEUX_TESTS_FULL \
    | ssh "$host" 'mkdir -p ~/HealthPlatform/Tools/EmailSender.Console && tar -C ~/HealthPlatform/Tools/EmailSender.Console -xf -'

  ssh "$host" "XDM='$XDM' bash -s" <<'REMOTE'
set -euo pipefail
if ! docker inspect postgres-pgvector >/dev/null 2>&1; then
  docker run -d --name postgres-pgvector --restart unless-stopped -p 5432:5432 \
    -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=postgres \
    --shm-size 256m -v postgres-pgvector-data:/var/lib/postgresql/data \
    pgvector/pgvector:pg16 postgres -c max_connections=500 >/dev/null
fi
docker start postgres-pgvector >/dev/null
for _ in $(seq 1 60); do docker exec postgres-pgvector pg_isready -U postgres >/dev/null 2>&1 && break; sleep 1; done
docker exec postgres-pgvector psql -U postgres -qc 'CREATE EXTENSION IF NOT EXISTS vector;'

if [ ! -f ~/.aspnet/https/localhost.pem ] || [ ! -f ~/.aspnet/https/localhost.key ]; then
  mkdir -p ~/.aspnet/https
  dotnet dev-certs https --export-path ~/.aspnet/https/localhost.pem --format Pem --no-password >/dev/null
fi
chmod 600 ~/.aspnet/https/localhost.key

echo "postgres-pgvector : $(docker inspect -f '{{.State.Status}}' postgres-pgvector), vector $(docker exec postgres-pgvector psql -U postgres -tAc "select extversion from pg_extension where extname='vector'")"
echo "certificat        : $(openssl x509 -in ~/.aspnet/https/localhost.pem -noout -subject -enddate | tr '\n' ' ')"
echo "jeux de test      : $(find ~/HealthPlatform/Tools/EmailSender.Console/JEUX_TESTS_FULL -type f | wc -l) fichiers, XDM $(stat -c %s ~/HealthPlatform/Tools/EmailSender.Console/$XDM) octets"
REMOTE
done
