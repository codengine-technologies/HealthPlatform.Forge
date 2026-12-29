# task-632 — Aide : fiches lire, trier, traiter, biologie et patients

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: done-task-630, done-task-631
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: moyenne
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

Vous voulez savoir comment retrouver ce qui reste à traiter, ce que montre l'anneau ou comment rattacher un document à un
patient. Ces questions portent sur votre travail quotidien : elles doivent avoir une réponse les premières.

## Objectif

Tous les parcours des domaines ci-dessous sont couverts par une fiche publiée, exacte pour le web et pour le mobile.

## Domaines à couvrir

- Boîte de réception, dossiers, messages : `INBOX`, `FOLDER`, `MAIL`, `LIVE`
- Lecture et pièces jointes : `DETAIL`, `ATTACH`
- Conversations : `CONV`
- Traiter, attribuer, anneau, étiquettes : `TRIAGE`, `ASSIGN`, `RING`, `TAG`
- Biologie : `BIO` (compléter la fiche existante : lecture d'un résultat, plusieurs patients, « Hors norme »)
- Patients : `PATIENT`
- Tableau de bord : `DASH`

**Fonctions sans scénario** (relevées dans le code le 2026-12-29 ; liste à compléter par l'inventaire de task-631) :
- Imprimer un message et l'exporter en PDF (web)
- Synthèse d'un message par l'IA
- Document reçu deux fois (« DOUBLON ») : confirmer, rejeter, nettoyer (web)
- Nouvelle version d'un document (« REMPLACÉ ») : ouvrir la version précédente (web)
- Demandes de suppression affichées dans un message (web)
- Supprimer définitivement, restaurer
- Fiche patient : chronologie des biologies, synthèse clinique, antécédents
- Oppositions du patient : envoi vers Mon Espace Santé, envoi entre professionnels
- Rattachement : score de correspondance, intégration en attente
- Espace utilisé par la boîte
- Avancement de la synchronisation, sur le tableau de bord (web)
- Tableau de bord : résumé des non lus, patients avec messages non lus, résultats anormaux
- Dossiers : créer un sous-dossier, renommer

Avant d'écrire, vérifier que chaque fonction est réellement accessible au médecin.

**Documents d'EPIC : une piste, jamais une preuve.** `Docs/epics/` décrit bien les fonctions voulues (E009 § 5, E012 § 10,
E020, E023, E024, E027 à E029), et a servi à compléter cette liste. Mais une partie est périmée. Exemples constatés le
2026-12-29 : E009 réserve l'acquittement au médecin et le dit visible de lui seul ; E009 décrit des réglages « Avancé » et
« Serveur » modifiables qui ne sont plus à l'écran ; E012 nomme encore « Clore le suivi ». La vérité est dans le code.

Une fiche regroupe plusieurs scénarios ou fonctions. Repère, à ajuster : 15 à 20 fiches, 30 fichiers au plus dans la PR.

## Règles métier

- **R1** — Le format et l'écriture suivent `conventions/aide.md` (task-630).
- **R2** — Chaque affirmation est **vérifiée dans le code actuel** ou par un scénario. Les documents d'EPIC et les anciennes
  tasks expliquent le pourquoi ; ils ne prouvent jamais l'état actuel.
- **R3** — Un défaut trouvé en écrivant n'est ni corrigé ni caché : la fiche décrit le comportement réel, et le défaut va
  dans une liste pour le PO.
- **R4** — Aucun conseil médical, aucune donnée de santé.

## Ce qui est établi

- Défauts déjà relevés sur l'acquittement, à reprendre dans la liste du PO : la note clinique n'est jamais réaffichée sur le
  mobile ; la confirmation du web parle toujours de « valeur critique » ; après « Marquer comme résolu », les boutons restent
  sur le mobile et disparaissent sur le web ; le mobile perd la note quand l'enregistrement échoue.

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

## Branches

> **Pré-flight** : bascule d'`api-mail` (task-629 en archived-) → develop @2f2d5168 ; `client-mobile` (task-629 en archived-) → develop @8c9bcecf ;
> `client-angular` (task-629 en archived-) → feature/nova-mss-weda-integration @72f48c74, non mis à jour (branche locale divergée d'origin).

- `api-mail` (pushed) : feat/hpf-task-632-aide-fiches-lire-trier-traiter-biologie — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-632-aide-fiches-lire-trier-traiter-biologie

## Timings

*(généré par `tools/timing/report.sh --task task-632 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 45 s | — | — | — | — |
| **Total cycle** | | **45 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
