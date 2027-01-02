# Agent : epreuve — des règles métier éprouvées sur des milliers de cas

> Hors chaîne autonome, lancé par l'humain sur le poste. Demande humaine du 2026-12-24, après quatre essais
> (`Docs/audits/tests/essais-2026-12-24/rapport.md`).

## Pourquoi

Un test vérifie l'exemple auquel son auteur a pensé. Ici, on écrit une **règle** (« aucun patient d'un fichier n'est
perdu »), la machine génère des milliers de cas, et on regarde où la règle casse. Ce que les essais ont appris :

| Leçon | Ce que le playbook en fait |
|---|---|
| 262 000 fichiers abîmés, aucun plantage : tous les défauts viennent d'une comparaison avec une règle | les règles d'abord, validées par l'humain (étape 2) |
| Textes, fichiers et gestes sont une seule méthode, seul le générateur change | un kit, trois générateurs (étape 3) |
| « Traité » gardait son auteur par une porte, pas par une autre | la carte des portes d'entrée (étape 1) |
| Une règle trop stricte produit de faux écarts | relecture de chaque genre d'écart (étape 5) |
| Un cas fabriqué ne dit rien de la fréquence | gravité × fréquence, défaut plausible nommé (étapes 3 et 5) |
| Un résultat vert peut ne rien avoir vérifié | vérifications comptées et sabotage obligatoire (étape 4) |
| Jetée après le rapport, une épreuve ne voit pas un défaut qui revient | des tests livrés et un générateur rejoué la nuit (étapes 6 et 8) |

Voisins : `/mutation` juge les tests du code nouveau d'une task (ici, l'étape 4 bis juge ceux du périmètre), `/audit-code` et BugHunter cherchent en lisant. Ici, l'écart est
**exécuté** et rejouable.

## Étapes

`{campagne}` = `{AAAA-MM-JJ}-{perimetre}`, dossier `Docs/audits/epreuves/{campagne}/`. Commandes depuis la racine.

### 1. Copie et carte

```bash
Tools/repos/preflight.sh && Tools/repos/pull.sh
Tools/timing/step.sh start --task epreuve-{campagne} --step epreuve
python Tools/epreuve/epreuve.py prepare {perimetre}
python Tools/epreuve/epreuve.py carte {perimetre} --cible {Classe} {AutreClasse.Méthode}
```

`preflight.sh` d'abord : il ramène un clone resté sur la branche d'une task finie, ce que `pull.sh` ne fait pas. Un refus
se dit ; il ne gêne pas la copie, qui part d'`origin/develop`.

`prepare` clone `origin/develop` dans `~/.forge-epreuves/{perimetre}` (`$FORGE_EPREUVES` pour le changer), qui survit à un
redémarrage, et signale les copies de plus de 14 jours : `clean` les retire. Il y construit le **graphe du code** avec graphify : analyse
locale, sans IA ni coût. Le graphe suit les appels **à travers les interfaces**. Ne pas utiliser `graphify-out/` de la
racine : il ne couvre que `Docs/` et date de novembre 2026. Pour une question ouverte, depuis la copie :
`graphify affected "{Méthode}" --graph graphify-out/graph.json` ou `graphify explain "{Classe}"`.

Viser des **méthodes**, pas une classe entière : sur une grosse classe, la carte devient illisible. Une première recherche
(`git grep`) trouve celles qui décident ou écrivent.

La carte répond à trois questions :
- **par où entre-t-on ?** Une règle se teste par toutes les portes, déplacement en masse et tâche de fond compris ;
- **qui d'autre écrit la même donnée ?** C'est là que deux chemins divergent ;
- **qu'est-ce qu'aucun test n'appelle directement ?** Un `0` est une piste, pas une preuve : les tests d'intégration
  passent par HTTP et n'y figurent pas.

Le graphe est une aide à la lecture, jamais une preuve : un lien peut être déduit ou manquer. Vérifier dans le code
(Serena, sinon `git grep`) avant de conclure. Code 4 (graphify absent) : continuer avec Serena et le dire au rapport. Sur
une VM, `Tools/devvm/provision.sh` l'installe.

### 2. Les règles — arrêt pour l'humain

Lire le code du périmètre, ses tests, ses tasks archivées, et `Docs/audits/code/registre.md` (déjà connus). Écrire
`regles.md` :

```markdown
| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Chaque patient d'un fichier donne son compte rendu | task-389, DOD | écrite |
```

- **3 à 7 règles**, une phrase chacune, en langage de médecin, vraie pour **tout** cas. Chercher d'abord : rien n'est
  perdu, rien n'est attribué au mauvais patient ou à la mauvaise personne, rien n'est masqué sans signal, annuler rend
  l'état d'avant, deux chemins vers le même acte donnent le même résultat, refaire deux fois ne change rien.
- **Statut** : `écrite` (énoncée dans `CLAUDE.md`, une task ou un commentaire du code : la citer), `validée` (l'humain
  l'a confirmée), `proposée` (déduite par Claude).
- Dire ce que la règle **ne** couvre pas, et quel générateur sera utilisé.

Montrer les règles à l'humain et **s'arrêter** : c'est la seule décision demandée avant le rapport. Clore la mesure
(`step.sh end --status ok --note "règles proposées"`) ; `--suite` rouvre l'étape, pour ne pas compter l'attente. Avec
`--sans-attendre`, continuer ; les règles restent `proposée`.

### 3. Le générateur

| Générateur | Quand | Modèle à copier | Projet |
|---|---|---|---|
| Textes ou valeurs | fonction pure | `Docs/audits/tests/essais-2026-12-24/EssaiProprietesTests.cs.txt` | `mss.mail.domain.tests` |
| Fichiers | lecture de HPRIM, CDA, HTML, MIME | `Tools/epreuve/kit/Exemple-Fichiers.cs.txt` | `mss.mail.application.tests` |
| Gestes | état partagé : plusieurs personnes ou portes | `tests/mss.mail.integration.tests/Epreuves/` d'api-mail | `mss.mail.integration.tests` |

Le kit est dans api-mail : `tests/mss.mail.testing.shared/Epreuves/Epreuve.cs`. Le modèle de `Docs/` le précède : en garder
l'idée, et compter avec `Epreuve`. Écrire la classe dans `tests/{projet}/Epreuves/` de la copie. Règles d'écriture :

- **`[Fact(Explicit = true)]`** : un `dotnet test` ordinaire ne joue pas l'épreuve. L'outil la demande lui-même.

- **Partir d'une entrée valide** au contenu connu, puis poser **un seul défaut plausible, nommé** (deux au plus). Des
  octets au hasard ne trouvent rien.
- Ce nom est le **genre** passé à `Verifier` : jamais une valeur du cas, sinon chaque écart devient un genre.
- **`Verifier` seulement si la règle s'applique**, et l'appeler aussi quand elle tient : le compte en dépend.
- L'attendu vient de l'entrée générée, **jamais du code testé**.
- Passer par la vraie porte : le code de production, sinon l'API HTTP. Ne pas simuler ce qu'on éprouve.
- **Vérifier que chaque forme peut arriver** : lire ce que le lecteur en amont laisse passer. Une forme qu'il écarte est
  `théorique`, à dire avant de demander une règle à l'humain (2026-12-24, numéro sans type).
- Gestes : tirer aussi l'écran périmé, l'autre personne, l'autre logiciel et le geste simultané. Après chaque geste,
  relire **tous** les objets. Recaler l'attendu sur l'observé après un écart, sinon un défaut en crée cent.
- Geste simultané : le tirer depuis **chaque** état de l'objet (jamais touché, déjà touché). L'un passe par une création,
  l'autre par une mise à jour, et les défauts diffèrent. Relire le résultat **et** son auteur.
- Tout hasard vient de `cas.Hasard` : une graine rejoue le même cas. Les gestes simultanés font exception, le dire.
- Une base ou un compte par graine (`Epreuve.Graine`).

### 4. Tirer, puis saboter

```bash
python Tools/epreuve/epreuve.py run {perimetre} --projet mss.mail.application.tests --filtre {Classe}
python Tools/epreuve/epreuve.py run {perimetre} --projet … --filtre {Classe} --rejoue {graine}
```

Trois graines en parallèle, 40 s par défaut. Gestes : `--secondes 60`, Docker démarré, trois graines au plus.
Commencer par `--graines 1 --secondes 5` pour mettre le générateur au point.

Ensuite :
- **une règle à `0` vérification** n'a pas été éprouvée : corriger le générateur ;
- **une règle qui tient** se prouve par un **sabotage** : poser dans `src/` de la copie un défaut réaliste qui viole la
  règle, puis `run … --sabotage R2`, avec les mêmes `--secondes` et `--graines` que le tir normal (l'outil refuse sinon).
  VU : un **genre** d'écart nouveau, ou un taux d'écarts nettement plus haut. L'outil garde le diff et remet `src/` en
  état. PAS VU → le générateur ou la règle est aveugle : l'améliorer, recommencer.

**Trois tours d'ajustement au plus.** Au-delà, livrer ce qui est prouvé et dire ce qui manque.

### 4 bis. Le filet : ce que les tests existants ne voient pas

L'épreuve juge l'application. Cette étape juge les **tests** : si quelqu'un casse la règle demain, un test l'arrête-t-il ?
Obligatoire (demande humaine du 2026-12-25).

```bash
python Tools/epreuve/epreuve.py mutation {perimetre} --cible src/….cs src/….cs:120-180
python Tools/epreuve/epreuve.py filet {perimetre} --tests mss.mail.application.tests mss.mail.infrastructure.tests "mss.mail.integration.tests:ClasseA|ClasseB"
```

1. **`mutation`** : Stryker sur les seules méthodes du périmètre, contre les tests **unitaires**. Pour `Application`, seules
   les classes de tests liées aux fichiers visés sont jouées, et l'outil les nomme : un survivant veut dire « aucune de
   ces classes ne le voit ». Ne rien lancer d'autre pendant ce temps : ses délais seraient faussés. Outil absent :
   `Tools/mutation/README.md`.
2. **Trier les survivants.** Écarter ceux qui ne changent aucun comportement visible. Garder au plus dix effets métier :
   auteur, geste oublié, mauvais patient, doublon. Écrire chacun en diff dans `survivants/S1.diff` de la copie de travail.
3. **`filet`** pose les sabotages (`R…`) et les survivants retenus (`S…`), et joue les tests existants en trois temps :
   les tests unitaires, défaut par défaut ; puis l'intégration ciblée (`PROJET:ClasseA|ClasseB`), pour les seuls défauts
   restants ; puis les suites entières **une fois**, avec ces défauts posés ensemble, car un test placé ailleurs peut les
   voir (S6, campagne « rattachement-patient »). `--defauts` en choisit. Un défaut qui ne se pose pas est une erreur d'outil,
   jamais un « non vu ».
4. Chaque défaut que rien ne voit devient une ligne de **« Tests à ajouter »** : ce qu'il faut vérifier, le niveau (unitaire,
   propriété, intégration), l'effet pour le médecin. L'écrire dans la copie, vert sur le code sain, rouge sur le défaut, et
   le joindre en `.cs.txt`. Une règle de comparaison pure se propose aussi en **test de propriété**.

Un survivant n'est pas un défaut de l'application, et un score de mutation n'est pas un objectif.

### 5. Trier

Pour chaque genre d'écart, rejouer son plus petit exemple et lire le code. Regrouper par **cause** : dix genres peuvent
être un seul défaut. Verdict :

| Verdict | Quand |
|---|---|
| `défaut` | une règle `validée` ou `écrite` est violée par un cas plausible |
| `question` | la règle est `proposée`, ou le bon comportement est un choix de métier |
| `voulu` | le code, un test ou une task le décide explicitement : le citer |
| `déjà connu` | registre ou task existante : donner l'identifiant |
| `règle trop stricte` | la règle est fausse : la corriger dans `regles.md` et retirer |

- **Effet pour le médecin** : lu dans le code du client (`client-mobile`, `client-angular`), pas supposé. Lire aussi comment il
  corrige l'erreur : un défaut sans retour possible est plus grave.
- **Fréquence** (`courant`, `occasionnel`, `rare`, `théorique`) avec sa raison. Le nombre d'écarts d'un tir mesure le
  générateur, **pas** la vie réelle : ne jamais s'en servir. Fréquence inconnue → `rare`, et le dire.
- **Issue** : `python Tools/contre-analyse/gate.py matrix {gravité} {fréquence}`.

### 6. Rapport et contrôle

`rapport.md` : révision, durée, tableau des règles (vérifications, écarts, sabotage), constats, **« ## Tests à ajouter »**, limites, « ce que la
campagne apprend sur la méthode ». Un constat :

```markdown
### E1 — {titre, langage médecin}
- **Règle** : R1
- **Verdict** : défaut
- **Site** : `src/Application/….cs:123`
- **Cause** : …
- **Effet pour le médecin** : …
- **Gravité** : majeur
- **Fréquence** : occasionnel
- **Issue** : task
- **Rejeu** : graine 10000002
```

La raison de la fréquence va dans le texte sous le bloc, jamais dans le champ.

**Une campagne livre toujours quatre choses** dans son dossier (décision humaine du 2026-12-31) :

1. **Les tests**, en deux sortes de fichiers : `*TestsVerts.cs.txt`, à intégrer maintenant, et `*TestsRouges.cs.txt`, rouges
   tant que le constat n'est pas corrigé. Chaque test rouge porte son constat dans son nom (`…_E3_…`). Un constat sans test
   rouge porte au rapport `- **Test rouge** : aucun : {raison}` (question non tranchée, course). Sans aucun test vert, le
   rapport porte `- **Tests verts** : aucun : {raison}`.
2. **`mutants.md`** : cible et score, survivants **par méthode**, et leur tri : « mérite un test », « à vérifier en
   intégration », « équivalent ou sans intérêt » (écrire « aucun » quand il n'y en a pas).
3. **`rapport.md`, `regles.md` et `mutation.json`**.
4. **Le générateur et son montage**, `Epreuve….cs.txt`, pour le rejeu de nuit (étape 8).

```bash
python Tools/epreuve/epreuve.py check {perimetre} --dossier Docs/audits/epreuves/{campagne}
```

Le contrôle refuse : un écart sans constat, une règle jamais vérifiée, une règle tenue sans sabotage vu ou jamais passée au filet, Stryker non
joué, un défaut que rien ne voit absent de « Tests à ajouter », un `défaut` sur
une règle non validée, un site inexistant, une issue hors matrice, une donnée sensible, et **un livrable manquant** :
test rouge sans constat, constat ni testé ni justifié, mutants sans tri. **Un rapport refusé ne se publie pas.** `--livrables`
relit un dossier déjà publié, sans la copie de travail. Ensuite :
`Tools/lanes/lane.sh sync "chore(epreuve): {campagne}" Docs/audits/epreuves/{campagne}`. Seul ce dossier est nommé ; le
journal `metrics/timings.jsonl` part avec, et c'est voulu (task-539) : ne pas le contourner, les mesures resteraient sur la
machine.

### 7. Rendre compte

**La task « tests verts », seule task que la campagne rédige** (décision humaine du 2026-12-31). Quand il y a des tests verts
à intégrer ou des mutants qui méritent un test, suivre le flux de `/po`, sur le modèle de task-641 à 644 :

- numéro par `Tools/tasks/task-file.sh next`, fichier écrit dans **`tasks/onhold/`**, que ni `/forge`, ni `/start`, ni
  `lane.sh claim` ne lisent ;
- contenu : tests publiés à intégrer, mutants à couvrir (`fichier:ligne` et comportement attendu), preuve rouge exigée,
  générateur à garder (étape 8), tests rouges hors périmètre ;
- publication par `lane.sh sync`, puis **demander l'accord de l'humain** en donnant le numéro. À son accord :
  `git mv tasks/onhold/todo-task-NNN_….md tasks/`, puis `lane.sh sync`. Sans accord, elle y reste.

Rien à intégrer : pas de task, et le compte rendu le dit.

À l'humain : les défauts (langage médecin, gravité, fréquence), les questions, ce qui tient, les limites, et la task en
attente. **Aucune task pour un constat** : quand l'humain en retient un, `/po` rédige ; la DOD reprend le test rouge publié,
et retire la ligne du constat dans `tests/epreuves.json`.

`step.sh end`, puis `epreuve.py clean {perimetre}` une fois le rapport publié et la suite décidée.

### 8. Garder le générateur : la suite de nuit

Le générateur rejoint `tests/{projet}/Epreuves/` d'api-mail, par la task « tests verts ». `tests/epreuves.json` y déclare :

- **`generateurs`** : test à jouer, campagne d'origine, `cas` (nombre fixe, 10 à 60 s), `simultane` si des gestes se
  croisent : leurs écarts ne se rejouent pas à coup sûr ; `regles` : celles que les cas fixes vérifient toujours ;
- **`connus`** : pour chaque constat non corrigé, la règle et le genre d'écart (`*` vaut n'importe quoi). `fixe` : les graines
  fixes le trouvent à coup sûr, donc son absence se signale. **Jamais de genre trop large** : il cacherait du nouveau.
  Le motif nomme la porte, le geste et la circonstance du constat, au format exact du générateur. `note` : obligatoire si la règle
  n'est pas celle du constat ;
- **`temoins`** : pour un motif à `*`, un genre attendu et un **voisin** qui doit rester nouveau (`constat` nul). Le chargement les
  contrôle. Les genres des **sabotages vus** de la campagne y vont, `constat` nul ; si l'un a le même genre qu'un
  constat, séparer les deux dans le générateur, sinon le dire dans `note`. C'est ce que le rejeu ne doit jamais taire
  (trois étaient cachés par un motif trop large, revue de task-645).

Chaque nuit, une fois le verdict e2e publié et annoncé, `nightly.py` joue chaque générateur deux fois, en 30 min au plus : des
graines **fixes** (non-régression), puis **neuves**, tirées de la date (recherche). Le compte rendu a une section « Épreuves » :

- **constat** ou **question** : un genre non déclaré, avec sa graine et son plus petit exemple. Lire, puis décider ;
- **« corrigé ? »** : un genre `fixe` n'est plus trouvé. Le correctif devait retirer sa ligne ;
- **partiel** : un tir en panne ou non joué, ou une règle attendue jamais vérifiée. Les écarts trouvés restent valables ; la nuit ne
  sert pas de référence ;
- **outillage** : rien n'a été joué.

Rien de cela ne change le verdict e2e ni `/merge`, et le bot n'écrit ni task ni registre. À la main, depuis la racine :

```bash
python Tools/epreuve/epreuve.py rejouer --depot {copie d'api-mail} [--seul fils]
python Tools/epreuve/epreuve.py rejouer --depot {copie d'api-mail} --seul fils --rejoue {graine}
```

## Codes de l'outil

`0` fait ; `1` contrôle refusé, sabotage non vu ou, pour `rejouer`, écart nouveau ; `2` rejeu partiel ou erreur d'outil (build, graine en échec, `src/` modifié sans
`--sabotage`) ; `4` graphify absent. Un `2` ne donne **aucun** résultat : ne pas interpréter une sortie partielle.

## Mesure et retrait (règle d'or 5 et 6)

Par campagne : durée, règles, défauts, questions, faux écarts, défauts devenus tasks. Après **trois** campagnes sans
défaut `critique` ou `majeur` devenu task, la forge propose le retrait.

Le rejeu de nuit se juge à part, après **14 nuits** : durée, écarts nouveaux, faux écarts. Sans écart utile, la forge propose de
le réduire ou de le retirer.

## Limites assumées

- **Un dossier par campagne** : deux campagnes du même jour sur le même périmètre se confondraient.
- Un genre déclaré trop large cache un défaut voisin. C'est le prix du silence sur les écarts connus.
- `api-mail` seulement. Les écrans ne sont pas joués.
- Banc d'intégration : Redis y est un substitut sans mémoire, donc les défauts de cache échappent aux gestes.
- La méthode ne trouve que ce qu'une règle énonce : un besoin que personne n'a écrit reste invisible.
