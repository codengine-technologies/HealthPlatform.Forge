# task-508 — /e2e bloqué (outillage) : forge-2 n'a pas le banc e2e

**Résolu** : le blocage Sonar de la version précédente de ce fichier (SonarQube installé sur forge-2, `/sonar` rejoué, Quality Gate OK). Les trois arbitrages (C2, actes système, écriture sans boîte) sont tranchés par l'humain le 2026-12-11.

**Étape** : e2e (motif **outillage**, code 2 deux fois de suite sur chaque voie). Aucun test n'a tourné : ce n'est pas une régression.

## Constat

Les deux voies s'arrêtent au montage, sur des prérequis que cette VM n'a pas :

1. **Voie mobile** : `Impossible de démarrer postgres-pgvector` (conteneur « Postgres du poste » absent ; décrit par `DevOps/Dev/PostgreSQL/docker-compose.yml`, dépôt `devops` non cloné ici). L'AppHost attend `postgres`/`postgres` sur le 5432 de l'hôte. L'image `pgvector/pgvector:pg16` est déjà présente sur la VM.
2. **Voie Angular** : `Certificat de dev introuvable (~/.aspnet/https/localhost.pem)`. Faisable à la main (certificat auto-signé), mais à confirmer.
3. **Les deux voies** : le compte rendu de biologie du seed, `Tools/EmailSender.Console/JEUX_TESTS_FULL/BIO-CR-BIO_2024.01_TSH_1/IHE_XDM.ZIP`, est absent (`Tools/` n'est pas versionné). Les jeux d'`Api/Mail/tests/.../cda-samples` ne contiennent pas ce CR (TSH) : y substituer un autre compte rendu fausserait les scénarios qui lisent ses valeurs.

## Décision attendue

Fournir à forge-2 (puis forge-1 et forge-3) le banc e2e :
- le `docker-compose.yml` du Postgres du poste (ou m'autoriser à lancer `pgvector/pgvector:pg16`, nom `postgres-pgvector`, `postgres`/`postgres`, port 5432, sur le modèle du compose de `devops`) ;
- le dossier `JEUX_TESTS_FULL` (au moins `BIO-CR-BIO_2024.01_TSH_1/IHE_XDM.ZIP`), ou la variable `E2E_XDM_FILE` ;
- OK pour générer le certificat auto-signé `localhost.pem/.key` dans `~/.aspnet/https`.

Puis relancer `/e2e task-508` (la chaîne reprend à e2e → review → tech-writer).

## État

Code approuvé et poussé : api-mail `1f79d63b`, client-angular `2642f5c9`, dtos-mss `7a06531`. `/sonar` : Quality Gate OK. `/lint-angular` : 0 erreur. `/lint-mobile` : skippé. Seul l'e2e est en attente d'outillage. `npm ci` de `Client/Mobile` effectué (aucun fichier suivi modifié).
