# task-611 — HPRIM : ne perdre aucun patient et ne jamais décaler l'en-tête

**Repos**: api-mail
**Reprises**: 2
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: E009
**Type**: fix

> Demande humaine du 2026-12-24. Défauts trouvés par l'essai de fichiers abîmés :
> `Docs/audits/tests/essais-2026-12-24/rapport.md`, cas F1, F2 et F3.

## Constat

Rejoué sur `HprimReader` et `HprimMedicalDocuments` (`67267b03`), avec deux patients fictifs, DUPONT (potassium 4,1) et
MARTIN (potassium 6,8) :

| Cas | Fichier reçu | Ce que l'application lit |
|---|---|---|
| F1 | Deux patients, le fichier finit par `****FIN****`, sans `****FINFICHIER****` | DUPONT seul. **MARTIN et son 6,8 manquent** ; seul le compteur technique `trailing_data_ignored` le dit |
| F2 | `****FINFICHIER****` après chaque patient (deux fichiers mis bout à bout) | DUPONT seul, **sans aucun signal** |
| F3 | Une ligne vide en tête du fichier, ou entre deux patients | Patient « LABO DU CENTRE Dupont », sans date de naissance : tout l'en-tête est décalé d'une ligne |

**Causes** (`src/Application/Hprim/HprimReader.cs`) :

- F1 : la dernière ligne du fichier n'est jamais lue comme fin de résultat (`HasEndOfResultFrom`, règle reprise de Weda).
- F2 : la boucle de `Read` s'arrête au premier `****FINFICHIER****`, quoi qu'il suive.
- F3 : l'en-tête est lu à positions fixes depuis la première ligne, vide ou non.

**Ce qui limite l'effet** : le fichier `.hpm` reste en pièce jointe, lisible tel quel (task-535). Rien ne dit pourtant au
médecin qu'il doit l'ouvrir.

**Fréquence : inconnue.** Les fichiers de l'essai sont fabriqués. Si l'humain indique un dossier de vrais fichiers de
laboratoire avant `/start`, compter les trois cas et noter ici **les seuls nombres** : aucun nom, aucun extrait, aucun
fichier copié. Sans dossier, la task se fait quand même.

## Objectif

Chaque patient d'un fichier HPRIM donne son compte rendu, sous sa propre identité, même quand le fichier finit mal ou
contient des lignes vides en trop.

## Règles

1. **F1** — une fin de résultat (`****FIN****` ou `***FIN***`) placée sur la dernière ligne du fichier est lue. Le dernier
   patient donne son compte rendu.
2. **F2** — après `****FINFICHIER****`, la lecture reprend si la suite est un résultat complet : douze lignes d'en-tête
   plausibles, puis une fin de résultat.
3. **F3** — les lignes vides placées avant un en-tête sont ignorées quand l'en-tête devient ainsi plausible. Une ligne vide
   à l'intérieur de l'en-tête (adresse absente) garde sa place : elle est normale.
4. **En-tête plausible** : la date de naissance (7e ligne) ou la date du résultat (10e ligne) se lit comme une date. Un
   en-tête qui n'est plausible nulle part se lit comme aujourd'hui.
5. **Au doute, ne rien inventer** : une suite sans résultat complet reste ignorée, comme aujourd'hui. Elle est comptée par
   `trailing_data_ignored`, y compris après `****FINFICHIER****`.
6. **Jamais un résultat sous le nom d'un autre patient** (task-468).
7. Un fichier bien formé donne exactement le même résultat qu'avant.

**Hors périmètre** : F8, le `****FIN****` du premier patient absent ou mal écrit (ses résultats et ceux du suivant se
mélangent). Le corriger demande de reconnaître un en-tête au milieu d'un texte : décision humaine à part. Weda n'est pas
modifié.

## Definition of Done

- [x] Tests unitaires de `HprimReader`, **vus rouges** puis verts : F1, F2, F3 en tête et F3 entre deux patients ; chaque
      patient a son nom, sa date de naissance et son résultat
- [x] Mêmes tests avec `***FIN***`, et avec les fins de ligne `\n`, `\r\n` et `\r`
- [x] Tests de non-régression : données parasites après le dernier résultat (test existant inchangé), ligne d'adresse
      vide dans l'en-tête, limite de 100 résultats, en-tête sans aucune date
- [x] Données parasites après `****FINFICHIER****` : ignorées et comptées, vu rouge
- [x] Test d'intégration de bout en bout (règle 1b), **vu rouge** : un message reçu avec le fichier du cas F1 rend, par la
      route de lecture du message, deux comptes rendus, chacun avec son patient et son potassium ; même preuve pour F3
- [x] `EssaiFuzz-HprimFuzz.cs.txt` rejoué dans une copie jetable : plus aucun résultat perdu quand le seul défaut est
      « sans FINFICHIER » ou « FINFICHIER entre deux patients », plus aucune identité fausse quand le seul défaut est « ligne
      vide en tête ». Avant → après au `## Develop log`
- [x] Aucune ligne de journal ne contient un nom, un résultat ou un extrait du fichier
- [x] Aucun changement de contrat ; `contract_impact.py check` sans impact
- [x] Build et suite complète d'api-mail verts

## Manual Test Plan

- Lancer l'application comme d'habitude sur le poste, avec une boîte de test.
- Préparer un fichier `essai.hpm` avec deux patients fictifs, finissant par `****FIN****`, sans `****FINFICHIER****`.
- L'envoyer en pièce jointe à la boîte, puis ouvrir le message : **les deux comptes rendus sont là**, chacun au bon nom,
  avec sa date de naissance et ses résultats.
- Recommencer avec une ligne vide ajoutée tout en haut du fichier : même affichage.
- Ouvrir un ancien message HPRIM : son compte rendu n'a pas changé.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Le HPRIM n'est pas un document du Ségur.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable.
- **INS** : le HPRIM ne porte pas d'INS. L'identité lue reste non qualifiée ; les règles de rattachement de task-468 ne
  changent pas.
- **Authentification PS** : inchangée.
- **Habilitations** : inchangées (règle 14).
- **Interop CI-SIS** : non applicable (format HPRIM Santé, hors CI-SIS).
- **Tracé PGSSI-S** : inchangé. Compteurs techniques seulement, sans donnée de santé.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun changement.
- **Hébergement HDS** : inchangé. Données de test fictives.
- **AIPD / impact RGPD** : inchangé. Aucune donnée nouvelle ; les données déjà reçues sont lues en entier.

## Notes pour la chaîne

- Les messages déjà analysés ne sont pas relus : la correction vaut pour les fichiers lus après elle. Une reprise de
  l'existant serait une autre task.
- Pas de nouveau scénario e2e : le parcours de lecture ne change pas.

## Branches

- `api-mail` (pushed) : fix/hpf-task-611-hprim-ne-perdre-aucun-patient-et-ne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-611-hprim-ne-perdre-aucun-patient-et-ne

## Develop log

- Repos touched : api-mail. DTOs : aucun changement. Interop : aucun changement.
- Serena : utilisé (2 recherches : appelants de `HprimReader.Read` et de `HasEndOfResultFrom`). Seul appelant de production :
  `HprimMedicalDocuments.FromFiles`.
- **Correctif** (`src/Application/Hprim/HprimReader.cs`) :
  - F1 : la fin de résultat est cherchée jusqu'à la dernière ligne du fichier.
  - F2 : la lecture continue après `****FINFICHIER****` si la suite a un en-tête plausible et une fin de résultat. Sinon elle est
    ignorée et comptée.
  - F3 : parmi les lignes vides qui précèdent un en-tête, le calage qui donne le plus de dates l'emporte. Sans aucune date,
    l'en-tête se lit comme avant.
  - Règle 6 : ni un en-tête ni un texte ne traverse un marqueur de fin. Sans cela, reprendre après `****FINFICHIER****` aurait pu
    donner les valeurs du fichier suivant au patient précédent.
- **Écart assumé** : des lignes vides seules avant `****FINFICHIER****` ne comptent plus comme données ignorées (compteur seul).
- **Tests unitaires** (`HprimReaderDamagedFileTests`) : F1, F2, F3 en tête et entre deux patients, × `****FIN****` / `***FIN***`, ×
  `\n` / `\r\n` / `\r`. **Vus rouges sur le code d'avant : 33 échecs**, verts après (177 tests HPRIM). Données parasites après
  `****FINFICHIER****` : vues rouges aussi.
- **Tests d'intégration (règle 1b)**, `HprimReceptionEndToEndTests`, route `GET mail/folders/{dossier}/emails/content/{uid}` :
  - `AnHprimEndingWithoutEndOfFile_GivesOneDocumentPerPatient_EachWithItsOwnPotassium` : rouge avant (1 document au lieu de 2) ;
  - `AnHprimWithBlankLinesBeforeItsHeaders_GivesOneDocumentPerPatient_EachUnderItsOwnIdentity` : rouge avant (aucun document au nom
    du premier patient).
- **`EssaiFuzz-HprimFuzz` rejoué** dans une copie jetable, 200 000 fichiers, mêmes graines, avant → après :

  | Constat | Avant | Après |
  |---|---|---|
  | Résultats perdus, seul défaut « sans FINFICHIER » | 3 945 | 0 |
  | Résultats perdus, seul défaut « FINFICHIER entre deux patients » | 3 961 | 0 |
  | Identité fausse, seul défaut « ligne vide en tête » | 5 933 | 0 |
  | Combinaisons de ces trois défauts | 6 323 constats | 0 |
  | Tous défauts : résultats perdus | 22 631 | 3 098 |
  | Tous défauts : identité fausse | 22 212 | 6 227 |
  | Tous défauts : résultats sous un autre patient | 902 | 985 |

  **La dernière ligne monte, et c'est à savoir.** Les 985 cas ont tous un `****FIN****` retiré ou abîmé : c'est F8, exclu de la
  task. La hausse vient de fichiers à deux défauts, dont le patient concerné était auparavant perdu ou mal nommé, et est
  maintenant lu.
- **Fichiers bien formés** : 50 000 fichiers générés, lecteur d'avant et d'après comparés, résultats et signal identiques (copie
  jetable).
- **Journaux** : `HprimReader` et `HprimMedicalDocuments` n'écrivent aucun journal ; seuls des compteurs sans donnée.
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular).
- Passe qualité : relecture des quatre axes de `/simplify` faite sans sous-agents (consigne du brief de pilotage), rien à appliquer.
- frontend-design : sans objet.
- Prévention : `conventions/csharp.md`, « format-a-positions-fixes-recale ».
- Commit : api-mail b20c3227. Build : 0 erreur, 0 avertissement. Suite complète verte : application 5 085, domain 432, infrastructure 766,
  api 1 554, intégration 1 747 réussis (en trois lots simultanés, 18 ignorés déjà marqués). Green marked : api-mail.
- Next step : /review task-611 --code

### Reprise 1 après /review

- **B1** : le premier en-tête suit désormais la même garde que les autres. Coupé par une fin, il est ignoré et compté, et la
  lecture reprend après elle. Un fichier sans un seul en-tête entier est rejeté (`too_short`), sans document. Vus rouges avant :
  `Read_FirstHeaderCutByAnEnd_…` (×3), `Read_AnEndOnTheFirstLine_…` (×2), `Read_NoCompleteHeaderAnywhere_IsTooShort`, et de bout en
  bout `AnHprimWhoseFirstHeaderIsCut_GivesOnlyTheNextPatient_UnderItsOwnIdentity` (le 6,8 sortait sous le premier patient).
- **B2** : `TwoHprimFilesInOneAttachment_GiveOneDocumentPerPatient_EachWithItsOwnPotassium`, vu rouge avec le lecteur de `develop`
  dans une copie jetable (1 document au lieu de 2).
- **S2** : à égalité de dates, une ligne de naissance vide l'emporte sur un autre texte. Vu rouge :
  `Read_BlankLineAtTheTop_ADatedFileNumberAndNoBirthDate_…`.
- Relecture du correctif : `Plausibility` lit la 10e ligne de l'en-tête, donc la garde « en-tête entier » passe avant elle.
- Fuzz rejoué : défauts visés toujours à 0 ; tous défauts : 3 139 pertes, 6 167 identités fausses, 985 résultats sous un autre
  patient (tous un `****FIN****` retiré ou abîmé, F8). 50 000 fichiers bien formés identiques à avant ; 500 000 suites de lignes
  au hasard lues sans exception.
- Tests HPRIM verts : 184 unitaires, 36 d'intégration. La suite complète est rejouée par `/sonar` ; vert non marqué ici.

### Reprise 2 après /review

- **B3** : à égalité de dates, le calage le plus bas l'emporte ; le bonus « naissance vide » est retiré (le test de S2 reste vert).
  Vus rouges avant : `Read_SeveralBlankLines_AndOnlyTheBirthDate_…` (3, 4 et 12 lignes vides, en tête et entre deux patients) et
  `Read_BlankLineAtTheTop_ADatedFileNumberAndASingleDate_…` (×2).
- **S4** : le caractère de fin de fichier DOS est rogné en fin de contenu. Vu rouge :
  `Read_DosEndOfFileStuckToTheLastEndOfResult_KeepsTheLastPatient`.
- **S5** : commentaire du compteur corrigé. **S3** : écart assumé, noté au passage 2.
- Prévention : la règle d'égalité est ajoutée à `format-a-positions-fixes-recale` (`conventions/csharp.md`).
- Tests HPRIM verts : 191 unitaires, 36 d'intégration. Suite complète rejouée par `/sonar` ; vert non marqué ici.
- **Fuzz rejoué sur le code final (f9b70ae5)** : défauts visés, seuls ou combinés entre eux : 0 perte, 0 identité fausse. Tous
  défauts : pertes 22 631 → 3 139, identités fausses 22 212 → 6 086, résultats sous un autre patient 902 → 985 (tous F8).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer`, sur api-mail b20c3227. Serena : utilisé (4 recherches). `contract_impact.py check` : aucun impact
(api-mcp, client-mobile, client-angular).

#### À corriger par la reprise

- **B1 (bloquant)** — `HprimReader.Read` : le premier en-tête traverse encore un marqueur de fin. Un en-tête coupé à 8 lignes,
  puis `****FIN****`, puis un second patient : les valeurs du second sortent sous le nom du premier (règle 6). Ignorer et compter le
  bloc, puis reprendre après lui. Fixer le cas où aucun bloc n'est lisible.
- **B2 (bloquant)** — F2 n'a pas de test d'intégration (règle 1b). Y ajouter le cas de B1.
- **S2** — à égalité de dates, départager les calages : un numéro de dossier lisible comme une date garde l'en-tête décalé quand la
  date de naissance est absente.

#### Suggestion non retenue

- **S1** — après `****FINFICHIER****`, une ligne parasite puis un numéro de dossier lisible comme une date rendent plausible un
  en-tête décalé. La règle 4 accepte une seule date : exiger davantage la contredirait. Limite connue, rare.

#### Arbitrage humain

- Aucun.

### Passage 2 (revue anticipée, après reprise 1) — CHANGES REQUESTED

Relecteur : `reviewer`, sur api-mail 685a606c. Serena : utilisé (2 recherches). B1 et B2 corrigés ; S2 en partie.

#### À corriger par la reprise

- **B3 (bloquant)** — `HeaderStart` : à égalité de dates, le calage le plus haut gagne. Trois lignes vides en trop et une seule date
  lisible donnent un patient sans nom ; un numéro de dossier daté et une date de résultat illisible donnent « LABO ». Garder le
  calage le plus bas, retirer le bonus « naissance vide ».
- **S4** — `****FIN****` collé au caractère de fin de fichier DOS : dernier patient perdu.
- **S5** — commentaire du compteur `trailing_data_ignored` à mettre à jour.

#### Écart assumé

- **S3** — un en-tête de onze lignes suivi aussitôt de `****FIN****`, sans texte, donnait un document vide. Il n'en donne plus :
  c'est la règle demandée pour B1, et aucun résultat n'est perdu.

#### Arbitrage humain

- Aucun.

### Passage 3 (revue anticipée, après reprise 2) — APPROVED

- `approved at` : api-mail f9b70ae5. Relecteur : `reviewer`. Serena : utilisé (2 recherches).
- B1, B2, B3, S2, S4 et S5 corrigés, sans récidive. Le relecteur a comparé les lecteurs hors dépôt : 200 000 fichiers bien formés
  lus comme sur `develop`, 200 000 fichiers portant les défauts visés sans perte ni identité fausse, aucune exception.
- `contract_impact.py check` : api-mcp, client-mobile et client-angular sans impact.
- Règle 1b, comportement → test (`HprimReceptionEndToEndTests`) → rouge : F1 `AnHprimEndingWithoutEndOfFile_…` ; F2
  `TwoHprimFilesInOneAttachment_…` ; F3 `AnHprimWithBlankLinesBeforeItsHeaders_…` ; en-tête coupé `AnHprimWhoseFirstHeaderIsCut_…`.
  Les quatre ont été vus rouges.
- **Suggestion ouverte S6** (non bloquante) : deux fichiers DOS collés en binaire laissent un caractère invisible devant le nom du
  laboratoire du second patient. Identité et résultats justes.

#### Arbitrage humain

- Aucun.

### Validation finale — APPROVED

- Aucun code nouveau depuis l'approbation (f9b70ae5) ; `develop` déjà intégré.
- Build + tests : vert de `/sonar` réutilisé (f9b70ae5). DOD : tous les points vérifiés. E2E : vert. Contrats : aucun impact.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/448 (`awaiting-human-merge`)

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 98,9 %, 0 issue nouvelle, 0 correctif nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Build / suite complète avec couverture : ✓ verts sur f9b70ae5 (intégration en trois lots simultanés, 7 rapports fusionnés).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 98,8 % | 98,9 % | +0,1 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : outillage en échec, aucun score** — borne de durée atteinte avant tout résultat. Non bloquant : la chaîne continue.

Fichiers visés : `src/Application/Hprim/HprimReader.cs`, `src/Application/Telemetry/MailProcessingMetrics.cs`.

## E2E log

Socle + 0 scénarios créés.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail touché | ✅ verte (jouée, avec angular) | 1 vert, 0 flaky, 0 rouge, 0 quarantaine | 3 min 22 s |
| angular | api-mail touché | ✅ verte (jouée, avec mobile) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 19 s |

- Phases : montage 132 s (build 54, reset 1, apphost 34, seed 42), suite mobile 40 s, suite angular 66 s, parité 1 s, démontage 2 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task, inchangé
- Quarantaines : aucune. Divergences ouvertes : aucune.
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## Timings

*(généré par `tools/timing/report.sh --task task-611 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 31 s | — | — | — | — |
| /develop | ok | 3 min 24 s | 1 (34 s) | 9 (38 min 12 s) | — | api-mail 1B/9T |
| /review-code | ok | 1 min 51 s | — | — | — | — |
| /sonar | ok | 28 min 57 s | 1 (56 s) | 7 (45 min 16 s) | 1 (1 min 12 s) | api-mail 1B/7T |
| /mutation | skipped | 0.1 s | — | — | — | mutation ×1 (20 min 01 s), outillage en échec (code 5, borne atteinte) — corrige le statut ok précédent |
| /lint-angular | skipped | 0.1 s | — | — | — | client-angular non touché |
| /lint-mobile | skipped | 0.1 s | — | — | — | client-mobile non touché |
| /e2e | ok | 3 min 39 s | — | — | — | e2e ×2 (3 min 23 s) |
| /review | ok | 26 s | — | — | — | — |
| /tech-writer | ok | 59 s | — | — | — | — |
| **Total cycle** | | **39 min 51 s** | **2 (1 min 30 s)** | **16 (1 h 23 min)** | **1 (1 min 12 s)** | |

## Merged

- Date : 2026-12-25
- api-mail : 229d86c661bf50fcd59490f50f394a4045422a98 (PR #448, squash)
- CI de `develop` : verte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/51855226053
