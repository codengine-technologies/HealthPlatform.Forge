# task-637 — [BUG] « Marie Durand » ne trouve personne dans le carnet de contacts

**Repos**: api-mail, client-mobile, client-angular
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

- [ ] Build et suite complète verts sur api-mail, client-mobile et client-angular.
- [ ] Test d'intégration de bout en bout pour `GET /api/v1/Contact/search` : « Marie Durand » et « Durand Marie » rendent la
      fiche de Marie Durand, lue dans la réponse réelle ; Marie Martin et Paul Durand n'y sont pas. Vu rouge (règle 1b).
- [ ] Même test pour R2 : sans accents, en majuscules, accents écrits autrement dans le texte tapé puis dans la fiche, « œ »,
      espaces en trop. Vu rouge, ou prouvé par mutation si le cas passait déjà.
- [ ] Même test pour R1 (deux mots de deux champs), R3 et R4 (nom de deux lettres, avec un prénom). Vu rouge.
- [ ] Même test pour R5 et R7 : une adresse entière ne rend que sa fiche, « % » et « _ » sont littéraux, l'ordre de la liste est
      gardé. Preuve par mutation si déjà verts.
- [ ] Cas d'échec : un nom absent du carnet, un texte vide ou fait d'espaces rendent une liste vide.
- [ ] Le prénom seul trouve la fiche : test joint à l'épreuve (`ContactsTestsAjoutes.cs.txt`, R6), ajouté à api-mail et vu rouge
      par mutation.
- [ ] La règle devient un test permanent : cas générés, réduits, graine fixe. Les quatre graines du tableau rejouées ne montrent
      plus d'écart.
- [ ] R8 : aucun texte tapé dans les journaux de la route, prouvé par un test vu rouge.
- [ ] Mobile, liste des contacts : tests unitaires de R1 à R5 sur le filtre, vus rouges. Le RPPS y reste hors recherche.
- [ ] Mobile et weda2, suggestions : tests unitaires de R6 sur un contact à deux adresses dont une par défaut, trouvé par
      « lefevre » et par « durand marie ». Une adresse précise tapée reste proposée (task-379).
- [ ] Vitesse : temps de la route mesuré avant et après sur un carnet de 2 000 fiches, au `## Develop log`. Un temps supérieur au
      double d'avant est signalé en tête de la PR.
- [ ] Scénario E2E-CONTACT-006 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans
      les deux clients : un contact au nom accentué est trouvé par « nom prénom » sans accents dans le carnet, puis proposé à la
      rédaction par le même texte.
- [ ] Trou du filet : ce scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [ ] Fiche d'aide `Api/Mail/docs/aide/contacts.md` mise à jour (« tapez le nom ou le prénom, pas les deux ensemble » et « tient
      compte des accents » ne sont plus vrais), `python Tools/aide/aide.py check --task task-637` vert.
- [ ] Prévention : `texte-tape-compare-normalise` (`conventions/csharp.md`) complétée, avec les filtres faits dans l'écran ;
      occurrence comptée.
- [ ] `python Tools/contracts/contract_impact.py check` : aucun impact.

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
