# task-626 — [BUG] Une copie ou une ancienne version d'un compte rendu de biologie reste à acquitter

**Repos**: dtos-mss, api-mail, client-mobile, client-angular
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: **3**
**Origine**: BugHunter BH-861f8fbf83bd3ff5 (P2)
**Contre-analyse**: élargie — 2026-12-27 (mineur, occasionnel) ; décision humaine du 2026-12-27 : développer

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Le laboratoire vous envoie deux fois le même compte rendu, ou en envoie une version corrigée. Vous acquittez le résultat.

### Le problème

L'autre courrier réclame encore un acquittement. « Traité » y est refusé : « Ce compte rendu de biologie reste à
acquitter. » Pourtant, la puce « Bio à acquitter » ne le compte pas.

### Le risque pour vous

Vous acquittez deux fois le même résultat, ou vous cherchez un résultat en attente qui n'existe pas.

### Le comportement attendu

Un même résultat se réclame une seule fois, et toute l'application donne la même réponse. **Un résultat non acquitté
reste toujours réclamé quelque part.**

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Une seule règle dit quels comptes rendus restent à acquitter. La puce « Bio à acquitter », le bouton « Traité », l'anneau
et le badge de la ligne l'appliquent tous.

## Règles métier

- **R1** — Un compte rendu ne réclame rien quand, **dans la même fiche patient**, il est la copie d'un autre compte rendu
  ou l'ancienne version d'un compte rendu remplacé, et que l'autre exemplaire est lui-même pris en compte (R2).
- **R2** — **Aucun résultat ne devient muet.** Un exemplaire ne se tait que si l'autre réclame à sa place ou est déjà
  résolu. Si l'autre est à la Corbeille, dans Envoyés ou Brouillons, retiré, ou arrivé avant le début du suivi sans être
  résolu, l'exemplaire restant réclame.
- **R3** — Un compte rendu dont le médecin a accepté le retrait par le laboratoire ne réclame rien.
- **R4** — Une copie rangée dans une **autre fiche** réclame pour elle-même. De même pour une copie que le médecin a
  déclarée « pas un doublon ».
- **R5** — Si la version corrigée ne porte plus d'anomalie signalée par le laboratoire, l'ancienne ne réclame plus rien :
  c'est le jugement du biologiste (task-392).
- **R6** — L'acquittement n'est ni copié ni inventé : rien n'est écrit sur l'autre exemplaire.

## Périmètre

La règle « document actif » existe (`ActiveMedicalDocuments`, task-467 et task-612), mais seule une partie du code
l'emploie. Constaté sur `origin/develop` d'api-mail (`5251ebb8`) :

| Site | Écarte copies, remplacés, retirés ? |
|---|---|
| Puce et file « Bio à acquitter » (`BiologyAckRepository.cs:92`, `377`, `440`) | oui |
| « Traité », « À traiter », « en retard » (`MailHandlingQueries.PendingDocuments`, l. 203) | **non** |
| Badge et anneau de la ligne (`MailRowRepository.EnrichManyWithBiologyAcksAsync`, l. 71-149) | **non** |
| Avancement publié après un acquittement (`BiologyAckRepository.cs:294-309`) | **non** |

Le détail du message est concerné aussi : l'anneau et le panneau d'acquittement y lisent l'état de chaque document
(`biologyAckState` ; mobile : `treatment-ring.util.ts:220` ; weda2 : `biology-ack-panel.component.ts`). Un document qui
ne réclame rien ne doit pas y apparaître « à acquitter ».

**Hors de la task** : la détection des doublons et des versions, et le contenu de la fiche patient.

## Contre-analyse (2026-12-27)

- **Q1, déclencheur** : la fiche décrivait la version remplacée. Le cas fréquent est la **copie**. Dans la plus grosse base
  de dev (comptages seulement), 12 messages sur 147 à biologie signalée ne contiennent que des copies, et aucun une
  version remplacée. Cette base contient des doublons de test : la fréquence réelle reste à confirmer. Fréquence :
  **occasionnel**.
- **Q2, écran** (code lu, écran non exécuté) : « Traité » est refusé avec l'avis de `MailHandlingController.cs:39`, et la
  ligne garde son badge, alors que la puce ne compte pas ce courrier.
- **Q3, voisins** : trois sites, et non un seul (tableau ci-dessus). Les comptes rendus retirés ont le même défaut.
- **Q4, chemin sensible** : sécurité clinique et performance. Appliquer telle quelle la règle « document actif » rendrait un
  résultat muet : elle écarte la copie sans regarder si l'original est à la Corbeille. C'est déjà vrai de la puce
  aujourd'hui, mais la ligne réclame encore. Après un correctif naïf, plus rien ne réclamerait. D'où R2, qui vaut aussi
  pour la puce. Ce cas est établi par lecture et n'a pas été compté.
- **Q5, preuve** : test en mémoire. C'est une preuve, pas le test de non-régression : la règle se vérifie sur PostgreSQL.

Issue de la matrice : **task**. Verdict : **élargie**.

## Résultat observé

Le courrier de la version remplacée est refusé à « Traité ». Preuve BugHunter sur `229d86c6` :
`Assert.Equal() Failure — Expected: Done, Actual: PendingBiology`.

## Critères d'acceptation

Résultat signalé par le laboratoire, courriers arrivés après le début du suivi, sauf mention contraire.

| Cas | Le second courrier réclame ? | « Traité » permis ? |
|---|---|---|
| A. Copie, même fiche, original non résolu en réception | non, l'original réclame | oui |
| B. Copie, même fiche, original résolu | non | oui |
| C. Copie, même fiche, original non résolu **à la Corbeille** | **oui** | non |
| D. Copie rangée dans une autre fiche | oui | non |
| E. Copie déclarée « pas un doublon » | oui | non |
| F. Ancienne version, nouvelle version signalée non résolue | non, la nouvelle réclame | oui |
| G. Ancienne version, nouvelle version sans anomalie | non | oui |
| H. Compte rendu au retrait accepté | non | oui |
| I. Copie, original d'avant le début du suivi, non résolu | **oui** | non |
| J. Courrier portant une copie **et** un autre résultat signalé non résolu | oui, pour l'autre résultat | non |

Pour chaque cas, la puce, « Traité », le filtre « À traiter », le badge et l'anneau donnent la même réponse.

## Pistes de correction

- Une seule expression de la règle, partagée par tous les sites. Pas de seconde copie en mémoire dans
  `EnrichManyWithBiologyAcksAsync`.
- **Performance** : `MailHandlingQueries` a été réécrit pour les grandes boîtes (task-499). Mesurer le plan des compteurs et
  de la liste avant et après, sur une boîte d'au moins 10 000 messages. Nombre fixe de lectures par page.
- Déplacer un courrier vers la Corbeille, ou l'en sortir, peut changer ce que réclame sa copie : vérifier les compteurs
  après ces gestes.
- Si le détail a besoin d'un indicateur nouveau, l'**ajouter** au contrat (`dtos-mss`), sans changer le sens d'un champ
  existant. Les clients ne déduisent pas la règle eux-mêmes.

## Definition of Done

- [x] Build et suite complète d'api-mail verts ; build et tests verts des clients touchés.
- [x] Test d'intégration sur PostgreSQL des cas A à J, vu rouge pour les cas en défaut, preuve par mutation pour les autres.
- [x] Test d'intégration de bout en bout de la route « Traité » : accepté pour le cas A, refusé (409) pour le cas C, lus dans
      la réponse réelle, vus rouges (règle 1b).
- [x] Test d'intégration de bout en bout de la liste des messages : `pendingBiologyAcksCount` à 0 pour le cas A et à 1 pour
      le cas C, lus dans la réponse réelle, vus rouges (règle 1b).
- [x] Test d'intégration du résumé « Bio à acquitter » : le cas C y est compté, vu rouge (règle 1b).
- [x] Test de parité : même réponse de la puce, de « Traité », de « À traiter », du badge et de l'anneau sur les dix cas.
- [x] Détail du message, sur les deux clients : aucun bouton « à acquitter » ni anneau ouvert pour un document qui ne
      réclame rien. Tests de composant.
- [x] Temps des compteurs et de la liste mesurés avant et après sur une boîte d'au moins 10 000 messages, consignés.
- [x] Aucun acquittement écrit ni attribué par la règle (R6) ; aucune migration de données.
- [x] Scénario E2E-BIO-012 (ou le premier numéro libre) ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`,
      `angular: requis` : compte rendu reçu deux fois, acquitté une fois, l'autre courrier se marque « Traité ».
- [x] Trou du filet : scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Prévention consignée (règle d'or) : le test de parité rougit si un site redéfinit la règle.

## Manual Test Plan

Monter la task sur le poste : `/recette task-626`. Se connecter à weda2, puis au mobile, avec la boîte de test.

1. Déposer deux fois le même compte rendu de biologie, avec un résultat signalé, pour le même patient fictif. Rattacher les
   deux documents à la même fiche.
2. La puce « Bio à acquitter » augmente de **un**. Une seule des deux lignes porte le badge.
3. Sur le courrier de la copie, choisir « Traité » : c'est accepté.
4. Remettre ce courrier à traiter. Mettre l'**original**, non acquitté, à la Corbeille, puis recharger : la copie réclame
   maintenant l'acquittement, et la puce la compte.
5. « Marquer comme résolu » sur la copie : plus rien n'est réclamé.
6. Refaire l'essai en rangeant la copie dans une autre fiche : les deux courriers réclament.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonctionnalité existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — comportement existant rétabli
- **INS** : inchangé — la règle lit la fiche de rattachement et ne la modifie pas
- **Authentification PS** : inchangé — mêmes routes, mêmes sessions
- **Habilitations** : inchangé — la règle est la même pour toutes les personnes de la boîte
- **Interop CI-SIS** : inchangé — CDA r2 et HPRIM déjà reçus, aucune relecture ni conversion nouvelle
- **Tracé PGSSI-S** : inchangé — « Traité » et l'acquittement restent tracés au nom de leur auteur ; aucun acte automatique
- **Consentement patient** : non applicable — aucun partage nouveau
- **Référentiels métier** : inchangé — seul l'indicateur d'anomalie du laboratoire compte (task-392)
- **MSSanté** : inchangé — aucun échange nouveau
- **Sécurité / confidentialité** : inchangé — aucune donnée de santé dans les journaux applicatifs
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données de santé
- **AIPD / impact RGPD** : inchangé — aucun nouveau traitement

## Traçabilité

BH-861f8fbf83bd3ff5, constaté sur api-mail `229d86c661bf50fcd59490f50f394a4045422a98`. Test
`BugHunterTraitementVersionRemplaceeTests.LeMessageDeLaVersionRemplaceePeutEtreMarqueTraite`, vu rouge deux fois. Il reste
sur le poste (`Tools/bughunter/state`, non versionné) : `/develop` écrit ses propres tests.

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-616-bug-une-coupure-fait-passer-la-corbeille (task-616 en done-) → develop @5251ebb8 ;
> `client-angular` fix/hpf-task-616-bug-une-coupure-fait-passer-la-corbeille (task-616 en done-) → feature/nova-mss-weda-integration @4d5f549f.

- `api-mail` (pushed) : fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de
- `client-mobile` (pushed) : fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de
- `client-angular` (pushed, TFS) : fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de — depuis feature/nova-mss-weda-integration
- `dtos-mss` (pushed, branche paresseuse) : fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de — https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/tree/fix/hpf-task-626-bug-une-copie-ou-une-ancienne-version-de

## Develop log

Conventions lues : `conventions/csharp.md`, `conventions/angular.md`, `conventions/e2e.md`. `Serena : non utilisé, repli git grep`
(appelants listés par recherche textuelle). `frontend-design : appliqué (panneau d'acquittement biology-ack-panel mobile et
weda2, retouche d'état)`. Stitch : aucun écran nouveau, retouche d'état d'un panneau existant, aucune génération.

**Correctif** — une seule règle, `BiologyAckClaims` (api-mail). Un compte rendu réclame quand le laboratoire y signale un
résultat, qu'il n'est pas résolu, et qu'il n'est pas **tu**. Il est tu si son retrait est accepté, ou si un autre exemplaire de
la même fiche (original, copie sœur, version suivante) est résolu ou réclame à sa place. En partent : puce et file « Bio à
acquitter », « Traité », « À traiter », « en retard », badge et anneau de la ligne, avancement en direct, détail.

**Contrat** — `MailMedicalDocumentDto.IsBiologyAckSilenced`, ajouté (`HealthPlatform.Dtos.Mss` 681.0.0). Les deux clients le
lisent, sans déduire la règle : pas de bouton d'acquittement, pas d'anneau ouvert, une phrase dit pourquoi, « Traité » offert.
client-blazor reste sur 533.0.0 : il ne lit pas ce champ. `contract_impact.py check` : aucun impact après synchronisation
(avant elle, un faux positif venait de deux commits de `develop` absents de la branche).

**Choix à relire au merge**
1. **R2, retrait de l'original** : quand le médecin accepte le retrait de l'original, la copie **réclame** (« retiré … l'exemplaire
   restant réclame »). L'ancien test `LaboratoryFlagsEndToEndTests` affirmait l'inverse : il a été adapté.
2. **R2 appliquée aussi aux versions** : une version corrigée à la Corbeille, retirée ou d'avant le suivi, et non résolue, ne
   tait pas l'ancienne.
3. Deux copies dont l'original n'est plus en place : seule la plus ancienne réclame.

**Limites** — la puce ne compte que la Réception ; un courrier lui-même à la Corbeille garde son badge ; l'avancement en direct
n'est publié que pour le courrier acquitté ; si seule la copie a été résolue, l'original remis en place réclame de nouveau ; le
widget « anormaux non lus » et la fiche patient gardent leur règle d'affichage (`ActiveMedicalDocuments`), hors périmètre.

**Preuves (règle 1b)** — `FolderOperationsEndToEndTests.BiologyClaims.cs`, vraie pile HTTP et PostgreSQL : cas A à J avec
**parité** (ligne, détail, puce, page « à acquitter », compteurs, avancement, « Traité » 200 / 409, « À traiter ») et R6 (aucun
acquittement écrit) ; Corbeille puis retour ; deux copies ; liens croisés.
- Vus rouges sur la **première forme** de la règle, avec les anciens calculs remis site par site : « Traité » (A, B, F, G, H :
  409), ligne (15 rouges), avancement (A, B, F, G, H, J), puce (C, I). Quinze mutants, tous tués.
- Rejoués sur la **forme finale** (code poussé), 8 mutants, tous tués : règle retirée (8 rouges), autre exemplaire jugé en place
  à tort (C, I + 5), autre fiche (D), « pas un doublon » (E), avancement (6), ligne (15), copies sœurs (1), lien mutuel (2).
- Clients, un mutant par lecture du champ : mobile 2 sur 2 tués, weda2 3 sur 3 tués (modèle, anneau, panneau).
- E2E-BIO-012 : vert sur les deux clients. **Vu rouge sur les deux clients** avec les lectures serveur de `develop` remises (bug non
  corrigé) : prémisses tenues, puis « l'écran dit pourquoi rien n'est à acquitter » échoue, la copie réclame toujours.
  Dépôt par un nouvel outil : `message --create … --kind bio-cda --document-key {clé}` (même clé, même document).

**Mesures** — boîte de 12 000 messages, médiane / p95 en ms.

| Lecture | Avant | Après |
|---|---|---|
| Page « À traiter » de la Réception | 349 / 537 | 288 / 524 |
| « Pour moi » | 112 | 51 |
| « Pour moi » et en retard | 204 / 236 | 174 / 231 |
| Page « en retard » | 576 / 1 018 | 860 / 1 133 |
| Page de liste, étiquette Biologie | 153 / 165 | 200 / 259 |
| Résumé « Bio à acquitter » | 31 / 55 | 71 / 78 |
| Compteurs du tableau de bord | 774 / 936 | 890 / 971 |
| Liste des dossiers | 977 | 965 |

Coût assumé : une lecture SQL fixe de plus par page (33 au lieu de 32). Une première forme, juste mais recopiée trois fois par
requête, portait « Pour moi » en retard à 2,3 s (compilation JIT de PostgreSQL) : corrigée, consignée dans `conventions/csharp.md`.

**Suites** — api-mail, après synchronisation avec `develop` : intégration 1 819 (+ 18 ignorés), application 5 196 (+ 1), api 1 562,
infrastructure 773, domaine 432, 0 échec au total. En lots parallèles, `HtmlBodySanitizerAllowlistTests…IsReadInLinearTime` (temps
mesuré) a rougi deux fois sous la charge ; la suite `application` rejouée seule est verte. Mobile 2 615 ; weda2 : build et suite
complète verts. Build api-mail : 0 erreur, 0 avertissement.

**Prévention (règle d'or)** — `conventions/csharp.md` : `regle-sql-reemployee-se-charge-une-fois` et
`regle-de-reclamation-ecrite-une-fois` ; `conventions/e2e.md` : trou du filet E2E-BIO-012 ; test de parité A à J.

### Reprise 1 après /review

`Serena : non utilisé (3 fichiers déjà lus en entier), repli git grep`. `frontend-design : sans objet (aucun gabarit ni libellé touché)`.

- **B1** — le détail gardé en cache figeait « tu ». L'état est relu à chaque lecture servie depuis le cache
  (`IMailRepository.RefreshBiologyAckSilenceAsync`, même règle `BiologyAckClaims`), donc aucun geste sur l'autre message ne peut
  être oublié. Coût : une requête, seulement si le message porte un document. Test `TheCachedDetailOfACopy_FollowsItsOriginal`
  (contenu réellement gardé, copie jamais évincée), **vu rouge** sur le code d'avant : « Expected: False, Actual: True ».
- **B2** — `DuplicateOfId` désigne aussi la nouvelle version d'une ancienne arrivée après elle. Même `SetId` et autre `Version` :
  la cible vaut version suivante (en place, elle suffit, signalée ou non), et deux anciennes versions ne sont plus des copies
  sœurs. Tests par la vraie réception, versions dans le désordre : `AnOldVersionReceivedAfterItsCorrection_ClaimsNothing`
  (v2 sans anomalie puis v1) et `TwoOldVersionsReceivedAfterTheLatest_AreNotCopiesOfEachOther` (v3, v1, v2), **vus rouges** sur
  le code d'avant (1 au lieu de 0 ; une seule des deux réclamait).
- **S1** — « en retard » entre dans le test de parité (`to-handle/page` et `pending-mail-uids/page`, `overdue=true`), cas A à J ;
  les messages arrivent il y a vingt jours.
- **S2** — l'anneau dit « Rien à acquitter » avant « Antérieur au suivi », comme le panneau, sur les deux clients. Un test par
  client, vu rouge.
- **S3** — `GetKeysByMessageIdsAsync`, seule lecture qui ne se sert pas de la règle, ne charge plus les comptes rendus tus.
- **S4** — commentaire : « la première enregistrée », l'identifiant (UUID v7) suit l'ordre de création.

**Mutation de la règle réécrite** : 8 mutants, tous tués, dont « version arrivée après » (1 rouge) et « versions prises pour des
copies sœurs » (1 rouge). **Mesure** rejouée : résumé « Bio à acquitter » 76 ms (71 avant la reprise), compteurs du tableau de
bord 891 (890), page « en retard » 825 (860), page par étiquette 185 (200). « À traiter » 477, puis **319** à la seconde
série sur poste au repos (288 avant la reprise) ; « Pour moi », qui n'emploie pas la règle, 114 puis 102 (51 avant) : bruit du poste.

**Rouge propre à « en retard »** : page « À traiter en retard » privée de la règle, 5 rouges sur sa propre assertion (A, B, F, G, H).
Page « Bio en retard » : la même mutation survit, car la route croise ce résultat avec la file « à acquitter », déjà vue rouge ;
elle ne peut donc rien ajouter à cette file.

**Limite** : la règle suit un seul lien. v3, v1, v2 reçues dans cet ordre puis v3 à la Corbeille : v1 et v2 réclament toutes deux.
L'erreur va vers une réclamation de trop, jamais vers un résultat muet (R2).

**Prévention** — `conventions/csharp.md` : `compteur-en-cache-chaque-geste` (3e occurrence, consigne du champ qui dépend d'un autre
message) et `regle-de-reclamation-ecrite-une-fois` (`DuplicateOfId` ne veut pas dire « copie »).

**Suites** — api-mail : intégration 1 822 (+ 18 ignorés), application 5 196 (+ 1), api 1 562, infrastructure 773, domaine 432, 0 échec
retenu. `…IsReadInLinearTime` (temps mesuré) a encore rougi en lots parallèles ; la suite `application` rejouée seule est verte.
Mobile 2 616 ; weda2 : build et suite complète verts. Build api-mail : 0 avertissement.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer`, sur api-mail `2d6f852a`, client-mobile `888f0e47`, client-angular `f958be6c`, dtos-mss `b26481d2`.
`Serena : utilisé (5 recherches, api-mail)`, repli git grep pour client-angular.
`contract_impact.py check` : api-mcp, client-mobile, client-angular, aucun impact.

#### À corriger par la reprise

- **B1** ❌ — Le contenu d'un message en cache (Redis) fige `IsBiologyAckSilenced`. L'original mis à la Corbeille, la copie rouverte
  dans les cinq minutes dit encore « rien à acquitter », sans bouton, alors que sa ligne réclame et que « Traité » est refusé.
  Recalculer l'état à la lecture ; test d'intégration avec le contenu réellement en cache, vu rouge.
- **B2** ❌ — Une version antérieure reçue **après** la nouvelle porte `DuplicateOfId`, pas `SupersededByDocumentId` : elle est jugée
  comme une copie. R5 violée (v2 sans anomalie, puis v1 : la v1 réclame) et R2 violée (v1 et v2 traitées en copies sœurs sous v3).
  Tests par la vraie réception, versions dans le désordre, vus rouges.
- S1 ⚠️ — « En retard » absent du test de parité.
- S2 ⚠️ — Copie antérieure au suivi **et** tue : l'anneau et le panneau ne disent pas la même chose, sur les deux clients.
- S3 ⚠️ — `MailHandlingRepository.QueriesAsync` charge les comptes rendus tus même quand la lecture ne s'en sert pas.
- S4 ⚠️ — « La plus ancienne » copie sœur est celle au plus petit identifiant (UUID v7) : le dire en commentaire.

#### Arbitrage humain

- **Original non résolu rangé hors de la Réception** (Archives, Indésirables), copie en Réception. La copie se tait, l'original ne
  réclame que dans son dossier, et la puce, qui ne compte que la Réception, affiche 0. R2 ne cite pas ce cas.
  Recommandation de la forge : garder ainsi, l'original reste réclamé dans son dossier et dans « À traiter ».
- Les trois « choix à relire au merge » du `## Develop log`.

### Passage 2 (revue anticipée) — APPROVED

Relecteur : agent `reviewer`, diff de la reprise d'abord. `Serena : utilisé (5 recherches, api-mail)`, repli git grep pour les clients.
`contract_impact.py check` : api-mcp, client-mobile, client-angular, aucun impact.

`approved at` : api-mail `92d60e72`, client-mobile `cedc031e`, client-angular `5c5ac4c9`, dtos-mss `b26481d2`.

B1, B2, S1 à S4 corrigés et prouvés, aucune récidive, aucun résultat rendu muet par la reprise. Trois suggestions, traitées au
`## Develop log` sans toucher au code : rouge propre à « en retard », limite « un seul lien », seconde mesure de « À traiter ».

| Comportement | Test | Preuve rouge |
|---|---|---|
| « Traité », ligne, puce, avancement, « À traiter », « en retard » (cas A à J) | `ACopyAnOldVersionOrAWithdrawnReport_ClaimsTheSameEverywhere` | oui, site par site |
| Corbeille puis retour | `TrashingTheOriginal_…` | oui |
| Copies sœurs | `TwoCopiesOfATrashedOriginal_…` | oui |
| Autre exemplaire incapable de réclamer | `ACopyOrAnOldVersion_StillClaims_…` | oui |
| Détail servi du cache | `TheCachedDetailOfACopy_FollowsItsOriginal` | oui |
| Ancienne version reçue après la nouvelle | `AnOldVersionReceivedAfterItsCorrection_ClaimsNothing` | oui |
| Deux anciennes versions ne sont pas des copies | `TwoOldVersionsReceivedAfterTheLatest_…` | oui |
| Parcours médecin | E2E-BIO-012, deux clients | oui |

Arbitrage humain : inchangé (passage 1).

### Passage 3 (validation finale) — APPROVED

Aucun commit depuis l'approbation du passage 2, branches à jour de leur branche d'intégration. Build + tests : vert de /develop
réutilisé pour api-mail (`92d60e72`), client-mobile (`cedc031e`) et client-angular (`5c5ac4c9`) ; dtos-mss compilé, 0 erreur.
`contract_impact.py check` : aucun impact pour api-mcp, client-mobile et client-angular. DOD couverte, `/e2e` vert.

## Sonar log

- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 96,8 % (cible 95 %), 0 issue nouvelle, 0 hotspot, 0 correctif nécessaire.
  11 des 13 lignes neuves non couvertes sont les propriétés de `BiologyAckClaims` (`Report`, `Link`) : EF les traduit en SQL, elles
  ne s'exécutent jamais en C#. Les tests d'intégration les prouvent.
- Phase 2 (legacy) : non jouée (optionnelle) ; la dette existante est inchangée.
- Suite complète avec couverture : verte sur `92d60e72`, 7 rapports (9 785 verts, 0 échec, 19 ignorés).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | = |
| New coverage | 99,1 % | 96,8 % | -2,3 (propriétés traduites en SQL) |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | = |

## Mutation log

**Mutation : 52,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `92d60e72` (base `origin/develop`)
- Projets de tests : `mss.mail.infrastructure.tests` (entier), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1112 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailController.cs` | 7 | 5 | 1 | 53,8 % | 3 |
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs` | 7 | 2 | 0 | 77,8 % | 0 |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs` | 11 | 10 | 0 | 52,4 % | 10 |
| `src/Infrastructure/Repositories/MailDb/BiologyAckRepository.cs` | 14 | 3 | 11 | 50,0 % | 1 |
| `src/Infrastructure/Repositories/MailDb/MailAssignmentRepository.cs` | 0 | 0 | 1 | 0,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs` | 0 | 0 | 1 | 0,0 % | 1 |
| `src/Infrastructure/Repositories/MailDb/MailHandlingRepository.cs` | 0 | 0 | 5 | 0,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailPredicates.cs` | 1 | 0 | 0 | 100,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs` | 0 | 0 | 9 | 0,0 % | 3 |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs` | 26 | 13 | 0 | 66,7 % | 2 |

Score nul sur peu de mutants, à lire avec prudence : `src/Infrastructure/Repositories/MailDb/MailAssignmentRepository.cs`, `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs`.

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Application/Services/Repository/IMailRepository.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs` (45), `src/Infrastructure/Repositories/MailDb/BiologyAckRepository.cs` (33), `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs` (3).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.infrastructure.tests`, `mss.mail.api.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Api/Controllers/V1/MailController.cs:776` | Survived | Statement mutation | `await mailRepository.RefreshBiologyAckS…` → `;` |
| `src/Api/Controllers/V1/MailController.cs:776` | Survived | Null coalescing mutation (remove left) | `cached.MedicalDocuments ?? []` → `[]` |
| `src/Api/Controllers/V1/MailController.cs:776` | Survived | Null coalescing mutation (remove right) | `cached.MedicalDocuments ?? []` → `cached.MedicalDocuments` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:93` | Survived | Logical mutation | `…!= null \|\| r.Document.SupersededByDo…` → `…!= null && r.Document.SupersededByDocu…` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:93` | Survived | Equality mutation | `r.Document.DuplicateOfId != null` → `r.Document.DuplicateOfId == null` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:93` | Survived | Equality mutation | `…umentId != null` → `…umentId == null` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:146` | Survived | Logical mutation | `…== d.Id && b.IsFlagged` → `…== d.Id \|\| b.IsFlagged` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:146` | Survived | Equality mutation | `b.MedicalDocumentId == d.Id` → `b.MedicalDocumentId != d.Id` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:148` | Survived | Linq method mutation (OrderByDescending() to OrderBy()) | `….OrderByDescending` → `….OrderBy` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:155` | Survived | Logical mutation | `…ccepted && mailsInPlace.Any(m => m.Id …` → `…ccepted \|\| mailsInPlace.Any(m => m.I…` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:155` | Survived | LogicalNotExpression to un-LogicalNotExpression mutation | `!d.SuppressionAccepted` → `d.SuppressionAccepted` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:155` | Survived | Linq method mutation (Any() to All()) | `mailsInPlace.Any` → `mailsInPlace.All` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckClaims.cs:155` | Survived | Equality mutation | `m.Id == d.MailId` → `m.Id != d.MailId` |
| `src/Infrastructure/Repositories/MailDb/BiologyAckRepository.cs:314` | NoCoverage | Equality mutation | `m.FolderPath == folderPath` → `m.FolderPath != folderPath` |
| `src/Infrastructure/Repositories/MailDb/MailHandlingQueries.cs:174` | NoCoverage | Boolean mutation | `true` → `false` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:1840` | NoCoverage | Equality mutation | `documents.Count == 0` → `documents.Count != 0` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:1842` | NoCoverage | Statement mutation | `return;` → `;` |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs:1856` | NoCoverage | Block removal mutation | `{ document.IsBiologyAckSilenced = silen…` → `{}` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:134` | Survived | Logical mutation | `…!= null && flaggedDocIds.Contains(a.Me…` → `…!= null \|\| flaggedDocIds.Contains(a.…` |
| `src/Infrastructure/Repositories/MailDb/MailRowRepository.cs:134` | Survived | Logical mutation | `… userId && a.MedicalDocumentId != null` → `… userId \|\| a.MedicalDocumentId != nu…` |

Autres survivants (reste des méthodes touchées) : 41.

## Lint log

- client-angular : `mss` et `mss-lib`, base `feature/nova-mss-weda-integration` : 0 erreur, aucun correctif, aucun commit. Sur les
  fichiers de la task, 34 avertissements hérités ; aucun ne vient d'une ligne de la task (`max-lines` de `mail-detail`, déjà dépassé).

## Lint mobile log

- client-mobile : `ng lint` propre sur tout le dépôt, 0 erreur, 0 avertissement, aucun correctif, aucun commit.

## E2E log

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge | 3 min 45 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge | 3 min 42 s |

- Phases : mobile, build 52 s, apphost 35 s, seed 44 s, suite 83 s, parité 0,4 s ; angular, suite 88 s, parité 0,6 s ; démontage 2 s.
- Catalogue : `Api/Mail/e2e/scenarios.yml`, branche de la task.
- Quarantaines : aucune. Divergences ouvertes sur ce périmètre : aucune. Écrans touchés sans spec modifiée : aucun.
- Démontage : complet (ports libres, aucun conteneur e2e résiduel).

Socle + 1 scénario créé : E2E-BIO-012

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-012 | 1 | headless | Un compte rendu reçu deux fois s'acquitte une fois, et l'autre courrier se marque « Traité » | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

Label `awaiting-human-merge`. Ordre de merge :

- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/87
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/458
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/169
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12905

## Timings

*(généré par `tools/timing/report.sh --task task-626 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 58 s | — | — | — | — |
| /develop | ok | 32 min 21 s | 18 (9 min 54 s) | 19 (1 h 10 min) | — | dtos-mss 1B/0T, api-mail 11B/12T, client-mobile 3B/4T, client-angular 3B/3T |
| /review-code | ok | 8 min 06 s | — | — | — | — |
| /sonar | ok | 23 min 50 s | 1 (1 min 09 s) | 7 (47 min 55 s) | 2 (1 min 29 s) | 1 itération(s), api-mail 1B/7T |
| /mutation | ok | 18 min 39 s | — | — | — | mutation ×1 (18 min 33 s) |
| /lint-angular | ok | 1 min 13 s | — | — | — | — |
| /lint-mobile | ok | 31 s | — | — | — | — |
| /e2e | ok | 9 min 44 s | — | — | — | e2e ×2 (3 min 46 s) |
| /review | ok | 1 min 26 s | 1 (5.3 s) | — | — | dtos-mss 1B/0T |
| /tech-writer | skipped | 0.1 s | — | — | — | aucun EPIC lié |
| **Total cycle** | | **1 h 36 min** | **20 (11 min 10 s)** | **26 (1 h 58 min)** | **2 (1 min 29 s)** | |

Autres commandes mesurées : lint ×2 (1 min 10 s), nuget-wait ×1 (23 s), restore ×1 (9.6 s)
