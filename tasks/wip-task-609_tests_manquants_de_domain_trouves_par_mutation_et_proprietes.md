# task-609 — Ajouter à api-mail les tests manquants de `Domain` trouvés par l'essai de mutation

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Epic**: aucun
**Type**: chore

> Demande humaine du 2026-12-24 : rédiger la task « pour ne pas perdre cette analyse ». Rapport complet, code des tests et
> liste des mutants restants : `Docs/audits/tests/essais-2026-12-24/` (plan de contrôle).
>
> **Tests seulement.** Aucun fichier de `src/` ne change.

## Objectif

Six règles de `Domain` peuvent aujourd'hui être cassées sans qu'aucun test unitaire ne rougisse. Deux touchent un risque
critique : l'accès au serveur de messagerie avec le jeton d'un autre professionnel, et la clé qui rattache un acquittement
à son document. Cette task ajoute les sept tests qui les protègent, déjà écrits et éprouvés sur `67267b03`.

## Règles

| Test | Règle protégée |
|---|---|
| `ATokenOfAnotherProfessional_NeverOpensTheMailServer` | Le jeton d'un autre professionnel n'ouvre ni la boîte, ni IMAP (`MailboxCompatibility`) |
| `TheKeyOfADocument_NeverChangesFromOneReleaseToTheNext` | La clé `v1:` d'un document est fixe : valeur calculée hors du code, d'après la forme documentée (`DocumentAnchor`) |
| `TheBoxInCopyAmongOthers_IsForInformation` | « Pour info » aussi quand la boîte est en copie avec d'autres (`SystemTagRule`) |
| `TheParent_IsInReplyTo_EvenWhenReferencesEndOnAnotherMessage` | `In-Reply-To` prime sur `References` (`MailReplySummaries`) |
| `AReplyMovedSinceItWasSent_IsShownWhereItIsToday` | L'emplacement actuel de la réponse prime sur l'archivage (`MailReplySummaries`) |
| `AMessageSentAtTheSameInstant_IsNotAPredecessor` | Un message du même instant n'est pas un précédent (`MailThreadHandlingRule`) |
| `TwoReportsActedAtTheSameInstant_NameTheSameAction_WhateverTheOrder` | Résultat stable quel que soit l'ordre de lecture (`BiologyAckProgressRule`) |

1. Source : `Docs/audits/tests/essais-2026-12-24/EssaiMutationDomainTests.cs.txt`. Chaque test rejoint le fichier de test
   existant de sa règle, avec ses aides et son style. Pas de fichier « Essai » dans api-mail.
2. Si un test échoue sur le code du jour, c'est un défaut : `questions/`, jamais un attendu adapté au code.
3. **Hors périmètre** : le paquet CsCheck et les tests par propriétés (technique encore à l'essai), et le défaut du
   découpage des citations ci-dessous.

## Défaut trouvé, à trancher par l'humain (non corrigé ici)

L'essai par propriétés a montré qu'une ligne écrite par le médecin peut être masquée dans une bulle de conversation, avec
la citation : « Traitement à réduire. / De : 10 mg à 5 mg par jour » s'affiche « Traitement à réduire. ». Le texte reste
accessible en dépliant. Fréquence estimée rare, non comptée. Détail et preuves : rapport, « Défaut trouvé ». Décision
attendue : une task de correction, ou le registre.

## Definition of Done

- [ ] Les sept tests sont dans les fichiers de test de leur règle, sous `tests/mss.mail.domain.tests/`
- [ ] Chaque test est **vu rouge** avec sa mutation appliquée dans une copie jetable, puis vert sur le code réel ; preuve au
      `## Develop log`
- [ ] Nouvelle mesure Stryker 5.2.0 de `Domain` avec `domain.tests` : avant → après consigné (essai : 82,4 % → 84,4 %)
- [ ] Aucun fichier de `src/` ni aucun paquet modifié
- [ ] Build et suite complète d'api-mail verts

## Manual Test Plan

- Dans `Api/Mail`, sur la branche de la task :
  `dotnet test tests/mss.mail.domain.tests/mss.mail.domain.tests.csproj`. Tous les tests passent.
- `git diff --stat origin/develop` ne liste que des fichiers de `tests/`.
- Aucun écran à vérifier : le comportement de l'application ne change pas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Tests unitaires seulement.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable. Aucun comportement ne change.
- **INS** : non applicable. Aucune donnée patient.
- **Authentification PS** : comportement inchangé ; un test protège le refus du jeton d'un autre professionnel.
- **Habilitations** : comportement inchangé (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : non applicable. Aucune trace modifiée.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Données fictives.
- **AIPD / impact RGPD** : inchangé.

## Notes pour la chaîne

- Pas de test d'intégration (règle 1b) ni de scénario e2e : aucun comportement ajouté ou modifié.
- `/mutation` saute : aucun fichier de production modifié. La mesure de la DOD se fait à la main.
