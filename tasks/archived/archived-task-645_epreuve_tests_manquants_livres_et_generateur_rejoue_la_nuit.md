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
- [x] `agents/epreuve.md`, `.claude/commands/epreuve.md` et `CLAUDE.md` (section `/epreuve`, table des commandes) décrivent les
      règles 1 à 6 ; plus aucune mention « aucune task rédigée » sans son exception
- [x] `epreuve.py check` : tests de l'outil **vus rouges** sur l'outil d'avant pour un dossier sans `*TestsVerts` ni explication, un
      test rouge sans constat, un constat ni testé ni justifié, un `mutants.md` sans tri
- [x] `check` passe sur au moins une des campagnes du 2026-12-31, ou ses refus sont justes et listés
- [x] Une task écrite dans `tasks/onhold/` n'est prise ni par `/forge` ni par `lane.sh claim`, et son numéro n'est pas
      réattribué : vérifié

**Générateur de nuit**
- [x] Les quatre générateurs du 2026-12-31 sont dans api-mail avec leur montage ; les trois plus anciens sont intégrés ou écartés avec
      leur raison
- [x] Un `dotnet test` ordinaire de la solution joue le même nombre de tests avec et sans cette suite
- [x] Les graines fixes jouent le même nombre de cas et trouvent les mêmes genres déclarés sur deux VM, gestes simultanés exceptés
- [x] Chaque genre déclaré renvoie à un constat existant
- [x] **Preuve d'un écart** : un défaut volontaire sur une branche d'essai (`nightly.py run --ref`) fait remonter un constat avec
      sa règle et sa graine ; la même graine le rejoue ; le verdict e2e et `merge-check` ne changent pas
- [x] **Preuve du silence** : sur `develop`, un tir ne signale aucun genre déjà déclaré
- [x] Tests de `nightly.py` vus rouges : panne d'une épreuve sans effet sur le verdict e2e, borne de durée atteinte, genre déclaré
      disparu
- [x] Message Telegram : compteurs seulement, aucun contenu généré

**Frictions**
- [x] Les sept lignes de la partie 3 sont traitées ou écartées comme décidé, chacune avec son test d'outil quand un code change
- [x] Sabotages R2 et R5 de la rédaction rejoués : **vus** par l'outil corrigé
- [x] `epreuve.py mutation` donne un score sur les cibles d'une campagne, **sur une VM**, dans sa borne ; durée notée
- [x] `lane.sh` n'est pas modifié

**Livraison**
- [x] `python -m unittest Tools/epreuve/test_epreuve.py Tools/mutation/test_mutation.py Tools/e2e/test_nightly.py` vert
- [x] api-mail : build et suites existantes verts, diff limité à `tests/`, PR ouverte avec le label `awaiting-human-merge`
- [x] **L'humain a relu le diff du plan de contrôle avant le push** (règle d'or 7), quand aucun couloir n'a de task en `wip-` ni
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

## Develop log

**api-mail** (tests seulement, 16 fichiers) : kit partagé `tests/mss.mail.testing.shared/Epreuves/Epreuve.cs`, 13 générateurs de sept
campagnes (les quatre du 2026-12-31, plus rattachement patient, recherche et filtres, contacts et annuaire, intégrées sans
réécriture), `tests/epreuves.json` (générateurs, écarts connus reliés à leur constat).

**Forge** : `Tools/epreuve/rejeu.py` (nouveau), `epreuve.py`, `nightly.py`, `task-file.sh next`, `provision.sh`, playbooks.

- **Tests hors des suites ordinaires** : `[Fact(Explicit = true)]` de xUnit v3.
- **Rattachement patient, générateur corrigé** : son attendu datait d'avant task-613 (fiche née d'un message, mots du nom sans
  ordre) et signalait à tort 5 documents rangés chez le bon patient (R1).
- **Sabotages de la rédaction rejoués** (3 graines × 40 s) : R2 vu, R5 vu, au genre d'écart nouveau. L'ancien outil disait « pas vu ».
- **Tests de l'outil vus rouges** : sur l'ancien `epreuve.py`, 14 rouges sur 45 (livrables, sabotage, filet, copie durable) ; sur
  l'ancien `nightly.py`, les 3 tests d'épreuves.
- **`check --livrables` sur les campagnes publiées** : actions groupées et pièces jointes conformes. Refus justes : rédaction
  (E6, E7, E8, E10 sans test rouge ni raison), fils (E1 à E10 de même), pannes (de même, et tri des mutants incomplet), réglages
  (tri et liste par méthode absents).
- **Task en attente** : `task-file.sh path … todo` et `lane.sh claim` ne lisent pas `tasks/onhold/` ; `next` compte ce dossier,
  prouvé par `test_task_file.sh`.
- **Mesures restées sur les VM** : 4 lignes de forge-6 (campagne « réglages ») bloquaient son `pull.sh` depuis le 2026-12-31 (221
  commits de retard). Parties par un `lane.sh sync` ordinaire.

**Après la fusion de task-648** (`6c4c109b`, sans conflit) : le générateur de la rédaction suit la signature de chaque lecteur, et 7
écarts connus corrigés par 648 sont retirés de la liste (il en reste 136). Commits `ebc2f34b` et `a8a01fe2`.

- **Suites ordinaires** sur `a8a01fe2` : build sans erreur ni avertissement ; 10 399 verts, 0 rouge, 18 sautés.
- **Nombre de tests avec et sans la suite** : identique (application 5 338, intégration 283 sur le lot comparé).
- **Trois nuits d'essai**, e2e vert sur les trois, `merge-check` à 0 sur les trois comptes rendus :

  | VM | Branche | Écarts nouveaux | Connus | Vérifications | Épreuves | Nuit |
  |---|---|---|---|---|---|---|
  | forge-5 | sans défaut | 0 | 2 950 | 785 855 | 14,0 min | 110 min |
  | forge-4 | défaut volontaire | 1 (R5, graine 1036600086) | | 541 064 | 14,6 min | 112 min |
  | forge-6 | défaut volontaire | 1 (le même) | 2 439 | 475 156 | 14,9 min | 95 min |

- **Même graine rejouée** sur forge-4 : 1 cas, le même écart retrouvé.
- **Tirs fixes sur trois VM** : mêmes nombres de cas et mêmes genres pour les 13 générateurs. Seules différences : deux genres de gestes
  simultanés (carnet, rattachement), et le défaut volontaire.
- **Rejeu complet après 648** (poste, `ebc2f34b`) : 26 tirs, 158 097 cas, 530 407 vérifications, 7,9 min, 0 écart nouveau. Rédaction
  rejouée sur `a8a01fe2` : 272 cas, 8 200 vérifications, 0 écart nouveau, aucun écart connu disparu.
- **Nouveaux contrôles vus rouges** (deux défauts posés ensemble, puis retirés) : `SignedBody.ReplaceText` qui laisse l'ancienne
  signature → R4, R5 et R7 ; `SmtpService` qui n'appelle plus `SignIfNeededAsync` → R2. `TakeOverAsync` désactivé → 4 écarts.
- **Mutation sur VM** (forge-6) : 507 s, score rendu ; 66 mutants sur 390 non jugés dans la borne.
- **Tests des outils** : epreuve 53, mutation 68 (1 sauté), nightly 62, task-file 29, tous verts.
- **Limites** : `SignatureId` n'est pas transmis à l'envoi direct pour le choix « autre » ; la mise en forme n'est pas comparée entre deux
  lecteurs d'un brouillon. Les campagnes « pièces jointes » et « réglages » n'ont pas de générateur dans la nuit.
- **À examiner** : un tir long de 200 s a trouvé 4 écarts non déclarés, à trancher par l'humain (actions groupées R4 graine 1036900105, R5
  graine 1036900012 ; rattachement R4 graines 1036901015 et 1036901151).

Serena : indisponible pour cette étape (tests et Python), repli git grep.
frontend-design : sans objet (aucun gabarit, style ni libellé touché).
Aide : sans objet.

## E2E log

**E2E : vert** — suites complètes des deux clients et parité complète, jouées trois fois par les nuits d'essai (forge-4, forge-5,
forge-6), avant la fusion de task-648. Depuis, seuls des tests « à la demande » ont changé. Flaky : E2E-AI-001, E2E-FOLDER-007.
Quarantaine : E2E-COMPOSE-002.

## Code Review Summary

- **Passages 1 à 4** : APPROVED après deux reprises (B3, générateurs et outils).
- **Passage 5** (`ebc2f34b` et fusion `6c4c109b`) : CHANGES REQUESTED. B1 : une signature restée dans la seule version texte n'était vue
  par aucun contrôle.
- **Passage 6** (`a8a01fe2`) — APPROVED. B1 et S1 à S4 corrigés, aucun bloquant.

Sonar, mutation et lint : sans objet, aucun code de production changé. Règle 1b : sans objet.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/485 (`awaiting-human-merge`)

## Timings

*(généré par `tools/timing/report.sh --task task-645 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| /develop | ok | 3 h 11 min | 1 (19 s) | 31 (1 h 05 min) | — | api-mail 1B/31T |
| /merge | ok | 1 min 23 s | — | — | — | — |
| **Total cycle** | | **3 h 13 min** | **1 (19 s)** | **31 (1 h 05 min)** | **0 (0.0 s)** | |

## Merged

- **2027-01-02**, demande humaine `/merge 645 --i-tested`. api-mail : PR #485, squash `8abcec2d`. Forge : `a7b23b09`, relu par l'humain avant le push.
- Nuit e2e : verte au moment du merge.
- Mesure des épreuves de nuit : à relire après 14 nuits.
