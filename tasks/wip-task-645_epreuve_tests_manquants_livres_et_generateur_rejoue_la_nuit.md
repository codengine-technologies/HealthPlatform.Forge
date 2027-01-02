# task-645 — « /epreuve » livre les tests manquants et garde son générateur

**Repos**: forge, api-mail
**Couloir**: desktop-dev-x2c
**Dependencies**: done-task-642
**Type**: feat
**Catégorie**: TECHNIQUE
**Priorité**: normale
**Epic**: aucun

> Décision humaine du 2026-12-31, après les campagnes « fils de conversation », « rédaction », « actions groupées » et
> « pannes et coupures » (`Docs/audits/epreuves/2026-12-31-*/`) : une épreuve doit produire les tests manquants, et la forge le
> fait d'elle-même pour les suivantes.
>
> **`forge`** : `Tools/epreuve/`, `agents/epreuve.md`, `.claude/commands/epreuve.md`, `Tools/e2e/nightly.py`, `Tools/devvm/`,
> `CLAUDE.md`. **`api-mail`** : la suite `Epreuves/`, tests seulement, sur sa branche et sa PR.
>
> **Règle d'or 7, non négociable** : l'humain relit le diff du plan de contrôle **avant tout push** sur `develop`, et la PR
> api-mail avant le merge. Task du plan de contrôle : faite à la main sur le poste, jamais par `/pilote` ni `/forge`.
>
> **Dépendance** : task-642 pose le montage « rédaction » que le générateur réutilise. Les parties 1 et 3 n'en dépendent pas.

## 🩺 Explication métier — Point de vue du médecin

Une épreuve joue des milliers de gestes et vérifie des règles comme « aucun message n'est perdu ». Aujourd'hui, elle est jetée
après le rapport : un défaut qui revient trois mois plus tard ne serait pas vu. Désormais, elle laisse ses tests dans
l'application, et ses règles sont rejouées chaque nuit. Rien ne change à l'écran.

## Ce qui est établi

- `Tools/epreuve/epreuve.py` : `record_sabotage` compare le **total** des écarts de la règle au total du tir normal. Un sabotage
  tiré moins longtemps sort « pas vu » à tort (R2 et R5 de la rédaction, R2 et R7 des fils). Récidive : déjà vu dans la
  campagne « contacts et annuaire ». Les genres d'écart sont pourtant déjà enregistrés.
- `epreuve.py mutation` joue toute la suite `application` (plus de 5 200 tests) et dépasse sa borne sans aucun score.
  `Tools/mutation/mutation.py` sait déjà choisir les classes liées (`related_tests`, task-602), mais l'épreuve ne l'appelle pas. Avec
  les seules classes liées : 10 min (fils), 17 min 45 (rédaction).
- `copy_dir` range la copie sous le dossier temporaire du système : perdue au redémarrage.
- `graphify` n'est installé par aucun script de `Tools/devvm/` : `prepare` sort en 4 sur les VM.
- `lane.sh sync` embarque toujours `metrics/timings.jsonl`. C'est **voulu** (task-539) : sans cela, 180 lignes étaient restées
  sur forge-3. Les quatre campagnes l'ont contourné, et leurs mesures sont restées sur les VM.
- `Tools/repos/pull.sh` sort en 1 quand un clone est resté sur la branche d'une task archivée ; `Tools/repos/preflight.sh`
  sait le ramener, mais `/epreuve` ne l'appelle pas.
- Le kit `Epreuve.cs` s'arrête au temps, pas au nombre de cas : la même graine joue plus ou moins de cas selon la machine. La
  graine choisit aussi l'utilisateur de test.
- Les générateurs trouvent **aujourd'hui** des écarts connus (E1 à E16 selon la campagne) : rejoués tels quels, ils en
  trouveraient chaque nuit.

## Règles

### Partie 1 — Fin de campagne

1. **`/epreuve --suite` finit toujours par quatre livrables** dans le dossier de campagne :
   - les tests séparés en `*TestsVerts.cs.txt` et `*TestsRouges.cs.txt`. Chaque test rouge porte l'identifiant de son constat
     (`E3`). Un constat sans test rouge est nommé, avec la raison (question non tranchée, course) ;
   - `mutants.md` : score et cible, liste groupée par méthode, tri (mérite un test, à vérifier en intégration, équivalent
     ou sans intérêt) ;
   - `mutation.json`, `rapport.md`, `regles.md`, le générateur et son montage, comme aujourd'hui.
2. **`epreuve.py check` refuse** un dossier sans ces livrables, un test rouge sans constat, un constat ni testé ni justifié, un
   `mutants.md` sans tri. Un rapport refusé ne se publie pas.
3. **Publication** : le seul dossier de campagne, par `lane.sh sync`, qui y joint le journal de mesure.
4. **Une task « tests verts » est rédigée** par le flux de `/po`, sur le modèle de task-641 à 644 : tests publiés à intégrer, liste
   des mutants à couvrir (`fichier:ligne`, comportement attendu), preuve rouge exigée, tests rouges hors périmètre. Une
   seule par campagne ; aucune s'il n'y a rien à intégrer, et le compte rendu le dit.
5. **L'humain la valide avant qu'elle parte.** Elle est écrite dans `tasks/onhold/`, que ni `/forge` ni `/start` ne lisent. À
   l'accord de l'humain, elle passe dans `tasks/`. Le compte rendu donne son numéro et demande l'accord. Le calcul du
   prochain numéro libre tient compte d'`onhold/`.
6. **Les correctifs restent au choix de l'humain** : aucune task rédigée pour un constat. La règle « aucune task rédigée » ne change
   que pour la task « tests verts », partout où elle est écrite.

### Partie 2 — Le générateur rejoué la nuit

7. **Une suite à part dans api-mail** : les générateurs et le kit vivent dans un dossier `Epreuves/` de leur projet de tests. Ils
   ne tournent **pas** dans un `dotnet test` ordinaire, ni en CI, ni dans `/develop`, `/review`, `/sonar` ou `/mutation`.
   Une commande unique les joue.
8. **Périmètre de départ** : les quatre campagnes du 2026-12-31. Les trois plus anciennes qui ont publié un générateur
   (rattachement patient, recherche et filtres, contacts et annuaire) sont intégrées si elles compilent sans réécriture ; sinon,
   la raison est écrite.
9. **Deux tirs par nuit et par générateur** : des graines **fixes**, à nombre de cas fixe, pour la non-régression ; des graines
   **neuves**, tirées de la date et écrites au compte rendu, pour chercher du nouveau. Tout écart est rejouable par sa graine,
   sauf un geste simultané, et le compte rendu le dit.
10. **Écarts connus déclarés** : un fichier versionné liste, par règle et genre d'écart, le constat qui l'explique. Un genre
    déclaré est compté, pas signalé. Un genre déclaré que les graines fixes ne trouvent plus est signalé « corrigé ? à retirer
    de la liste » : le correctif d'un constat retire sa ligne.
11. **Un écart non déclaré sur une règle validée ou écrite remonte comme constat** : règle, genre, graine, plus petit exemple,
    campagne d'origine, merges depuis la dernière nuit sans écart. Sur une règle `proposée`, il est une question.
12. **Même automation** : `nightly.py run` joue les épreuves **après** les deux voies e2e et la porte, dans ses clones de nuit,
    dans une durée bornée (30 min au départ, à ajuster sur la mesure). À la borne, le compte rendu dit ce qui n'a pas été joué.
13. **Le verdict e2e ne change pas.** Un écart d'épreuve ne rend pas la nuit rouge et ne bloque pas `/merge` : il est écrit dans
    une section « Épreuves » du compte rendu et annoncé sur Telegram par des compteurs seulement. Une panne des
    épreuves donne « épreuves : outillage », sans toucher au verdict e2e.
14. **Le bot constate** : ni task, ni registre modifié, ni code. L'humain décide.

### Partie 3 — Frictions des campagnes

| Friction | Décision |
|---|---|
| Publication qui embarque `metrics/timings.jsonl` | **Écartée, comportement gardé** (task-539). `agents/epreuve.md` le dit : dossier + journal, sans contournement. Les mesures restées sur les VM partent au prochain `sync` de chacune ; le vérifier |
| `graphify` absent des VM | **Traiter** : version épinglée, installée par `Tools/devvm/provision.sh`. Si l'installation n'est pas possible sur les VM, retirer `carte` et `graphify` de l'outil et du playbook, avec la raison : pas d'état entre les deux |
| `mutation` joue toute la suite `application` | **Traiter** : reprendre `related_tests` de `Tools/mutation/mutation.py`, sans copie ; nommer les classes jouées |
| `filet` trop long | **Traiter** : tests unitaires d'abord, puis intégration ciblée sur les seuls défauts restants, puis une suite entière avec ces défauts posés ensemble. Un défaut non posé est une erreur d'outil |
| Sabotage jugé au total | **Traiter** : jugé au **genre** d'écart nouveau, ou au taux d'écarts par vérification. Refuser deux durées différentes |
| Copie jetable sous `/tmp` | **Traiter** : dossier durable de l'utilisateur, hors dépôts, `clean` inchangé ; les copies de plus de 14 jours sont signalées |
| Clone resté sur la branche d'une task archivée | **Traiter** : `/epreuve` joue `preflight.sh` avant `pull.sh`. `pull.sh` ne bascule toujours aucune branche |

## Hors périmètre

- Les correctifs des constats E1 à E16 et leurs tests rouges.
- L'intégration des tests verts des quatre campagnes : task-641 à 644.
- Rendre un écart d'épreuve bloquant pour `/merge` : à rediscuter après la mesure.
- Tout code de production d'api-mail.

## Definition of Done

**Fin de campagne**
- [ ] `agents/epreuve.md`, `.claude/commands/epreuve.md` et `CLAUDE.md` (section `/epreuve`, table des commandes) décrivent les
      règles 1 à 6 ; plus aucune mention « aucune task rédigée » sans son exception
- [ ] `epreuve.py check` : tests de l'outil **vus rouges** sur l'outil d'avant pour un dossier sans `*TestsVerts` ni explication, un
      test rouge sans constat, un constat ni testé ni justifié, un `mutants.md` sans tri
- [ ] `check` passe sur au moins une des campagnes du 2026-12-31, ou ses refus sont justes et listés
- [ ] Une task écrite dans `tasks/onhold/` n'est prise ni par `/forge` ni par `lane.sh claim`, et son numéro n'est pas
      réattribué : vérifié

**Générateur de nuit**
- [ ] Les quatre générateurs du 2026-12-31 sont dans api-mail avec leur montage ; les trois plus anciens sont intégrés ou écartés avec
      leur raison
- [ ] Un `dotnet test` ordinaire de la solution joue le même nombre de tests avec et sans cette suite
- [ ] Les graines fixes jouent le même nombre de cas et trouvent les mêmes genres déclarés sur deux VM, gestes simultanés exceptés
- [ ] Chaque genre déclaré renvoie à un constat existant
- [ ] **Preuve d'un écart** : un défaut volontaire sur une branche d'essai (`nightly.py run --ref`) fait remonter un constat avec
      sa règle et sa graine ; la même graine le rejoue ; le verdict e2e et `merge-check` ne changent pas
- [ ] **Preuve du silence** : sur `develop`, un tir ne signale aucun genre déjà déclaré
- [ ] Tests de `nightly.py` vus rouges : panne d'une épreuve sans effet sur le verdict e2e, borne de durée atteinte, genre déclaré
      disparu
- [ ] Message Telegram : compteurs seulement, aucun contenu généré

**Frictions**
- [ ] Les sept lignes de la partie 3 sont traitées ou écartées comme décidé, chacune avec son test d'outil quand un code change
- [ ] Sabotages R2 et R5 de la rédaction rejoués : **vus** par l'outil corrigé
- [ ] `epreuve.py mutation` donne un score sur les cibles d'une campagne, **sur une VM**, dans sa borne ; durée notée
- [ ] `lane.sh` n'est pas modifié

**Livraison**
- [ ] `python -m unittest Tools/epreuve/test_epreuve.py Tools/mutation/test_mutation.py Tools/e2e/test_nightly.py` vert
- [ ] api-mail : build et suites existantes verts, diff limité à `tests/`, PR ouverte avec le label `awaiting-human-merge`
- [ ] **L'humain a relu le diff du plan de contrôle avant le push** (règle d'or 7), quand aucun couloir n'a de task en `wip-` ni
      `review-`
- [ ] Mesure (règle d'or 5) : durée des épreuves de nuit, écarts nouveaux, faux écarts, relus après 14 nuits. Sans écart utile, la
      forge propose de réduire ou de retirer le rejeu (règle d'or 6)

## Manual Test Plan

1. Depuis la racine : `python -m unittest Tools/epreuve/test_epreuve.py Tools/e2e/test_nightly.py`. Tout passe.
2. Sur une VM libre, lancer un essai de nuit sur une branche qui porte un défaut volontaire :
   `python3 Tools/e2e/nightly.py run --ref api-mail=origin/{branche d'essai}`.
3. Ouvrir le compte rendu sous `metrics/e2e-nuit/essai/` : la section « Épreuves » nomme la règle, le genre et la graine, et le
   verdict e2e est séparé.
4. Refaire l'essai sans défaut : aucun écart signalé, seulement le nombre d'écarts connus.
5. Lire `agents/epreuve.md` : la fin de campagne dit quoi livrer, et que la task « tests verts » attend votre accord.
6. À la prochaine campagne réelle : la task apparaît dans `tasks/onhold/`, et rien ne démarre avant votre accord.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — outillage de la forge et tests automatiques, aucune fonctionnalité médecin.
- **Vague Ségur** : hors Ségur — qualité interne.
- **Exigences DSR honorées** : non applicable — aucun comportement produit ne change.
- **INS** : non applicable — patients et messages synthétiques seulement.
- **Authentification PS** : non applicable — identités fictives du banc.
- **Habilitations** : non applicable — les rôles joués sont simulés par le montage de test.
- **Interop CI-SIS** : non applicable — aucun échange réel.
- **Tracé PGSSI-S** : inchangé — les comptes rendus de nuit ne portent que des règles, des genres, des graines et des exemples synthétiques.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : non — bases et serveurs de messagerie jetables du banc.
- **AIPD / impact RGPD** : inchangé — aucune donnée réelle, ni dans les tests, ni dans les journaux, ni dans la PR.

## Notes pour la chaîne

- Pas de `.feature` (BDD abandonné, règle 1), ni de scénario e2e : aucun parcours médecin ne change.
- `CLAUDE.md` et les playbooks changent : nouvelle session de chat sur chaque VM ensuite.

## Branches

- `api-mail` (pushed) : feat/hpf-task-645-epreuve-tests-manquants-livres-et
- `forge` : plan de contrôle, sans branche ; diff relu par l’humain avant le push (règle d’or 7)

## Timings

*(généré par `tools/timing/report.sh --task task-645 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| **Total cycle** | | **34 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
