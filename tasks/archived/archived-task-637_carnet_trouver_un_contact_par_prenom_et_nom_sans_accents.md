# task-637 — [BUG] « Marie Durand » ne trouve personne dans le carnet de contacts

**Repos**: api-mail, client-mobile, client-angular
**Reprises**: 2
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, courant)
**Epic**: E022
**Origine**: épreuve du 2026-12-30, constat E9 (`Docs/audits/epreuves/2026-12-30-contacts-annuaire/rapport.md`), règle R6 validée par l'humain le 2026-12-30

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous écrivez à une consœur qui est dans votre carnet. Dans le champ des destinataires, vous tapez « Marie Durand ».

### Le problème

L'application ne propose personne. « Durand » seul la trouve, « Marie » seul aussi, mais pas les deux ensemble. De même,
« Lefevre » ne trouve pas « Lefèvre ».

### Le risque pour vous

Vous croyez le contact absent. Vous le créez une seconde fois, ou vous tapez l'adresse à la main, avec un risque d'erreur de
destinataire.

### Le comportement attendu

Vous tapez le nom, le prénom ou les deux, dans l'ordre que vous voulez, avec ou sans accents : le contact apparaît, dans le
carnet comme à la rédaction.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Un contact du carnet se trouve par son nom, son prénom ou les deux, dans n'importe quel ordre, avec ou sans accents, partout
où l'application cherche dans le carnet.

## Règles métier

- **R1** — Chaque mot tapé doit se trouver dans la fiche : nom, prénom, organisation, adresse MSSanté ou RPPS. L'ordre des
  mots ne compte pas, et deux mots peuvent venir de deux champs (« Durand CHU »). Un mot de plus réduit la liste.
- **R2** — Les accents, les majuscules et les espaces en trop sont sans effet, dans le texte tapé comme dans la fiche. Un
  accent écrit autrement par un Mac ou un iPhone, « œ » et « oe » se valent (étend RG-E022-01 au carnet).
- **R3** — Le trait d'union et l'apostrophe, droite ou courbe, valent un espace : « jean pierre » trouve « Jean-Pierre »,
  « d’arcy » trouve « D'Arcy ».
- **R4** — Un début ou un morceau de mot suffit, comme aujourd'hui. **Aucun mot tapé n'est ignoré**, même court : « Li » ou
  « Le » sont des noms.
- **R5** — Une adresse tapée se cherche d'un seul tenant : elle ne rend que les fiches qui la portent. « % » et « _ » restent
  des caractères ordinaires.
- **R6** — À la rédaction, un contact trouvé par son nom et qui a une adresse par défaut n'est proposé qu'avec celle-ci, même
  si le nom est tapé sans accents ou dans l'autre ordre (règle de task-379).
- **R7** — Les contacts trouvés par leur nom ou leur organisation restent en tête de liste, comme aujourd'hui.
- **R8** — Le texte tapé n'est pas écrit dans les journaux techniques : le carnet contient aussi des patients.

## Ce qui est établi

Révision `2ab636e0` d'api-mail, `22d4ea80` de client-mobile, `e85da1dd` de client-angular.

**Exécuté par l'épreuve**, sur la vraie route et une vraie base PostgreSQL :

| Cas | Graine |
|---|---|
| Prénom puis nom | 10000011 |
| Nom puis prénom | 10000070 |
| Sans accents | 10000594 |
| Accents écrits par un Mac | 10000013 |

Un nom ou un prénom seul, écrit avec ses accents, est trouvé. Aucun test existant ne rougit quand le prénom est retiré de la
recherche (défaut volontaire R6 du rapport).

**Lu dans le code, non exécuté** :
- `ContactRepository.cs`, `SearchAsync` (l. 315-346) : le texte entier est comparé à chaque champ séparément par `ILike`, qui
  n'ignore que la casse. Le tri `MatchesName` (l. 348) a la même limite.
- `ContactController.cs` (l. 119 et 125) écrit le texte tapé dans les journaux techniques.
- **Écrans qui lisent `GET /api/v1/Contact/search`** : le carnet de weda2 ; la rédaction, sur weda2 et mobile ; le champ « De »
  de la recherche de messages, dans weda2 ; l'assistant IA du mobile, qui vérifie qu'une adresse est au carnet ; l'outil
  `search_contacts` d'`api-mcp`.
- **La liste des contacts du mobile n'appelle pas cette route** : elle filtre sur place (`contacts.page.ts`, `matchesTerm`,
  l. 1025). Le texte y est cherché d'un seul tenant et les accents comptent. Corriger le serveur ne la corrige pas.
- **Suggestions de destinataires** (`contactRecipientSuggestions`, un fichier par client) : `matchesName` compare lui aussi le
  texte entier, accents compris. Si seul le serveur est corrigé, « lefevre » trouvera Lefèvre, mais l'écran croira que le
  médecin tape une adresse et proposera ses autres adresses en plus de l'adresse par défaut. D'où R6.

## Périmètre

La recherche dans le carnet : la route ci-dessus, la liste des contacts du mobile et les suggestions de destinataires des deux
clients. Aucun changement de contrat : `api-mcp` profite du correctif sans modification.

**Hors de la task** :
- la recherche dans l'annuaire national (E10, E11) et les autres constats de l'épreuve ;
- chercher par spécialité, alors que le champ de weda2 l'annonce, et par RPPS dans la liste du mobile : la fiche d'aide dit déjà
  ces deux limites ;
- ignorer un titre tapé (« Dr Durand ») ;
- tolérer une faute de frappe ;
- `client-blazor`, non examiné.

## Pistes de correction

- La normalisation existe : `search_normalize` en base, `SearchTerms.Normalize` en C#. Lire d'abord
  `texte-tape-compare-normalise` dans `conventions/csharp.md` : ordre entre normalisation et jokers, espaces insécables.
- **Piège** : `SearchTerms.Parse` écarte les mots de moins de trois lettres et les mots courants. L'employer ici violerait R4.
- **Piège** : découper une adresse sur ses points et son « @ » violerait R5.
- Côté mobile, une seule règle partagée par la liste et les suggestions ; `normalize` existe dans
  `attachment-reminder.util.ts`.

## Definition of Done

- [x] Build et suite complète verts sur api-mail, client-mobile et client-angular.
- [x] Test d'intégration de bout en bout pour `GET /api/v1/Contact/search` : « Marie Durand » et « Durand Marie » rendent la
      fiche de Marie Durand, lue dans la réponse réelle ; Marie Martin et Paul Durand n'y sont pas. Vu rouge (règle 1b).
- [x] Même test pour R2 : sans accents, en majuscules, accents écrits autrement dans le texte tapé puis dans la fiche, « œ »,
      espaces en trop. Vu rouge, ou prouvé par mutation si le cas passait déjà.
- [x] Même test pour R1 (deux mots de deux champs), R3 et R4 (nom de deux lettres, avec un prénom). Vu rouge.
- [x] Même test pour R5 et R7 : une adresse entière ne rend que sa fiche, « % » et « _ » sont littéraux, l'ordre de la liste est
      gardé. Preuve par mutation si déjà verts.
- [x] Cas d'échec : un nom absent du carnet, un texte vide ou fait d'espaces rendent une liste vide.
- [x] Le prénom seul trouve la fiche : test joint à l'épreuve (`ContactsTestsAjoutes.cs.txt`, R6), ajouté à api-mail et vu rouge
      par mutation.
- [x] La règle devient un test permanent : cas générés, réduits, graine fixe. Les quatre graines du tableau rejouées ne montrent
      plus d'écart.
- [x] R8 : aucun texte tapé dans les journaux de la route, prouvé par un test vu rouge.
- [x] Mobile, liste des contacts : tests unitaires de R1 à R5 sur le filtre, vus rouges. Le RPPS y reste hors recherche.
- [x] Mobile et weda2, suggestions : tests unitaires de R6 sur un contact à deux adresses dont une par défaut, trouvé par
      « lefevre » et par « durand marie ». Une adresse précise tapée reste proposée (task-379).
- [x] Vitesse : temps de la route mesuré avant et après sur un carnet de 2 000 fiches, au `## Develop log`. Un temps supérieur au
      double d'avant est signalé en tête de la PR.
- [x] Scénario E2E-CONTACT-006 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans
      les deux clients : un contact au nom accentué est trouvé par « nom prénom » sans accents dans le carnet, puis proposé à la
      rédaction par le même texte.
- [x] Trou du filet : ce scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Fiche d'aide `Api/Mail/docs/aide/contacts.md` mise à jour (« tapez le nom ou le prénom, pas les deux ensemble » et « tient
      compte des accents » ne sont plus vrais), `python Tools/aide/aide.py check --task task-637` vert.
- [x] Prévention : `texte-tape-compare-normalise` (`conventions/csharp.md`) complétée, avec les filtres faits dans l'écran ;
      occurrence comptée.
- [x] `python Tools/contracts/contract_impact.py check` : aucun impact.

## Manual Test Plan

Monter la task sur le poste : `/recette task-637`. Dans le carnet de la boîte de test, créer un contact fictif « Hélène
Lefèvre-Durand » avec deux adresses de test, la seconde par défaut.

1. Dans weda2, menu **Contacts**, taper « Hélène Lefèvre », puis « lefevre helene ». **Attendu** : la fiche apparaît les deux fois.
2. Taper « lefevre durand », sans trait d'union. **Attendu** : la fiche apparaît.
3. Taper « Hélène Martin ». **Attendu** : la fiche n'apparaît pas.
4. Ouvrir **Nouveau message**, taper « lefevre helene » dans « À ». **Attendu** : une seule proposition, l'adresse par défaut.
5. Taper le début de l'autre adresse. **Attendu** : elle est proposée aussi.
6. Sur mobile, **Paramètres**, **Contacts** : refaire les étapes 1 à 3. Puis, à la rédaction, les étapes 4 et 5.
7. Dans weda2, recherche de messages, champ **De** : taper « lefevre helene ». **Attendu** : le contact est proposé.
8. Supprimer le contact de test.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'une recherche existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — l'INS n'est ni cherchée ni affichée par cette recherche. Le nom sert à trouver une fiche, jamais à
  identifier ou à rattacher un patient
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; le carnet appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — la lecture du carnet à la frappe est exemptée de trace (`TraceExempt`), ses modifications restent
  tracées au nom de la personne réelle, 3 653 jours. Le texte tapé sort des journaux techniques (R8)
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes ; moins de données dans les journaux


## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-635-notification-biologie-anormale-envoyee (task-635 en archived-) → develop @2ab636e0 ;
> `client-mobile` même branche → develop @22d4ea80 ; `client-angular` même branche → feature/nova-mss-weda-integration @e85da1dd.

- `api-mail` (pushed) : fix/hpf-task-637-carnet-trouver-un-contact-par-prenom-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-637-carnet-trouver-un-contact-par-prenom-et
- `client-mobile` (pushed) : fix/hpf-task-637-carnet-trouver-un-contact-par-prenom-et — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-637-carnet-trouver-un-contact-par-prenom-et
- `client-angular` (pushed, TFS) : fix/hpf-task-637-carnet-trouver-un-contact-par-prenom-et — depuis feature/nova-mss-weda-integration

## Develop log

**Commits** : api-mail `10444daa`, client-mobile `2151a0b`, client-angular `02379a11` et `a4c0cf35` (branche `fix/hpf-task-637-…` des trois dépôts).

**Ce qui change**
- api-mail : `ContactSearch` (nouveau) lit la fiche entière, normalisée par la base (`search_normalize`), et exige **chaque** mot
  tapé. Trait d'union et apostrophe séparent les mots ; une adresse reste entière ; jokers échappés après la normalisation.
  `ContactController` n'écrit plus le texte tapé dans les journaux (R8).
- client-mobile : filtre du carnet et suggestions de rédaction ; client-angular : suggestions de rédaction. Même règle dans les deux
  (`contact-search.util.ts`). Le carnet de weda2 passe par la route : rien à changer dans son écran.

**Preuves rouges (règle 1b)**
- `ContactSearchEndpointIntegrationTests` (45 cas, route réelle et PostgreSQL) : 36 rouges sur l'ancien code, dont 3 par le montage du
  test et non par le défaut (texte vide). Vert après.
- Mutations, chacune posée puis retirée : prénom retiré → 22 rouges, dont `TheFirstNameAlone_FindsTheContact` ; jokers non échappés → 4 ;
  adresse découpée → 3 ; tri « nom d'abord » retiré → 3 ; garde du texte vide retirée → 1 ; adresses retirées → 7.
  Une septième (trait d'union de la fiche) restait **verte** : le code visé était inutile, il a été retiré.
- Clients : 3 cas de liste et 3 cas de suggestion rouges sur l'ancien code mobile, 3 cas de suggestion sur weda2.
- Épreuve du 2026-12-30 rejouée dans une copie jetable : graines 10000011, 10000070, 10000594 et 10000013 sans écart, puis 321 cas
  nouveaux (3 852 vérifications), aucun écart. Test permanent : 600 tirages, graine 637, avec réduction.

**Vitesse de la route, 2 000 fiches** (médiane de 20 appels, même machine, avant → après) : nom absent « Durand1999 » 54 → 42 ms ;
« durand » (256 fiches) 120 → 111 ms ; « Marie Durand » 54 ms (0 fiche) → 53 ms (26 fiches) ; « zzz » 25 → 38 ms ; une adresse 53 → 42 ms ;
« cabinet » (2 000 fiches) 294 → 334 ms. **Aucun cas ne double.**

**E2E-CONTACT-006** : vu rouge sur les deux clients avec l'ancien code des trois dépôts (« la recherche ne garde qu'un contact » : 0 au
lieu de 1), puis vert sur les deux avec le correctif. Le rouge prouve le carnet ; la règle R6 en rédaction est prouvée par les tests
unitaires des deux clients.

**Contrôles**
- `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular).
- Aide : fiche mise à jour (contacts). `aide.py check --task task-637` vert. Questions rejouées contre le vrai modèle et relues : les 10 voisines
  (`633-40` à `633-49`), justes pour les contacts ; trois questions propres à la task (nom et prénom ensemble, accents, RPPS sur mobile),
  justes. `633-49` (message archivé, autre fiche, non touchée) reste sans réponse.
- Passe qualité : relue sur les trois dépôts, sans agents, aucun changement à faire.
- Serena : disponible mais oublié au premier passage, repli `git grep`. Les appelants ont été relus par Serena en revue.
- frontend-design : sans objet (ni gabarit, ni style, ni libellé).
- Prévention : `conventions/csharp.md` (`texte-tape-compare-normalise`, occurrence 2) et `conventions/e2e.md` (trous du filet).

**Suites complètes** : api-mail 10 042 cas (4 projets unitaires, intégration en 5 parts), client-mobile 2 670, client-angular vertes. Deux
tests d'api-mail, étrangers à la task, sont tombés une fois puis ont été rejoués au vert :
- `LockImapFolderAsync_WhenCancelledAsTheLockIsGranted…`, instable connu ; projet entier rejoué, vert ;
- `HelpEndpointIntegrationTests.NothingOfTheQuestionNorOfTheAnswer…` (task-634) : le test recopie une file de journaux pendant qu'elle se
  remplit encore. Classe rejouée, verte. **À corriger dans une task à part** (règle 6).

Vert marqué sur les trois dépôts (`green.py mark`).

### Reprise 1 après /review
- **B1** (R8) : texte tapé remis dans la ligne « Found » de `ContactController.SearchAsync` → `TheTypedText_IsNeverWrittenInTheLogs` échoue
  sur `Assert.DoesNotContain` (1 rouge, 44 verts). Mutation retirée. Le code de production était juste.
- **S1** : `ı ð þ ħ ŋ` lus comme en base sur les deux clients. Test « lit les lettres étrangères comme la base », rouge avec les anciennes
  tables.
- **S2** : dans E2E-CONTACT-006, l'adresse non désignée porte « lefevre », et « lefevre » seul est tapé aussi. Avec les anciennes suggestions et
  le serveur corrigé : 2 adresses au lieu d'une, rouge sur les deux clients. Vert avec le correctif. Version 1 gardée : jamais livrée.
- **S3** : ligne Serena corrigée.
- Commits : api-mail `adda2a13` (catalogue seul), client-mobile `cbabaaa`, client-angular `abc31a35`. Suites complètes des deux clients
  rejouées, vert marqué. api-mail : aucun code changé, vert non remarqué ; `/sonar` rejoue la suite.
- Prévention : `conventions/csharp.md`, une preuve rouge se lit sur l'assertion visée.
- Passe qualité : sans objet, quelques lignes.

### Reprise 2 après /review
- **B2** : dans E2E-CONTACT-006, un nom que personne ne porte est tapé entre les deux textes, et la liste doit se vider. Preuve : réponse vide
  simulée pour le seul « nom prénom » en rédaction → rouge sur ce texte, sur les deux clients ; simulation retirée → vert sur les deux.
- Commits : client-mobile et client-angular, spec e2e seule. Builds et suites complètes rejoués, vert marqué.
- Prévention : `conventions/e2e.md`, `deux-saisies-memes-attendus`. Serena : sans objet (specs e2e seules).

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (4 recherches). Code : api-mail `10444daa`, client-mobile `2151a0b`, client-angular `a4c0cf35`.
Contrats : aucun impact (api-mcp, client-mobile, client-angular). Aide : fiche mise à jour (contacts), relue contre le diff : exacte.
Règle 1b : R1 à R5 et R7 prouvés par `ContactSearchEndpointIntegrationTests` (rouge sur l'ancien code ou par mutation) ; R6 par les
tests unitaires des clients. R8 : test présent, preuve rouge manquante (B1).

#### À corriger par la reprise
- **B1 (bloquant)** : `TheTypedText_IsNeverWrittenInTheLogs` était rouge sur l'ancien code parce qu'aucune fiche n'était trouvée, pas à
  cause du journal. Remettre le texte tapé dans la ligne de journal, voir échouer l'assertion sur les journaux, retirer, consigner.
- **S1** : les deux clients ne ramènent pas `ı ð þ ħ ŋ` comme la base (« yildiz » ne trouve pas Yıldız sur le mobile).
- **S2** : à la rédaction, E2E-CONTACT-006 ne peut pas révéler une régression de R6. Mettre `lefevre` dans l'adresse non désignée et
  taper aussi « lefevre » seul.
- **S3** : ligne Serena du `## Develop log` sans raison.

#### Arbitrage humain
Aucun.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (3 recherches). B1, S1 et S3 corrigés ; S2 corrigé, mais sa correction introduit B2. Contrats : aucun
impact. Aide : fiche mise à jour (contacts).

#### À corriger par la reprise
- **B2 (bloquant)** : à la rédaction, E2E-CONTACT-006 tape deux textes aux mêmes attendus. La liste du premier est encore affichée quand le
  second est vérifié : « nom prénom » n'est plus prouvé. Rattacher chaque texte à sa propre réponse et à sa propre liste, sur les deux
  clients, preuve rouge comprise, et consigne dans `conventions/e2e.md`.

#### Arbitrage humain
Aucun.

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

Relecteur : `reviewer`. Serena : sans résultat (3 appels), repli `git grep` ; aucun code de production dans la reprise. B2 corrigé et prouvé.
Contrats : aucun impact. Aide : fiche mise à jour (contacts).

- `approved at` api-mail : `adda2a13`
- `approved at` client-mobile : `f9248772`
- `approved at` client-angular : `1bb9d8b3`

Suggestions, hors périmètre (tasks à part, règle 6) :
- weda2, rédaction (`mail-compose.component.ts:1146`) : une requête par frappe, sans annuler la précédente. Une réponse en retard peut
  remplacer la bonne liste. Défaut antérieur à la task.
- api-mail : `HelpEndpointIntegrationTests.NothingOfTheQuestionNorOfTheAnswer…` instable (file de journaux recopiée pendant qu'elle se remplit).

### Passage 4 (validation finale) — APPROVED

- Aucun commit depuis l'approbation (`/sonar`, `/mutation` et les lints n'ont rien changé) : rien à relire.
- Build + tests : vert de /sonar réutilisé (api-mail `adda2a13`), vert de /develop réutilisé (client-mobile `f9248772`).
- client-angular : `feature/nova-mss-weda-integration` fusionnée sans conflit (`ea2ec71f`, 4 commits, aucun fichier commun avec la task).
  Build et suite complète rejoués après la fusion, verts. `/e2e` a joué `1bb9d8b3`, avant cette fusion.
- DoD : toutes les cases tenues. Verrous 1b et e2e tenus. Contrats : aucun impact. Aide : fiche mise à jour (contacts).

## Sonar log

- Analyse sur api-mail `adda2a13`, SonarQube 26.12.
- Phase 1 (new code) : ✓ Quality Gate OK, new_coverage = 100 % (cible 95 %), 0 anomalie, 0 hotspot, aucune correction nécessaire.
- Phase 2 (legacy) : non jouée (optionnelle, hors du périmètre de ce correctif).
- Build / tests en Release avec couverture : 10 022 réussis, 20 ignorés, 9 rapports. Un rouge propre à la couverture, déjà connu
  (`Sanitize_AParseWithinTheBudget_IsAnalysed`, budget de temps) : projet rejoué sans couverture, vert.
- `conventions/csharp.md` : rien à ajouter au titre de Sonar.

### KPIs qualité (baseline → final)

La baseline est la dernière analyse du serveur de ce couloir, celle d'une task précédente.

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 98,8 % | 100 % | +1,2 pt |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 9 | 9 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,2 % | 0,2 % | 0 pt |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 54,5 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `adda2a13` (base `origin/develop`)
- Projets de tests : `mss.mail.infrastructure.tests` (entier), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 661 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/ContactController.cs` | 4 | 1 | 0 | 80,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/ContactSearch.cs` | 2 | 0 | 4 | 33,3 % | 4 |

Sans mutant jouable (rien que Stryker sache muter, ou tout filtré, statique ou non compilable) : `src/Infrastructure/Repositories/MailDb/ContactRepository.cs`.

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Infrastructure/Repositories/MailDb/ContactRepository.cs` (8).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.infrastructure.tests`, `mss.mail.api.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/ContactSearch.cs:49` | NoCoverage | String mutation | `"""SELECT public.search_normalize({0}) …` → `""` |
| `src/Infrastructure/Repositories/MailDb/ContactSearch.cs:54` | NoCoverage | Conditional (true) mutation | `patterns.Length == 0 ? [] : await db.Da…` → `(true?[] :await db.Database.SqlQueryRaw…` |
| `src/Infrastructure/Repositories/MailDb/ContactSearch.cs:54` | NoCoverage | Conditional (false) mutation | `patterns.Length == 0 ? [] : await db.Da…` → `(false?[] :await db.Database.SqlQueryRa…` |
| `src/Infrastructure/Repositories/MailDb/ContactSearch.cs:54` | NoCoverage | Equality mutation | `patterns.Length == 0` → `patterns.Length != 0` |

Autres survivants (reste des méthodes touchées) : 1.

## Lint log

- client-angular `1bb9d8b3`, projets `mss` et `mss-lib` : 0 erreur. Aucun avertissement sur une ligne de la task : 0 itération, aucun commit.
  Les 8 avertissements de `functional.e2e.ts` sont antérieurs.

## Lint mobile log

- client-mobile `f9248772` : lint propre, 0 erreur et 0 avertissement. 0 itération, aucun commit.

## E2E log

Socle + 1 scénario créé — E2E-CONTACT-006.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail et client-mobile touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 sauté | 2 min 58 s |
| angular | api-mail et client-angular touchés | ✅ verte (jouée, avec mobile) | 3 verts, 0 flaky, 0 rouge, 0 sauté | 2 min 55 s |

- Phases : mobile — montage (build, reset, apphost, seed) 101 s, suite 67 s, parité 0,4 s, démontage 2 s ;
  angular — attente du backend commun 102 s, suite 72 s, parité 0,7 s
- Code joué : api-mail `adda2a13`, client-mobile `f9248772`, client-angular `1bb9d8b3`
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task
- Quarantaines : aucune
- Divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-CONTACT-006 | 1 | headless | Un contact au nom accentué se trouve par son nom et son prénom tapés sans accents | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/468 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/175 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13109 — `awaiting-human-merge`

À merger ensemble, api-mail en premier.

## Merged

Le 2026-12-30, sur `/merge task-637 --i-tested` (recette faite par l'humain). Dernière nuit e2e complète : verte (2026-12-30).

- api-mail : `d0eeb907d452652e825723a0ca378f35bdb52cbc` (PR #468) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52853657181
- client-mobile : `dd24232e86f587461659933cce5d7c9a551ca89d` (PR #175) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52853685344
- client-angular : `b330ba428bae4457f3579204d7940daac1171d6c` (PR 13109, vers `feature/nova-mss-weda-integration`)
- Staging : aucune branche

## Timings

*(généré par `tools/timing/report.sh --task task-637 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 55 s | — | — | — | — |
| /develop | ok | 7 min 42 s | 8 (4 min 21 s) | 18 (37 min 01 s) | — | api-mail 1B/5T, client-mobile 3B/7T, client-angular 4B/6T |
| /review-code | ok | 1 min 21 s | — | — | — | — |
| /sonar | ok | 22 min 42 s | 1 (1 min 05 s) | 2 (18 min 41 s) | 2 (1 min 25 s) | api-mail 1B/2T |
| /mutation | ok | 21 min 02 s | — | — | — | mutation ×1 (11 min 02 s) |
| /lint-angular | ok | 1 min 19 s | — | — | — | — |
| /lint-mobile | ok | 27 s | — | — | — | — |
| /e2e | ok | 3 min 17 s | — | — | — | e2e ×2 (2 min 59 s) |
| /review | ok | 4 min 13 s | 1 (43 s) | 1 (2 min 14 s) | — | client-angular 1B/1T |
| /tech-writer | ok | 25 s | — | — | — | — |
| /merge | ok | 6 min 16 s | — | — | — | — |
| **Total cycle** | | **1 h 09 min** | **10 (6 min 11 s)** | **21 (57 min 58 s)** | **2 (1 min 25 s)** | |

Autres commandes mesurées : lint ×2 (1 min 08 s)
