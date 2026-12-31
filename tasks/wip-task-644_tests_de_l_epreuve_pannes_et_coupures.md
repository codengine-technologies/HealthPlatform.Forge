# task-644 — Tests de l'épreuve « pannes et coupures »

**Repos**: api-mail
**Couloir**: forge-5
**Dependencies**: aucune
**Type**: chore
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31 : une épreuve doit produire les tests manquants, et ces tests entrent dans api-mail.
> **Source** : `Docs/audits/epreuves/2026-12-31-pannes-coupures/` (commit `11deea6a`, api-mail `e81b534d`) : `rapport.md`, `mutants.md`,
> `mutation.json`. Un seul dépôt : aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

La messagerie coupe pendant que vous supprimez un message ou juste après un envoi. L'application doit dire que c'est une panne,
réessayer la copie dans « Envoyés », et noter au journal ce qui s'est vraiment passé. Une partie de ces points n'est gardée par aucun
test. Cette task les ajoute. Rien ne change à l'écran.

## Objectif

Intégrer les 7 tests verts de l'épreuve et couvrir les défauts que `mutants.md` juge dignes d'un test. Score de départ : 238
mutants vus sur 310 (76,8 %), tests unitaires seuls. 27 méritent un test : 8 sont couverts par les tests publiés, **19 restent**.

## Partie A — Tests verts à intégrer (7 méthodes, unitaires)

`PannesTestsVerts.cs.txt`, projet `tests/mss.mail.application.tests` :

| Test publié | Défaut (`src/Application/Services/Implementation/`) |
|---|---|
| `Supprimer_MessagerieInjoignable_ResteUneIndisponibilite` | S1, `ImapService.cs:3888` |
| `Supprimer_MessageDejaParti_NeVidePasLesAutresMessagesMarques` | S2, `ImapService.cs:4028` |
| `Supprimer_OublieLesListesDesDeuxDossiers` | S3, `ImapService.cs:4041` et `4042`, **chacun seul** |
| `SupprimerUnDossier_OublieLArbreDesDossiers` | S4, `ImapFolderService.cs:562` |
| `CopieEnvoyes_LesReprisesSontEspacees` | S5, `SentArchiveService.cs:89` |
| `Supprimer_TraceUneReussite` | S6, `ImapService.cs:4049` |
| `Supprimer_MessageDejaParti_OublieLArbreDesDossiers` | S7, `ImapService.cs:4027` |

S2 et S3 sont déjà vus par des tests d'`api.tests` : ils entrent quand même, comme garde directe. Ces sept tests n'ont **pas**
besoin d'`harnais.diff.txt` ni de `Coupure.cs.txt`, qui servent au générateur et arrivent avec task-645.

## Partie B — Tests à écrire, par priorité (8 prévus, 2 renforcés)

| # | Site | Comportement attendu, que le test affirme | Tests |
|---|---|---|---|
| 1 | `SentArchiveService.cs:95` (2 mutants) | une copie « Envoyés » abandonnée est comptée une fois, sous le nom `failed` | 1 |
| 2 | `SentArchiveService.cs:71` (2) | une copie réussie du premier coup est comptée `success` ; après une reprise, `retried` | 1 (2 cas) |
| 3 | `SentArchiveService.cs:79` (3), `83` | la première reprise attend le **premier** délai, la seconde le second, et rien n'attend après le dernier essai | renforcer S5 |
| 4 | `SmtpService.cs:154` (3) | la trace d'un envoi en échec garde ses destinataires ; sans liste de destinataires, la trace est écrite quand même | 1 (2 cas) |
| 5 | `ImapService.cs:4055` (2), `4096`, `4098` | la trace d'une mise à la corbeille garde les destinataires et dit la commande réelle : MOVE, ou copie de repli si le serveur refuse MOVE | renforcer S6 (2 cas) |
| 6 | `ImapFolderService.cs:709` | la trace d'un déplacement en échec dit d'où vers où | 1 |
| 7 | `ImapFolderService.cs:357` | un nom de dossier avec un caractère de contrôle ou « / » est refusé, et rien n'est envoyé au serveur | 1 (2 cas) |
| 8 | `ImapFolderService.cs:725` | sans UIDPLUS, si le serveur nomme les messages déplacés, seuls ceux-là sont comptés déplacés | 1 |
| 9 | `ImapFolderService.cs:724` | sans liste rendue par le serveur, la réponse contient une liste vide, pas « rien » | 1 |
| 10 | parcours assemblé des lignes 4 et 5 | par la vraie route, sur un envoi en échec et sur une mise à la corbeille, le journal porte les destinataires et la personne réelle. Règle 3 d'abord : si un test d'intégration l'affirme déjà, le citer | 1 |

**Rien à écrire** pour les 45 mutants classés équivalents ou sans intérêt. Parmi eux, `ImapService.cs:4093` et `4110` sont
du code mort présumé : à signaler dans la PR, **pas** à retirer ici.

## Points de vigilance

- **Tests de durée** (S5) : une VM chargée est lente. Des délais courts, une borne basse stricte et une borne haute large ;
  pour distinguer les deux délais, les choisir très différents plutôt que de serrer la borne.
- **Vérifier que chaque défaut est bien posé.** S7 touche les mêmes lignes que S2 et avait manqué dans un tir groupé.
- **Un test instable peut « garder » un défaut à tort** : `LockImapClientAsync_WhenCancelledAsTheLockIsGranted_ReleasesItAndThrows`
  a rougi une fois sur le code intact. Son rouge ne prouve rien.
- La fermeture qui efface (`CloseAsync(true)`) est interdite partout par un test d'architecture d'`api.tests`.
- E15 et E16 (copie « Envoyés » absente ou en double) sont des questions ouvertes : les tests 1 à 3 affirment le comptage et
  l'espacement actuels, pas le nombre d'essais.
- La suite d'intégration entière dure environ 46 min : la jouer une fois, à la fin.

## Règles

1. **Seuls des tests changent**, sous `Api/Mail/tests/`.
2. **Chaque test ajouté passe sur le code actuel et a été vu rouge sur son défaut** : le mutant ou le sabotage est remis dans
   `src/`, le test échoue **à l'assertion attendue** (pas à la compilation ni au montage), puis `src/` est restauré. Les
   mutations exactes (avant, après) sont dans `mutation.json`. Pour les tests unitaires, une passe Stryker ciblée sur les
   lignes et les classes de tests liées vaut preuve, si elle nomme le mutant comme tué.
3. **Vérifier l'intégration d'abord.** Stryker n'a joué que les tests unitaires. Avant d'écrire un test pour un mutant d'une
   requête en base, le rejouer contre les tests d'intégration proches. S'il y est déjà vu, ne rien écrire et citer le test.
4. **Un test qui échoue sur le code actuel est un constat, pas un test vert.** Il ne s'intègre pas, ne se contourne pas et ne
   s'ajuste pas au défaut : il est signalé dans la PR et au `## Develop log`.
5. **Les numéros de ligne valent pour api-mail `e81b534d`.** Si `develop` a avancé, retrouver le code par la mutation, pas par
   la ligne. Un mutant dont le code a disparu est dit « sans objet ».
6. **Conventions du dépôt** : nom de test en anglais `Méthode_Contexte_Résultat`, pas de `S3`, `Ajout_` ni `Ajoute_` dans les
   noms, espace de noms du projet (pas `Epreuves`), `conventions/csharp.md` lu avant d'écrire.
7. Un test peut couvrir plusieurs mutants, et un test existant peut être renforcé plutôt que doublé. Le nombre de tests
   ci-dessous est une prévision ; la liste des **défauts à couvrir**, elle, est ferme.

## Hors périmètre

- **Les tests rouges** (`PannesTestsRouges.cs.txt`) ne s'intègrent pas ici : ils partent avec la task corrective de leur constat. Le
  seul publié, `TemoinPieceJointe`, prouve l'observation hors règles du rapport.
- **Les constats E1 à E16 et leurs correctifs** ne sont pas dans cette task. L'humain choisit ceux qui deviennent des tasks.
- **Le générateur** (tirages au hasard) n'entre pas dans la suite ordinaire : task-645 l'intègre comme suite à part.
- **Aucun code de production** : rien ne change sous `src/`, même pour rendre un test plus simple à écrire.

## Definition of Done

- [ ] Partie A : les 7 tests verts sont intégrés, chacun rejoué sur son défaut (S1 à S7)
- [ ] Partie B : les 10 lignes sont couvertes ; les 19 mutants restants ont chacun un verdict
- [ ] Les tests de durée passent dix fois de suite, suite `application` entière en parallèle
- [ ] Chaque test ajouté ou renforcé est vert sur le code actuel **et** vu rouge sur son défaut *(règle 2)*
- [ ] La PR api-mail porte un tableau **défaut → test → preuve rouge** (assertion échouée), une ligne par défaut listé, y
      compris ceux « déjà vus par {test} » ou « sans objet »
- [ ] `git diff --stat origin/develop` ne montre que des fichiers sous `tests/`
- [ ] Aucun test rouge de la campagne n'est intégré, aucun `Skip` n'est ajouté
- [ ] Build sans erreur, et suites existantes entières vertes : `domain`, `application`, `infrastructure`, `api` et `integration`
- [ ] Les tests ajoutés passent trois fois de suite, sans dépendre de l'ordre ni des données d'un autre test
- [ ] Aucune donnée de santé réelle, aucune adresse réelle dans les tests, les journaux ou la PR

## Manual Test Plan

Aucun écran à tester. Depuis `Api/Mail` :

1. `dotnet test tests/mss.mail.application.tests` : vert.
2. Dans `SentArchiveService.cs`, ligne 95, retirer le comptage de l'abandon, relancer le test B1 : il échoue. Restaurer.
3. Dans `ImapService.cs`, ligne 4049, remplacer `true` par `false`, relancer le test S6 : il échoue. Restaurer.
4. Lire dans la PR le tableau défaut → test → preuve, et le diff : rien hors de `tests/`.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — des tests vérifient que la trace d'un envoi, d'un déplacement ou d'une mise à la corbeille dit vrai.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.
