# task-628 — [BUG] Des mots avec un critère ne trouvent que les messages récents

**Repos**: api-mail, client-mobile, client-angular
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, courant)
**Epic**: E022
**Origine**: épreuve du 2026-12-27, constats E1 et E7 (`Docs/audits/epreuves/2026-12-27-recherche-filtres/rapport.md`)

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous cherchez un compte rendu ancien. Vous tapez le nom du patient et vous cochez « Avec pièce jointe ».

### Le problème

L'application répond « Aucun résultat », alors que le message est dans votre boîte. Sans la case cochée, il apparaît.

Elle regarde d'abord les messages les plus récents qui ont une pièce jointe, puis cherche le nom parmi eux seulement. Un
message plus ancien n'est jamais examiné. Il en va de même avec « Non lus », une période ou tout autre critère.

### Le risque pour vous

- Vous concluez qu'un résultat n'est pas arrivé, alors qu'il est là.
- Dans weda2, « Sélectionner tous les résultats » peut prendre des messages que la liste ne vous a jamais montrés. Une
  action groupée porte alors sur un message que vous n'avez pas vu.
- Dans weda2, « Voir plus » peut sauter un message.

### Le comportement attendu

Un critère réduit les résultats, il n'en cache aucun. La liste, « Voir plus » et « Sélectionner tous » désignent
exactement les mêmes messages.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Des mots et un critère cherchent ensemble dans tout l'historique de la boîte, quels que soient la taille de la page et le
nombre de messages qui respectent le critère.

## Règles métier

- **R1** — Un message qui contient tous les mots et respecte tous les critères est toujours trouvé, quel que soit son âge
  (décision humaine du 2026-12-27 ; étend RG-E022-03 aux critères).
- **R2** — Aucun message rendu ne contredit un critère, résultats « proches » compris.
- **R3** — De page en page, chaque résultat apparaît une fois et une seule, dans un ordre qui ne change pas d'une page à
  l'autre. « Sélectionner tous les résultats » désigne exactement ces messages.
- **R4** — « Aucun résultat » est vrai. Une réponse incomplète se signale comme telle, résultats « proches » compris.
- **R5** — L'ordre des groupes ne change pas : tous les mots, puis une partie des mots, puis les résultats proches.

## Ce qui est établi

Révision `1caffbf1` d'api-mail. Constats exécutés sur la vraie route et une vraie base PostgreSQL.

- **Cause unique** — `SemanticSearchService.cs:95` : avec des mots, `SearchByFiltersAsync` ne rend que les `pageEnd * 10`
  messages les plus récents qui respectent le critère. Les résultats des mots sont ensuite croisés avec cette liste.
- **Seuil** : 150 messages en pages de 15, 250 en pages de 25, 500 sur mobile (50 résultats demandés). La boîte cible compte
  environ 10 000 messages.
- **Page suivante et sélection complète** : la fenêtre grandit avec la page, donc l'ensemble examiné change d'une demande à
  l'autre. D'où les messages sautés et la sélection plus large que la liste.
- **Résultats proches** : le moteur de sens lit deux fois la fin de page, sans le critère, puis on croise. Un résultat
  proche conforme peut manquer.
- **Rejeux** : graines 20000127 (E1), 10000276 (réponse dite complète à tort), 30000190 (E7).

Lu dans le code, non exécuté : mobile demande 50 résultats et n'a ni page suivante ni sélection de tous les résultats.

## Périmètre

La route `POST /api/v1/search/semantic`, avec des mots et au moins un critère. Aucun changement de contrat attendu ; les
clients ne changent que par leurs tests e2e.

**Hors de la task** :
- E2, De et Objet sensibles aux accents : task-629 ;
- E3 (« À ou Cc » par nom), E4 (mot ignoré), E5 (ancienne numérotation) et E6 (historique partagé) ;
- l'arrêt du mobile à 50 résultats, et « Non lus » / « Lus » dans la liste d'un dossier.

## Pistes de correction

- Appliquer le critère et les mots **dans la même requête**, avant toute limite. La requête des mots est déjà composable
  avec le dossier (`SearchTextSchema.MatchesSql`) : le critère s'y joindrait de la même façon.
- Ne pas se contenter de relever le facteur 10 : le défaut reviendrait sur une boîte plus grande.
- Garder une seule écriture des critères, commune à la recherche avec et sans mots.
- Résultats proches : appliquer le critère avant la coupe. Vérifier que l'index vectoriel sert encore et rend assez de
  voisins quand le critère est rare.
- Tri par date : départager les messages de même date, sinon deux pages peuvent se recouvrir.

## Definition of Done

- [ ] Build et suite complète d'api-mail verts.
- [ ] Test d'intégration de bout en bout pour `POST /api/v1/search/semantic` : un message plus ancien que `10 × la fin de
      page` messages respectant le critère est dans `Hits`, pour « Non lus », « Avec pièce jointe » et une période ; un
      message qui porte le mot sans respecter le critère n'y est pas. Vu rouge (règle 1b).
- [ ] Test d'intégration de bout en bout de la même route : parcourue de page en page, la réponse rend chaque message une
      fois, dans l'ordre d'une demande unique, et la demande de sélection complète rend le même ensemble. Vu rouge (règle 1b).
- [ ] Test d'intégration de bout en bout : la réponse est complète quand tout est rendu, et signalée incomplète quand un
      résultat manque, résultats proches compris (R4). Vu rouge (règle 1b).
- [ ] Les tests S1, S4 et S10 de `RechercheTestsAjoutes.cs.txt` (dossier de l'épreuve) sont repris dans api-mail, chacun vu
      rouge sur son défaut. Si le correctif rend S4 sans objet, le `## Develop log` le dit et R4 garde son test.
- [ ] La règle devient un test permanent : cas générés, réduits, graine fixe, boîtes qui **dépassent** les limites du code.
- [ ] L'épreuve rejouée sur les graines 20000127, 10000276 et 30000190 ne montre plus d'écart d'E1 ni d'E7.
- [ ] **Vitesse** : temps de la recherche avec mots et critère mesuré avant et après, sur une boîte d'au moins 10 000
      messages, pour un critère large (« Avec pièce jointe ») et un critère rare, première page et sélection complète.
      Mesures et plans SQL au `## Develop log`. Un temps après correctif supérieur au double d'avant est signalé en tête de la PR.
- [ ] Scénario E2E-SEARCH-017 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis` : des mots et un
      critère trouvent un message plus ancien que les messages récents qui respectent le critère.
- [ ] Scénario E2E-SEARCH-018 ajouté, `angular: requis`, `mobile: non-applicable` (la sélection de tous les résultats n'existe
      pas sur mobile) : avec un critère, « Voir plus » jusqu'au bout et « Sélectionner tous les résultats » désignent les mêmes
      messages.
- [ ] Trou du filet : les deux scénarios prouvés rouges sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`. Une
      petite page suffit à passer sous la limite sans remplir la boîte (réglage `pageSize`, comme E2E-SEARCH-006 ; sur
      mobile, réduire `maxResults` dans la requête interceptée).
- [ ] Prévention consignée dans `conventions/csharp.md` : une limite posée avant un croisement cache des résultats.
- [ ] Aucun terme cherché ni donnée de santé dans les logs. Trace de recherche inchangée, au nom de la personne réelle.

## Manual Test Plan

Monter la task sur le poste : `/recette task-628`. Prendre la boîte de test qui contient le plus de messages.

1. Dans weda2, sans critère, chercher un mot rare porté par un message **ancien** qui a une pièce jointe. Il apparaît.
2. Ajouter « Avec pièce jointe » et relancer. **Attendu** : le message est toujours là.
3. Recommencer avec une période large, puis avec « Non lus » sur un message ancien non lu.
4. Chercher un mot fréquent avec un critère. Cliquer « Voir plus » jusqu'au bout. **Attendu** : aucun doublon, et le nombre
   final est celui de « Sélectionner les N résultats de la recherche ».
5. Sur mobile, refaire les étapes 1 à 3. **Attendu** : même message trouvé. La limite de 50 résultats affichés demeure.
6. Vérifier que la recherche ne paraît pas plus lente qu'avant.

Le défaut n'est visible que si plus de 150 à 500 messages plus récents respectent le critère, selon la taille de page.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'une recherche existante
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun changement d'identité ; l'INS n'est ni affichée ni journalisée
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; la donnée lue appartient à la boîte
- **Interop CI-SIS** : non applicable — aucun échange modifié
- **Tracé PGSSI-S** : inchangé — chaque recherche tracée au nom de la personne réelle, avec son rôle, 3 653 jours ; ni terme
  ni identité de patient dans la trace
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : aucun
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches

> **Pré-flight** : bascule de `api-mail` (task-625 en done-) → develop @1caffbf1 ; `client-mobile` (task-625 en done-)
> → develop @25fc8c7b ; `client-angular` (task-625 en done-) → feature/nova-mss-weda-integration @72f48c74.

- `api-mail` (pushed) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l
- `client-mobile` (pushed) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l
- `client-angular` (pushed, TFS) : fix/hpf-task-628-recherche-mots-et-critere-sur-tout-l — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-628 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 35 s | — | — | — | — |
| /develop | ok | 1 h 38 min | 3 (56 s) | 8 (25 min 54 s) | — | api-mail 1B/6T, client-mobile 1B/1T, client-angular 1B/1T |
| **Total cycle** | | **1 h 39 min** | **3 (56 s)** | **8 (25 min 54 s)** | **0 (0.0 s)** | |
