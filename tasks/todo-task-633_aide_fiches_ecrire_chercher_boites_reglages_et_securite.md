# task-633 — Aide : fiches écrire, chercher, boîtes, réglages et sécurité

**Repos**: api-mail
**Dependencies**: done-task-630, done-task-631
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: moyenne
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

Vous voulez savoir comment écrire pour le compte d'un confrère, retrouver un ancien message, rattacher une boîte ou
comprendre une erreur. Ces fiches complètent la documentation.

## Objectif

Tous les parcours des domaines ci-dessous sont couverts par une fiche publiée, exacte pour le web et pour le mobile.

## Domaines à couvrir

- Écrire et répondre : `COMPOSE`, `DRAFT`, `QUOTE`, `RECEIPT`, `SIGNATURE`, et les modèles
- Contacts : `CONTACT`
- Recherche : `SEARCH`
- Boîtes, délégation, journal d'audit : `MAILBOX`, `SHARED`, `AUDIT`
- Réglages : `SETTINGS` (compléter la fiche existante)
- Assistant IA et messagerie dans Weda : `AI`, `WEDA`
- Connexion, sécurité, erreurs : `AUTH`, `SESSION`, `SECURITY`, `ERROR`

Une fiche regroupe plusieurs scénarios. Repère, à ajuster : 12 à 18 fiches, 30 fichiers au plus dans la PR.

## Règles métier

- **R1** — Le format et l'écriture suivent `conventions/aide.md` (task-630).
- **R2** — Chaque affirmation est **vérifiée dans le code actuel** ou par un scénario. Les documents d'EPIC et les anciennes
  tasks expliquent le pourquoi ; ils ne prouvent jamais l'état actuel.
- **R3** — Un défaut trouvé en écrivant n'est ni corrigé ni caché : la fiche décrit le comportement réel, et le défaut va
  dans une liste pour le PO.
- **R4** — Aucun conseil médical, aucune donnée de santé.

## Ce qui est établi

- Sur le web, trois réglages s'enregistrent sans rien changer : « Densité d'affichage », « Son des notifications » et
  « Filtre de la boîte de réception ». Lu dans le code de client-angular `b0b19c53`. À porter à la liste du PO.

## Definition of Done

- [ ] Build et tests des fiches verts.
- [ ] L'outil de couverture (task-631) ne liste plus aucun manque dans ces domaines ; chaque élément écarté a sa raison.
- [ ] L'outil de contrôle ne signale aucune fiche périmée.
- [ ] Le `## Develop log` donne, par fiche, les fichiers de code lus pour le web et pour le mobile.
- [ ] Relecture par un agent qui n'a pas écrit les fiches : il cherche à réfuter au moins 5 affirmations par fiche, code à
      l'appui. Les erreurs trouvées sont corrigées.
- [ ] Au moins 3 questions d'essai par fiche, avec la réponse attendue, dont une question à laquelle elle ne répond pas.
      Elles servent au contrôle des réponses de task-634.
- [ ] La liste des défauts trouvés est dans la PR, avec l'effet pour le médecin.
- [ ] Aucune route ni écran modifié : règle 1b et scénario e2e sans objet, dit au `## Develop log`.

## Manual Test Plan

1. Lire les fiches dans la PR. **Attendu** : compréhensibles sans aide, sans mot technique.
2. Choisir une fiche par domaine et suivre ses gestes dans l'application, sur le web puis sur le mobile.
3. Lire la liste des défauts et décider lesquels deviennent une task.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — documentation du logiciel
- **Vague Ségur** : hors Ségur — aucune exigence visée
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; les exemples sont fictifs
- **Authentification PS** : non applicable — aucun accès nouveau
- **Habilitations** : non applicable — aucune donnée de boîte lue ni écrite
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : non applicable — aucun acte sur une boîte
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé dans les fiches
- **AIPD / impact RGPD** : inchangé — aucun traitement de donnée personnelle
