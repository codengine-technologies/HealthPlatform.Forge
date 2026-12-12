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
#   4. (constaté le 2026-12-11 sur forge-1, task-519) les secrets que l'AppHost exige dans le `.env` du workspace
#      (`AppHostSecrets.Require`), sans quoi il s'arrête au démarrage (code 134) :
#      - `OpenAi__ApiKey`, `FhirOptions__ApiKey` et les autres clés de `Api/Mail/.env` du poste : recopiés, fusionnés
#        dans le `.env` racine de la VM (celui que son AppHost charge), jamais affichés (demande humaine du 2026-12-11).
#        Sauf les valeurs propres à la machine (FLAGSMITH_*, SEQ_ADMIN_PASSWORD) : les volumes Flagsmith et Seq de la
#        VM ont été créés avec les mots de passe par défaut de l'AppHost, ceux du poste en fermeraient l'accès ;
#        `bash Tools/devvm/e2e-prereqs.sh --secrets-only forge-1 …` ne refait que cette étape (rotation d'une clé) ;
#      - `FLAGSMITH_ENVIRONMENT_KEY` : la clé de l'environnement « Development » du Flagsmith LOCAL de la VM, que
#        l'AppHost crée et sème au premier démarrage (conteneurs persistants). Elle n'est donc pas celle du poste : au
#        premier passage, un montage `--serve-only` démarre Flagsmith, la clé est lue par son API (compte admin local
#        par défaut du seeder), écrite dans le `.env` (600, jamais affichée), puis le montage est démonté.
#   5. (constaté le 2026-12-11 sur forge-1, task-519) Google Chrome : les suites jouent `E2E_BROWSER_CHANNEL=chrome` par
#      défaut, comme sur le poste. Sans lui, chaque parcours échoue en quelques millisecondes (« Chromium distribution
#      'chrome' is not found »). Installé par Playwright (`npx playwright install --with-deps chrome`), même navigateur
#      que le poste.
#   6. (constaté le 2026-12-11 sur forge-3) les dépendances npm des deux clients : sans elles, `ng serve` sort en 1
#      (« could not determine executable to run ») et le montage s'arrête. `npm ci` là où `@playwright/test` manque.
#   7. Le paquet privé HealthPlatform.Dtos.Mss est copié depuis le cache NuGet du poste : les VM n'ont pas besoin
#      d'un jeton GitHub Packages pour restaurer api-mail (constaté le 2026-12-12 : forge-3 renvoyait HTTP 401).
set -euo pipefail

ROOT=$(git -C "$(dirname "$0")" rev-parse --show-toplevel)
SRC="$ROOT/Tools/EmailSender.Console"
XDM="JEUX_TESTS_FULL/BIO-CR-BIO_2024.01_TSH_1/IHE_XDM.ZIP"
SECRETS_ONLY=0
[ "${1:-}" = "--secrets-only" ] && { SECRETS_ONLY=1; shift; }
[ $# -gt 0 ] || { echo "usage : $0 [--secrets-only] <vm>…" >&2; exit 64; }
[ -f "$SRC/$XDM" ] || { echo "jeux de test introuvables sur le poste : $SRC/$XDM" >&2; exit 2; }
APPHOST_ENV="$ROOT/Api/Mail/.env"
[ -f "$APPHOST_ENV" ] || { echo "secrets de l'AppHost introuvables sur le poste : $APPHOST_ENV" >&2; exit 2; }
if [ "$SECRETS_ONLY" = 0 ]; then
DTO_PACKAGE_VERSION=$(sed -nE 's/.*<PackageVersion Include="HealthPlatform\.Dtos\.Mss" Version="([^"]+)".*/\1/p' "$ROOT/Api/Mail/Directory.Packages.props" | head -n 1)
[ -n "$DTO_PACKAGE_VERSION" ] || { echo "version de HealthPlatform.Dtos.Mss introuvable dans Directory.Packages.props" >&2; exit 2; }
DTO_PACKAGE_CACHE="$HOME/.nuget/packages/healthplatform.dtos.mss/$DTO_PACKAGE_VERSION"
[ -f "$DTO_PACKAGE_CACHE/healthplatform.dtos.mss.$DTO_PACKAGE_VERSION.nupkg" ] || {
  echo "paquet NuGet HealthPlatform.Dtos.Mss $DTO_PACKAGE_VERSION absent du cache poste : $DTO_PACKAGE_CACHE" >&2; exit 2;
}
fi
# Propres à la machine : liés aux volumes persistants Flagsmith / Seq de chaque hôte, ou à son Flagsmith local.
MACHINE_KEYS='^(FLAGSMITH_ENVIRONMENT_KEY|FLAGSMITH_ADMIN_EMAIL|FLAGSMITH_ADMIN_PASSWORD|FLAGSMITH_DB_PASSWORD|SEQ_ADMIN_PASSWORD)='

push_secrets() {  # push_secrets HÔTE : fusionne les clés de Api/Mail/.env dans ~/HealthPlatform/.env, sans les afficher
  # Fins de ligne CRLF du poste : splitlines() côté VM les retire.
  grep -E '^[A-Za-z_][A-Za-z0-9_]*=.' "$APPHOST_ENV" | grep -vE "$MACHINE_KEYS" | ssh "$1" 'umask 077; cat > ~/.e2e-prereqs-secrets'
  ssh "$1" 'python3 - <<'"'"'PY'"'"'
import os
home = os.path.expanduser("~")
src, dst = os.path.join(home, ".e2e-prereqs-secrets"), os.path.join(home, "HealthPlatform", ".env")
try:
    incoming = dict(l.split("=", 1) for l in open(src).read().splitlines() if "=" in l)
    incoming = {k: v for k, v in incoming.items() if v.strip()}
    lines = open(dst).read().splitlines() if os.path.exists(dst) else []
    out, seen = [], set()
    for line in lines:
        key = line.split("=", 1)[0]
        if "=" in line and key in incoming:
            out.append(key + "=" + incoming[key]); seen.add(key)
        else:
            out.append(line)
    out += [k + "=" + v for k, v in incoming.items() if k not in seen]
    fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(chr(10).join(out) + chr(10))
    os.chmod(dst, 0o600)
    print("secrets poste      : %d clés fusionnées dans .env (%s) — valeurs non affichées" % (len(incoming), ", ".join(sorted(incoming))))
finally:
    os.remove(src)
PY'
}

push_private_dto_package() {  # push_private_dto_package HOST : restores the pinned private package without a GitHub token
  tar -C "$(dirname "$DTO_PACKAGE_CACHE")" -cf - "$DTO_PACKAGE_VERSION" \
    | ssh "$1" 'mkdir -p ~/.nuget/packages/healthplatform.dtos.mss && tar -C ~/.nuget/packages/healthplatform.dtos.mss -xf -'
}

for host in "$@"; do
  echo "== $host"
  push_secrets "$host"
  [ "$SECRETS_ONLY" = 1 ] && continue
  push_private_dto_package "$host"
  echo "NuGet             : HealthPlatform.Dtos.Mss $DTO_PACKAGE_VERSION added to VM cache (no token copied)"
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

cd ~/HealthPlatform
for client in Client/Mobile Client/Angular/front; do
  if [ ! -d "$client/node_modules/@playwright/test" ]; then
    echo "npm               : npm ci dans $client…"
    (cd "$client" && npm ci --no-audit --no-fund >/tmp/e2e-prereqs-npm.log 2>&1)       || { echo "npm               : npm ci en échec dans $client — voir /tmp/e2e-prereqs-npm.log" >&2; exit 3; }
  fi
done
if [ ! -x /opt/google/chrome/chrome ]; then
  echo "chrome            : installation par Playwright…"
  (cd Client/Mobile && sudo env "PATH=$PATH" npx --yes playwright install --with-deps chrome >/tmp/e2e-prereqs-chrome.log 2>&1)     || { echo "chrome            : installation en échec — voir /tmp/e2e-prereqs-chrome.log" >&2; exit 3; }
fi
touch .env && chmod 600 .env
set_env() {  # set_env CLÉ VALEUR : remplace ou ajoute, sans jamais afficher la valeur
  if grep -q "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else printf '%s=%s\n' "$1" "$2" >> .env; fi
}
grep -q '^FhirOptions__ApiKey=.' .env || set_env FhirOptions__ApiKey e2e-faux-annuaire-local
admin_email() { grep '^FLAGSMITH_ADMIN_EMAIL=' .env | cut -d= -f2- || true; }
# L'image Flagsmith crée elle-même `admin@example.com` à son premier démarrage (mot de passe à choisir par lien) :
# l'initialisation par l'API est alors fermée, et le seeder de l'AppHost ne peut plus se connecter. On adopte ce
# compte : mot de passe local du seeder (défaut de FlagsmithSeeder), et compte déclaré dans le .env.
adopt_image_admin() {
  local app
  app=$(docker ps --format '{{.Names}}' | grep -m1 'mss-mail-flagsmith-app' || true)
  [ -n "$app" ] || return 0
  docker exec "$app" python manage.py shell -c "from users.models import FFAdminUser
u = FFAdminUser.objects.filter(email='admin@example.com').first()
if u:
    u.set_password('flagsmith-admin-local-only'); u.save(); print('adopte')" 2>/dev/null | grep -q adopte     && set_env FLAGSMITH_ADMIN_EMAIL admin@example.com
  return 0  # rien à adopter (compte absent, conteneur pas prêt) n'est pas un échec : set -e ne doit pas sortir
}
flagsmith_key() {  # la clé de l'environnement Development du Flagsmith local, ou un échec
  FS_EMAIL="$(admin_email)" python3 - <<'PY'
import json, os, sys, urllib.request
base = 'http://localhost:8400/api/v1/'
def call(path, data=None, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Token ' + token
    body = json.dumps(data).encode() if data is not None else None
    return json.load(urllib.request.urlopen(urllib.request.Request(base + path, data=body, headers=headers), timeout=5))
try:
    email = os.environ.get('FS_EMAIL') or 'admin@healthplatform.local'
    token = call('auth/login/', {'email': email, 'password': 'flagsmith-admin-local-only'})['key']
    project = next(p['id'] for p in call('projects/', token=token) if p['name'] == 'HealthPlatform.Mss')
    environments = call(f'environments/?project={project}', token=token)
    environments = environments.get('results', environments) if isinstance(environments, dict) else environments
    print(next(e['api_key'] for e in environments if e['name'] == 'Development'))
except Exception:
    sys.exit(1)
PY
}
key=$(flagsmith_key || true)
if [ -z "$key" ]; then
  if ss -ltn | grep -qE ':(5052|8100) '; then
    echo "flagsmith         : clé absente, et un banc e2e tourne déjà (5052/8100) : relancer plus tard" >&2
    exit 3
  fi
  grep -q '^FLAGSMITH_ENVIRONMENT_KEY=.' .env || set_env FLAGSMITH_ENVIRONMENT_KEY a-renseigner-par-e2e-prereqs
  # Deux démarrages au plus : au tout premier, le seeder de l'AppHost interroge Flagsmith alors que son conteneur
  # vient d'être créé, échoue (« Initial setup failed »), et rien n'est semé. Au second, le conteneur persistant est
  # déjà prêt et le semis passe (constaté sur forge-1 le 2026-12-11).
  apphost_log=Client/Mobile/e2e/headless/out/logs/apphost.log
  for attempt in 1 2; do
    [ -n "$key" ] && break
    adopt_image_admin
    echo "flagsmith         : démarrage $attempt du Flagsmith local (montage --serve-only)…"
    (cd Client/Mobile && setsid node e2e/headless/run.mjs --serve-only > /tmp/e2e-prereqs-flagsmith.log 2>&1 &)
    for _ in $(seq 1 120); do
      key=$(flagsmith_key || true)
      [ -n "$key" ] && break
      grep -qE 'FlagsmithSeeder\] (Initial setup failed|Failed to authenticate)' "$apphost_log" 2>/dev/null && break
      sleep 5
    done
    pkill -TERM -f 'e2e/headless/run.mjs --serve-only' || true
    for _ in $(seq 1 90); do pgrep -f 'e2e/headless/run.mjs --serve-only' >/dev/null || break; sleep 2; done
  done
  [ -n "$key" ] || { echo "flagsmith         : clé introuvable — voir /tmp/e2e-prereqs-flagsmith.log et $apphost_log" >&2; exit 3; }
fi
set_env FLAGSMITH_ENVIRONMENT_KEY "$key"

echo "postgres-pgvector : $(docker inspect -f '{{.State.Status}}' postgres-pgvector), vector $(docker exec postgres-pgvector psql -U postgres -tAc "select extversion from pg_extension where extname='vector'")"
echo "certificat        : $(openssl x509 -in ~/.aspnet/https/localhost.pem -noout -subject -enddate | tr '\n' ' ')"
echo "jeux de test      : $(find ~/HealthPlatform/Tools/EmailSender.Console/JEUX_TESTS_FULL -type f | wc -l) fichiers, XDM $(stat -c %s ~/HealthPlatform/Tools/EmailSender.Console/$XDM) octets"
echo "chrome            : $(/opt/google/chrome/chrome --version 2>/dev/null || echo absent)"
echo "e2e AI profile    : validating fake provider and AppHost configuration..."
(cd Api/Mail && dotnet test tests/mss.mail.api.tests/mss.mail.api.tests.csproj \
  --filter 'FullyQualifiedName~E2eProfileTests.FakeAiEmbeddingConfiguration_MatchesTheFakeProviderCommand|FullyQualifiedName~FakeAiTests.OllamaConnector_GetsDeterministicUnitVectors_FromTheFakeServer')
echo "secrets AppHost   : clés du poste (OpenAi, Fhir…) + FLAGSMITH_ENVIRONMENT_KEY (Flagsmith local) — valeurs non affichées"
REMOTE
done
