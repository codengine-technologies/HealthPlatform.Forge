# todo-task-535.md — HPRIM : lire le fichier .hpm joint à un message

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-2
**Dependencies**: aucune
**Epic**: E009

> Demande humaine du 2026-12-15 : « lorsque je clique sur une pièce jointe au format hpm (résultat de laboratoire
> HPRIM) au format texte, je dois pouvoir visualiser son contenu dans l'application ». Arbitrages du même jour :
> - **clients** : weda2 et mobile ;
> - **contenu** : le fichier **tel quel**, lignes techniques comprises. La vue décodée (résultats + texte du
>   laboratoire) existe déjà dans le compte rendu HPRIM du message (task-534) : ce fichier-ci est la source, que le
>   médecin doit pouvoir relire ;
> - **écran** : la vue de lecture d'un message seulement. La vue conversation garde son comportement.

## Ce qui est établi

Relevé du code au 2026-12-15, après le merge de task-534 :

- **Le fichier `.hpm` reste dans la liste des pièces jointes**, à côté du compte rendu HPRIM décodé :
  `Api/Mail/src/Application/Helpers/MedicalSourceParts.cs:136-153` (`VisibleAttachments()`), test
  `MedicalSourcePartsTests.cs:153-157` (un `second.hpm` déclaré `application/octet-stream` reste visible). Un HPRIM
  est reconnu à son extension `.hpm` seule, jamais à son type MIME (`MedicalSourceParts.cs:10,23,32-33`).
- **C'est le type déclaré par le laboratoire qui décide de l'affichage, jamais l'extension.** L'API rend le type de
  la partie MIME tel quel (`ImapService.cs:3721-3722`, `EmailAddressHelper.cs:107-115`), sans correspondance
  extension → type ni jeu de caractères. Route : `GET folders/{dossier}/emails/{id}/download/attachment/{nom}`
  (`MailController.cs:805-891`).
- **weda2** (`Client/Angular/front/libs/mss`) : seul `text/plain` s'affiche en texte
  (`core/utils/attachment-preview.util.ts:21-31`), avec un décodage UTF-8 puis Windows-1252 qui cite déjà HPRIM
  (`:53-77`). Un `.hpm` déclaré `application/octet-stream` est **téléchargé** au clic, jamais affiché
  (`mail-attachment.component.ts:56-62`, `:159-162`).
- **Mobile** (`Client/Mobile/src`) : tout `text/*` s'affiche dans un `<pre>` (`mail-attachment.component.ts:76-79`,
  `mail-detail.component.ts:1401-1451`), mais **lu en UTF-8 seulement** (`blob.text()`, `:1432-1439`) : les accents
  d'un fichier Windows-1252 sortent en « � ». Un `.hpm` déclaré `application/octet-stream` est téléchargé par un lien
  temporaire, qui ne produit probablement rien de visible dans l'app Android (non vérifié).
- Côté serveur, la lecture d'un HPRIM détecte déjà son encodage (`Application/Hprim/HprimReader.cs:174-202` :
  UTF-16, UTF-8, puis Windows-1252, Mac ou DOS cp850), pour construire le compte rendu décodé, pas pour servir le
  fichier.
- **L'ouverture d'une pièce jointe est déjà tracée**, au nom de la personne : `[TracedInCode(AuditActionType.AttachmentDownload)]`
  (`MailController.cs:804`, `:865`).
- **e2e** : aucun scénario n'ouvre un `.hpm` brut. `E2E-ATTACH-001` vérifie seulement qu'une pièce jointe est
  listée (seed `mail-avec-pj`, pièce jointe texte) ; `E2E-BIO-003` et `E2E-BIO-010` portent sur le compte rendu
  décodé.

## Objectif

Dans la vue de lecture d'un message, sur weda2 et sur le mobile, un clic sur un fichier `.hpm` joint **affiche son
contenu en texte**, quel que soit le type que le laboratoire a déclaré (`text/plain`, `application/octet-stream` ou
autre), **avec des accents justes**.

Règles :

1. **Reconnu à l'extension `.hpm`** (insensible à la casse), comme à l'arrivée. Le type déclaré ne change rien.
2. **Le fichier tel quel** : toutes ses lignes, dans l'ordre, lignes techniques `****LAB****`, `RES|`, `TEX|`
   comprises. Rien n'est décodé, retiré ni mis en forme. Les retours à la ligne du fichier sont respectés.
3. **Accents justes** : le texte affiché porte les mêmes caractères que le compte rendu décodé du même fichier
   (task-534). Les encodages des laboratoires sont ceux que `HprimReader` sait déjà lire : UTF-8, Windows-1252, Mac,
   DOS cp850.
4. **Rien n'est interprété** : le contenu s'affiche comme du texte, jamais comme du HTML ou du script.
5. **Le téléchargement reste possible** depuis l'aperçu, comme pour les autres pièces jointes affichables.
6. **Aucun autre type ne change** : PDF, images et autres pièces jointes gardent leur comportement, y compris un
   `.txt` déclaré `application/octet-stream`.

Le choix technique est laissé à `/develop` (type servi par l'API, détection côté client, ou les deux), du moment que
les deux clients se comportent pareil.

### Hors périmètre

- **La vue conversation** (fil de discussion) : une carte « fichier » `.hpm` y garde son comportement actuel
  (décision humaine du 2026-12-15).
- **L'extension `.hpr`** : elle n'est reconnue nulle part comme HPRIM, et les `.hpr` reçus jusqu'ici ne portaient
  aucun résultat de biologie.
- Le téléchargement dans l'app Android native, s'il ne produit rien de visible : constat à faire, task séparée.
- La vue décodée du compte rendu HPRIM (task-534) ne change pas.

## Definition of Done

- [ ] Build passes (0 errors) sur api-mail, client-angular, client-mobile
- [ ] Tests pass (0 failures) sur les trois dépôts
- [ ] weda2, tests de composant : un `.hpm` déclaré `application/octet-stream` s'affiche en texte au clic, sans
      téléchargement ; un `.hpm` Windows-1252 s'affiche avec ses accents ; un `.txt` déclaré
      `application/octet-stream` est toujours téléchargé (règle 6). Vus rouges sur le code d'avant.
- [ ] Mobile, tests de composant : les trois mêmes cas, plus un `.hpm` déclaré `text/plain` en Windows-1252 dont
      les accents ne sortent plus en « � ». Vus rouges sur le code d'avant.
- [ ] Si la réponse de l'API change (type de contenu ou jeu de caractères servis pour un `.hpm`) : test
      d'intégration de bout en bout pour `GET …/download/attachment/{nom}.hpm`, qui lit le type et le contenu dans la
      réponse réelle (un `.hpm` déclaré `application/octet-stream` + un `.txt` au même type, inchangé), vu rouge
      (règle 1b). Si l'API ne change pas, le `## Develop log` le dit et cite le scénario e2e comme preuve
      d'intégration.
- [ ] Scénario **E2E-ATTACH-002** v1 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client
      requis :
  - titre : « Lire le fichier HPRIM joint à un message » ;
  - attendu : dans la vue de lecture, un clic sur le `.hpm` joint affiche son texte, avec une ligne `RES|` et un mot
    accentué du fichier lus à l'écran ;
  - seed : un message portant un `.hpm` **déclaré `application/octet-stream`, encodé en Windows-1252**, avec au
    moins un mot accentué (patient fictif ; enrichir `cr-bio-hprim` ou un seed dédié, au choix de `/develop`, sans
    casser `E2E-BIO-003`) ;
  - clients : mobile requis, angular requis.
- [ ] Trou du filet : E2E-ATTACH-002 prouvé rouge sur le code d'avant sur les deux clients, puis vert. Une ligne est
      ajoutée dans `conventions/e2e.md` : un scénario d'aperçu de pièce jointe affirme le texte lu à l'écran, avec un
      caractère accentué, sur un fichier déclaré `application/octet-stream`.
- [ ] `/e2e` vert sur les deux clients : socle et scénario ajouté
- [ ] Aucune donnée de santé dans les logs ajoutés : ni contenu du fichier, ni nom du fichier, ni identité patient
- [ ] Textes de l'interface en français, sans texte en dur hors du mécanisme de libellés de chaque client ;
      `data-testid` sur tout élément ajouté

## Manual Test Plan

- Montage : `/recette task-535` sur le poste (weda2 https://localhost:4200, mobile http://localhost:8100).
- Données : un fichier HPRIM de test (patient fictif ou patient de test de la boîte de Virginie) **en Windows-1252**,
  avec un mot accentué (« Hémoglobine », « Créatinine »), nommé `resultat.hpm`. Par exemple
  `C:\temp\recette-468\1-hprim-deux-patients\resultat.hpm` s'il existe encore. S'envoyer deux mails :
  - mail A : `resultat.hpm` joint en `application/octet-stream` (le type par défaut de la plupart des clients de
    messagerie pour une extension inconnue) ;
  - mail B : le même fichier joint en `text/plain`.

1. weda2, mail A : cliquer sur `resultat.hpm` dans la liste des pièces jointes. Son texte s'affiche, lignes `RES|`
   comprises, accents justes. Aucun téléchargement ne part. Le bouton de téléchargement de l'aperçu fonctionne.
2. weda2, mail B : même résultat.
3. Mobile, mails A et B : même résultat, accents justes (plus de « � »).
4. Contrôle : un PDF et une image du même mail s'affichent comme avant ; un `.txt` joint en
   `application/octet-stream` est toujours téléchargé.
5. Ouvrir le compte rendu HPRIM décodé du mail (task-534) : inchangé, mêmes accents que le fichier brut.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : biologie médicale (réception par le médecin des résultats d'un laboratoire)
- **Vague Ségur** : hors Ségur — HPRIM Santé est un format historique hors CI-SIS ; le compte rendu Ségur de
  biologie est le CDA CR-BIO, déjà traité ailleurs
- **Exigences DSR honorées** : non applicable — HPRIM n'est pas un volet CI-SIS
- **INS** : non applicable à la US — le fichier est affiché tel que le laboratoire l'a écrit, identité comprise ;
  aucune identité n'est lue, rapprochée ni enregistrée. Le contenu n'apparaît ni dans un libellé, ni dans une URL,
  ni dans les journaux
- **Authentification PS** : PSC (e-CPS), eIDAS substantiel — session existante, inchangée
- **Habilitations** : inchangées (règle 14) — la pièce jointe se lit avec les droits de lecture du message, via le
  verdict de l'opérateur ; délégataire et membre voient ce qu'ils voient déjà ; aucune action nouvelle sur la boîte
- **Interop CI-SIS** : non applicable — HPRIM Santé (format propriétaire historique des laboratoires), affiché brut,
  sans interprétation
- **Tracé PGSSI-S** : inchangé — l'ouverture d'une pièce jointe est déjà tracée (`AttachmentDownload`) au nom de la
  personne réelle, famille `HealthDataAccess`, 3 653 jours
- **Consentement patient** : non applicable — consultation par le destinataire d'un résultat qui lui est adressé
- **Référentiels métier** : aucun — les codes d'analyse du laboratoire ne sont pas interprétés
- **Hébergement HDS** : oui — l'API et les données de la boîte
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle collectée ni conservée, l'affichage porte sur un
  document déjà reçu et déjà téléchargeable

## Branches
> **Pré-flight** : bascule de `api-mail` feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux (task-471 en done-) → develop @6c69f5c6 ;
> `client-mobile` feat/hpf-task-471-acces-a-l-api-jeton-diagnostics-flux (task-471 en done-) → develop @d27c66d6.

- `api-mail` (pushed) : feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint
- `client-angular` (pushed, TFS) : feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint — depuis feature/nova-mss-weda-integration
- `client-mobile` (pushed) : feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint

## Retours de recette

### Recette du 2026-12-16 — **ok** (humain, poste)

Montés : api-mail `c431ff9d`, client-mobile `382fb19` (branches de la task, fusionnées localement avec `develop`),
client-angular `5bf137b7`. Boîte de Virginie, environnement réel du poste (PSC).

**Déclaré conforme par l'humain**, sur les données de la boîte (INBOX) :
- UID 16335, `resultat.hpm` déclaré `application/octet-stream` : texte affiché au clic sur weda2 et sur le mobile ;
- UID 16285, `261105928156.hpm` déclaré `text/plain` : idem ;
- contrôle sur l'UID 16335 : PDF et `LISEZMOI.txt` inchangés ; compte rendu HPRIM décodé inchangé.

**Non vérifié en recette** : un `.txt` déclaré `application/octet-stream` toujours téléchargé (règle 6) — aucun dans la
boîte ; couvert par les tests de composant des deux clients, vus rouges.

**Incident de montage** : le premier montage a été défait par le lancement du dev du poste (Stream Deck) sur les
mêmes ports ; recette arrêtée, bases restaurées, puis remontée (111 s). Sans effet sur le code recetté.

## Timings

*(généré par `tools/timing/report.sh --task task-535 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 01 s | — | — | — | — |
| /develop | ok | 1 h 03 min | 3 (2 min 31 s) | 3 (30 min 02 s) | — | api-mail 1B/1T, client-angular 1B/1T, client-mobile 1B/1T |
| /review-code | ok | 3 min 23 s | — | — | — | — |
| /sonar | ok | 32 min 58 s | 1 (1 min 49 s) | 5 (29 min 03 s) | 2 (1 min 10 s) | 1 itération(s), api-mail 1B/5T |
| /lint-angular | ok | 50 s | — | — | — | 0 erreur |
| /lint-mobile | ok | 25 s | — | — | — | 0 erreur |
| /e2e | ok | 9 min 30 s | — | — | — | e2e ×4 (8 min 21 s), vert — socle + E2E-ATTACH-002, Angular rejouée seule |
| /review | ok | 1 min 15 s | — | — | — | — |
| /tech-writer | ok | 31 s | — | — | — | — |
| /recette | ok | 14 min 10 s | — | — | — | — |
| **Total cycle** | | **2 h 07 min** | **4 (4 min 21 s)** | **8 (59 min 06 s)** | **2 (1 min 10 s)** | |

Autres commandes mesurées : lint ×2 (1 min 02 s)

## Develop log

- Repos touched : api-mail (seed e2e et catalogue seulement), client-angular, client-mobile
- DTOs published : no DTO change — Interop published : no interop change
- **Choix technique** : détection côté client, **aucun changement de l'API**. Un `.hpm` (extension, insensible à la casse)
  s'affiche en texte quel que soit le type déclaré. Le texte est décodé dans le navigateur selon les mêmes règles que
  `HprimReader.DetectEncoding` (préambule UTF-16/UTF-8, UTF-16 sans préambule, UTF-8 strict, sinon la page de codes où
  « é » puis « è » domine : windows-1252, Mac Roman, DOS 850 par table). Repli final windows-1252 (HprimReader : ASCII).
  Le téléchargement garde les octets d'origine du fichier (bouton de téléchargement de la ligne, inchangé). Vue
  conversation weda2 inchangée (elle appelle `attachmentPreviewKind` sans nom de fichier).
- **API inchangée** : pas de test d'intégration de route ajouté (DOD, cas « si l'API ne change pas ») ; preuve
  d'intégration = scénario **E2E-ATTACH-002**, joué contre le vrai backend e2e sur les deux clients.
- Commits :
  - api-mail : 331bb3ee test(e2e): E2E-ATTACH-002 — fichier HPRIM joint lu à l'écran, seed en windows-1252
  - client-angular : 5bf137b7 feat(mss): afficher le fichier HPRIM .hpm joint, accents justes
  - client-mobile : 14936a8 feat(mobile): afficher le fichier HPRIM .hpm joint, accents justes
- Seed : `cr-bio-hprim` encodé en windows-1252 (`HprimSamples.EncodeCodePage`), toujours déclaré
  `application/octet-stream`. Aucun message ajouté : ni compteur, ni tri, ni filtre médical touché. E2E-BIO-003 rejoué
  vert sur les deux clients avec le seed en windows-1252.
- Tests unitaires, vus rouges sur le code d'avant puis verts :
  - weda2 `attachment-preview.util.spec.ts` : `.hpm` déclaré octet-stream / text/plain / vide / null / pdf / html → texte ;
    `.txt`, `.hpr`, `.hpm.zip` en octet-stream → téléchargement ; UTF-16 sans préambule, Mac Roman, DOS 850 (6 rouges).
  - weda2 `mail-attachment.component.spec.ts` : `.hpm` octet-stream émis en aperçu sans téléchargement ; `.txt`
    octet-stream toujours téléchargé (règle 6).
  - weda2 `mail-detail.component.spec.ts` : `.hpm` windows-1252 déclaré octet-stream → aperçu texte UTF-8, accents justes.
  - mobile `mail-attachment.component.spec.ts` : `.hpm` octet-stream → aperçu ; `.txt` octet-stream → téléchargement.
  - mobile `mail-detail.component.spec.ts` : `.hpm` windows-1252 déclaré octet-stream **et** text/plain → texte accentué
    (rouge : « H�moglobine »).
  - mobile `text-decoding.util.spec.ts` (nouveau) : extension, windows-1252, UTF-8, UTF-16, Mac Roman, DOS 850.
- E2E-ATTACH-002 v1 (catalogue, mobile, weda2), joué sur un montage `--serve-only` :
  - vert sur le code neuf, les deux clients ;
  - **M1** (composants client d'avant, HEAD~1) : rouge sur « le fichier s'affiche avec ses lignes techniques »
    (aucun aperçu, le clic télécharge), mobile et weda2 ;
  - **M2** (code neuf, décodage forcé en UTF-8 seul) : rouge sur « le mot accentué du fichier est lu avec son
    accent », mobile et weda2 ; bundle muté vérifié servi (journal ng serve mobile, contenu des chunks weda2) ;
  - restauré, revu vert avec E2E-BIO-003 sur les deux clients.
- Trou du filet : ligne ajoutée dans `conventions/e2e.md` ; `conventions/angular.md` « texte-recu-force-en-utf8 »
  étendue au mobile (Occurrences 2 : `blob.text()` sur un texte reçu).
- Local build / test : ✓ api-mail (build ; suite complète 8 790 tests verts, intégration 26 min) ; client-angular
  (build, `npm test` 12 projets verts) ; client-mobile (build, 2 390 tests verts). ESLint 0 erreur sur les fichiers touchés.
- contract_impact : api-mcp, client-mobile, client-angular — aucun impact (avertissements de lecture tolérante préexistants).
- Serena : non sollicité (sites connus par le relevé du task file), repli git grep.
- Passe qualité (/simplify) : revue directe des diffs (réutilisation, simplification, efficacité, altitude), aucune
  simplification appliquée sur api-mail, client-angular, client-mobile ; le décodeur est recopié dans chaque client
  (dépôts distincts, aucun paquet commun).
- DOD self-check : build/tests ✓, tests de composant weda2 et mobile ✓ (vus rouges), cas API inchangée documenté ✓,
  E2E-ATTACH-002 ✓ (rouge puis vert, deux clients), ligne `conventions/e2e.md` ✓, aucun log ajouté ✓, aucun texte
  d'interface ajouté (aucun `data-testid` nouveau nécessaire). `/e2e` vert : à jouer par l'étape `/e2e`.
- Green marked : api-mail, client-angular, client-mobile (`Tools/green/green.py`)
- Next step : /review task-535 --code

## Code Review Summary

### Passage 1 (revue anticipée) — APPROVED

- approved at : api-mail 331bb3ee · client-angular 5bf137b7 · client-mobile 14936a8b
- Relecteur : sub-agent `reviewer` (indépendant). Serena : non sollicité, repli git grep (appelants de
  `attachmentPreviewKind`, `decodeText`, `previewBlob`, `isPreviewable`, `onAttachmentSelected`, lecteurs du seed).
- contract_impact : api-mcp aucun impact · client-mobile aucun impact · client-angular aucun impact.
- Règle 1b : API inchangée (diff api-mail = catalogue + seed e2e) ; preuve d'intégration = E2E-ATTACH-002 sur les deux
  clients, rouge par M1 et M2 (Develop log).
- DOD, clause scénario : E2E-ATTACH-002 v1 au catalogue, tests des deux clients en version 1.
- Vue conversation weda2 inchangée (appel sans nom de fichier), règle 4 tenue (blob forcé, iframe sandbox, `<pre>` interpolé).

#### Suggestions (non bloquantes)
- Repli final en windows-1252 côté client, ASCII côté `HprimReader` : un fichier sans « é » ni « è » majoritaire montre
  ses accents dans le fichier brut et « ? » dans le compte rendu décodé. Plus juste pour le médecin ; alignement du
  serveur à proposer dans une task séparée.
- Sonde UTF-8 : le client vérifie tout le fichier, le serveur les 51 200 premiers octets (préambule suffisant côté serveur).
  Cas marginal (UTF-8 > 50 Ko avec un octet invalide tardif).
- Mobile : toute pièce `text/*` passe désormais par `decodeText` (un `.txt` windows-1252 déclaré `text/plain` affiche ses
  accents au lieu de « � »), alignement sur weda2 ; à signaler dans la PR au regard de la règle 6.

#### À corriger par la reprise
- aucun

#### Arbitrage humain
- aucun

## Sonar log

Mode A (chaîné). Diff analysé : `tests/mss.mail.e2e/E2eSeed.cs` (seed e2e) et `e2e/scenarios.yml`. Une analyse complète
(build Release, 5 passes de couverture OpenCover, 8 790 tests verts), aucune correction nécessaire.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 97,7 % | 100 % | +2,3 |
| New bugs / vulnérabilités / smells / hotspots | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | = |
| Bugs / Vulnérabilités / Code smells (projet) | 11 / 4 / 9 | 11 / 4 / 9 | = |
| Coverage projet | 97,5 % | 97,5 % | = |
| Duplication | 0,3 % | 0,3 % | = |
| Ratings Reliability / Security / Maintainability | C / D / A | C / D / A | = |

- Phase 1 (code neuf) : 0 constat, terminée en 1 itération.
- Phase 2 (dette existante) : non jouée — facultative, et la dette existante (11 bugs, 4 vulnérabilités) est sans lien
  avec le diff, qui ne touche qu'un seed de test.
- Aucune règle corrigée à la main : aucune entrée dans `conventions/csharp.md`.

## Lint log

### client-angular (/lint-angular)
- `npx nx affected -t lint --base=origin/feature/nova-mss-weda-integration --projects=tag:scope:mss` : vert, 0 erreur
  (avertissements préexistants seulement : `max-lines`, `complexity` de `classify`, `jsdoc/require-example` du spec e2e).
- Aucune correction, aucun commit. Build et tests inchangés depuis `/develop` (vert marqué sur 5bf137b7).

## Lint mobile log
- `npm run lint` (ng lint) : « All files pass linting », 0 erreur. Aucune correction, aucun commit.
  Build et tests inchangés depuis `/develop` (vert marqué sur 14936a8b).

## E2E log

| Voie | Passage | Périmètre | Verdict | Durée |
|---|---|---|---|---|
| mobile | jouée (voies concurrentes, montage commun), puis réutilisée au rejeu | socle,E2E-ATTACH-002 | ✅ 2/2 | montage commun |
| angular | 1er passage concurrent : rouge aux deux essais (`socket hang up` du proxy weda2 sur `OtherDevice.mailBySubject`, avant toute assertion) ; rejouée seule | socle,E2E-ATTACH-002 | ✅ 3/3 (rejeu seul) | 161 s |

HEAD joués : api-mail 331bb3ee · client-mobile 14936a8b · client-angular 5bf137b7.
Flaky / quarantaine / divergences : aucune quarantaine, aucune divergence. Le rouge du premier passage Angular est
consigné au registre des flaky (`conventions/e2e.md`, E2E-ATTACH-002 : même signature que E2E-SEARCH-008, E2E-BIO-001,
E2E-FOLDER-005). Démontage vérifié : ports libres, aucun conteneur e2e résiduel.

Socle + 1 scénario créé : E2E-ATTACH-002

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-ATTACH-002 | 1 | headless | Lire le fichier HPRIM joint à un message | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

### Validation finale — APPROVED

- build + tests : vert de /sonar réutilisé (api-mail 331bb3ee), vert de /develop réutilisé (client-angular 5bf137b7,
  client-mobile 14936a8b) — `green.py check` rc=0 sur les trois dépôts.
- Diff depuis l'approbation : vide (aucun commit de /sonar ni des lints). Synchronisation : déjà à jour avec
  `origin/develop` et `origin/feature/nova-mss-weda-integration`.
- DOD : vérifiée ; contract_impact rc=0 (aucun impact) ; E2E log vert, « socle + 1 scénario créé : E2E-ATTACH-002 »
  conforme au diff du catalogue (E2E-ATTACH-002 v1).

## PRs
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/410 [awaiting-human-merge]
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/155 [awaiting-human-merge]
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12547 [awaiting-human-merge] — cible feature/nova-mss-weda-integration
- Ordre de merge : api-mail, puis client-mobile et client-angular (même US, règle 11).

## Merged

Mergé le 2026-12-16 par `/merge task-535 --i-tested`, déclenché par l'humain (HAG), après la recette `ok` du même jour.

- `api-mail` : `e2fad5d2` (PR #410, squash) — CI `develop` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/49828465650
- `client-mobile` : `7a61e395` (PR #155, squash) — CI `develop` : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/49828504239
- `client-angular` : PR Azure DevOps 12547 complétée (squash) dans `feature/nova-mss-weda-integration` → `ef8de3a6`.
- Branches `feat/hpf-task-535-hprim-lire-le-fichier-hpm-joint` supprimées (distantes ; locales déjà absentes).

**Dérogation humaine au contrôle de la nuit e2e (gate 2 ter), décision du 2026-12-16.** `nightly.py merge-check`
rendait 1 : nuit du 2026-12-16 rouge (E2E-BIO-002, E2E-BIO-008). L'humain a demandé explicitement de forcer le
merge (« force /merge 535 --i-tested »). Seul ce contrôle a été levé ; `**Corrige la nuit**` n'a pas été posé. Les deux
rouges sont sans lien avec task-535 (ordre de la suite pour BIO-008, attendu en dur pour BIO-002 weda2) ; leur
correction est task-537.

**Gate 6 (arbre local)** : `Client/Angular` portait une ligne ajoutée à `front/.claude/compact-log.txt` (journal
d'outillage, hors task). La PR ne touche pas ce fichier et la synchronisation locale l'a laissé intact : merge
poursuivi, modification conservée. Les autres contrôles ont passé (`--i-tested`, labels, aucune revue bloquante, CI
des PR verte, PR `MERGEABLE`/`CLEAN`, PR TFS `active`/`succeeded`).
