# task-626 — [BUG] Une copie ou une ancienne version d'un compte rendu de biologie reste à acquitter

**Repos**: api-mail, client-mobile, client-angular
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

- [ ] Build et suite complète d'api-mail verts ; build et tests verts des clients touchés.
- [ ] Test d'intégration sur PostgreSQL des cas A à J, vu rouge pour les cas en défaut, preuve par mutation pour les autres.
- [ ] Test d'intégration de bout en bout de la route « Traité » : accepté pour le cas A, refusé (409) pour le cas C, lus dans
      la réponse réelle, vus rouges (règle 1b).
- [ ] Test d'intégration de bout en bout de la liste des messages : `pendingBiologyAcksCount` à 0 pour le cas A et à 1 pour
      le cas C, lus dans la réponse réelle, vus rouges (règle 1b).
- [ ] Test d'intégration du résumé « Bio à acquitter » : le cas C y est compté, vu rouge (règle 1b).
- [ ] Test de parité : même réponse de la puce, de « Traité », de « À traiter », du badge et de l'anneau sur les dix cas.
- [ ] Détail du message, sur les deux clients : aucun bouton « à acquitter » ni anneau ouvert pour un document qui ne
      réclame rien. Tests de composant.
- [ ] Temps des compteurs et de la liste mesurés avant et après sur une boîte d'au moins 10 000 messages, consignés.
- [ ] Aucun acquittement écrit ni attribué par la règle (R6) ; aucune migration de données.
- [ ] Scénario E2E-BIO-012 (ou le premier numéro libre) ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`,
      `angular: requis` : compte rendu reçu deux fois, acquitté une fois, l'autre courrier se marque « Traité ».
- [ ] Trou du filet : scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [ ] Prévention consignée (règle d'or) : le test de parité rougit si un site redéfinit la règle.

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

## Timings

*(généré par `tools/timing/report.sh --task task-626 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 58 s | — | — | — | — |
| **Total cycle** | | **58 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
