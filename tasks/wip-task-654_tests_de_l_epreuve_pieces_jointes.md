# task-654 — Tests de l'épreuve « pièces jointes et lecture MIME »

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), api-mail `e81b534d` : `rapport.md`, `mutants.md`, `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

Deux comptes rendus qui portent le même nom sont bien listés tous les deux, et chacun s'ouvre avec son contenu. C'est le cas
aujourd'hui. Mais si une modification future en faisait disparaître un, aucun test ne l'arrêterait. Cette task pose ces tests. Rien ne
change à l'écran.

## Objectif

Intégrer les 4 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 165 mutants
vus sur 238 (69,3 %), tests unitaires seuls.

IS = `ImapService.cs`, OMS = `OutgoingMailService.cs`, MC = `MailController.cs`, SI = `ServiceImplementation.cs`.

## Partie A — Tests verts à intégrer (4 méthodes, d'intégration)

`PiecesJointesTestsVerts.cs.txt`, dans `tests/mss.mail.integration.tests/` :

| Test publié | Défaut |
|---|---|
| `R1_DeuxPiecesDeMemeNom_SontListeesToutesLesDeux` | R1, `EmailAddressHelper.cs:109` : une des deux homonymes disparaît |
| `R5_LExportPdf_CiteChaquePieceJointe` | R5, `MailExportService.cs:127` : le PDF s'arrête à trois noms |
| `S5_UnHprimPlaceDansLeCorps_SeTelecharge` | S5, IS:3813 : le résultat de laboratoire est listé mais ne s'ouvre pas |
| `S7_OuvrirLaSecondeHomonyme_NeChangePasLaPremiere` | S7, IS:3824 : la première rend ensuite le contenu de la seconde |

Le test R5 relit le PDF : il demande **`PdfPig`** au projet d'intégration. Le paquet est déjà utilisé par
`mss.mail.application.tests` : même version, déjà gérée au niveau de la solution.

## Partie B — Assertions à ajouter (4 défauts)

| # | Site | Comportement attendu, que le test affirme |
|---|---|---|
| 1 | OMS:176 | une référence de pièce sans dossier, ou sans numéro de message, est refusée avec un motif (400), rien ne part |
| 2 | MC:1042 et 1045 | le ZIP sort en « pièce jointe », avec son nom |
| 3 | IS:3812 (ordre inversé) | une pièce jointe et une partie du corps de même nom : la pièce jointe est servie d'abord |
| 4 | OMS:207 | une pièce transférée garde son type |

## Partie C — À rejouer contre l'intégration, test seulement si rien ne les voit

MC:830 ; SI:190 (trois mutants) ; IS:3730, 3802, 3803 et 3813. Chacun reçoit un verdict : vu par un test cité, ou test ajouté.

**Déjà vus, rien à écrire** : S2, S3, S4, S6, S8 et S10. Rien non plus pour ceux classés équivalents ou sans intérêt.

## Points de vigilance

- **task-647 et task-652 changent ce code.** Aucun test ajouté ici ne doit affirmer un comportement qu'elles corrigent : fichier du
  corps non listé, pièce sans nom, message joint, pièce vide ou ZIP incomplet. EAH:111 et IS:3690 partent avec task-652.
- Si l'une d'elles est mergée avant, rejouer chaque défaut sur le nouveau code.
- Les tests rouges publiés utilisent les aides du fichier vert. Si task-647 les a déjà intégrées, les reprendre sans copie.
- Le nettoyage d'un grand corps HTML dépasse sa limite de temps quand plusieurs lots tournent : ce n'est pas un défaut de cette task.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`, plus la référence à `PdfPig` dans le projet d'intégration.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans `src/`, le
   test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les mutations exactes sont
   dans `mutation.json`.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Si un test d'intégration voit déjà le défaut, ne rien
   écrire et citer ce test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas et ne s'ajuste pas au défaut : il est
   signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation. Un mutant dont le
   code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom en anglais `Méthode_Contexte_Résultat`, sans identifiant de campagne (`R1_`, `S5_`, `AjoutReglages_`),
   espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test existant peut être renforcé plutôt que doublé. Le nombre de tests est une prévision ; la liste des **défauts à couvrir** est
   ferme.

## Hors périmètre

- **Les tests rouges** (`PiecesJointesTestsRouges.cs.txt`) : ceux de E1, E2 et E8 partent avec task-647, ceux de E3, E4, E6 et E7 avec
  task-652. Les autres constats sont au registre ou non retenus.
- **Le générateur** : task-645.
- **Aucun code de production** : rien ne change sous `src/`.

## Definition of Done

- [ ] Partie A : les 4 tests verts sont intégrés, chacun rejoué sur son défaut (R1, R5, S5, S7)
- [ ] Partie B : les 4 lignes sont couvertes
- [ ] Partie C : les 8 mutants ont chacun un verdict
- [ ] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [ ] La PR porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y compris ceux « déjà vus
      par {test} » ou « sans objet »
- [ ] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`, projet de tests compris
- [ ] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [ ] Build sans erreur, et suites entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [ ] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [ ] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail`, Docker démarré :

1. `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR) : vert.
2. Dans `MailExportService.cs`, limiter la liste des pièces du PDF à trois, relancer le test de l'export : il échoue. Restaurer.
3. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin
- **Vague Ségur** : hors Ségur — qualité interne
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change
- **INS** : non applicable — patients et messages synthétiques seulement
- **Authentification PS** : non applicable — identités fictives du banc
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test
- **Interop CI-SIS** : non applicable — aucun échange réel
- **Tracé PGSSI-S** : inchangé
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR
