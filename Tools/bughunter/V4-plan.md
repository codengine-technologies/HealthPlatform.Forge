# BugHunter V4 — percer le plafond (plan du 2026-12-23)

> Plan à relire par l'humain. Rien n'est appliqué au-delà de la phase 0. Prérequis : la V3 (`V3.md`), relue et
> commitée. La V4 se branche sur sa file et ses états, elle ne la réécrit pas.

## 1. Le plafond, chiffré

- **14 fiches publiées sur `develop`** (584 à 600, hors 590 retirée comme doublon), **toutes sur api-mail**.
  client-angular n'est entré dans 600 qu'à la contre-analyse.
- **9 fiches examinées de près** : 3 justes, 5 corrigées (587, 588, 597, 599, 600), 1 doublon (590). L'humain les
  juge « assez proches des cas limites ».
- **Couverture** (`night status`, 2026-12-23) : 37 fonctionnalités sur 304 (12,2 %), 39 unités sur 15 986 (0,24 %).

Six causes :

| Cause | Effet |
|---|---|
| Il parcourt le **code** (unité = fichier + symbole), priorité aux unités les moins vues | une purge nocturne pèse autant que la boîte de réception |
| Ses 13 **axes** sont techniques (cas limites, concurrence, retries, fuite mémoire…) | son mandat même produit des cas limites |
| La gravité ne note que **l'effet**, jamais la **fréquence** | un en-tête hors norme jamais vu devient un défaut publié (599) |
| La preuve est un **xUnit en mémoire**, sans Docker | pas de vraie base, pas d'écran : effet à l'écran supposé, clients hors champ |
| Le **même modèle** découvre et relit (Codex, deux VM) | mêmes angles morts |
| Aucun **apprentissage** des verdicts humains | les mêmes erreurs de fiche reviennent |

## 2. Pourquoi la cage refuse Docker, et comment l'ouvrir sans la défaire

Le problème n'est pas Docker. C'est l'**accès au démon** :

1. **Le socket Docker vaut root sur la VM.** Un processus qui parle au démon lance un conteneur qui monte `/`, lit
   `~/.forge-vm.env` (jetons GitHub, Azure, Telegram, secrets de l'AppHost) et sort de la cage. Et tout ce que Codex
   lit part chez OpenAI.
2. **Les fixtures d'intégration lisent les secrets** : `DotEnvLoader` charge `Api/Mail/.env`. Il est absent des clones
   d'audit, mais présent dans les clones des couloirs.
3. **Le démon est partagé** avec le couloir (`/e2e`), la nuit e2e et les conteneurs persistants d'Aspire : mêmes
   ports, mêmes réseaux.
4. **Les données** : la décision du 2026-12-20 n'envoie à OpenAI que du code versionné. Les jeux `JEUX_TESTS_FULL` et
   la base e2e du couloir n'en sont pas.

**Principe de la V4 : Codex décide, un exécutant de confiance agit.** La cage reste telle qu'elle est. Codex n'a
jamais le socket. Il écrit une **preuve déclarative** (données à injecter, gestes, vérifications) et, au besoin, un
test. Un exécutant écrit par la forge, hors cage, la joue dans un **monde Docker jetable et sans secret**, puis ne lui
rend que les verdicts et les valeurs observées sur des données synthétiques.

## 3. Le banc de preuve

### 3.1 Un monde jetable par VM

- Utilisateur Linux dédié `bughunter`, **Docker rootless** à lui : démon distinct de celui du couloir, aucun accès à
  `~/.forge-vm.env` ni aux clones du couloir. Plage de ports propre, réseau Docker interne sans Internet.
- Images préchargées depuis le cache de la VM (`pgvector/pgvector:pg16`, Redis, Dovecot ou GreenMail, OpenLDAP). Pas
  de téléchargement pendant une preuve.
- Seulement sur une VM libre (`nightly.py busy`), comme aujourd'hui.
- **Profil AppHost `bughunter`** : IA simulée, aucune clé, Keycloak de test, session de test du socle e2e (identité
  fictive). Les données ne viennent que des corpus versionnés (`MailboxCorpus`, `CdaSampleCorpus`) et de ce que Codex
  décrit.

### 3.2 Trois niveaux de preuve

| Niveau | Ce que Codex écrit | Ce que l'exécutant joue | Ce qu'il prouve |
|---|---|---|---|
| **Unitaire** (actuel) | un `[Fact]` xUnit | dans la cage, deux rejeux | une branche de code |
| **Intégration** | un test dans `mss.mail.integration.tests`, avec les fixtures existantes (`PostgreSqlFixture`, Redis, Dovecot) | hors cage, sous `bughunter`, `DotEnvLoader` sans `.env`, TRX filtré | le comportement sur la **vraie base**, par la vraie pile HTTP (règle 1b) |
| **Parcours** | une preuve déclarative : `seed`, `actions`, `assertions` (§ 3.3) | stack montée (`run.mjs --serve-only`, profil `bughunter`) | l'effet **à l'écran** et **en base** |

Un défaut majeur exige au moins le niveau intégration. Un effet à l'écran ne s'affirme qu'au niveau parcours.

### 3.3 La preuve déclarative de parcours

```yaml
seed:                       # appliqué par un injecteur de confiance
  imap:                     # messages déposés dans la boîte de test (GreenMail ou Dovecot)
    - folder: INBOX
      headers: { Message-ID: " cible@exemple.test ", From: "Labo <labo@exemple.test>" }
      body: corpus:hprim-simple
  sql:                      # instructions dans la base jetable de la boîte, rôle sans superutilisateur
    - "UPDATE ... SET ..."
actions:                    # HTTP avec la session de test ; deux sessions = deux postes
  - { as: poste-1, call: "POST /api/v1/mails/search/bulk-move", body: {...} }
  - { as: poste-2, call: "POST /api/v1/mails/move", body: {...}, concurrent: true }
  - { as: poste-1, ui: mobile, spec: preuve.spec.ts }   # Playwright, pour l'écran
assertions:
  - { response: 1, status: 200, json: "$.moved", equals: 1 }
  - { sql: "SELECT count(*) FROM ...", equals: 0 }       # lecture seule, délai borné
  - { ui: "data-testid=bulk-move-result", text: "1 message déplacé" }
```

C'est ce qu'il manquait :
- **injecter en base les données choisies par BugHunter** : par IMAP, comme un vrai message, ou par SQL dans la base
  jetable ;
- **vérifier en base** : `SELECT` seulement, sous un rôle en lecture seule ;
- **voir l'écran** : Playwright sur le client mobile ou Angular ;
- **jouer deux postes à la fois** : la concurrence prouvée sur la vraie pile, et non simulée par un double.

### 3.4 Sécurité, prouvée avant chaque campagne (comme `audit.py verify`)

- Codex n'a ni socket, ni variable secrète. L'environnement de l'exécutant est vide.
- `bughunter` ne lit pas `~/.forge-vm.env`. Le réseau de la stack est interne.
- Le rôle SQL de l'injecteur n'est pas superutilisateur : ni `COPY … PROGRAM`, ni extension. Les assertions passent
  par un rôle en lecture seule.
- Le Playwright écrit par Codex tourne sous `bughunter`, dans le seul réseau de la stack.
- Ne repart vers OpenAI que du code versionné et des résultats sur des données synthétiques.

## 4. Chercher là où le médecin souffre

- **L'unité devient un parcours** : les 139 scénarios du catalogue e2e, suivis de l'écran jusqu'à la base, plutôt
  qu'un fichier isolé.
- **Les axes techniques deviennent des moyens. Les questions deviennent celles du médecin** :
  - « Mon action a-t-elle eu l'effet annoncé ? »
  - « Ce que je vois est-il juste et à jour ? »
  - « Mon message est-il parti, une fois, au bon destinataire ? »
  - « Si ça échoue, le sais-je, et sais-je quoi faire ? »
  - « Est-ce que je retrouve ce que je cherche ? »
  - « Mon geste est-il tracé à mon nom ? »
- **Poids par exposition** : socle et parcours quotidiens d'abord, tâches de fond en dernier.
- **Graines réelles**, qui rapportent bien plus qu'un balayage :
  - les constats de recette (`## Retours de recette`) ;
  - les rouges et les instables de la nuit e2e ;
  - les erreurs 500 et les exceptions que Seq enregistre pendant les nuits e2e (route, type d'exception, compte ;
    aucun contenu).

  Chaque graine produit une question : « Trouve les frères de ce défaut réel. »
- **Les clients entrent dans le champ** : le niveau parcours rend leurs défauts publiables. L'archivage d'office des
  défauts mineurs côté client (`CLIENT_MINOR`) se retire.

## 5. Juste à la source

- **Fréquence** (phase 0, faite) : le brief exige « Fréquence : … » et « Écran : … », et la revue refuse un défaut rare
  classé majeur. La V4 ajoute aux objections de la V3 : `UNREALISTIC_TRIGGER`, `UNPROVEN_SCREEN_EFFECT`,
  `INCOMPLETE_SCOPE`.
- **La contre-analyse par Claude remonte avant la publication** : nouvel état V3 `CLAUDE_REVIEW_PENDING`, entre
  `READY_FOR_TASK` et `TASK_CREATED`. Il est joué sur le poste (Claude Code, lecture seule, comptages en base). La porte
  de `/start` devient un filet, puis se retire si elle ne retient plus rien.
- **Une fiche par cause** : une fois un défaut trouvé, la découverte liste les sites de même cause et les met dans la
  même fiche (leçon de 600).
- **Le test de la fiche est une preuve, pas le test de non-régression** : au niveau intégration, il devient
  directement le test de la règle 1b.

## 6. Apprendre des verdicts

Une table `bh_verdicts` enregistre, par fiche, chaque verdict de la contre-analyse et chaque décision humaine, avec
son motif : improbable, écran inventé, périmètre étroit, titre trompeur, doublon, juste. Les cinq motifs les plus
fréquents entrent dans le brief comme contre-exemples, revus à chaque vague.

## 7. Mesure (règle d'or 5) et retrait (règle d'or 6)

| Indicateur | Aujourd'hui | Cible proposée |
|---|---|---|
| Fiches justes sans retouche | 3 sur 9 | 7 sur 10 |
| Fiches retenues par la porte (registre, doublon, écarter) | 1 sur 2 contre-analysées (599) | en baisse, vers 0 |
| Fiches sur un défaut courant ou occasionnel | à mesurer par les contre-analyses | 8 sur 10 |
| Fiches touchant un client | 0 sur 14 | une sur trois |
| Heures de VM par task acceptée | à mesurer (`bh_jobs`) | suivi, sans cible |
| Défauts vus en recette ou au HAG dans un territoire déclaré vu | non suivi | suivi, chaque cas devient une graine |

Retraits prévus :
- la porte de `/start`, après 20 fiches sans rétention ;
- le niveau parcours, s'il ne publie rien de plus que l'intégration en trois vagues ;
- un axe qui ne produit rien en dix vagues.

## 8. Phases

| Phase | Contenu | Condition de sortie |
|---|---|---|
| **0** (faite, 2026-12-23) | Porte `/contre-analyse` à `/start`, matrice gravité × fréquence, fréquence et écran dans le brief | relue par l'humain, poussée |
| **1** | V3 relue, commitée, en ASSISTED ; contre-analyse déplacée avant publication ; nouvelles objections | 10 fiches passées par la nouvelle file |
| **2** | Banc intégration : utilisateur `bughunter` et Docker rootless sur une VM pilote, recette de sécurité, puis les six VM par `provision.sh` | isolement prouvé, une preuve d'intégration rouge rejouée deux fois |
| **3** | Banc parcours : profil AppHost `bughunter`, injecteur IMAP et SQL, assertions en lecture seule, HTTP à deux postes, Playwright | un défaut client publié et confirmé en recette |
| **4** | Ciblage par parcours et graines réelles ; retrait de `CLIENT_MINOR` | trois vagues mesurées |
| **5** | Apprentissage (`bh_verdicts`), bilan chiffré, décisions de garder ou retirer | rapport à l'humain |

## 9. Décisions humaines (prises le 2026-12-23)

1. **Docker : oui, par l'exécutant de confiance.** Docker rootless sous un utilisateur dédié, jamais le socket à
   Codex, isolement prouvé avant chaque campagne. Pilote sur une VM, puis les six.
2. **Injection : IMAP et SQL encadré.** Messages déposés par IMAP, plus des instructions SQL dans la base jetable sous
   un rôle sans superutilisateur (ni `COPY … PROGRAM`, ni extension). Pas de SQL libre en propriétaire.
3. **Playwright écrit par Codex : oui, encadré.** Une spec par preuve, utilisateur sans secret, réseau interne de la
   stack seulement, deux rejeux sur deux VM.
4. **Graines Seq : oui, en résumés.** Route, type d'exception et compte, filtrés par le coordinateur ; constats de
   recette et rouges de la nuit e2e en plus.
5. **Ordre : la V3 d'abord.** Recette de la V3 sur une VM libre, ASSISTED sur 5 dossiers majeurs, puis la V4 se
   branche sur ses états.

## 10. Risques

- **Coût de VM** : monter une stack par preuve coûterait trop cher. Prévoir un montage par vague, et une base clonée
  par preuve depuis une base gabarit (`CREATE DATABASE … TEMPLATE`). Coût à mesurer en phase 2.
- **Faux verts de parcours** : un bundle client périmé servi tel quel (piège déjà vu en e2e). L'exécutant prouve la
  recompilation.
- **Instabilité des specs générées** : deux rejeux sur deux VM, comme aujourd'hui. Une preuve instable n'est jamais
  publiée.
- **Conflits avec les couloirs** : réglés par le démon distinct, la plage de ports propre et `nightly.py busy`.
