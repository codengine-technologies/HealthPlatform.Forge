# task-647 — Tout fichier reçu est listé, même placé dans le corps du message

**Repos**: api-mail, client-mobile, client-angular
**Reprises**: 2
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E009

> Décision humaine du 2026-12-31 (R1, question Q1) : lister **tout fichier**, sauf une image citée dans le texte **et** affichée.
> Constats **E1, E2 et E8** de l'épreuve « pièces jointes ».
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), `rapport.md`, sur api-mail `e81b534d`.
> Le correctif est dans api-mail. Les deux clients sont listés pour leur scénario e2e, obligatoire des deux côtés.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un confrère vous envoie un compte rendu en PDF. Son logiciel le place dans le texte du message, et non en pièce jointe.

### Le problème

Le message s'ouvre sans aucune pièce, et rien ne le signale. Une photo collée dans le texte laisse un cadre vide.

### Le risque pour vous

Vous ne savez pas qu'un document vous a été envoyé. Si vous transférez le message, le confrère suivant ne le reçoit pas non plus,
et l'envoi est annoncé réussi.

### Le comportement attendu

Tout fichier reçu apparaît dans les pièces jointes, s'ouvre, et part avec un transfert.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Graines |
|---|---|---|---|
| **E1**, critique, occasionnel | R1 : chaque fichier reçu est listé, avec son nom | un PDF, une photo ou un message placés dans le corps sont invisibles | 30000063 (PDF `inline`), 10000022 (PDF sans mention), 30000090 (photo), 40000032 (message joint) |
| **E2**, majeur, occasionnel | R1 | une image collée dans le texte n'est ni affichée ni listée | 40000069 |
| **E8**, majeur, occasionnel | R4 : un transfert part avec toutes ses pièces, ou dit pourquoi | un transfert part sans ces fichiers, sans avertir personne | 40000124, 20000083, 10000112 |

**Site commun** : `src/Application/Helpers/MedicalSourceParts.cs:144` (`VisibleAttachments`), appelé par
`EmailBuildingService.cs:52` et `:139`. Seules les parties marquées « pièce jointe » sont listées, plus les fichiers `.hpm` depuis
task-389.

## Règles

1. Toute partie qui est un fichier est listée : `inline`, sans mention, image, PDF ou message joint.
2. **Exception décidée** : une image citée dans le texte **et** réellement affichée n'est pas listée. Aujourd'hui, aucun des deux
   clients n'affiche ces images (`cid:`) : elles sont donc **toutes** listées.
3. Le texte du message, en version simple ou mise en forme, n'est jamais listé comme un fichier.
4. Une pièce listée s'ouvre et rend le fichier envoyé. Deux pièces de même nom gardent chacune leur contenu : l'ordre de la liste
   et celui du téléchargement restent les mêmes.
5. Un document médical n'apparaît pas deux fois. Le traitement des CDA, `.hpm` et `IHE_XDM.ZIP` ne change pas.

**Conséquence à montrer à l'humain dans la PR** : les logos de signature de confrères apparaîtront aussi dans les pièces jointes. C'est
l'application de la décision. Afficher les images dans le texte les en retirerait : c'est task-658, qui suit celle-ci.

## Messages déjà reçus

**Hors périmètre, décision humaine du 2027-01-01** : les messages déjà enregistrés sont dans des bases de test. Le correctif vaut
pour les messages reçus après lui. Ni migration, ni relecture de la boîte, ni complément à l'ouverture, ni test sur ce cas.

## Tests rouges à intégrer (3 tests, 5 cas)

`PiecesJointesTestsRouges.cs.txt` : `Constat_E1_…` (3 cas), `Constat_E2_…`, `Constat_E8_…`. Ils utilisent les aides de
`PiecesJointesTestsVerts.cs.txt`. Les renommer selon `conventions/csharp.md`. Ils passent au vert avec le correctif.

## Hors périmètre

- L'**ouverture** d'un message joint, d'une pièce sans nom ou vide, et le ZIP incomplet : task-652. Ici, le message joint est
  seulement listé.
- L'affichage des images à leur place dans le texte : task-658.
- E5 (« %20 ») et E12 (homonymes dans la conversation) : non retenus. E9 à E11, E13 et E14 : au registre.

## Definition of Done

- [x] Build et tests verts sur chaque dépôt touché
- [x] Les 3 tests rouges sont intégrés, vus rouges sur le code actuel, puis verts (règle 1b)
- [x] Le PDF et la photo placés dans le corps se **téléchargent** octet pour octet, lus dans la vraie réponse
- [x] Deux fichiers de même nom, l'un joint, l'autre dans le corps : chacun rend son contenu
- [x] Le texte du message n'est jamais listé ; un message médical (CDA, `.hpm`, XDM) garde la même liste qu'avant (sauf PDF placé dans le corps à côté d'un `.hpm`, décision 2, à trancher dans la PR)
- [x] Scénario **E2E-ATTACH-004** ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients, vu rouge : un message porte un PDF placé dans le corps ; la pièce est listée et s'ouvre
- [x] Fiches d'aide `pieces-jointes.md`, `erreurs-et-securite.md` et `message-lire.md` relues et mises à jour ;
      `python Tools/aide/aide.py check --task task-647` vert
- [x] Trou du filet noté dans `conventions/e2e.md` : aucun scénario n'avait de fichier placé dans le corps
- [x] Aucune donnée de santé ni nom de fichier dans les journaux

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web puis sur le mobile.
2. Depuis Apple Mail, ou avec l'équipe de test, envoyer un **nouveau** message fictif avec un PDF et une photo placés dans le texte.
3. Ouvrir le message : le PDF et la photo sont dans les pièces jointes. Les ouvrir.
4. Transférer ce message à une autre boîte de test : le PDF et la photo arrivent.
5. Ouvrir un message médical de test : ses documents apparaissent une seule fois.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : lecture inchangée des documents CDA, HPRIM et XDM
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — les fichiers restent où ils sont aujourd'hui
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-642-tests-de-l-epreuve-redaction (task-642 en done-) → develop @4c898ea3.
- `api-mail` (pushed) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers
- `client-mobile` (pushed) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers
- `client-angular` (pushed, TFS) : fix/hpf-task-647-pieces-jointes-lister-les-fichiers — depuis feature/nova-mss-weda-integration

## Develop log

- Repos touchés : api-mail, client-mobile, client-angular (les deux clients : parcours e2e seulement, aucun code d'écran)
- DTOs, interop, SDK : aucun changement. `contract_impact.py check` : aucun impact (api-mcp, client-mobile, client-angular)
- Commits :
  - api-mail : 7964c04a (correctif, tests, fiches), 7e0cb7bb (E2E-ATTACH-004), ea92b648 (passe qualité), 3fe5d07d (outil e2e)
  - client-mobile : ba7914b ; client-angular : e7cdaa6d, 51fd593a (passe qualité)
- **Correctif** : `MedicalSourceParts.VisibleAttachments` liste les pièces jointes, puis tout fichier placé dans le corps
  (`MessageBodyFiles`). Le téléchargement (`ImapService.FindAttachmentPartAsync`) lit **la même liste** : le rang d'une homonyme y
  désigne la même pièce. Les fichiers du corps viennent après les pièces jointes : un message déjà enregistré garde ses rangs.
- **Preuves rouges**
  - Intégration (`FilesInMessageBodyEndToEndTests`, 9 cas, vraie pile HTTP, PostgreSQL et IMAP) sur le code d'avant : **8 rouges**, chacun
    sur son assertion de liste ; le 9e, la liste d'un message médical, est un contrôle qui devait rester vert. Après le correctif : verts.
  - **E2E-ATTACH-004** vu rouge sur **les deux clients**, `VisibleAttachments` réduit à `summary.Attachments` : « le PDF placé dans le
    corps est listé », attendu 1, reçu 0. Restauré, recompilé : vert sur les deux, avec E2E-ATTACH-003.
- **Décisions à relire par l'humain (reprises dans la PR)**
  1. Les logos de signature des confrères apparaissent dans les pièces jointes (application de la décision R1).
  2. Un PDF placé dans le corps à côté d'un `.hpm` est listé, même s'il est aussi rattaché au document : comme un PDF joint aujourd'hui.
     Le masquer ferait disparaître un compte rendu quand le HPRIM est illisible.
  3. Les parties techniques (sceau de signature, accusé lisible par machine, attributs Apple) ne sont pas listées, sauf si
     l'expéditeur les a marquées « pièce jointe ».
  4. Un message joint ou un fichier sans nom est listé mais ne s'ouvre pas encore, et un transfert le refuse tant qu'il n'est pas retiré :
     task-652. Une archive `IHE_XDM.ZIP` placée dans le corps est listée, toujours pas analysée (règle 5).
- Passe qualité (/simplify) :
  - Appliqué : api-mail (identifiant de partie en un seul endroit, boucle remplacée, commentaire de classe périmé), client-angular (`removeQuietly`)
  - Sans changement : client-mobile
  - Écarté : analyser une archive XDM placée dans le corps et désigner une pièce par sa partie MIME (hors périmètre) ; factorisation
    d'aides de test déjà dupliquées ailleurs
- frontend-design : sans objet (aucun gabarit, style ni libellé touché)
- Aide : fiche mise à jour (pieces-jointes, erreurs-et-securite, message-lire) ; `aide.py check` : aucune fiche périmée
- Serena : utilisé (1 recherche, appelants de `VisibleAttachments`)
- Trou du filet : ligne ajoutée dans `conventions/e2e.md`
- Build et suites complètes : api-mail 10 155 tests verts (20 ignorés), dont 1 994 d'intégration ; client-mobile 2 704 ; client-angular build et suite verts
- Vert marqué : api-mail, client-mobile, client-angular (`Tools/green/green.py`)
- Étape suivante : /review task-647 --code

### Reprise 1 après /review

- **B1** (dc082953) : le texte affiché est toujours exclu, même nommé et quand un autre texte ne l'est pas. `TheDisplayedText_IsNotAFile_…` (2 cas)
  et le test d'intégration `TheDisplayedText_IsNeverListed_EvenNamed` vus rouges avant (« message.txt » listé), verts après.
- **S3** (dc082953) : `APdfPlacedInTheBody_BesideAnHprim_IsListedOnce_…`, avant et après analyse, octets relus. Mutation (retour aux seuls `.hpm`) : rouge.
- **Contrôle médical** : mutation (dédoublonnage retiré) : `AMedicalMessage_KeepsTheSameList_…` rouge, l'archive listée deux fois.
- **S5** (941a5da8) : nom retiré des lignes du contrôleur et des services (incomplet, voir reprise 2). `DownloadAttachment_NeverLogsTheFileName` vu rouge avant.
- **S6, S7** (dc082953) : fiches nuancées ; exception du transfert écrite dans `message-lire.md`.
- Relecture du correctif : `MessageTexts` n'a qu'un appelant ; un `.hpm` reste listé par sa propre condition ; aucun autre code ne lit ces messages de journal.
- Serena : utilisé à la revue ; aucune nouvelle recherche.

### Reprise 2 après /review

- **B2** (1719d7c2) : l'opération du verrou IMAP ne porte plus le nom de la pièce ; `SensitiveRequestDataSanitizer` masque le segment qui suit
  `download/attachment`. Le journal d'audit garde ce nom, qu'il écrit lui-même : c'est ce que la personne a ouvert.
  `ADownload_NeverWritesTheFileNameInTheLogs` (vraie pile, vrai middleware de requête) vu rouge avant, puis par mutation sur **chaque** chemin seul.
- **S8** : ligne de la reprise 1 corrigée.
- Joués : api 1 605 et application 5 312 tests verts, intégration ciblée verte (72). Suite complète rejouée par `/sonar`, qui marque le vert.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : agent `reviewer`. Serena : utilisé (5 recherches). Contrats : aucun impact (api-mcp, client-mobile, client-angular).
Aide : fiche mise à jour (pieces-jointes, erreurs-et-securite, message-lire).

Règle 1b : chaque comportement a son test d'intégration sur la vraie pile, vu rouge (`FilesInMessageBodyEndToEndTests`), sauf les formes
B1 et S3 ci-dessous. Parcours couvert par E2E-ATTACH-004, vu rouge sur les deux clients.

#### À corriger par la reprise
- **B1 (bloquant)** : le texte affiché, quand il porte un nom, est listé comme un fichier dès qu'un autre texte du message n'en porte pas
  (`MessageBodyFiles.MessageTexts`). Toujours exclure la partie affichée ; tests unitaires et d'intégration vus rouges.
- **S3** : aucun test d'intégration pour un PDF placé dans le corps à côté d'un `.hpm` (décision 2), avant et après analyse.
- **Contrôle médical** : prouver par mutation le test de la liste d'un message médical.
- **S5** : le nom de la pièce téléchargée est écrit dans les journaux (`MailController`), contraire à la DoD.
- **S6, S7** : fiches d'aide trop absolues sur les images du texte ; exception du transfert absente de `message-lire.md`.

#### Arbitrage humain
- **S4** : une image sans nom dans le texte est désormais listée, et fait refuser un transfert qui partait avant (sans elle). Recommandation :
  merger task-652 juste après.
- **Décision 2** : un PDF placé dans le corps à côté d'un `.hpm` ajoute une ligne à la liste. Recommandation : accepter.
- **S1** : un avis de non-distribution peut montrer le message d'origine comme une pièce sans nom. Recommandation : accepter, task-652 l'ouvrira.
- **S2** (défaut antérieur) : un texte placé après un fichier n'est pas affiché. Recommandation : nouvelle task.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : agent `reviewer`. Serena : utilisé (2 recherches). B1, S3, S6, S7 et contrôle médical : corrigés et prouvés ; rien de cassé par la reprise.

#### À corriger par la reprise
- **B2 (bloquant)** : le nom de la pièce atteint encore les journaux, par l'opération du verrou IMAP (`ImapService`, avertissement dès 5 s) et par
  l'adresse de la requête (`RequestLoggingMiddleware`, `SensitiveRequestDataSanitizer`). Test sur la vraie pile, vu rouge sur les deux chemins.
- **S8** : le Develop log l'affirmait déjà réglé.

#### Arbitrage humain
Inchangé (passage 1).

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

Relecteur : agent `reviewer`. Serena : utilisé (1 recherche). Contrats : aucun impact. B2 et S8 corrigés, chaque chemin prouvé par mutation ; aucun autre
chemin trouvé. Une suggestion (commentaire périmé de `LockWaitHolderTests`), traitée au commit suivant.

`approved at` : api-mail 1719d7c2, client-mobile ba7914b, client-angular 51fd593a.

#### Arbitrage humain
Inchangé (passage 1).

### Passage 4 (validation finale) — APPROVED

Relecteur : agent `reviewer`, sur `1719d7c2..19f2eb76` (un fichier de test ; clients inchangés). Serena : non utilisé, aucun symbole de production
modifié. Contrats : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour (pieces-jointes, erreurs-et-securite, message-lire).
Suggestion laissée : une assertion de `LockWaitHolderTests` (ligne 30) ne peut plus échouer ; `SessionLockTests` éprouve toujours ce cas.

Fusion d'`origin/develop` dans api-mail (task-643, 644, 646) sans conflit : d4f4a90b. Les deux clients étaient à jour.

#### Arbitrage humain
Inchangé (passage 1).

## Sonar log

- Phase 1 (code nouveau) : ✓ Quality Gate OK, new_coverage 96,8 % sur 53 lignes, aucun constat ; une analyse, aucun correctif
- Phase 2 (dette existante) : non jouée (facultative)
- Build : vert. Tests en 4 lots avec couverture : 10 163 verts, dont 1 997 d'intégration, et **1 rouge au chronomètre**,
  `HtmlBodySanitizerAllowlistTests.Sanitize_AParseWithinTheBudget_IsAnalysed` (budget de temps dépassé sous couverture, sans lien avec la
  task). Rejouée seule sans couverture sur le même code : la suite `application` entière est verte. Défaut connu, déjà vu sur d'autres tasks.

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | ERROR (2 constats d'une task précédente) | OK | → |
| New coverage | 99,3 % | 96,8 % | période glissante d'un jour, autre code |
| Bugs | 11 | 11 | 0 |
| Vulnerabilities | 4 | 4 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 11 | 11 | 0 |
| Coverage (projet) | 97,5 % | 97,6 % | +0,1 pt |
| Duplication | 0,2 % | 0,2 % | 0 |
| Reliability / Security / Maintainability | C/D/A | C/D/A | → |

## Mutation log

**Mutation : 63,7 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `19f2eb76` (base `origin/develop`)
- Projets de tests : `mss.mail.application.tests` (en partie : 66 classes de tests liées aux fichiers mutés ; un test d'une autre classe peut voir un survivant), `mss.mail.api.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 1044 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Api/Controllers/V1/MailController.cs` | 13 | 8 | 0 | 61,9 % | 0 |
| `src/Api/Telemetry/SensitiveRequestDataSanitizer.cs` | 22 | 2 | 0 | 91,7 % | 1 |
| `src/Application/Helpers/MedicalSourceParts.cs` | 10 | 9 | 1 | 50,0 % | 3 |
| `src/Application/Helpers/MessageBodyFiles.cs` | 24 | 7 | 0 | 77,4 % | 7 |
| `src/Application/Services/Implementation/ImapService.cs` | 32 | 25 | 0 | 56,1 % | 2 |
| `src/Application/Services/Implementation/OfflineMailDataProvider.cs` | 6 | 1 | 0 | 85,7 % | 0 |
| `src/Application/Services/Implementation/OnlineMailDataProvider.cs` | 1 | 0 | 0 | 100,0 % | 0 |
| `src/Application/Session/ImapLockScope.cs` | 6 | 12 | 0 | 33,3 % | 0 |

Mutants non compilables, retirés par Stryker avec ceux de leur méthode, donc jamais joués : `src/Application/Helpers/MessageBodyFiles.cs` (3), `src/Application/Services/Implementation/ImapService.cs` (5), `src/Application/Session/ImapLockScope.cs` (5).

Mutants statiques, hors score (verdict instable) : `src/Application/Helpers/MessageBodyFiles.cs` (7).

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.application.tests`, `mss.mail.api.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Api/Telemetry/SensitiveRequestDataSanitizer.cs:131` | Survived | Equality mutation | `start >= 0` → `start > 0` |
| `src/Application/Helpers/MedicalSourceParts.cs:44` | Survived | Null coalescing mutation (remove right) | `summary.BodyParts ?? []` → `summary.BodyParts` |
| `src/Application/Helpers/MedicalSourceParts.cs:149` | Survived | Null coalescing mutation (remove right) | `summary.Attachments ?? []` → `summary.Attachments` |
| `src/Application/Helpers/MedicalSourceParts.cs:153` | NoCoverage | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Application/Helpers/MessageBodyFiles.cs:31` | Survived | Statement mutation | `ArgumentNullException.ThrowIfNull(summa…` → `;` |
| `src/Application/Helpers/MessageBodyFiles.cs:33` | Survived | Null coalescing mutation (remove right) | `summary.BodyParts ?? []` → `summary.BodyParts` |
| `src/Application/Helpers/MessageBodyFiles.cs:44` | Survived | Null coalescing mutation (left to right) | `summary.HtmlBody ?? MedicalSourceParts.…` → `MedicalSourceParts.TextBodyOf(summary)?…` |
| `src/Application/Helpers/MessageBodyFiles.cs:49` | Survived | Boolean mutation | `false` → `true` |
| `src/Application/Helpers/MessageBodyFiles.cs:63` | Survived | Logical mutation | `isVersion && multipart.ContentType.IsMi…` → `isVersion \|\| multipart.ContentType.Is…` |
| `src/Application/Helpers/MessageBodyFiles.cs:63` | Survived | String mutation | `"multipart"` → `""` |
| `src/Application/Helpers/MessageBodyFiles.cs:63` | Survived | String mutation | `"related"` → `""` |
| `src/Application/Services/Implementation/ImapService.cs:3603` | Survived | String mutation | `$"GetAttachment:{folderPath}:{uid}"` → `$""` |
| `src/Application/Services/Implementation/ImapService.cs:3709` | Survived | String mutation | `$"GetAttachmentStream:{folderPath}:{uid…` → `$""` |

Autres survivants (reste des méthodes touchées) : 52.

## Lint log

- client-angular : `nx affected -t lint` (base `origin/feature/nova-mss-weda-integration`, `scope:mss`) : 0 erreur. Fichiers e2e touchés : 0 erreur,
  24 avertissements (JSDoc, longueur de fichier), presque tous antérieurs. Aucun correctif.

## Lint mobile log

- `ng lint` : 0 erreur. Aucun correctif. Les deux fichiers e2e touchés n'étaient déjà pas au format Prettier sur `develop` : non reformatés.

## E2E log

Socle + 1 scénario créé — E2E-ATTACH-004.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-mobile et api-mail touchés | ✅ verte (jouée, avec angular) | 2 verts, 0 flaky, 0 rouge, 0 quarantaine | 3 min 34 s |
| angular | client-angular et api-mail touchés | ✅ verte (jouée, avec mobile) | 0 flaky, 0 rouge, 0 quarantaine | 3 min 31 s |

- Phases : mobile — montage 142 s, suite 63 s, parité 0,4 s, démontage 2 s ; angular — suite 68 s, parité 0,7 s
- Catalogue : `Api/Mail/e2e/scenarios.yml` @ branche de la task (api-mail 19f2eb76)
- Quarantaines : aucune ; divergences ouvertes : aucune
- Parcours touchés sans spec e2e modifié : aucun
- Démontage : complet (ports libres, aucun conteneur e2e résiduel)

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-ATTACH-004 | 1 | headless | Un PDF placé dans le corps du message est listé et s'ouvre | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- `api-mail` : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/477
- `client-mobile` : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/178 (à merger après api-mail)
- `client-angular` : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13198 (cible feature/nova-mss-weda-integration, à merger après api-mail)

Label : `awaiting-human-merge`. Build et suite complète d'api-mail rejoués au vert sur le code fusionné (d4f4a90b).

## Timings

*(généré par `tools/timing/report.sh --task task-647 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| /develop | ok | 13 min 22 s | 4 (2 min 31 s) | 13 (1 h 09 min) | — | api-mail 2B/11T, client-mobile 1B/1T, client-angular 1B/1T, reprise 2 |
| /review-code | ok | 2 min 45 s | — | — | — | — |
| /sonar | ok | 25 min 57 s | 1 (57 s) | 9 (58 min 11 s) | 2 (1 min 44 s) | 1 itération(s), api-mail 1B/9T |
| /mutation | ok | 17 min 42 s | — | — | — | mutation ×1 (17 min 24 s) |
| /lint-angular | ok | 1 min 30 s | — | — | — | — |
| /lint-mobile | ok | 28 s | — | — | — | — |
| /e2e | ok | 4 min 00 s | — | — | — | e2e ×2 (3 min 35 s), socle + E2E-ATTACH-004 |
| /review | ok | 22 min 17 s | 1 (46 s) | 8 (57 min 04 s) | — | api-mail 1B/8T |
| /tech-writer | ok | 33 s | — | — | — | — |
| **Total cycle** | | **1 h 29 min** | **6 (4 min 16 s)** | **30 (3 h 05 min)** | **2 (1 min 44 s)** | |

Autres commandes mesurées : lint ×2 (57 s)

## Merged

Mergée le 2027-01-02 par l’humain (`/merge 647 --i-tested`). Nuit e2e du 2027-01-02 : verte.

- api-mail : `9404dfa216e2c33253e576d4588be713c7ee28d0` (PR #477) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/53298029396
- client-mobile : `cff56b53ffed80b6c7b3e98ca096db80639021ab` (PR #178) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/53298048444
- client-angular : `e7c00e3b31cd38bfc05aefca648add3871061465` (PR Azure DevOps 13198), sur `feature/nova-mss-weda-integration`
