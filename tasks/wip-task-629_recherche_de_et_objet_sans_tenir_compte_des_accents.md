# task-629 — [BUG] « resultat » dans Objet ne trouve pas « Résultat »

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, courant)
**Epic**: E022
**Origine**: épreuve du 2026-12-27, constat E2 (`Docs/audits/epreuves/2026-12-27-recherche-filtres/rapport.md`)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous cherchez un courrier par son objet. Vous tapez « resultat », sans accent, comme vous le faites dans la recherche
principale.

### Le problème

L'application répond « Aucun résultat », alors que des messages s'intitulent « Résultat de biologie ». La recherche
principale ignore les accents, les champs du formulaire non. Sur mobile, le champ « De » a le même défaut : « Lefevre » ne
trouve pas « Lefèvre ».

Un espace tapé en trop dans weda2 suffit aussi à ne rien trouver.

### Le risque pour vous

Vous concluez qu'un courrier n'est pas arrivé, alors qu'il est dans votre boîte.

### Le comportement attendu

Les champs du formulaire se lisent comme la recherche principale : accents, majuscules et espaces en trop sans effet.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Un critère tapé trouve le même message, qu'il soit écrit avec ou sans accents, en majuscules ou en minuscules, avec ou sans
espaces en trop.

## Règles métier

- **R1** — Dans De, À ou Cc et Objet, les accents, la casse et les espaces en trop sont sans effet, dans le texte tapé comme
  dans le message (décision humaine du 2026-12-27 ; étend RG-E022-01 aux critères).
- **R2** — Un même accent peut être écrit de deux façons selon l'appareil (Mac, iPhone). Les deux se valent, des deux côtés.
- **R3** — « œ » et « oe », « æ » et « ae » se valent, comme dans la recherche principale.
- **R4** — Le texte tapé reste cherché **d'un seul tenant**, au milieu d'un mot compris. « % » et « _ » restent des
  caractères ordinaires.
- **R5** — Un champ rempli d'espaces seulement équivaut à un champ vide.
- **R6** — La même règle vaut pour le nom et le prénom du patient, qui ont le même défaut (voir « Ce qui est établi »).

## Ce qui est établi

Révision `1caffbf1` d'api-mail.

**Exécuté par l'épreuve**, sur la vraie route et une vraie base PostgreSQL :

| Cas | Graine |
|---|---|
| Objet sans accent | 20000219 |
| De sans accent | 30000042 |
| Accents écrits autrement dans le texte tapé | 20000287, 10000251 |
| Accents écrits autrement dans le message | 30000189 |
| Espaces en trop | 10000273, 10000219, 20000312 |

**Lu dans le code** :
- `SemanticSearchRepository.cs`, `ApplyFieldFilters` (l. 829-879) : De (l. 840), Objet (l. 853) et l'adresse d'À ou Cc
  (l. 859) sont comparés au texte brut par `ILike`, qui n'ignore que la casse.
- **Même cause, non éprouvé** : le nom et le prénom du patient, dans la même méthode et dans `ApplyPatientFilters`. weda2 et
  mobile ne les envoient pas ; Blazor et l'assistant IA (`api-mcp`) les envoient.
- La bonne normalisation existe : `search_normalize` en base et `SearchTerms.Normalize` en C#. Le nom de pièce jointe
  l'emploie déjà (`ApplyAttachmentNameFilter`).
- Portée par écran : dans weda2, « De » se choisit parmi les contacts, donc les accents ne touchent qu'Objet. Sur mobile, De
  et Objet sont touchés. Mobile enlève les espaces au début et à la fin.

## Périmètre

La route `POST /api/v1/search/semantic`, critères tapés. Aucun changement de contrat ; les clients ne changent que par leurs
tests e2e.

**Hors de la task** :
- chercher le **nom** du destinataire dans « À ou Cc » (E3) : question ouverte pour l'humain, l'adresse seule reste lue ;
- chercher les mots d'un critère dans le désordre (« Martin Paul » pour « Paul Martin ») ;
- E1 et E7 : task-628. Les deux tasks touchent le même fichier ; celle qui merge en second rattrape `develop`.

## Pistes de correction

- Une seule façon de comparer un critère tapé, partagée par tous les champs. Pas de seconde normalisation.
- `search_normalize` ne réduit pas les espaces : les réduire des deux côtés.
- **Vitesse** : normaliser à la volée coûte plus que comparer le texte brut. La colonne `SearchText` de `Mails`, déjà
  normalisée et indexée, contient l'objet, le nom et l'adresse de l'expéditeur : elle peut présélectionner les messages, le
  champ demandé étant vérifié ensuite. Attention aux espaces, qu'elle garde tels quels, et aux boîtes où elle n'est pas
  encore construite.

## Definition of Done

- [ ] Build et suite complète d'api-mail verts.
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/search/semantic` : « resultat » dans Objet rend le message
      « Résultat … » dans `Hits`, et l'inverse ; un message d'un autre objet n'y est pas. Vu rouge (règle 1b).
- [ ] Même test pour De, par le nom et par l'adresse, et pour l'adresse d'À ou Cc avec des espaces en trop. Vu rouge (règle 1b).
- [ ] Même test pour les accents écrits autrement (R2), dans le texte tapé puis dans le message, pour les espaces en trop au
      début, au milieu et à la fin, et pour « œ » (R3). Vu rouge, ou prouvé par mutation si le cas passait déjà.
- [ ] Même test pour le nom et le prénom du patient (R6). Vu rouge (règle 1b).
- [ ] Tests de R4 et R5 : « % » et « _ » cherchés tels quels ; un champ d'espaces ne filtre rien. Preuve par mutation si déjà verts.
- [ ] La règle devient un test permanent : cas générés, réduits, graine fixe. L'épreuve rejouée sur les huit graines du
      tableau ne montre plus d'écart d'E2.
- [ ] **Vitesse** : temps d'une recherche par Objet et par De mesuré avant et après, sur une boîte d'au moins 10 000 messages,
      colonne `SearchText` construite puis absente. Mesures et plans SQL au `## Develop log`. Un temps après correctif supérieur
      au double d'avant est signalé en tête de la PR.
- [ ] Scénario E2E-SEARCH-019 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis` : le critère Objet,
      tapé sans accent, trouve un message dont l'objet est accentué.
- [ ] Trou du filet : scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [ ] Prévention consignée dans `conventions/csharp.md` : un texte tapé par le médecin se compare par `search_normalize`, jamais
      par `ILike` sur le texte brut.
- [ ] Aucun critère tapé ni donnée de santé dans les logs. Trace de recherche inchangée, au nom de la personne réelle.

## Manual Test Plan

Monter la task sur le poste : `/recette task-629`. Envoyer à la boîte de test un message fictif dont l'objet est « Résultat
d'échographie », depuis un compte dont le nom porte un accent.

1. Dans weda2, ouvrir la recherche, taper « resultat » dans **Objet** et lancer. **Attendu** : le message apparaît.
2. Recommencer avec « RÉSULTAT », puis avec deux espaces entre « Résultat » et « d'échographie ».
3. Sur mobile, ouvrir la recherche avancée et refaire l'étape 1.
4. Sur mobile, taper dans **De** le nom de l'expéditeur sans son accent. **Attendu** : le message apparaît.
5. Taper un objet qui n'existe pas. **Attendu** : « Aucun résultat ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'une recherche existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — l'INS reste comparée exactement et n'est ni affichée ni journalisée. Le nom du patient sert à
  trouver un message, jamais à identifier ou à rattacher un patient
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; la donnée lue appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — chaque recherche tracée au nom de la personne réelle, avec son rôle, 3 653 jours ; ni critère
  tapé ni identité de patient dans la trace
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-626-… (task-626 en done-) → develop @1caffbf1 ;
> `client-mobile` fix/hpf-task-626-… (task-626 en done-) → develop @25fc8c7b ;
> `dtos-mss` fix/hpf-task-626-… (task-626 en done-) → develop @5d39b2ab ;
> `client-angular` fix/hpf-task-626-… (task-626 en done-) → feature/nova-mss-weda-integration @72f48c74.

- `api-mail` (pushed) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte
- `client-mobile` (pushed) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte
- `client-angular` (pushed, TFS) : fix/hpf-task-629-recherche-de-et-objet-sans-tenir-compte — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-629 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 44 s | — | — | — | — |
| **Total cycle** | | **44 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
