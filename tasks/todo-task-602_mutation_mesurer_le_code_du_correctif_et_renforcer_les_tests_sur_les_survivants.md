# todo-task-602 — Mutation : mesurer le code du correctif et renforcer les tests sur les survivants

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : l'outil `Tools/mutation/` et ses tests, les playbooks
`agents/mutation.md`, `agents/develop.md`, `agents/review.md` et leurs commandes `.claude/commands/`, `Tools/mutation/README.md`,
`Tools/timing/README.md`, `CLAUDE.md`)*
**Dependencies**: aucune
**Epic**: aucun

> Demande humaine du 2026-12-23, au bilan des tests de mutation de la journée : « on devrait permettre à la forge
> d'augmenter la couverture de test en fonction des résultats des mutations. Or à ce jour rien n'est fait. » L'humain a
> retenu deux étapes : **fiabiliser la mesure**, puis **une passe de renfort des tests** sur les survivants des lignes
> modifiées. Les campagnes de mutation sur le code existant restent reportées (décision du 2026-12-22) : elles ne
> viennent qu'une fois cette task prouvée sur de vraies tasks.
>
> Cette task avance le « durcir » prévu par la règle 12 de task-592, sans attendre le bilan des 10 tasks : ce bilan
> aurait porté sur une mesure qui ne voit pas le correctif (voir ci-dessous).
>
> **Précisée le 2026-12-24** (demande humaine) : « il faut que le processus soit capable d'ajouter les tests manquants de
> manière automatique, pour une amélioration continue sur les nouveaux développements ». La passe de renfort s'enchaîne
> donc seule après la mesure, sans geste humain. Le code existant relève de `/epreuve` (task-608 supprimée le 2026-12-25). Constats revus le même jour sur les
> journaux Stryker restés sur les VM.
>
> **Exécution** : task du plan de contrôle, **faite à la main sur le poste**, jamais par `/pilote`. Les rejeux de mesure
> se font sur une VM libre, en SSH, hors `/pilote`. L'humain relit le diff avant le push sur `develop` (règle d'or 7).

## Ce qui est établi (journaux de mutation des 2026-12-22 et 2026-12-23)

- **Aucun fichier d'`Application` n'a jamais eu de score.** Sur les 5 tasks api-mail passées par Stryker depuis task-592 :

  | Task | Couloir | Résultat | Fichiers du correctif non mutés |
  |---|---|---|---|
  | task-588 | forge-3 | aucun score (borne atteinte avant tout résultat) | tous |
  | task-594 | forge-3 | aucun score (borne atteinte avant tout résultat) | `AuditService.cs`, `MailboxManagementService.cs` |
  | task-595 | forge-1 | 23,9 %, partiel | `MailHandlingService.cs` |
  | task-597 | forge-2 | 63,0 %, partiel | `BulkMailActionService.cs`, `ImapFolderService.cs`, `MailHandlingService.cs`, `MoveOutcome.cs` et 2 interfaces |
  | task-600 | forge-5 | 82,8 %, partiel | `ImapService.cs`, `MailExportService.cs`, `MailServerOutage.cs` |

  Chaque run s'arrête à la borne de 20 min (1 201 à 1 202 s). Seuls des contrôleurs d'`Api` ont un score.
- **Pourquoi `Api` passe en premier** : `Tools/mutation/mutation.py` regroupe les fichiers par projet dans l'ordre du
  diff, donc alphabétique. `src/Api/` précède `src/Application/` et prend 6 à 7 min 30 des 20 min.
- **L'ordre n'est pas la cause principale.** Seul dans la borne (task-588, task-594), `Application` n'aboutit pas non
  plus : sa capture de couverture, test par test, tourne environ 16 min sans finir. L'exécution des mutants, elle, est
  rapide (task-597 : 420 mutants en 51 s). La règle 2 est donc la clé ; la règle 1 seule ne donnerait aucun score.
- **Pourquoi `Application` ne rend rien** : journal Stryker de task-594, 21 749 mutants créés pour
  `mss.mail.application`, puis la capture de couverture des 5 002 tests (mode `CoverageBasedTest`, runner `mtp`) n'a pas
  fini à 20 min. Aucun mutant n'a été joué.
- **La borne a été calibrée sur le poste, les runs tournent sur les VM.** L'essai du 2026-12-22 (poste, même projet de
  tests, 4 974 tests, 3 fichiers) a pris 238 à 256 s. Les 5 runs réels ont tourné sur forge-1, 2, 3 et 5. Une suite
  api-mail y est environ 3,4 fois plus lente que sur le poste (mesure du banc ESXi).
- **Un fichier hors périmètre s'affiche** : `src/Api/DependencyInjection.cs` figure dans la table de task-595, 597 et
  600 (0 tué, 0 survivant, 0 sans couverture) alors qu'aucune de ces tasks ne le modifie. `parse_report` garde tout
  fichier du rapport JSON qui porte un mutant non `Ignored`. Cause (rapports JSON des VM) : son seul mutant non `Ignored` est en `CompileError`, que
  `parse_report` ne retire pas.
- **Des mutants disparaissent sans trace** : quand une mutation ne compile pas, Stryker (« Safe Mode ») retire toutes
  celles de la méthode. Exemple : `AppendNodeText` de `MailExportService.cs`. Le log ne le dit pas.
- **Les scores des contrôleurs sont faussés vers le bas** : les tests d'intégration sont hors de la mutation, or la
  règle 1b fait prouver un contrôleur par eux. Les 30 mutants « sans couverture » de `MailHandlingController.cs`
  (task-595) sont en partie couverts par des tests d'intégration non joués.
- **Le seul signal de la journée** : task-597, deux survivants sur lignes modifiées de `MailController.cs` (2185 et
  2231) : `await onTidied(...)` → `;`. C'est l'appel qui marque « traité » un message après un déplacement réussi.
  Aucun test unitaire ne le vérifie. À la lecture, deux tests d'intégration
  (`FolderOperationsEndToEndTests`) lisent l'effet : `TidyingAMessageOutOfTheInbox_HandlesIt_AsTidied` (2185) et
  `BulkMovesOutOfTheInbox_HandleTheMessages_AsTidied` (2231). Non prouvé par mutation. Aucune étape de la forge n'avait
  à le trancher.
- **Rien n'agit sur la mesure** : `agents/mutation.md` interdit d'ajouter un test, et ses survivants ne sont pas des
  constats de revue.

## Objectif

Deux choses, dans cet ordre :

1. **La mesure porte sur le code du correctif.** Sur une VM, dans la borne, les fichiers d'`Application`, de `Domain` et
   d'`Infrastructure` modifiés par la task ont un score. La table ne liste que les fichiers du périmètre.
2. **La forge agit sur ce qu'elle mesure.** Après `/mutation`, chaque survivant sur une ligne modifiée reçoit un verdict.
   Quand c'est un test manquant, la forge ajoute le test unitaire qui tue le mutant, avant `/review`. Le
   `## Mutation log` et la PR api-mail disent « survivants sur lignes modifiées : avant → après ».

L'humain voit au merge ce que les tests vérifient du code nouveau, et un trou de test trouvé par la mutation est comblé
dans la task qui l'a créé.

## Règles

### Étape 1 — Fiabiliser la mesure

1. **Le code métier d'abord.** Les projets sont mutés dans l'ordre `Application`, `Domain`, `Infrastructure`, puis
   `Api`. Quand la borne tombe, ce sont les contrôleurs qui restent non mutés, jamais les services.
2. **Plus de coût fixe qui vide la borne.** La capture de couverture des 5 000 tests d'un projet ne doit plus consommer
   la borne avant le premier mutant. `/develop` choisit le moyen et le justifie par une mesure. Pistes à évaluer :
   - **à mesurer en premier** : la capture en un seul passage (`coverage-analysis: all`), si le runner `mtp` la
     respecte. Tous les tests restent joués, donc pas de verdict « couvert ailleurs » ;
   - ne muter que les lignes modifiées (portions de fichier de `--mutate`). Réduit l'exécution, pas la capture ; le
     score porte alors sur ces lignes, et le log le dit ;
   - ne jouer que les classes de tests associées au fichier muté (`MailExportService.cs` → `MailExportServiceTests*`).

   Limite assumée si les tests sont restreints : un mutant tué par un test rangé ailleurs passe pour survivant. La
   passe de renfort (règle 6) le classe alors « couvert ailleurs », avec le nom du test.
3. **Une borne qui tient sur une VM.** La borne est fixée sur une mesure faite **sur une VM**, pas sur le poste. Elle
   peut rester à 20 min si les règles 1 et 2 suffisent. Sinon, `/develop` propose une autre valeur, chiffres à l'appui.
4. **La table ne liste que le périmètre.** Seuls les fichiers du diff de la task apparaissent dans le `## Mutation log`.
   Un fichier du rapport Stryker hors périmètre est ignoré, comme un fichier sans autre mutant que `CompileError`. La cause de l'apparition de `DependencyInjection.cs` est
   écrite dans le README de l'outil.
5. **Les limites restent écrites.** Le `## Mutation log` dit toujours que les tests d'intégration ne sont pas joués, et
   quels tests ont été joués (projet entier ou classes associées). Il porte aussi, **même en cas d'échec**, le SHA muté
   (absent aujourd'hui des logs de task-588 et task-594), et par fichier le nombre de mutants non compilables.

> **Point d'arrêt.** L'étape 2 ne commence que si les rejeux de task-594 et task-600 ont donné un score aux fichiers
> d'`Application`. Sinon, le dire à l'humain avec les mesures.

### Étape 2 — Passe de renfort sur les survivants des lignes modifiées

6. **Un verdict par survivant sur ligne modifiée, automatiquement.** Après la mesure, la passe de renfort s'enchaîne
   sans geste humain. « Survivant » couvre `Survived` et `NoCoverage`. Elle classe chacun :

   | Verdict | Suite |
   |---|---|
   | **Test manquant** | Un test unitaire est ajouté, qui tue le mutant |
   | **Couvert par un test d'intégration** | Le test est nommé (`Classe.Méthode`) et **vu rouge avec le mutant appliqué** ; citer l'assertion ne suffit pas |
   | **Couvert ailleurs** (test unitaire hors des classes jouées, règle 2) | Le test est nommé |
   | **Mutant équivalent** | La raison est écrite : le changement ne modifie aucun comportement observable |
   | **Défaut révélé** | Un test fidèle à la DoD ou au contrat échoue sur le code réel : `questions/{task-id}.md`, la chaîne s'arrête (règle 13, fail-fast) |

   Les survivants du reste des fichiers ne sont pas traités : ils relèvent des campagnes sur le code existant,
   reportées.
7. **L'attendu vient de la spécification, jamais du code.** Le test d'un mutant affirme ce que la DoD, le contrat ou le
   comportement du médecin exigent. Un test qui recopie ce que fait le code fige le défaut. Quand la spécification ne
   dit rien du comportement muté, le verdict est « mutant équivalent » s'il ne change rien d'observable, sinon une
   question.
8. **Preuve rouge par construction.** Un test ajouté doit tuer son mutant : on le voit échouer avec le mutant appliqué
   (preuve par mutation, règle 1b point 3), puis passer sur le code réel. La preuve est consignée. Le mutant s'applique
   dans une **copie jetable**, jamais dans le clone d'api-mail.
9. **Tests seulement.** La passe n'écrit que sous `tests/` d'api-mail. Elle ne modifie jamais le code de production.
   Build et suite complète d'api-mail sont rejoués, le marqueur vert est posé (`green.py mark`), puis commit
   `test(module): mutation — …` et push sur la branche de la task.
10. **Bornée, une fois, non bloquante.**
    - Une seule passe par cycle, sur le code approuvé, jamais dans la boucle courte des reprises.
    - Si une reprise relance `/mutation`, les verdicts déjà rendus sont gardés ; seuls les survivants nouveaux sont
      traités.
    - Au plus 10 survivants traités. Au-delà, les suivants sont listés « non traités (plafond) ».
    - Une passe qui échoue (test impossible à écrire, build rouge irréparable) est annulée sur le dépôt, dite dans le
      `## Mutation log`, et la chaîne continue. Seul un défaut révélé l'arrête.
11. **Place dans la chaîne.** `/sonar` → `/mutation` → passe de renfort → `/lint-angular`. `/develop` décide si la passe
    est une sous-étape de `/mutation` ou une étape à part, et le justifie. `/e2e` tourne après, donc sur les tests
    ajoutés.
12. **`/review` relit la passe.** La validation finale relit déjà le diff postérieur à l'approbation de `--code` : les
    tests ajoutés y passent. Elle vérifie en plus :
    - chaque verdict « couvert par un test d'intégration » ou « couvert ailleurs » : le test nommé existe et lit l'effet
      muté ;
    - chaque test ajouté : attendu tiré de la spécification (règle 7), preuve rouge consignée (règle 8).

    Un verdict faux est un CHANGES REQUESTED corrigeable.
13. **Restitution.** Le `## Mutation log` porte une ligne « Survivants sur lignes modifiées : avant N → après M » et le
    compte par verdict. « Après » vient d'une **nouvelle mesure** des fichiers visés, jamais d'un décompte ; les
    survivants restants sont ceux qui ont un verdict autre que « test manquant », ou le plafond. `/review` la recopie dans la PR api-mail et dans le rapport de fin de cycle.

### Mesure et retrait

14. **Mesure (règle d'or 5).**
    - Durée de la passe, mesurée par `step.sh` (`--step mutation-renfort`, ou une note sur `--step mutation` si la passe
      en est une sous-étape).
    - Par task : survivants avant et après, tests ajoutés, verdicts par type, défauts révélés.
    - Part des tasks api-mail dont le fichier du correctif a un score.
15. **Retrait ou ajustement (règle d'or 6).** Après **10 tasks** api-mail passées par la nouvelle version, la forge
    propose à l'humain de garder, d'ajuster ou de retirer la passe, avec ces chiffres. Ce bilan remplace celui de la
    règle 12 de task-592.

## Definition of Done

- [ ] `Tools/mutation/` mute les projets dans l'ordre `Application`, `Domain`, `Infrastructure`, `Api` *(règle 1)*
- [ ] `Tools/mutation/` ne liste que les fichiers du périmètre dans le `## Mutation log` *(règle 4)*
- [ ] Le coût fixe de capture de couverture ne vide plus la borne. Le moyen retenu est décrit dans le README de l'outil,
      avec la mesure qui le justifie *(règle 2)*
- [ ] Tests unitaires de l'outil, qui passent, dont trois **vus rouges** sur le code d'avant :
  - l'ordre des projets (un diff `Api` + `Application` mute `Application` d'abord) ;
  - un fichier hors périmètre présent dans le rapport JSON n'apparaît pas dans la table (rapport réel de task-595, sur
    forge-1 dans `/tmp/forge-mutation-0bfwc1l7` tant que la VM n'a pas redémarré ; versionné sans code applicatif, comme
    les autres jeux) ;
  - la ligne « survivants avant → après » et le compte par verdict.

  *(règles 1, 4, 13 ; règle d'or 1)*
- [ ] Le `## Mutation log` porte le SHA muté même en cas d'échec, et le nombre de mutants non compilables par fichier ;
      un test de l'outil pour chacun *(règle 5)*
- [ ] **Rejeu sur une VM** (SSH, hors `/pilote`) des SHA mutés de task-594 (`0ccdf5c2`, PR 437) et task-600
      (`87b4302e`). Les fichiers d'`Application` du
      correctif ont un score dans la borne. Durées et scores consignés au `## Develop log` *(règles 2, 3)*
- [ ] **Passe de renfort rejouée à blanc sur task-597** (SHA `f1f5d35e`, copie jetable, aucun push) : les deux
      survivants de `MailController.cs:2185` et `:2231` reçoivent chacun un verdict. Si c'est « test manquant », le test
      est écrit et vu tuer son mutant. Si c'est « couvert par un test d'intégration », le test est nommé et vu rouge
      avec le mutant *(règles 6 à 8)*
- [ ] **Passe rejouée à blanc sur un vrai trou**, car task-597 ne devrait donner aucun test à écrire. Candidats : les
      survivants d'`ImapMoveHelper` lignes 90 et 129 (SHA `a6e3e82c`, essai du 2026-12-22), à confirmer. Au moins un test
      est **écrit par la passe**, vu tuer son mutant, et la nouvelle mesure donne « après » < « avant » *(règles 6 à 8,
      13)*
- [ ] La passe s'enchaîne seule après la mesure, sans geste humain : écrit dans `agents/mutation.md` *(règle 6)*
- [ ] `agents/mutation.md` et `.claude/commands/mutation.md` décrivent l'étape 1 et la passe de renfort ; l'interdiction
      d'ajouter un test est levée pour la seule passe *(règles 6 à 11)*
- [ ] `agents/review.md` vérifie les verdicts et les tests ajoutés (validation finale), et recopie la ligne « avant →
      après » dans la PR api-mail et le rapport *(règles 12, 13)*
- [ ] `agents/develop.md` : si la passe y est rattachée, ses consignes y sont (attendu tiré de la spécification, tests
      seulement, preuve rouge) *(règles 7 à 9)*
- [ ] `Tools/timing/README.md` : le nouveau pas ou la note de mesure est documenté *(règle 14)*
- [ ] `CLAUDE.md` à jour :
  - section « Mutation du code nouveau » : la passe de renfort, ses verdicts, la non-régression du caractère non
    bloquant ;
  - schéma du cycle et table « Étapes du cycle — ownership », si la passe est une étape à part ;
  - le bilan des 10 tasks porte sur la nouvelle version.

  *(règles 11, 15)*
- [ ] Mémoire de session : la leçon « borne calibrée sur le poste, runs sur les VM » est écrite dans le README de l'outil
      *(règle d'or 1)*
- [ ] **Différé (après le push)** : une task api-mail réelle passe par la nouvelle version sur une VM. Son fichier de
      correctif a un score, et son `## Mutation log` porte la ligne « avant → après »
- [ ] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop`

## Manual Test Plan

- Depuis la racine du plan de contrôle, lancer les tests de l'outil :
  `python -m unittest Tools/mutation/test_mutation.py`. Tous passent.
- Sur une VM libre (vérifier avec `/status` qu'aucune task n'y est en `wip-` ni `review-`), lancer l'outil sur le SHA
  muté de task-600 (`87b4302e`). Vérifier :
  - `ImapService.cs` et `MailExportService.cs` ont un score ;
  - `DependencyInjection.cs` n'apparaît pas ;
  - le log dit quels tests ont été joués ;
  - la durée tient dans la borne.
- Même chose sur le SHA muté de task-594 (`0ccdf5c2`) : `AuditService.cs` et `MailboxManagementService.cs` ont un score.
- Lire le `## Develop log` de cette task : la passe de renfort à blanc sur task-597 donne un verdict pour chacun des deux
  survivants de `MailController.cs`, avec le test ajouté et sa preuve, ou le test d'intégration nommé.
- Relire le diff des playbooks : `/mutation` enchaîne la passe, puis `/lint-angular` ; `/review` vérifie les verdicts.
- Après le push, sur la première task api-mail qui passe sur une VM : lire son `## Mutation log` et la section Mutation
  de sa PR.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit ne change ; la passe ajoute des tests
  unitaires, jamais de code de production.
- **INS** : non applicable. Aucune donnée patient lue ni produite.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Le journal de mesure ne porte que l'identifiant de la task, l'étape et des durées.
  Le `## Mutation log` ne porte que des chemins de code, des numéros de ligne, des mutateurs et des noms de tests.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Les tests ajoutés utilisent des données fictives, comme le reste des tests unitaires
  d'api-mail. Stryker tourne en local sur le couloir, dans une copie jetable sans base de données.
- **AIPD / impact RGPD** : inchangé. Aucune donnée personnelle traitée.

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** : aucun endpoint ni parcours médecin. Les preuves sont les
  tests de l'outil, les rejeux sur VM et la passe à blanc sur task-597.
- **`/sonar`, `/lint-*`, `/e2e`** : aucun dépôt applicatif touché, ces étapes sautent pour cette task.
- **Changement de la chaîne** (règle d'or 7, et « mise à jour de la forge elle-même ») : il modifie `/mutation` et
  `/review`, donc il se pousse quand aucun couloir n'a de task en `wip-` ni `review-` (`/status`). Une session de chat
  neuve par VM ensuite.
- **Pilotage** : `**Repos**: forge`. Task faite à la main sur le poste ; diff relu par l'humain avant le push.
