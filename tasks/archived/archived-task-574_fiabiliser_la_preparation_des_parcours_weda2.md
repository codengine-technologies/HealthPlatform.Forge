# task-574 — Fiabiliser la préparation des parcours weda2

**Repos**: client-angular
**Couloir**: forge-2
**Single frontend**: true
**Dependencies**: aucune

## Objectif

En tant que responsable de la recette, je veux que les préparatifs du banc weda2 permettent de
vérifier le parcours demandé et qu’une vraie indisponibilité reste visible. Seul le harnais de
test Angular est concerné. Ni parcours métier, ni contrat, ni application mobile à modifier.

Le 20 décembre sur forge-1, pendant task-556, les deux essais de E2E-INBOX-002 v1 ont échoué
dans OtherDevice.userSettings avant la première action au clavier. Playwright signale
`apiRequestContext.get: socket hang up` sur `GET /api/v1/Settings/getsettings`, sans réponse HTTP.
Le montage partagé attend la disponibilité de la racine weda2. Les préparatifs passent ensuite
par le proxy HTTPS de développement sur 4200 vers le serveur local sur 5052. La voie mobile et
les autres parcours weda2 passent. Le journal AppHost ne permet pas de localiser la coupure.
Le registre de conventions/e2e.md signale des coupures semblables sur d’autres préparatifs,
y compris en voie seule. Ne pas présumer que la concurrence explique à elle seule le défaut.

## Cas à vérifier

- Sur le montage commun avec le mobile, les réglages initiaux sont lus et la première action au clavier est atteinte.
- Si la boîte reste indisponible, l’étape de préparation en échec est identifiable, sans faux vert ni divulgation de données privées.

## Definition of Done

- [x] Localiser la rupture entre préparation Playwright, serveur de développement et backend
  local sur une reproduction instrumentée. Comparer le premier appel aux réglages en montage
  commun et seul. Consigner les observations sans en-têtes sensibles.
- [x] Corriger le harnais commun de préparation, avec test déterministe vu rouge avant correction
  puis vert. Couvrir une coupure pendant la préparation et une indisponibilité persistante.
  Une erreur réelle reste bloquante et compréhensible. Ne pas répéter une écriture à l’aveugle.
- [x] Garder le trajet réel du navigateur, les identités de test distinctes, les assertions et
  les délais métier. Aucune quarantaine, aucun contournement, aucun relèvement des retries.
- [x] Build et suite weda2 verts. Socle vert sur les deux voies. Rejouer explicitement
  E2E-INBOX-002 v1 sur montage commun puis seul, observer les assertions clavier et le
  rétablissement des réglages. Vérifier la parité et le démontage à chaque passage.
- [x] Aucun changement de comportement exposé par le serveur ni de parcours médecin,
  donc aucun nouvel identifiant de catalogue ni changement de version.
- [x] Aucun secret ni donnée de santé dans le rapport ou les journaux ajoutés.

## Manual Test Plan

1. Sur un banc libre avec les seules identités synthétiques, lancer les deux clients avec le
   socle et E2E-INBOX-002. Vérifier que la préparation aboutit, que la sélection au clavier
   s’exécute et que les réglages initiaux sont rétablis. Refaire le contrôle avec weda2 seul.
2. Sur le double de test prévu, simuler une coupure puis une indisponibilité persistante.
   Vérifier le résultat explicite de la préparation, sans faux vert ni action dupliquée.
3. Vérifier la libération des ports et des conteneurs et l’absence de secret dans le diagnostic.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** — hors couloir, outillage interne de recette.
- **Vague Ségur** — hors Ségur, aucun acte clinique.
- **Exigences DSR honorées** — non applicable, pas de modification produit.
- **INS** — non applicable, aucune identité patient réelle.
- **Authentification PS** — non applicable, banc isolé avec comptes synthétiques, aucun changement PSC ou eIDAS.
- **Habilitations** — non applicable, droits et délégations inchangés.
- **Interop CI-SIS** — non applicable, aucun échange clinique modifié.
- **MSSanté** — banc local uniquement, aucun envoi à une boîte réelle.
- **Tracé PGSSI-S** — aucun événement métier ajouté, accès et conservation des traces inchangés.
- **Consentement patient** — non applicable, aucun partage patient.
- **Référentiels métier** — aucun.
- **Hébergement HDS** — non applicable, aucune donnée de santé personnelle.
- **Sécurité et confidentialité** — conserver la protection des échanges et masquer secrets, identifiants et contenus.
- **AIPD / impact RGPD** — inchangé, aucun nouveau traitement de données personnelles.

## Timings

*(généré par `tools/timing/report.sh --task task-574 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 41 s | — | — | — | — |
| /develop | ok | 18 min 04 s | 3 (17 s) | 10 (19 min 00 s) | — | client-angular 3B/7T, client-mobile 0B/2T, api-mail 0B/1T |
| /review-code | ok | 3 min 19 s | — | — | — | — |
| /lint-angular | ok | 2 min 12 s | 1 (3.8 s) | 1 (6.9 s) | — | 1 itération(s), client-angular 1B/1T |
| /lint-mobile | skipped | 0.4 s | — | — | — | client-mobile non touché |
| /e2e | ok | 5 min 59 s | — | — | — | e2e ×3 (5 min 28 s) |
| /review | ok | 1 min 09 s | — | — | — | — |
| /tech-writer | skipped | 0.1 s | — | — | — | aucun EPIC lié |
| **Total cycle** | | **32 min 26 s** | **4 (21 s)** | **11 (19 min 07 s)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×6 (2 min 16 s)

## Branches
- `client-angular` (pushed, TFS) : fix/hpf-task-574-fiabiliser-la-preparation-des-parcours — depuis feature/nova-mss-weda-integration @54f54a75

## Develop log

- client-angular seul, commit poussé `487955f1` — `fix(mss-e2e): isoler les préparatifs du proxy de développement — task-574`. Aucun changement DTO, interop, API, mobile, scénario ou catalogue. Aucune modification du trajet HTTPS du navigateur, des identités, des délais ou des retries.
- Serena : indisponible (connecteur absent), repli git grep. Les appels HTTP de préparation passent par le support du banc (OtherDevice, ActorInMailbox et fonctions de compte et de délégation).
- frontend-design : sans objet (harnais uniquement).
- Préparation sur la cible locale du proxy de développement, sans redirection ni rejeu. Les réponses HTTP restent contrôlées par chaque appelant. Erreur de transport sans en-tête, URL, contenu ou identifiant.
- Tests déterministes `npx nx test mss-e2e` intégrés à `npm test`. Avant correction, Vitest constate quatre échecs sur cinq (coupure du relais, panne durable, notification d’écriture incertaine, préparation de compte). Le contrôle du statut 503 était déjà vert. Après correction, cinq sur cinq, dont le contrôle d’un seul POST.
- TypeScript e2e vert. Build weda2 vert (construction initiale au contrôle de push, résultat Nx réutilisé ensuite). Suite complète `npm test` verte, 13 cibles dont 9 en cache. ESLint ciblé après correction automatique du formatage, 0 erreur, 15 avertissements existants (14 exemples JSDoc et taille du fichier), spec exclue par la configuration. Marqueur vert de /develop posé sur 487955f1.
- Passe qualité (/simplify) : revue du diff sur les quatre axes du §Q en session, outil natif Claude absent. Transport commun, options conservées et aucune répétition. Contrôles mécaniques TS, fins de ligne et diff propres. Aucune simplification supplémentaire.

### Diagnostic instrumenté avant correction

- Observation temporaire des événements HTTP Node, limitée aux méthodes, ports, statuts et instants, sur les deux montages. Premier GET des réglages en commun, Playwright → 4200 → 5052, HTTP 200 après 1 446 ms dont 1 426 ms sur l’appel amont. Seul, même trajet, HTTP 200 après 2 564 ms dont 2 536 ms en amont. Les deux passages ont atteint les assertions clavier. Aucune coupure spontanée sur ces deux premiers appels.
- Sur le banc seul, un relais TLS local de diagnostic a coupé la réponse vers Playwright après réception du 200 de weda2. Reproduction de `socket hang up` sans statut côté demandeur alors que la même lecture sur 5052 a répondu 200. La reproduction localise la coupure injectée entre Playwright et le relais, sans établir la cause de l’incident historique de forge-1 ni incriminer la concurrence.

### Rejeux explicites après correction

- Périmètre additionnel `E2E_SCOPE=socle,E2E-INBOX-002` (v1 existante, colonne mobile non applicable). D’abord `npm run e2e:headless:all` depuis Client/Mobile, ensuite `npm run e2e:mss` depuis Client/Angular/front. Montage partagé, 1/1 mobile et 3/3 weda2. Montage seul, 3/3 weda2. Zéro flaky, échec ou saut. Parités vertes à chaque passage, porte à deux rapports verte sur le passage partagé.
- Premier GET du support directement sur 5052, HTTP 200 après 2 926 ms en commun et 3 345 ms seul. Navigateur inchangé. E2E-INBOX-002 atteint les assertions de focus, de navigation, de sélection et de retour au message. Dans chacun des deux montages, une sonde temporaire a comparé en mémoire le premier résultat et le JSON relu sur 5052 après le troisième POST (restauration). Égalité complète dans les deux cas, seul le booléen a été consigné.
- Démontage contrôlé à chaque passage. Ports 4200, 47399, 5052, 8100, 3993, 3465 et 3143 libres. Aucun conteneur de session résiduel. Les services persistants Aspire sont conservés. En voie seule sur Linux, le lanceur attend le délai de 3 min alors que le processus enfant est déjà terminé (état Zs) et les ports libérés. Le signalement d’arrêt forcé du lanceur n’indique pas de backend restant.
- DOD vérifiable 6/6. Aucune donnée clinique ni valeur sensible dans les diagnostics ajoutés. Contrôle humain du plan manuel différé au HAG. Étape suivante, /review task-574 --code.

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- client-angular approved at `487955f1f1dd18def7bcaddc47e194acedb4a14f`. Relecteur indépendant `reviewer` via Claude, 4 fichiers approuvés, 0 bloquant, aucun arbitrage. Critères 5.1 à 5.6 vérifiés.
- Serena : indisponible (outil MCP différé non chargé dans la session du relecteur), repli git grep (une dizaine de recherches).
- Contrôle 1b sans objet côté serveur. Harnais seul, aucun parcours médecin modifié, aucun changement de catalogue. Quatre échecs Vitest avant correction puis cinq tests verts et scénario existant joué sur les deux montages. Appelants préservés.
- Suggestions non bloquantes : distinguer les motifs de transport sans recopier l’erreur brute, veiller à garder la cible fixe alignée avec le proxy (test de concordance), signaler au HAG que la cause historique reste non prouvée.
- Contrats vérifiés (lectures tolérantes préexistantes, 14 mobile et 13 Angular).

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

### Passage 2 (validation finale) — APPROVED

- client-angular, build + tests verts de /develop réutilisés sur `487955f1`. Aucun changement depuis la revue indépendante des 4 fichiers. Les trois suggestions figurent dans la PR. Aucun bloquant. La branche d’intégration est déjà incluse et la branche distante porte le commit approuvé.
- Les 6 critères de la DOD sont vérifiés. Socle vert sur les deux voies, parité verte et rejeux explicites verts. Règle 1b sans objet, sans changement côté serveur. Aucun changement de parcours, de catalogue ou d’écran. Le plan de test manuel reste à exécuter au HAG.
- Contrats vérifiés à nouveau, avertissements préexistants sur les lectures tolérantes (14 mobile, 13 Angular).

```
api-mcp        : aucun impact
client-mobile  : aucun impact
client-angular : aucun impact
```

## Lint log

- Mode affected, base `origin/feature/nova-mss-weda-integration`, lint limité à `tag:scope:mss`, build et tests sans filtre projet. Le rapport Nx a été lu sous le préfixe local du workspace.
- Une itération sur cinq, aucun fichier modifié. Les 52 avertissements existants restent hors des lignes introduites. Aucun build affecté, cible de test mss-e2e rejouée sans cache avec couverture, 5/5 verts.

| Itération | Erreurs avant → après | Avertissements avant → après | Build | Tests |
|---|---|---|---|---|
| 1 | 0 → 0 | 52 → 52 | 0 cible | 5 verts |

## Lint mobile log
- skipped — no mobile change

## E2E log

> Quarantaine hors socle à retirer par l’humain — E2E-COMPOSE-002, 72 jours, task-350 archivée.

Aucun scénario ajouté ou versionné.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | Empreinte inchangée | ♻️ Verte réutilisée (task-550, 19/12/2026 à 23 h 57) | 1 vert | 0 s |
| angular | Harnais weda2 modifié | ✅ Verte jouée seule | 2 verts | 5 min 28 s |

- Angular — backend 92,1 s, app 0,1 s, suite 54,3 s, parité 0,7 s. Le lanceur a attendu 180 s au démontage malgré la fin des processus enfants. Ports libres et aucun conteneur de session résiduel.
- Catalogue `Api/Mail/e2e/scenarios.yml` sur origin/develop @0b49c09f. Aucun flaky, saut, échec, scénario en quarantaine ou divergence sur le périmètre. Aucun écran modifié.
- Contrôle supplémentaire de E2E-INBOX-002 v1 avec le socle pendant /develop. En commun, mobile 1/1 et weda2 3/3. Seul, weda2 3/3. Assertions clavier, restauration des réglages et parité vérifiées dans les deux cas.

Socle + 0 scénarios créés

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12705 [awaiting-human-merge]

## Amélioration continue

- Les cinq tests de `support/e2e-backend.spec.ts` protègent le trajet des préparatifs, les diagnostics et l’absence de répétition des écritures. Le README du banc précise le trajet du navigateur.
- La quarantaine historique hors socle reste à retirer par l’humain. Le délai de démontage Angular seul sur Linux reste à examiner séparément.

## Merged

Mergée le 2026-12-20 par l'humain (`/merge task-574 --i-tested`).

- `client-angular` : PR 12705 complétée, squash `216be1d3` sur `feature/nova-mss-weda-integration` ; branche `fix/hpf-task-574-fiabiliser-la-preparation-des-parcours` supprimée (distante ; aucune branche locale).
