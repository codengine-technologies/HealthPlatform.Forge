# todo-task-608 — État des tests : photo d'Application et Domain, feu vert / orange / rouge, et tasks de renfort

**Repos**: forge *(plan de contrôle `HealthPlatform.Forge` : un nouveau skill `/etat-tests`, son playbook, son outil et ses
tests sous `Tools/mutation/`, le registre `Docs/audits/tests/`, `Tools/timing/README.md`, `CLAUDE.md`)*
**Dependencies**: task-602 *(même outil : capture de couverture, mutants non compilables, verdicts, SHA dans le log)*
**Epic**: aucun

> Demande humaine du 2026-12-24 : « un nouveau skill qui prend la photo de Application et Domain, puis classe par risque
> pour le médecin et crée les tasks via /po pour traiter ce qui manque. La DOD de chaque task doit prouver le résultat.
> Le skill doit présenter à la fin de l'analyse une forme d'état de situation pour que l'humain puisse mesurer la
> progression, vert on est très bon, orange moyen, rouge très bas + un % global. » Périmètre **fixe** : `Domain` et
> `Application`. Lancé occasionnellement, en plus de `/mutation`, qui traite en continu le code nouveau (task-602).
>
> Cette demande lève le report des campagnes de mutation sur le code existant (décision du 2026-12-22).
>
> **Exécution** : task du plan de contrôle, **faite à la main sur le poste**, jamais par `/pilote`. L'humain relit le
> diff avant le push sur `develop` (règle d'or 7).

## Ce qui est établi (2026-12-22 au 2026-12-24)

- La couverture de lignes d'api-mail est de 97,5 %, mais elle ne dit pas si un test **vérifie** l'effet d'une ligne.
  La mutation le dit : Stryker.NET casse une ligne, et un mutant qui survit est un comportement que rien ne vérifie.
- `Application` : environ 21 750 mutants créés, 5 000 tests. `Domain` : jamais mesuré.
- Le coût fixe (compilation, capture de couverture) se paie une fois par projet. Une photo complète est donc
  proportionnellement moins chère qu'une mesure par task. Sur le poste, l'essai du 2026-12-22 (3 fichiers) a tout fait
  en 4 min. Sur une VM, la capture seule dépasse 16 min.
- Durée d'une photo complète : **estimée** à 1 h environ sur le poste, 2 à 4 h sur une VM. Jamais mesurée.
- Les tests d'intégration ne sont pas joués par Stryker. Les classes prouvées surtout par eux (par exemple
  `src/Application/Services/Repository/`) sortiraient en rouge à tort.

## Objectif

`/etat-tests`, lancé par l'humain, sans argument de périmètre. Il produit trois choses :

1. **une photo** de ce que les tests vérifient dans `Domain` et `Application` ;
2. **un état de situation** lisible en une minute : un pourcentage global, un feu par domaine, l'évolution depuis la photo
   précédente ;
3. **des tasks de renfort**, rédigées selon `/po`, pour les trous les plus risqués pour le médecin. Chacune prouve son
   résultat par une nouvelle mesure.

## Règles

### La photo

1. **Périmètre fixe** : tous les fichiers de production de `src/Domain` et `src/Application` à `origin/develop`, avec
   les exclusions de `Tools/mutation/`. Aucune option pour l'élargir.
2. **Sans la borne de 20 min**, avec une limite de sécurité (4 h, à ajuster sur la première mesure). `Domain` d'abord,
   puis `Application`. Si la limite tombe, la photo est dite **incomplète** et ne donne ni pourcentage global ni task.
3. **Rien n'est modifié dans api-mail** : copie jetable, comme `/mutation`. L'outil réutilise `Tools/mutation/mutation.py`.
4. **Où** : sur le poste par défaut. `/develop` confirme ou change ce choix par une mesure.

### L'état de situation

5. **Le pourcentage** est la part des mutants détectés parmi les mutants mesurables :
   `détectés / (détectés + survivants + sans couverture)`. Un survivant qui a reçu le verdict « couvert par un test
   d'intégration » (prouvé rouge) compte comme détecté. Un « mutant équivalent » sort du calcul. Le pourcentage brut, sans
   ces corrections, est donné à côté dans le détail.
6. **Les feux** (valeurs de départ, seuils par défaut de Stryker, à confirmer par l'humain après la première photo) :

   | Feu | Seuil | Sens |
   |---|---|---|
   | 🟢 vert | 80 % et plus | très bon |
   | 🟠 orange | de 60 % à moins de 80 % | moyen |
   | 🔴 rouge | moins de 60 % | très bas |
   | ⚪ gris | non mesurable par Stryker | prouvé surtout par les tests d'intégration, hors du pourcentage |

   Les seuils ne changent plus ensuite sans décision humaine : sinon la progression ne se compare plus. Le gris est
   une liste écrite et justifiée, jamais un moyen de cacher un rouge ; son nombre de fichiers est toujours affiché.
7. **La présentation**, dans le chat et dans le rapport :

   ```
   État des tests — {date}, api-mail {sha}
   GLOBAL  🟠 72 %   (photo précédente : 68 %, +4)

   Domaine                       Risque    Feu   Score   Évolution   Trous   Tasks ouvertes
   Envoi et brouillons           critique  🔴    54 %    +2          41      task-NNN
   Déplacement et suppression    critique  🟠    71 %    +9          18      —
   …
   Non mesurable (gris) : 31 fichiers.  Mutants non compilables : 640.
   ```

   Chiffres d'exemple. Le domaine le plus risqué vient en premier. La première photo dit « première mesure ».
8. **L'historique** : une ligne par photo dans `Docs/audits/tests/registre.md` (date, SHA, pourcentage global, score de
   `Domain` et d'`Application`, durée), et le rapport complet dans `Docs/audits/tests/{AAAA-MM-JJ}.md`.

### Le classement par risque

9. **Une table versionnée** range chaque fichier dans un domaine, avec son niveau de risque pour le médecin :
   - **critique** : envoi et brouillons ; déplacement et suppression ; rattachement patient et INS ; biologie et comptes
     rendus ; accès aux boîtes et imputation (règle 14) ;
   - **important** : synchronisation, recherche, notifications, pièces jointes ;
   - **secondaire** : le reste.

   Un fichier non rangé est signalé et compté « secondaire ». L'humain relit la table avec le diff.
10. **Ordre des trous** : niveau de risque, puis nombre de survivants **utiles**. Avant de proposer une task, Claude lit
    les survivants du domaine et écarte les équivalents évidents et ceux qu'un test d'intégration couvre déjà. Un tas de
    mutants sans intérêt ne fait pas de task.

### Les tasks de renfort

11. **Rédigées par le skill selon `agents/po.md`** (`todo-*.md`, numéro lu sur `origin/develop`), sans validation une par
    une : l'humain les voit dans l'état de situation et peut en supprimer. **Cinq au plus par photo**, une task par classe
    ou petit groupe de classes, 15 trous au plus par task.
12. **Aucun doublon** : un trou déjà porté par une task ouverte n'en crée pas de seconde. L'état affiche la task ouverte.
13. **Tests seulement.** Une task de renfort n'écrit que sous `tests/`. Elle reprend les verdicts et les preuves de la
    passe de renfort de task-602 (règles 6 à 9) : attendu tiré du besoin et non du code, test vu tuer son mutant.
    Un défaut révélé ne se corrige pas dans la task : `questions/`, puis une task à part.
14. **La DOD de chaque task prouve le résultat.** Elle porte au moins :
    - `[ ]` la liste des trous visés (`fichier:ligne`, mutateur), copiée de la photo ;
    - `[ ]` un verdict par trou, et chaque test ajouté vu tuer son mutant ;
    - `[ ]` une **nouvelle mesure** des mêmes fichiers, avec la même version de Stryker : « trous avant N → après M »,
      « score avant → après ». Il ne reste aucun trou visé au verdict « test manquant » ;
    - `[ ]` aucun fichier de `src/` modifié ;
    - `[ ]` build et suite complète d'api-mail verts.
15. **HAG inchangé** : les tasks passent par le cycle normal, l'humain merge les PR.

### Mesure et retrait

16. **Mesure (règle d'or 5)** : `step.sh --task etat-tests-{date} --step etat-tests`, et par photo le nombre de tasks
    créées, de tests ajoutés et de défauts révélés depuis la précédente.
17. **Retrait (règle d'or 6)** : après trois photos, si les tasks de renfort n'ont révélé aucun défaut et que le score
    global n'a pas progressé, la forge propose à l'humain d'ajuster ou de retirer le skill.

## Definition of Done

- [ ] `/etat-tests` existe (`.claude/commands/etat-tests.md`, `agents/etat-tests.md`), sans option de périmètre *(règle 1)*
- [ ] L'outil mute tout `Domain` puis tout `Application` dans une copie jetable ; `git status` d'api-mail est identique
      avant et après *(règles 1 à 3)*
- [ ] Tests unitaires de l'outil, qui passent :
  - bornes des feux (59,9 ; 60 ; 79,9 ; 80) *(règle 6)*
  - pourcentage : verdicts pris en compte, gris exclu, pourcentage brut à côté *(règle 5)*
  - évolution : première photo, hausse, baisse *(règles 7, 8)*
  - photo incomplète : ni pourcentage global, ni task *(règle 2)*
  - fichier non rangé signalé *(règle 9)*
  - cinq tasks au plus, et aucun doublon d'une task ouverte *(règles 11, 12)*
- [ ] La table des domaines et la liste des fichiers gris couvrent tous les fichiers du périmètre, chaque gris est
      justifié *(règles 6, 9)*
- [ ] **Première photo réelle** jouée jusqu'au bout sur `origin/develop` : durée réelle, état de situation et ligne au
      registre publiés *(règles 2, 7, 8)*
- [ ] Les tasks issues de cette photo existent en `todo-*`, et chacune porte les cinq lignes de la règle 14 *(règles 11
      à 14)*
- [ ] L'humain a confirmé ou changé les seuils et la table des risques à la vue de la première photo *(règles 6, 9)*
- [ ] `Tools/timing/README.md` et `CLAUDE.md` (section, table des commandes, lien avec `/mutation`) à jour *(règle 16)*
- [ ] **Différé** : une première task de renfort est allée jusqu'à sa PR, avec « trous avant → après » ; une seconde photo
      montre l'évolution du domaine touché
- [ ] Règle d'or 7 : l'humain relit le diff du plan de contrôle avant le push sur `develop`

## Manual Test Plan

- Depuis la racine du plan de contrôle, lancer les tests de l'outil :
  `python -m unittest discover -s Tools/mutation -p "test_*.py"`. Tous passent.
- Dans une session Claude Code du poste, taper `/etat-tests`, puis laisser tourner. Prévoir un moment où le poste n'est
  pas utilisé : il sera très chargé.
- À la fin, vérifier dans le chat :
  - un pourcentage global avec son feu ;
  - un tableau par domaine, les plus risqués en premier ;
  - la liste des tasks créées, cinq au plus.
- Ouvrir une des tasks créées : ses trous sont listés, sa DOD exige « avant → après ».
- Ouvrir `Docs/audits/tests/registre.md` : la photo du jour y a sa ligne.
- Lancer `git -C Api/Mail status` et `git -C Api/Mail worktree list` : aucun changement, aucune copie restante.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Outillage interne de la forge, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur. Outillage de développement.
- **Exigences DSR honorées** : non applicable. Aucun comportement produit ne change.
- **INS** : non applicable. Aucune donnée patient lue ni produite.
- **Authentification PS** : non applicable. Aucun accès PS.
- **Habilitations** : non applicable.
- **Interop CI-SIS** : non applicable. Aucun échange métier.
- **Tracé PGSSI-S** : non applicable. Les rapports ne portent que des chemins de code, des lignes, des mutateurs et des
  scores.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non. Stryker tourne en local, sans base de données ; les tests ajoutés utilisent des données
  fictives.
- **AIPD / impact RGPD** : inchangé. Aucune donnée personnelle traitée.

## Notes pour la chaîne

- **Pas de `.feature`** : le BDD est abandonné dans le workspace (CLAUDE.md, règle 1).
- **Pas de test d'intégration (règle 1b) ni de scénario e2e** pour cette task : aucun endpoint ni parcours médecin.
- **`/etat-tests` est hors chaîne** : jamais lancé par `/forge`, `/pilote` ni une étape du cycle. Les tasks qu'il crée,
  elles, sont des tasks `api-mail` ordinaires.
