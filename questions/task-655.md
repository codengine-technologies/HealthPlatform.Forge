> **Résolu le 2027-01-02.** Décision humaine du 2027-01-02 : option 1. La PR s'ouvre et nomme en tête les trois tests rouges hors du diff.
> La task pour les deux tests instables est rédigée à part par `/po`.

# task-655 — Ouvrir la PR malgré des tests instables qui existent déjà sur `develop` ?

**Étape** : `/review` (validation finale), le 2027-01-02. **Aucune PR n'est ouverte.** La branche est poussée : api-mail
`chore/hpf-task-655-tests-de-l-epreuve-reglages` @ `e134ee52`, `origin/develop` (`f1b3279f`) compris.

## Ce qui bloque

La suite complète n'est pas verte, et `/review` n'ouvre pas de PR dans ce cas, même quand le rouge existe déjà sur `develop`.
Trois tests sont en cause. Aucun n'est dans le diff, qui ne touche que huit fichiers de test sous `UseCases/` et rien sous `src/`.

| Test | Pendant le cycle | Lancé seul, sur la branche | Lancé seul, sur `develop` | Cause |
|---|---|---|---|---|
| `TenantRegistryIntegrationTests.AttachMailboxAsync_UnderConcurrency_PersistsExactlyOneTenant` | rouge dans 1 suite complète sur 4 | rouge 6 fois sur 6 | rouge 7 fois sur 7 | Le test attend un seul gagnant. Un appel qui perd la course reçoit le rattachement du gagnant au lieu d'un refus. Une seule ligne existe en base. |
| `MailClientSessionManagerCoverageTests.Lock…_WhenCancelledAsTheLockIsGranted_…` (deux variantes) | rouge dans 1 suite `application` sur 6 | rouge 4 fois sur 5 | rouge 2 fois sur 3 | Le test libère le verrou **puis** annule l'attente. Si l'attente finit avant l'annulation, l'exception attendue n'arrive pas. |
| `BugHunterTests.LeFluxDeLaBoiteDetacheeSignaleLaFinDuRattachement` | rouge dans la suite de validation | vert 3 fois sur 3 (et 3 suites `infrastructure` sur 3) | vert 3 fois sur 3 (et 3 suites sur 3) | Délai de 3 s du registre dépassé. Dix lots de tests tournaient en parallèle sur la machine, à l'initiative de la forge. |

Dernier tir complet, sur `e134ee52` : build 0 erreur, 0 avertissement ; `domain` 473, `application` 5 448, `api` 1 604 et `integration` 2 082
verts ; `infrastructure` 800 verts et **1 rouge**, le troisième test du tableau. Les deux autres tests y sont passés, par chance.

## Le reste est prêt

- Revue de code approuvée après une reprise. Depuis, seule la fusion de `develop` s'est ajoutée, sans conflit.
- Sonar : Quality Gate OK, 0 problème nouveau. Mutation : sans objet (aucun code de production modifié).
- `/e2e` : vert sur mobile et Angular, parité verte.
- Chaque défaut à couvrir a un test vu rouge, ou un test existant qui le voit déjà.

## Décision attendue

1. **Accepter ces trois rouges pour cette task** (recommandé). La PR s'ouvre et les nomme en tête. La task n'ajoute que des tests et ne touche
   à aucun des trois. Écrire ici : « Décision humaine du {date} : option 1 ».
2. **Corriger d'abord les deux tests instables**, par une task dédiée, puis reprendre celle-ci. Plus long, mais toute la forge en profite : ils
   peuvent bloquer n'importe quelle task.
3. **Élargir task-655** à leur correction. Déconseillé : le test du registre demande de dire quel est le bon comportement (refus, ou réponse
   du gagnant), ce qui sort du périmètre « réglages ».

Quel que soit le choix, une task est à rédiger pour les deux tests instables : `/po`.

Après l'option 1, la relance est `/review task-655`.
