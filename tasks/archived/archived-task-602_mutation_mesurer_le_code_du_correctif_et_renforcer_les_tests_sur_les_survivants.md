# todo-task-602 — Mutation : mesurer le code du correctif

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : l'outil `Tools/mutation/` et ses tests, `Tools/mutation/README.md`,
`agents/mutation.md`, `.claude/commands/mutation.md`, `CLAUDE.md`)*
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Epic**: aucun

> **Recentrée le 2026-12-25 (décision humaine) sur la seule fiabilisation de la mesure.** La fiche prévoyait aussi une passe
> automatique qui ajoute les tests manquants (demandes humaines des 2026-12-23 et 2026-12-24). Cette passe est
> **reportée, pas abandonnée** : elle se décidera sur les chiffres d'une mesure qui marche (règle 9). Sa conception complète
> reste lisible dans l'historique : `git show 18d8d264:tasks/todo-task-602_mutation_mesurer_le_code_du_correctif_et_renforcer_les_tests_sur_les_survivants.md`.
> Le titre du fichier garde l'ancien libellé : il ne change jamais après la création.
>
> Les tests manquants du **code existant** relèvent de `/epreuve` (task-608 supprimée le 2026-12-25).
>
> **Exécution** : task du plan de contrôle, **faite à la main sur le poste**, jamais par `/pilote`. Les rejeux de mesure
> se font sur une VM libre, en SSH, hors `/pilote`. L'humain relit le diff avant le push sur `develop` (règle d'or 7).

## Ce qui est établi (journaux de mutation du 2026-12-22 au 2026-12-25)

- **Aucun fichier d'`Application` n'a jamais eu de score.** Sur les 9 tasks api-mail passées par Stryker depuis task-592 :

  | Task | Couloir | Résultat | Fichiers du correctif non mutés |
  |---|---|---|---|
  | task-588 | forge-3 | aucun score (borne atteinte avant tout résultat) | tous |
  | task-594 | forge-3 | aucun score (idem) | `AuditService.cs`, `MailboxManagementService.cs` |
  | task-595 | forge-1 | 23,9 %, partiel | `MailHandlingService.cs` |
  | task-597 | forge-2 | 63,0 %, partiel | `BulkMailActionService.cs`, `ImapFolderService.cs`, `MailHandlingService.cs`, `MoveOutcome.cs` et 2 interfaces |
  | task-600 | forge-5 | 82,8 %, partiel | `ImapService.cs`, `MailExportService.cs`, `MailServerOutage.cs` |
  | task-606 | forge-2 | aucun score (idem) | `ImapConnectionService.cs`, `ImapService.cs`, `OutgoingMailService.cs` |
  | task-610 | forge-3 | **83,2 %, complet, 107 s** | aucun (`Domain` seul) |
  | task-611 | forge-1 | aucun score (idem) | `HprimReader.cs`, `MailProcessingMetrics.cs` |
  | task-612 | forge-3 | 66,7 %, partiel | tous les fichiers d'`Application`, de `Domain` et d'`Infrastructure` (14) |

  Huit runs sur neuf s'arrêtent à la borne de 20 min, soit environ 2 h 40 de VM. Les quatre scores partiels ne portent que
  sur des contrôleurs d'`Api`.
- **L'ordre des projets est mauvais, mais ce n'est pas la cause principale.** `Tools/mutation/mutation.py` suit l'ordre du
  diff, donc alphabétique : `src/Api/` passe d'abord et prend 6 à 7 min 30. Mais seul dans la borne (task-588, 594, 606,
  611), `Application` n'aboutit pas non plus.
- **La cause principale est la capture de couverture.** Journal Stryker de task-594 : 21 749 mutants créés pour
  `mss.mail.application`, puis la capture des 5 002 tests, un par un (mode `CoverageBasedTest`, runner `mtp`), n'a pas fini à
  20 min. Aucun mutant n'a été joué. L'exécution, elle, est rapide (task-597 : 420 mutants en 51 s).
- **La borne a été calibrée sur le poste, les runs tournent sur les VM.** Une suite api-mail y est environ 3,4 fois plus
  lente (mesure du banc ESXi). Sur le poste : 238 à 256 s pour 3 fichiers (2026-12-22), et 5 min 33 pour les méthodes de
  6 fichiers dans `/epreuve` (campagne du 2026-12-24). À ce rapport, le second cas prendrait environ
  19 min sur une VM : estimation, à mesurer.
- **Un fichier hors périmètre s'affiche** : `src/Api/DependencyInjection.cs` figure dans la table de task-595, 597, 600 et
  612 alors que ces tasks ne le modifient pas. Son seul mutant non `Ignored` est en `CompileError`, que `parse_report` ne
  retire pas.
- **Des mutants disparaissent sans trace** : quand une mutation ne compile pas, Stryker (« Safe Mode ») retire toutes
  celles de la méthode. Exemple : `AppendNodeText` de `MailExportService.cs`. Le log ne le dit pas.
- **Les listes et champs statiques donnent de faux survivants** (essais du 2026-12-24) : le mutant ne s'active plus après
  l'initialisation, et le verdict change d'une mesure à l'autre.
- **Un seul projet de tests ne dit pas tout** (mêmes essais) : `MailThreadHandlingRule` sort à 0 % avec `domain.tests`
  seul, alors qu'`application.tests` la couvre. Sur `Domain`, le score passe de 82,4 % à 86,7 % avec les quatre projets de
  tests unitaires.
- **Les scores des contrôleurs sont faussés vers le bas** : les tests d'intégration sont hors de la mutation, or la règle 1b
  fait prouver un contrôleur par eux.

## Objectif

Sur une VM, dans la borne, les fichiers d'`Application`, de `Domain` et d'`Infrastructure` modifiés par une task ont un
score, et ce score ne porte que sur eux. L'humain voit au merge ce que les tests unitaires vérifient du code du correctif.

L'étape reste un **indicateur, jamais bloquant**. Elle n'ajoute aucun test.

## Règles

1. **Le code métier d'abord, le moins cher en tête.** Les projets sont mutés dans l'ordre `Domain`, `Application`,
   `Infrastructure`, puis `Api`. `Domain` a été mesuré en 107 s sur une VM (task-610) ; derrière `Application`, il
   risquerait de n'être jamais mesuré. Quand la borne tombe, les contrôleurs restent non mutés en premier.
2. **Plus de coût fixe qui vide la borne.** La capture de couverture d'un projet ne doit plus consommer la borne avant le
   premier mutant. Le moyen est choisi et justifié par une mesure **sur une VM**. Pistes :
   - **à mesurer en premier** : la capture en un seul passage (`coverage-analysis: all`), si le runner `mtp` la respecte.
     Tous les tests restent joués ;
   - ne muter que les lignes modifiées (portions de fichier de `--mutate`, déjà fait par `epreuve.py mutation`). Réduit
     l'exécution, pas la capture ; le score porte alors sur ces lignes, et le log le dit ;
   - ne jouer que les classes de tests associées au fichier muté (`MailExportService.cs` → `MailExportServiceTests*`).
     Limite : un mutant tué par un test rangé ailleurs passe pour survivant, et le log le dit.
3. **Une borne fixée sur une VM**, pas sur le poste. Elle reste à 20 min si les règles 1 et 2 suffisent ; sinon, une autre
   valeur est proposée à l'humain, chiffres à l'appui.
4. **La table ne liste que le périmètre.** Seuls les fichiers du diff de la task apparaissent dans le `## Mutation log`. Un
   fichier dont les seuls mutants sont en `CompileError` ou `Ignored` n'a pas de ligne de score.
5. **Les mutants statiques sortent du score.** Ils sont comptés à part dans le log, jamais listés comme survivants.
   Stryker les marque par `"static": true` dans son rapport JSON ; les jeux de `fixtures/` ont perdu ce champ. Vérifier que ce
   marquage couvre bien les faux survivants des essais, et qu'il subsiste avec le mode de capture retenu (règle 2).
6. **Un survivant n'est pas annoncé plus fort qu'il n'est prouvé.** Le log dit « non vu par {projets de tests joués} »,
   jamais « aucun test ». Rejouer les fichiers de `Domain` contre `application.tests` n'est retenu que si la mesure
   sur VM montre que cela tient dans la borne.
7. **Les limites restent écrites.** Le log dit toujours que les tests d'intégration ne sont pas joués, et si le projet de
   tests entier ou une partie a été joué. Il porte aussi, **même en cas d'échec**, le SHA muté, et par fichier le nombre de
   mutants non compilables.

> **Point d'arrêt.** Si les rejeux de task-594 et task-600 ne donnent pas de score aux fichiers d'`Application`, ne pas
> pousser : montrer les mesures à l'humain et lui proposer de **retirer** `/mutation` de la chaîne (règle d'or 6).

### Mesure et décision

8. **Mesure (règle d'or 5)** : part des tasks api-mail dont les fichiers du correctif ont un score, durée de l'étape, et
   nombre de survivants sur lignes modifiées par task. Avant : 1 task sur 9, 20 min pour huit d'entre elles.
9. **Décision après 10 tasks** api-mail passées par la nouvelle version. La forge propose à l'humain, chiffres à l'appui, de
   garder l'étape telle quelle, d'ajouter la passe de renfort automatique, ou de retirer l'étape. Ce bilan remplace celui
   de la règle 12 de task-592. Pour juger la passe de renfort, relire les survivants sur lignes modifiées de ces tasks et
   compter ceux qui sont de vrais tests manquants (repère : 6 utiles pour 81 sur `Domain`, essais du 2026-12-24). Si elle
   est retenue, partir de `epreuve.py filet`, qui rejoue déjà un défaut contre les tests, intégration comprise.

## Definition of Done

- [x] `Tools/mutation/` mute les projets dans l'ordre `Domain`, `Application`, `Infrastructure`, `Api` *(règle 1)*
- [x] Le coût fixe de capture ne vide plus la borne. Le moyen retenu est décrit dans le README de l'outil, avec les mesures
      sur VM qui le justifient, pistes écartées comprises *(règles 2, 3)*
- [x] Tests unitaires de l'outil, qui passent. **Vus rouges** sur le code d'avant :
  - un diff `Api` + `Application` + `Domain` mute `Domain`, puis `Application`, puis `Api` *(règle 1)* ;
  - un fichier hors périmètre présent dans le rapport JSON n'apparaît pas dans la table *(règle 4)* ;
  - un mutant statique non détecté n'est ni dans le score ni dans les survivants, et il est compté à part *(règle 5)* ;
  - le SHA muté est présent dans le log d'un run en échec *(règle 7)* ;
  - le nombre de mutants non compilables est donné par fichier *(règle 7)*.

  Jeux de test tirés de rapports Stryker réels, versionnés sans code applicatif, comme les autres.
- [x] Le log nomme les projets de tests joués et n'écrit nulle part « aucun test » *(règle 6)*
- [x] **Rejeu sur une VM** (SSH, hors `/pilote`) des SHA mutés de task-594 (`0ccdf5c2`, PR 437) et task-600 (`87b4302e`) :
      les fichiers d'`Application` du correctif ont un score dans la borne. Durées et scores au `## Develop log`
      *(règles 2, 3)*
- [x] **Rejeu sur une VM** du SHA muté de task-612 (`1b3ed3a5`), le diff le plus large : `Domain` a un score, et le log
      dit ce qui n'a pas pu être muté *(règles 1, 7)*
- [x] `epreuve.py mutation`, qui réutilise les fonctions de `mutation.py`, marche toujours :
      `python -m unittest Tools/epreuve/test_epreuve.py` passe
- [x] `agents/mutation.md`, `.claude/commands/mutation.md` et la section « Mutation du code nouveau » de `CLAUDE.md` à jour,
      dont le bilan des 10 tasks *(règles 1 à 9)*
- [x] La leçon « borne calibrée sur le poste, runs sur les VM » est écrite dans le README de l'outil *(règle d'or 1)*
- [x] **Différé (après le push)** : une task api-mail réelle passe par la nouvelle version sur une VM, et ses fichiers
      d'`Application` ont un score. Task-620, forge-1, 2026-12-26 : `PatientService.cs` 75,0 %, 511 s. Le même run a montré un
      faux 0 % sur `Infrastructure`, corrigé le 2026-12-27 (voir « Suite » du `## Develop log`)
- [x] Règle d'or 7 (accord de l'humain le 2026-12-26) : l'humain relit le diff du plan de contrôle avant le push sur `develop`

## Manual Test Plan

- Depuis la racine du plan de contrôle : `python -m unittest Tools/mutation/test_mutation.py`. Tous les tests passent.
- Sur une VM libre (vérifier avec `/status` qu'aucune task n'y est en `wip-` ni `review-`), lancer l'outil sur le SHA muté
  de task-600 (`87b4302e`). Vérifier :
  - `ImapService.cs` et `MailExportService.cs` ont un score ;
  - `DependencyInjection.cs` n'apparaît pas ;
  - le log dit quels tests ont été joués ;
  - la durée tient dans la borne.
- Même chose sur le SHA muté de task-594 (`0ccdf5c2`) : `AuditService.cs` et `MailboxManagementService.cs` ont un score.
- Après le push, lire le `## Mutation log` de la première task api-mail passée sur une VM, et la section Mutation de sa PR.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit ne change.
- **INS** : non applicable. Aucune donnée patient lue ni produite.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Le `## Mutation log` ne porte que des chemins de code, des numéros de ligne, des
  mutateurs et des noms de projets de tests.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Stryker tourne en local sur le couloir, dans une copie jetable sans base de données.
- **AIPD / impact RGPD** : inchangé. Aucune donnée personnelle traitée.

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. Les preuves sont les
  tests de l'outil et les rejeux sur VM.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent pour cette task.
- **Moment du push** : quand aucun couloir n'a de task en `wip-` ni `review-` (`/status`), puisque l'étape `/mutation`
  change. Une session de chat neuve par VM ensuite.

## Branches

- Plan de contrôle seul (`HealthPlatform.Forge`, `develop`) : ni branche ni PR. Aucun dépôt applicatif touché.

## Develop log

Fait à la main sur le poste le 2026-12-26. Rejeux sur VM en SSH, hors `/pilote`.

**Ce qui change**
- Projets mutés dans l'ordre `Domain`, `Application`, `Infrastructure`, `Api`.
- Seules les méthodes touchées par le correctif sont mutées (`git diff -W`, avec un découpage écrit dans l'outil).
- `Application` ne joue que les classes de tests liées aux fichiers mutés. La capture de couverture passe de 5 010 à
  743 tests sur task-600.
- Mutants statiques hors score, mutants non compilables comptés par fichier, fichiers hors périmètre retirés, SHA muté
  écrit même en échec, projets de tests joués nommés (en entier ou en partie).
- Un projet sans score n'efface pas celui des autres ; il est nommé avec sa raison.

**Rejeux de la version finale** (borne de 20 min, tous complets) :

| Task (SHA) | VM | Score | Durée | Fichiers métier du correctif |
|---|---|---|---|---|
| task-594 (`0ccdf5c2`) | forge-6 | 82,1 % | 519 s | `AuditService` 63,6 %, `MailboxManagementService` 86,7 % |
| task-600 (`87b4302e`) | forge-6 | 78,3 % | 812 s | `ImapService` 77,2 %, `MailExportService` 78,6 % |
| task-612 (`1b3ed3a5`) | forge-3 | 71,0 % | 938 s | 9, dont `DocumentAnchor` (`Domain`) 93,8 % ; 5 fichiers dits sans mutant jouable |

Les scores sont ceux du passage précédent (420, 730 et 914 s). Après ces rejeux, seul le texte du log a changé
(suggestions N1 à N4), pas le calcul. Pistes écartées et mesures : `Tools/mutation/README.md`.

**Preuves rouges**
- Tests de la task joués sur l'outil d'avant (`HEAD`) : 11 échecs, 10 erreurs.
- Constats de la première relecture : 9 échecs, 2 erreurs avant correction.
- Suggestions N1 à N3 : 4 échecs avant correction. N4 ne porte que sur l'aide de l'outil.
- Ligne des statiques d'`epreuve.py` retirée : son test échoue.

**Tests** : `Tools/mutation` 66 verts (1 sauté) et `Tools/epreuve` 21 verts, sur le poste et sous Linux (forge-3).

**Défaut ancien corrigé au passage** : deux tests de `LaunchTests` échouaient souvent sous Linux, déjà sur `HEAD`. Le
descendant était bien arrêté, mais lu pendant qu'il était encore « zombie » (environ 1 ms). Vert 8 fois sur 8 ensuite, et
rouge si `launch` n'arrête plus les descendants.

**Suite, 2026-12-27** : task-620, première task réelle, a affiché 7,7 %, avec un faux 0 % sur `Infrastructure`.
- Cause : Stryker réécrivait une projection statique de `MailRepository`, dont la classe ne se chargeait plus. 44 tests sur
  773 échouaient avant tout mutant. L'outil laisse désormais ces champs intacts, dans la copie : 0 échec.
- La garde « faux zéro » comptait les mutants statiques tués, et ces 44 tests en « tuaient » un. Ils n'y comptent plus.
- Preuves : deux tests vus rouges sur l'outil d'avant ; `Tools/mutation` 67 verts (1 sauté), `Tools/epreuve` 21 verts.
- Rejeu sur forge-1 : **53,8 %**, complet, 513 s. Les deux mutants que la chaîne avait rejoués à la main sont maintenant vus.

Serena : sans objet (outil Python du plan de contrôle).

## Code Review Summary

Relecture par l'agent `reviewer`, deux passages le 2026-12-26.

1. **CHANGES REQUESTED** : 2 bloquants, 8 suggestions, tous corrigés.
   - B1 : un faux zéro ou une erreur sur un projet effaçait les scores des autres.
   - B2 : un projet arrêté à la borne était dit joué.
2. **APPROVED** : aucun bloquant, 4 suggestions (N1 à N4), toutes corrigées. Ces dernières corrections n'ont pas été relues
   par l'agent : l'humain les voit dans le diff.

**Amélioration continue** : une borne se calibre sur la machine où tourne l'étape (README de l'outil).

## Timings

*(généré par `tools/timing/report.sh --task task-602 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| /develop | ok | 1 h 05 min | — | — | — | — |
| **Total cycle** | | **1 h 06 min** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Merged

- 2026-12-27, archivée à la demande de l'humain.
- Plan de contrôle seulement (règle 5) : aucune PR, aucun dépôt applicatif, aucune branche ni staging à supprimer. Le code
  est sur `develop` du dépôt `HealthPlatform.Forge`. Dernier correctif : `bbc6d13d` (faux zéro sur `Infrastructure`),
  non relu par l'agent `reviewer`.
- Reste à venir, hors de cette task : le bilan après 10 tasks api-mail (`agents/mutation.md`). task-620 est la première.
