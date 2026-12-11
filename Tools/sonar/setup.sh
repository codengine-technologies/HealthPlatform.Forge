#!/usr/bin/env bash
# Installe et configure SonarQube sur la VM courante (idempotent, relançable).
#   bash Tools/sonar/setup.sh
# Effets : Java + dotnet-sonarscanner, `docker compose up`, mot de passe admin, projet
# `healthplatform-api-mail`, jeton USER_TOKEN, et écriture de SONAR_HOST_URL / SONAR_TOKEN /
# SONAR_PROJECT_KEY dans le `.env` (gitignoré) à la racine du plan de contrôle.
# Secrets : ~/.forge-sonar/ (700). Aucun secret n'est affiché ni commité.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
STATE="$HOME/.forge-sonar"; mkdir -p "$STATE"; chmod 700 "$STATE"
URL="http://localhost:9000"; KEY="healthplatform-api-mail"
rnd() { head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24; }

# 1. Java (scanner) et dotnet-sonarscanner
if ! command -v java >/dev/null; then sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openjdk-17-jre-headless; fi
export PATH="$PATH:$HOME/.dotnet/tools"
if ! dotnet tool list -g | grep -qi dotnet-sonarscanner; then dotnet tool install --global dotnet-sonarscanner >/dev/null; fi
grep -q '.dotnet/tools' "$HOME/.profile" 2>/dev/null || echo 'export PATH="$PATH:$HOME/.dotnet/tools"' >> "$HOME/.profile"

# 2. Elasticsearch de SonarQube exige vm.max_map_count >= 262144
if [ "$(cat /proc/sys/vm/max_map_count)" -lt 262144 ]; then
  sudo sysctl -w vm.max_map_count=262144 >/dev/null
  echo 'vm.max_map_count=262144' | sudo tee /etc/sysctl.d/99-sonarqube.conf >/dev/null
fi

# 3. Compose
[ -f "$STATE/compose.env" ] || { echo "SONAR_DB_PASSWORD=$(rnd)" > "$STATE/compose.env"; chmod 600 "$STATE/compose.env"; }
docker compose -p sonar --env-file "$STATE/compose.env" -f "$HERE/docker-compose.yml" up -d
for i in $(seq 1 90); do
  [ "$(curl -s -m 3 "$URL/api/system/status" | sed -n 's/.*"status":"\([A-Z_]*\)".*/\1/p')" = UP ] && break
  sleep 5; [ "$i" = 90 ] && { echo "SonarQube n'est pas UP après 450 s" >&2; exit 1; }
done

# 4. Mot de passe admin (admin/admin au premier démarrage)
if [ -f "$STATE/admin-password" ]; then ADMIN_PW="$(cat "$STATE/admin-password")"; else
  ADMIN_PW="$(rnd)A1!"
  curl -sf -u admin:admin -X POST "$URL/api/users/change_password" \
    --data-urlencode login=admin --data-urlencode previousPassword=admin \
    --data-urlencode "password=$ADMIN_PW" >/dev/null
  echo "$ADMIN_PW" > "$STATE/admin-password"; chmod 600 "$STATE/admin-password"
fi
api() { curl -sf -u "admin:$ADMIN_PW" "$@"; }

# 5. Projet
api "$URL/api/projects/search?projects=$KEY" | grep -q "\"key\":\"$KEY\"" || \
  api -X POST "$URL/api/projects/create" --data-urlencode "project=$KEY" --data-urlencode "name=HealthPlatform Api Mail" >/dev/null

# 6. Jeton USER_TOKEN (un seul : on le révoque et le recrée si le .env ne l'a plus)
ENVF="$ROOT/.env"; touch "$ENVF"; chmod 600 "$ENVF"
if ! grep -q '^SONAR_TOKEN=' "$ENVF"; then
  api -X POST "$URL/api/user_tokens/revoke" --data-urlencode name=forge >/dev/null 2>&1 || true
  TOKEN="$(api -X POST "$URL/api/user_tokens/generate" --data-urlencode name=forge --data-urlencode type=USER_TOKEN \
    | sed -n 's/.*"token":"\([^"]*\)".*/\1/p')"
  [ -n "$TOKEN" ] || { echo "jeton non créé" >&2; exit 1; }
  echo "SONAR_TOKEN=$TOKEN" >> "$ENVF"
fi
for kv in "SONAR_HOST_URL=$URL" "SONAR_PROJECT_KEY=$KEY"; do
  k="${kv%%=*}"; grep -q "^$k=" "$ENVF" && sed -i "s|^$k=.*|$kv|" "$ENVF" || echo "$kv" >> "$ENVF"
done
echo "OK : SonarQube UP sur $URL, projet $KEY, variables dans $ENVF (jeton non affiché)."
