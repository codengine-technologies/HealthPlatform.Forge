# todo-task-544.md — Vue email mobile : une information, un seul emplacement

**Repos**: api-mail, client-mobile
**Reprises**: 1
**Couloir**: forge-2
**Dependencies**: task-542, task-543 (mergées d'abord : elles montent les scénarios e2e que cette tâche résorbe)
**Epic**: E028

> **Origine.** Demande humaine du 2026-12-17, même analyse que task-542 : **« une information ne s'affiche qu'une
> fois »**, en respectant les codes d'une messagerie. Décision du même jour : trois tâches, le mobile à part
> (celle-ci), après la vue email du poste (task-542) et la biologie (task-543).
>
> **Cadre fixé par l'humain le 2026-12-17** : « On ne doit rien perdre comme fonctionnalité, ce n'est que de
> l'optimisation de l'affichage pour réduire la charge visuelle et permettre au médecin de se concentrer sur
> l'information médicale. »
>
> **À relire par l'humain avant `/start`.** L'humain a validé la cible du poste de travail, pas un écran mobile. Les
> règles ci-dessous transposent ses décisions à l'écran mobile, relu le 2026-12-17. Trois choix sont ceux de la forge :
> 1. le bloc « Traitement » reste au-dessus du contenu (décision du 2026-11-27, task-497), mais **sous** l'en-tête, et
>    il est déplié seulement quand un geste est attendu ;
> 2. les pièces jointes restent **sous le corps**, comme aujourd'hui et comme dans les messageries mobiles. Sur le
>    poste, l'humain les a voulues toujours visibles : à remonter sous l'en-tête s'il le décide aussi ici ;
> 3. la puce « Biologie critique » de l'en-tête reste ; la puce « Biologie » simple disparaît.
>
> Analyse du poste : `Docs/audits/messagerie-ux-vue-email-une-information-une-fois-20261217.md`.

## Objectif

En tant que médecin qui ouvre un message sur son téléphone, je veux voir d'abord de quoi il s'agit (objet, expéditeur,
patient), puis le contenu médical, et trouver l'état de traitement à un seul endroit.

Aujourd'hui, l'objet du message arrive après huit blocs au plus : l'anneau et ses étapes, les boutons d'acquittement,
trois bandeaux, la ligne de traitement, la ligne d'attribution et le rattachement. L'état de traitement se lit à cinq
endroits.

**Aucune fonctionnalité ne disparaît, et aucune règle du serveur ne change.**

### Ce qui est établi (code relu le 2026-12-17, `client-mobile`, branche `develop`)

`mail-detail.component.html` (415 lignes) affiche, de haut en bas :

1. le bloc de l'anneau (`detail-ring-block`). Pour chaque unité : un anneau de 72 px, ses étapes, l'état en clair
   (`detail-ring-label`), la phrase d'ancienneté (`detail-ring-aging`). Pour un compte rendu : le bloc d'acquittement
   (`biology-ack-panel` : titre « Biologie anormale », pastille de statut, « Dernière action … par … », trois groupes
   de boutons avec leur libellé) ;
2. le bandeau d'accusé de lecture ;
3. le bandeau « Vous avez répondu à ce message le … » et « Voir la réponse » ;
4. « Voir en conversation » ;
5. la ligne de traitement (`detail-handling`) : « Traité par … » ou la puce « À traiter », et le bouton « Traité » ou
   « Remettre à traiter » ;
6. la ligne d'attribution (`detail-assignment`) : la phrase d'attribution et la liste « À traiter par » ;
7. le bandeau « Document non rattaché » et ses boutons ;
8. le rattachement à la main (`mss-manual-attachment-panel`) ;
9. **l'en-tête** (`mail-meta-card`) : objet et version ; expéditeur, date, « pour le compte de », « À », « Cc » ;
   patient (nom, INS) ; étiquettes modifiables ; puces « Biologie » ou « Biologie critique », « À rattacher (N) »,
   « Marqué », « Non lu » ;
10. « Synthèse IA » et « Poser une question à l'IA » ;
11. le corps : onglets (l'onglet Biologie porte son nombre d'alertes, `mail-tab-biology-badge`), biologie, documents ;
12. les pièces jointes.

Vue Biologie (`biology.component.html`) : « N analyses » (`biology-stat-total`), « N hors norme »
(`biology-stat-abnormal`) et le bouton « Hors norme » (`biology-toggle-abnormal`).

Serveur, inchangé : « Traité » est refusé tant qu'un compte rendu signalé et suivi n'est pas résolu
(`MailHandlingRule.CanMarkHandled`), et l'avis en bas d'écran amène alors l'acquittement à l'écran.

### Règles

**Cadre**

1. **Rien n'est perdu.** Tout élément du détail figure dans la table « Rien n'est perdu » plus bas. Un élément
   **déplacé** garde son texte, ses conditions d'affichage, son comportement, les appels de service qu'il déclenche et
   son `data-testid`. Seuls les doublons marqués « retiré » disparaissent, et leur information reste lisible à
   l'emplacement nommé.
2. **Aucune règle du serveur, aucun contrat, aucune route ne change.** api-mail n'est touché que par le catalogue e2e.
3. **La liste des messages ne change pas**, ni la barre de la page (Répondre, Transférer et les autres commandes).

**Ordre de l'écran**

4. De haut en bas : l'en-tête ; l'accusé de lecture ; le bloc « Traitement » ; le rattachement patient (s'il y a
   lieu) ; une rangée de commandes ; le corps ; les pièces jointes.

**En-tête**

5. L'en-tête garde son contenu : objet et version, expéditeur et date, « pour le compte de », « À », « Cc », patient
   (nom et INS, écrits comme aujourd'hui), étiquettes modifiables, puces « Marqué » et « Non lu ».
   - La puce « Biologie critique » reste. La puce « Biologie » simple disparaît : l'onglet Biologie et son nombre le
     disent.
   - La puce « À rattacher (N) » disparaît : le bandeau « Document non rattaché », juste dessous, le dit avec le
     nombre de documents.

**Bloc « Traitement »**

6. **Un seul bloc dit l'état de traitement et le change.** Il remplace le bloc de l'anneau, le bandeau de réponse, la
   ligne de traitement et la ligne d'attribution.
7. **Replié : une ligne.** L'anneau à la taille de la liste, l'état en clair (le texte de `detail-ring-label`), et
   l'ancienneté « J+N » ou « H+N » (mêmes seuils, même préférence). Toute la ligne est un bouton qui déplie
   (`aria-expanded`), haut d'au moins 44 px. La liste n'étant pas à l'écran, cet anneau est le seul pictogramme
   d'état du détail.
8. **Déplié** :
   - « À traiter par » : la liste actuelle (`detail-assignee-select`, « Retirer l'attribution ») et la phrase
     d'attribution (`detail-assignment-label`), aux mêmes conditions ;
   - les étapes, une liste par unité comme aujourd'hui (`detail-ring-step`), avec l'auteur et la date de chaque
     étape faite ; le titre du compte rendu quand il y en a plusieurs ;
   - compte rendu à acquitter : chaque bouton sur la ligne de son étape (`biology-ack-action-*`), même fenêtre de
     confirmation. Sous l'étape faite : l'action enregistrée et son auteur (`biology-ack-author`). Le texte
     « Arrivé avant la date de début du suivi… » reste ;
   - message sans compte rendu à acquitter : l'étape « Traité » porte le bouton « Traité » (`detail-handle-btn`) ;
     une fois traité, la phrase actuelle (`detail-handled-label`) et « Remettre à traiter » (`detail-to-handle-btn`) ;
   - tant qu'un compte rendu reste à acquitter, le bloc n'offre pas « Traité » : le geste qui ferme est « Marquer
     comme résolu », comme sur le poste (task-542, règle 12). Dès que plus rien n'est à acquitter, le pied du bloc
     porte « Traité » ou « Remettre à traiter », aux conditions d'aujourd'hui ;
   - réponse envoyée, une seule ligne : si le message a été traité par sa réponse, l'étape « Traité » porte sa
     phrase (« … — répondu ») suivie de « Voir la réponse » ; sinon, sous les étapes, la ligne actuelle du bandeau
     (« Vous avez répondu à ce message le … », « Voir la réponse »).
9. **Disparaissent, parce que le bloc le dit déjà** : l'anneau de 72 px ; l'état en clair sous l'anneau quand le bloc
   est déplié (les étapes le disent) ; la phrase d'ancienneté (elle devient le nom accessible de « J+N ») ; le titre
   « Biologie anormale », la pastille de statut et la ligne « Dernière action … » du bloc d'acquittement ; les
   libellés des groupes de boutons ; la puce « À traiter ».
   Une unité hors suivi garde son état écrit en clair (par exemple « Antérieur au suivi : aucune action
   attendue. »).
10. **Le bloc est déplié quand un geste est attendu** : message à traiter, ou compte rendu à acquitter. Sinon il est
    replié (message traité, envoyé, hors suivi). Déplié ou replié à la main, il garde ce choix pour ce message
    pendant la session. L'avis en bas d'écran qui amène l'acquittement à l'écran déplie le bloc.

**Rattachement patient, commandes, biologie**

11. Le bandeau « Document non rattaché » et le rattachement à la main gardent leur contenu et leurs gestes. Ils se
    placent sous le bloc « Traitement ».
12. « Voir en conversation », « Synthèse IA » et « Poser une question à l'IA » tiennent sur une seule rangée, aux
    mêmes conditions d'affichage, au-dessus du corps.
13. Vue Biologie, comme sur le poste (task-543) : « N analyses » quitte la barre ; « N hors norme » et le bouton
    « Hors norme » deviennent un seul bouton « Hors norme · N » (`biology-toggle-abnormal`), « Hors norme » sans
    nombre s'il n'y a pas d'anomalie. L'onglet Biologie n'écrit son nombre que lorsqu'un autre onglet est affiché.
14. Ne changent pas : le corps (documents, HPRIM, images distantes), les lignes de résultat, les pièces jointes et
    leur aperçu, les fenêtres de rattachement et de confirmation, les avis en bas d'écran.

### Rien n'est perdu

| Aujourd'hui | Après |
|---|---|
| Anneau de 72 px | anneau à la taille de la liste, sur la ligne du bloc « Traitement » |
| Étapes, auteur et date, titre du compte rendu | gardé, dans le bloc déplié |
| État en clair sous l'anneau | résumé du bloc replié |
| Phrase d'ancienneté | « J+N » sur la ligne du bloc, phrase en nom accessible |
| Acquittement : titre, pastille de statut, libellés de groupe | retiré : l'étape le dit |
| Acquittement : dernière action, auteur | sous l'étape faite |
| Acquittement : boutons, confirmation, « Arrivé avant le suivi… » | gardé, sur la ligne de l'étape |
| Accusé de lecture | gardé, sous l'en-tête |
| « Vous avez répondu… », « Voir la réponse » | bloc « Traitement », une ligne (règle 8) |
| « Voir en conversation », « Synthèse IA », « Poser une question à l'IA » | gardé, une rangée (règle 12) |
| « Traité par … », bouton « Traité » / « Remettre à traiter » | étape « Traité » du bloc |
| Puce « À traiter » | retiré : le bloc déplié le dit |
| Phrase d'attribution, liste « À traiter par » | bloc « Traitement » |
| « Document non rattaché », rattachement à la main | gardé, sous le bloc « Traitement » |
| En-tête : objet, version, expéditeur, date, destinataires, patient, étiquettes, « Marqué », « Non lu » | gardé, en haut de l'écran |
| Puce « Biologie critique » | gardé |
| Puce « Biologie » | retiré : l'onglet Biologie le dit |
| Puce « À rattacher (N) » | retiré : le bandeau « Document non rattaché » le dit |
| Biologie : « N analyses » | retiré : la liste des résultats le montre |
| Biologie : « N hors norme », bouton « Hors norme » | un bouton « Hors norme · N » |
| Onglet Biologie : nombre d'alertes | gardé quand un autre onglet est affiché ; retiré sur l'onglet ouvert |
| Corps, pièces jointes, aperçu, fenêtres, avis en bas d'écran | gardé |

Identifiants de test retirés avec leur élément : `biology-ack-status`, `biology-ack-last`, `detail-ring-aging`,
`detail-to-handle-chip`, `detail-badge-biology` (puce simple seulement), `biology-stat-total`,
`biology-stat-abnormal`. Tous les autres sont gardés.

### Référence de design

Avant de coder, `/stitch-design` produit ou reprend l'écran `mail-detail` du projet Stitch `client-mobile`, dans
trois états : compte rendu à acquitter (bloc déplié), message traité (bloc replié), message simple avec pièces
jointes. Données fictives. Stitch est une référence, pas du code.

### Parcours e2e (catalogue `Api/Mail/e2e/scenarios.yml`)

- **Résorbe les divergences `mobile`** ouvertes par task-542 et task-543 : le mobile implémente E2E-BIO-001 (v5),
  E2E-BIO-003 (v3), E2E-BIO-007 (v3), E2E-RING-002 (v2), E2E-DETAIL-006 (v2) et E2E-BIO-011 (v1). Leurs entrées
  `divergences` sont retirées du catalogue. Si l'humain n'a pas accordé ces divergences, les scénarios sont à la
  version que task-542 et task-543 ont laissée : `/develop` part de l'état réel du catalogue.
- **E2E-DETAIL-007, v1, nouveau** — « Sur le mobile, le message s'ouvre sur son objet ». Un compte rendu à acquitter
  s'ouvre avec son objet et son patient en haut de l'écran, puis le bloc « Traitement » déplié, « Pris
  connaissance » sur la ligne de son étape. Un message traité s'ouvre bloc replié sur son état en clair ; déplié, il
  dit « Traité par … ». Clients : `mobile: requis` ; `angular: non-applicable — la lecture weda2 a un panneau
  latéral, couverte par E2E-DETAIL-004`.
- Restent verts sans changer de version, sur le mobile : E2E-RING-001, E2E-TRIAGE-001, E2E-TRIAGE-007,
  E2E-SHARED-003, E2E-ASSIGN-001, E2E-ASSIGN-002, E2E-RECEIPT-002, E2E-PATIENT-002, E2E-TAG-001, E2E-ATTACH-001,
  E2E-ATTACH-002, E2E-CONV-001, E2E-BIO-008, E2E-BIO-009, E2E-BIO-010.

### Hors périmètre

- weda2 : task-542 et task-543.
- La liste des messages, la recherche, la rédaction.
- Toute règle du serveur.

## Definition of Done

- [ ] Build passes : client-mobile, `npm ci && npm run build` (0 erreur) ; api-mail inchangé hors catalogue e2e.
- [ ] Tests pass : client-mobile, `npm test -- --watch=false --browsers=ChromeHeadless` (0 échec) ;
      `ScenarioCatalogTests` d'api-mail verts.
- [ ] Aucun fichier modifié sous `Api/Mail/src`, ni dans les services et modèles de client-mobile.
- [ ] **Rien n'est perdu** : pour chaque ligne « gardé » ou déplacée de la table, un test de composant trouve
      l'élément à son emplacement d'arrivée, avec son texte et son `data-testid`. Pour chaque ligne « retiré », un test
      prouve que l'information reste lisible à l'emplacement nommé.
- [ ] Tests de composant du détail, chacun vu rouge :
      - l'en-tête est le premier bloc de l'écran, avant le bloc « Traitement » ;
      - bloc replié : anneau, état en clair, « J+N » (absent si la préférence masque l'ancienneté) ; `aria-expanded`
        suit ;
      - bloc déplié pour un message à traiter et pour un compte rendu à acquitter ; replié pour un message traité ;
        le choix fait à la main tient sur ce message ;
      - boutons d'acquittement sur la ligne de leur étape ; action et auteur sous l'étape faite ; plus de titre
        « Biologie anormale », de pastille de statut ni de libellé de groupe ;
      - « Traité » sur l'étape « Traité » ; absent tant qu'un compte rendu reste à acquitter ; « Remettre à traiter »
        sur un message traité ; un seul bouton de traitement dans le détail ;
      - « À traiter par » et sa phrase dans le bloc ; l'attribution et son retrait appellent les mêmes méthodes
        qu'aujourd'hui ;
      - réponse : une seule ligne, selon la règle 8 ;
      - en-tête : « Biologie critique » présente pour une valeur critique, pas de puce « Biologie » simple, pas de
        « À rattacher (N) » alors que le bandeau « Document non rattaché » est présent ;
      - « Voir en conversation », « Synthèse IA » et « Poser une question à l'IA » sur une rangée, chacune à sa
        condition d'aujourd'hui ;
      - biologie : « Hors norme · 3 » pour 3 anomalies, « Hors norme » sans anomalie, plus de « N analyses » ; le
        filtre fonctionne comme aujourd'hui ; l'onglet Biologie ouvert ne porte pas son nombre, un autre onglet
        affiché le lui rend.
- [ ] Les identifiants de test retirés sont exactement ceux de la liste ci-dessus ; `data-testid` sur tout élément
      interactif nouveau (ligne du bloc « Traitement »).
- [ ] Zones d'appui d'au moins 44 px pour la ligne du bloc et pour chaque bouton d'étape.
- [ ] Libellés en français, écrits comme les libellés existants de l'application.
- [ ] `## Stitch design log` du task file renseigné pour l'écran `mail-detail` (ou l'indisponibilité de Stitch
      consignée).
- [ ] Scénario E2E-DETAIL-007 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il est
      requis (mobile), vu rouge puis vert.
- [ ] E2E-BIO-001 (v5), E2E-BIO-003 (v3), E2E-BIO-007 (v3), E2E-RING-002 (v2), E2E-DETAIL-006 (v2) et E2E-BIO-011 (v1)
      implémentés sur le mobile ; plus aucune divergence `mobile` vers `task-544` dans le catalogue.
- [ ] Les scénarios listés « sans changer de version » sont verts sur le mobile.
- [ ] Mesure (règle d'or 5), dans le `## Develop log`, sur le compte rendu de référence, écran de 390 × 844, avant et
      après : nombre de blocs au-dessus de l'objet, nombre d'endroits qui disent l'état de traitement, distance en
      pixels entre le haut de l'écran et le début du corps, bloc replié puis déplié.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- Mobile : `cd Client/Mobile && npm start`, écran de 390 × 844.
- Données : un compte rendu de biologie à acquitter avec une valeur critique ; un courrier à traiter non attribué ; un
  message traité par une réponse ; un document sans INS ; un message avec deux pièces jointes.

1. Ouvrir le compte rendu. L'écran commence par l'objet, l'expéditeur et le patient. La puce « Biologie critique » est
   là, sans autre puce « Biologie ».
2. Sous l'en-tête, le bloc « Traitement » est déplié : « Pris connaissance » est sur la ligne de son étape, sans grand
   anneau ni titre « Biologie anormale ». Aucun bouton « Traité ».
3. « Pris connaissance », confirmer : l'étape affiche l'action et son auteur. « Marquer comme résolu » : le bloc dit
   « Résolu », et la ligne de la liste porte la coche.
4. Replier le bloc : une ligne, avec l'anneau, l'état en clair et l'ancienneté. Quitter le message, y revenir : il est
   resté replié.
5. Onglet Biologie : la barre porte « Hors norme · N », sans « N analyses ». L'onglet ne porte pas son nombre ; sur
   un autre onglet, il le porte.
6. Courrier à traiter : bloc déplié, « À traiter par » en tête. Attribuer : la phrase d'attribution apparaît.
   « Traité » : l'étape dit « Traité par … », et « Annuler » en bas d'écran fonctionne.
7. Message traité par une réponse : bloc replié. Le déplier : « … — répondu », et « Voir la réponse » ouvre le
   message envoyé. Une seule mention de la réponse.
8. Document sans INS : le bandeau « Document non rattaché » est sous le bloc « Traitement », sans puce « À rattacher »
   dans l'en-tête. Rattacher, puis détacher.
9. Message avec deux pièces jointes : elles sont sous le corps, avec l'aperçu, le téléchargement et « ZIP ».
10. Depuis la liste, « Traité » sur un compte rendu à acquitter : l'avis s'affiche et amène au bloc « Traitement »,
    déplié.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du cabinet, application mobile).
- **Vague Ségur** : hors Ségur — ergonomie de la lecture, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : aucune donnée nouvelle. Le nom et l'INS du patient s'affichent dans l'en-tête comme aujourd'hui ; seul
  l'ordre des blocs change.
- **Authentification PS** : inchangée — CIBA e-CPS par psc-auth-proxy.
- **Habilitations** : inchangées — aucun geste ajouté.
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : aucun acte nouveau. Les gestes déplacés (acquitter, traiter, attribuer, rattacher) appellent les
  mêmes routes et gardent leur trace au nom de leur auteur réel (règle 14 de `CLAUDE.md`).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun changement.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle ; les écrans Stitch ne portent que des données fictives.
- **AIPD / impact RGPD** : inchangée.

## Branches

> **Pré-flight**
> api-mail basculé : feat/hpf-task-543-biologie-anomalies-comptees-une-fois (task-543 en archived-) → develop @c3524480
> client-angular basculé : feat/hpf-task-543-biologie-anomalies-comptees-une-fois (task-543 en archived-) → feature/nova-mss-weda-integration @a3264a4e
> forge NON MIS À JOUR : des modifications locales seraient écrasées (rien n’a bougé). Journal synchronisé ensuite par lane.sh sync.

- api-mail (pushed) feat/hpf-task-544-vue-email-mobile-une-information-un — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-544-vue-email-mobile-une-information-un
- client-mobile (pushed) feat/hpf-task-544-vue-email-mobile-une-information-un — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/feat/hpf-task-544-vue-email-mobile-une-information-un

## Timings

*(généré par `tools/timing/report.sh --task task-544 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 2 min 47 s | — | — | — | — |
| /develop | ok | 5 min 34 s | 7 (2 min 01 s) | 21 (1 h 18 min) | — | api-mail 1B/1T, client-mobile 6B/20T |
| /review-code | ok | 2 min 14 s | — | — | — | — |
| /sonar | skipped | 13 s | — | — | — | aucun fichier analysé par Sonar |
| /lint-angular | skipped | 1.0 s | — | — | — | aucun changement Angular |
| /lint-mobile | ok | 32 s | — | — | — | — |
| /e2e | ok | 4 min 00 s | — | — | — | e2e ×2 (2 min 58 s) |
| /review | ok | 5 min 08 s | — | 1 (9.6 s) | — | api-mail 0B/1T |
| /tech-writer | ok | 1 min 51 s | — | — | — | — |
| **Total cycle** | | **22 min 23 s** | **7 (2 min 01 s)** | **22 (1 h 19 min)** | **0 (0.0 s)** | |

Autres commandes mesurées : lint ×5 (1 min 05 s), restore ×2 (2 min 11 s)

## Stitch design log

- client-mobile (10088502293310567548), écran mail-detail. MCP Stitch indisponible sur forge-2. Aucune création ni référence récupérée.
- Prompt pour reprise manuelle — mail-detail, mobile 390 × 844, Clinical Precision, données fictives. Ouvrir la lecture sur objet, expéditeur et patient. Montrer trois états, compte rendu à acquitter avec les gestes alignés sur les étapes, courrier traité replié sur son état, courrier simple avec pièces jointes après le corps. Garder la barre Ionic, une rangée de commandes et des cibles de 44 px.

## Develop log

- frontend-design : appliqué (mail-detail et biologie).
- Conserver la carte Ionic de métadonnées et ses étiquettes en premier, avant l'accusé.
- Utiliser l'anneau de liste et les jetons app-space et app-type du thème pour une ligne de traitement dépliable. Garder les gestes de chaque unité près de leur étape.
- Placer le rattachement puis une rangée de commandes avant le corps. Le filtre de biologie porte seul le nombre sur l'onglet actif.
- Serena : indisponible (MCP absent), repli git grep.
- Catalogue — E2E-DETAIL-007 est déjà pris par les images distantes sur les deux clients. Selon conventions/e2e.md, identifiant-de-scenario-entre-couloirs, E2E-DETAIL-008 v1 est le premier libre après contrôle des branches distantes et de develop. La DoD reste intacte.
- api-mcp : aucun impact
- client-mobile : aucun impact, avertissement sur 14 champs lus absents de origin/develop (lecture tolérante).
- client-angular : aucun impact, avertissement sur 13 champs lus absents de origin/develop (lecture tolérante).


### Preuves avant modification

- API Mail — seul e2e/scenarios.yml change, aucune route ni règle serveur. Les six divergences mobile ont été retirées. Relecture YAML réussie.
- Karma — 17 rouges sur 185 tests ciblés avec l'ancienne interface (ordre, carte, actions, attribution, réponse, commandes, filtres, compteur et ancienneté).
- Playwright mobile, banc réel --serve-only, ancienne interface — 7 rouges sur 7. BIO-001 et BIO-003 ne trouvent pas le geste dans son étape, RING-002 ne trouve pas Rappel patient dans Suite donnée, BIO-007 et DETAIL-006 ne trouvent pas le bouton de dépliage, BIO-011 attend le nombre du filtre et DETAIL-008 attend aria-expanded.
- Écran 390 × 844, même dépôt HPRIM de test que DETAIL-008 — avant, 4 blocs précèdent l’objet (y = 1 015 px), début du corps à 1 352 px. Pas de repli auparavant.
- Première vérification — le parcours BIO-007 révèle deux libellés hors suivi dont un masqué. Test Karma ajouté, rouge sur la cardinalité (2 au lieu de 1). PATIENT-002 à rejouer après une surimpression Vite, dernier build du serveur de développement réussi.


- Deux comptes rendus dont le second est critique — Karma rouge sur le résumé et la cible du défilement, puis priorité à l'unité critique ouverte. RING-001 a aussi relevé des blancs autour de la date, retirés du gabarit sans assouplir le test.

### Mesures du détail

Même dépôt de référence HPRIM, Playwright mobile 390 × 844. Mesure des positions par getBoundingClientRect après hydratation. L'état est compté par emplacement distinct, en regroupant les indications internes d'un même bloc.

| État | Blocs avant l'objet | Emplacements de traitement | Haut de l'objet | Début du corps |
| --- | ---: | ---: | ---: | ---: |
| Avant, affichage fixe | 4 | 3 (anneau, acquittement, ligne de traitement) | 1 015 px | 1 352 px |
| Après, replié | 0 | 1 | 72 px | 726 px |
| Après, déplié | 0 | 1 | 72 px | 1 078 px |

- Contrôle des identifiants retirés du gabarit — biology-ack-status, biology-ack-last, biology-stat-abnormal, biology-stat-total, detail-ring-aging, detail-to-handle-chip. La puce critique garde detail-badge-biology.
- Seuils de taille Angular — mail-detail.component.scss 7,50 ko (avertissement à 2, erreur à 8).

### Résultats mobile

- Commit client-mobile 8a134bf. npm ci, npm run build, Karma ChromeHeadless 2 507 réussis, type-check e2e et ESLint des fichiers modifiés (ESLINT_USE_FLAT_CONFIG=false) verts. Les deux tests ciblés sur le libellé et le défilement passent.
- Banc de développement Playwright, 20/23 au premier passage. PATIENT-002 et RING-001 verts au rejeu, DETAIL-008 vert deux fois dont une avec la hauteur des boutons d'étape et du dépliage vérifiée à 44 px minimum. BIO-007 a franchi le contrôle du doublon puis n'a pas trouvé le compteur de liste sur le banc réutilisé. Rejoué seul sur banc neuf, vert sans changer le test. Les deux bancs ont été démontés.
- Parcours vérifiés au fil des passes — BIO-001 v5, BIO-003 v3, BIO-007 v3, BIO-011 v1, DETAIL-006 v2, DETAIL-008 v1, RING-002 v2. Sans changement de version — RING-001, TRIAGE-001 et 007, SHARED-003, ASSIGN-001 et 002, RECEIPT-002, PATIENT-002, TAG-001, ATTACH-001 et 002, CONV-001, BIO-008 à 010. BIO-004 également vert. Porte /e2e distincte à venir.
- Vérification du périmètre — aucun changement dans Api/Mail/src ni dans les services et modèles du mobile.

### Bilan de développement

- Dépôts — api-mail cd5e3504 (catalogue seul), client-mobile 8a134bf (détail, biologie et scénarios). Aucun DTO, SDK ou interop publié.
- API Mail — restauration et build réussis, suite complète 9 106 réussites, 19 ignorés, 0 échec. ScenarioCatalogTests inclus dans les 1 493 tests de mss.mail.api.tests. Aucun comportement d'endpoint modifié, règle 1b sans objet.
- Passe qualité — commande native Claude /simplify absente de Codex. Relecture directe des deux diffs, réemploi des étapes et du panneau et contrôles mécaniques du §Q (clés de message, dossiers, minuteries, fins de ligne, git diff --check). Rien à retoucher, pas de diff C#. Dépôts de contrat et exclus hors périmètre.
- DoD — 13 points vérifiés, dont le scénario de lecture sous E2E-DETAIL-008 v1 par application de la convention de collision. Inspection visuelle et plan manuel à la validation humaine.
- Marqueurs verts de développement — api-mail et client-mobile, branches distantes vérifiées.
- Suite — /review task-544 --code.


### Reprise 1 après /review

- B1 — mail-detail.ring.spec.ts, geste vérifié directement. Mutation avec la recherche à plat de develop dans canHandle, rouge sur Sent/X, Drafts/X et Trash/X car Traité était offert. Seconde mutation qui interdit Patients/X, rouge sur ce seul test (1/48). Rétablissement de ringFolderType, qui hérite du type exclu, et correction de dossier-cherche-dans-l-arbre dans conventions/angular.md. La détection séparée de la Corbeille reste signalée hors périmètre.
- Préférences et avis — sans la transmission de ringDisplay, gravité critique au lieu de neutre. Sans mémorisation du dépliage au clic de l'avis dans la liste, choix resté faux. Ces deux tests ont échoué sur mutation puis retrouvé les branchements du premier commit.
- BIO-011 — rétablir le total en texte sans l'ancienne classe CSS fait échouer le contrôle du texte complet de la barre (trois analyses en trop). RING-001 lit désormais detail-handled-label, le gabarit n'emprunte plus de classe aux étapes.
- Nettoyage — quatre calculs sans lecteur de production retirés, tests reportés sur les valeurs critiques, l'état réel et les lignes du groupe. Commentaires replacés sur les bons membres. Relecture du diff et recherche des appelants, aucun autre usage des membres supprimés dans les composants concernés.
- Validation du commit mobile 40b4849 — TypeScript e2e, ESLint du diff, build et 2 512 tests Karma verts, BIO-011 et RING-001 verts au rejeu sur banc réel. Aucun changement dans api-mail, validation du catalogue conservée. Passe qualité du diff sans retouche.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

- Relecteur indépendant reviewer, critères 5.1 à 5.6. Serena indisponible, repli git grep. API Mail sans changement C#, mobile hors Serena.
- Règle 1b — aucun comportement d'endpoint modifié, aucun test HTTP à ajouter. Catalogue et spec mobile concordent sur E2E-DETAIL-008 v1.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

#### À corriger par la reprise

- B1 bloquant, mail-detail.component.ts:683 — prouver en rouge l'héritage des dossiers exclus et le geste conservé dans Patients/X. Documenter le cas et actualiser dossier-cherche-dans-l-arbre.
- Mineurs mobile — couvrir showSeverity et le dépliage depuis la liste, consolider le négatif des statistiques dans BIO-011, retirer les calculs délaissés et la classe de test détournée, rattacher les commentaires à leur membre.

#### Arbitrage humain

- Historique « Traité par » en présence d'un acquittement en attente (mail-detail.component.html). Conserver le masquage du geste et de sa phrase tant que l'acquittement est attendu, à valider en recette.
- Identifiant du parcours (scenarios.yml). Conserver DETAIL-008 selon la convention, car DETAIL-007 vérifie les images distantes. Le seed du catalogue est indicatif, la spec dépose elle-même les deux messages pour isoler leur état.

### Passage 2 (revue anticipée) — APPROVED

- api-mail approved at cd5e35043f465cab7da5d1b2110d8804223aedff
- client-mobile approved at 40b4849ccb3f97a14673a2f017249c62e26c2f72
- Relecteur indépendant reviewer. Serena indisponible sur mobile et aucun C# modifié, repli git grep. Relecture de 8a134bf..HEAD puis des deux diffs complets, aucune régression de la reprise.
- B1 corrigé, tests de gravité, avis et BIO-011 vérifiés. Deux réserves mineures sur les assertions d'absence par classe ou identifiant dans les tests des composants de biologie et du détail. Arbitrages du passage 1 maintenus pour la PR.
- Règle 1b sans objet côté API Mail, catalogue seul. DETAIL-008 v1, sept scénarios mobiles vus rouges.
- api-mcp        : aucun impact
- client-mobile  : aucun impact
- client-angular : aucun impact

### Passage 3 (validation finale) — APPROVED

- Relecteur indépendant reviewer. Diffs vides depuis les SHA du passage 2. Serena sans symbole à chercher, repli git grep sur le catalogue.
- Build et tests verts de /develop réutilisés pour api-mail cd5e3504 et client-mobile 40b4849. DoD vérifiée, plan manuel à jouer par l'humain. Aucun comportement HTTP modifié. Aucun impact sur api-mcp, client-mobile ou client-angular.
- Double verrou E2E vert, socle et DETAIL-008 v1, deux rapports exécutés. Six divergences retirées à version constante, vérifiées en développement hors porte. Deux arbitrages non bloquants du passage 1 recopiés dans les PR.
- Étape 8 — synchronisation api-mail depuis develop 5d64506c sans conflit, tête 303caf53. Diff limité au catalogue. Build avant push, 20 tests ScenarioCatalogTests et contrôle de contrat après synchronisation, verts. La suite API complète et la porte E2E portent sur la révision précédant cette synchronisation.
- Amélioration continue — conventions/angular.md pour les sous-dossiers et conventions/e2e.md pour les compteurs. Lors du retrait d'une divergence à version constante, vérifier le parcours explicitement en développement.

## Sonar log

- skipped — aucun fichier analysé par Sonar, seul le catalogue e2e change.

## Lint log

- skipped — aucun changement Angular.

## Lint mobile log

- client-mobile — npm run lint, 0 erreur, 0 avertissement, 0 itération sur 5. Aucun correctif, build et tests verts de /develop conservés.

## E2E log

Quarantaine de 71 jours hors socle, E2E-COMPOSE-002 Angular, task-350 archivée. Retrait réservé à la décision humaine.

Socle + 1 scénario créé — E2E-DETAIL-008 v1. Les deux rapports ont été exécutés, périmètres identiques à scope.txt.

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | client-mobile et api-mail | ✅ jouée | 2 verts, 0 flaky, 0 rouge, 0 sauté | 176,841 s |
| angular | api-mail | ✅ jouée | 2 verts, 0 flaky, 0 rouge, 0 sauté | 158,761 s |

- Mobile — montage 96,731 s, app 0,087 s, suite 76,986 s, parité 0,688 s, démontage 1,991 s.
- Angular — backend partagé 98,124 s, app 0,140 s, suite 59,719 s, parité 0,745 s, démontage partagé. Commande commune 177,443 s, sous la médiane des dix précédentes (195,403 s).
- Catalogue de la branche de tâche, api-mail cd5e3504. Aucune quarantaine ou divergence dans le périmètre joué. Hors socle, neuf divergences mobiles SEARCH (001, 004 à 007 et 009 vers task-450, 008, 010 et 012 vers task-451, fiches absentes du plan local). Six divergences mobile résorbées par task-544.
- Aucun parcours touché sans modification de spec. Branche Angular alignée en avance rapide. Ports libres et aucun conteneur e2e résiduel.

Socle + 1 scénario créé : E2E-DETAIL-008

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-DETAIL-008 | 1 | headless | Sur le mobile, le message s'ouvre sur son objet | — | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- api-mail — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/421 — awaiting-human-merge
- client-mobile — https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/160 — awaiting-human-merge
- Validation humaine commune, API Mail puis mobile. Aucune PR fusionnée.

## Merged

- **Date** : 2026-12-20, par `/merge task-544 --i-tested` (HAG : recette attestée par l'humain). Dépendances task-542 et task-543 déjà archivées.
- `api-mail` : PR #421 squash-mergée dans `develop` → `e31d4d17a0d45969d6ae549c53856b6ba12bfaf5`.
- `client-mobile` : PR #160 squash-mergée dans `develop` → `cf4ec4d8302cd66939acf994dfd564c69ba9dcd7`.
- Labels `awaiting-human-merge` retirés ; branche `feat/hpf-task-544-vue-email-mobile-une-information-un` supprimée sur origin des deux dépôts (pas de branche locale sur le poste).
- **Avant merge** : fichiers communs avec les merges du jour — api-mail `e2e/scenarios.yml` (catalogue fusionné à blanc sain : 141 scénarios, aucun identifiant ni clé en double) ; client-mobile `mail-detail.component.ts` et `e2e/specs/functional.spec.ts`, aussi modifiés par #156 (task-476) : fusion sans conflit, recompilée par la CI `develop`.
- **Nuit e2e** (`nightly.py merge-check`) : nuit du 2026-12-20 verte.
- **CI `develop`** : verte — api-mail https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/50624367087 ; client-mobile https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/50624383873
- **Staging** : aucune (task lancée par `/pilote` sur forge-2, hors run `/forge`).
