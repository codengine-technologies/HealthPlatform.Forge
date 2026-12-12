**Résolu** le 2026-12-12 par l'humain : option 1, bypass e2e (champ `**E2E**` posé dans le task file), `/e2e task-522` relancé sur forge-1.

# task-522 — /e2e rouge : la recherche est en panne sur la VM forge-1 (rouges préexistants, hors diff)

**Étape** : `/e2e` (couloir forge-1). Chaîne arrêtée, task laissée en `wip-*`. Aucune PR ouverte.

## Nature du blocage : régression constatée, mais antérieure à la task (environnement de la VM)

La porte `gate` rend **ROUGE, 14 motifs**. Parité **verte**. Aucun outillage en panne : montage, AppHost, seed et
démontage ont réussi sur les deux voies, jouées ensemble.

- **12 rouges de recherche** : mobile E2E-SEARCH-002 et 003 ; angular E2E-SEARCH-002 à 007, 009, 010, 012 et 015.
  Extrait d'erreur Playwright : `la recherche répond — Expected: 200, Received: 409`. Le 409 est le `ConflictException`
  « le modèle d'embedding actif ne produit pas des vecteurs de la dimension de ceux déjà indexés » (même panne
  `different vector dimensions 3 and 1536` que 4 tests d'intégration pgvector sur cette VM).
- **2 rouges angular** `apiRequestContext.get: socket hang up` : E2E-DETAIL-001 et E2E-MAILBOX-005, non rejoués isolés.
- Traces : `Client/Mobile/e2e/headless/out/` et `Client/Angular/front/e2e/mss-e2e/out/` sur forge-1 ; rapports copiés
  dans `/tmp/forge-e2e/task-522/`.

## Pourquoi ce n'est pas la task

- Le diff de la task se limite à `src/AppHost/mss.mail.AppHost.csproj` (`RestorePackagesWithLockFile=false`) et à la
  suppression de `src/AppHost/packages.lock.json`. Il ne change ni la recherche, ni le profil IA, ni aucun code.
- task-519 a relevé **les mêmes rouges sur `develop`**, sur forge-1 (mobile E2E-SEARCH-002/003 ; angular, les parcours
  de recherche E2E-SEARCH-002 à 010, 012 et 015), avec cette conclusion : « La recherche est en panne sur les VM : à
  instruire par une task ».
- Aucun passage vert n'a jamais été mémorisé sur forge-1 (`lane_cache.py status`) : aucun `/e2e` ne peut passer au vert
  sur cette VM tant que la recherche y est en panne.

## Décision attendue de l'humain

`/e2e` bloque sans exemption, y compris sur un rouge déjà présent sur `develop`. La forge ne pose ni quarantaine ni
bypass. Options :

1. **Bypass e2e pour task-522** : écrire `**E2E**: bypass — décision humaine du {date}` sous `**Repos**:` du task file,
   puis relancer `/e2e task-522` (skip mesuré → `/review` → PR). L'AppHost démarre bien : c'est la clause de DOD que
   l'e2e devait prouver, et le montage l'a prouvé.
2. **Quarantaine des parcours de recherche** (tag `@quarantaine` + task de correction), puis relancer `/e2e task-522`.
3. **Corriger d'abord la recherche sur les VM** (task à rédiger par `/po`), puis relancer `/e2e task-522`.
4. Rejouer `/e2e task-522` sur le poste Windows, où la recherche fonctionne.

Recommandation de la forge : **option 1**, et ouvrir la task de l'option 3 (déjà demandée par task-519).

## État des dépôts

- api-mail : branche `feat/task-522-api-mail-l-apphost-ne-tient-plus-de-lock`, commit `23d3c8b2` poussé, arbre propre.
- Revue anticipée : APPROVED. Sonar : skipped (aucun fichier analysé). Lint : skipped (aucun client touché).
