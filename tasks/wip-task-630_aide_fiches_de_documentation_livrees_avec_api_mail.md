# task-630 — Aide : des fiches de documentation livrées avec api-mail

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: haute
**Epic**: E030
**EpicTitle**: Aide en ligne

## 🩺 Explication métier — Point de vue du médecin

Demain, vous poserez une question à l'application et une IA vous répondra. Pour répondre juste, elle a besoin d'une
documentation exacte, de la même version que l'application que vous utilisez.

Cette task pose cette base : des fiches courtes, écrites avec vos mots, livrées avec le serveur. Vous ne les voyez pas
encore. L'écran d'aide arrive avec task-634.

## Objectif

Les fiches vivent dans api-mail, ont un format unique contrôlé par un test, et partent avec chaque livraison. Les deux
fiches de l'essai, « Acquitter un résultat de biologie » et « Régler l'application », en sont les premières.

## Règles métier

- **R1** — Une fiche traite **un sujet du médecin**, pas un écran ni une task. Ses sous-titres sont des questions qu'il
  poserait.
- **R2** — Une fiche décrit **l'état actuel seulement** : ni historique, ni numéro de task ou d'EPIC, ni terme de code.
- **R3** — Une fiche dit la vérité, même gênante : une limite, un réglage sans effet, une différence entre web et mobile.
- **R4** — Les libellés de l'écran sont écrits entre « guillemets », exactement comme à l'écran.
- **R5** — Quand le geste diffère, la fiche dit « Sur le web » et « Sur le mobile ». Un nom propre à une application est
  toujours rattaché à elle : l'essai a vu l'IA citer « Accueil », nom du mobile, pour le web.
- **R6** — Une fiche ne contient ni image, ni donnée de santé, ni conseil médical, ni secret.
- **R7** — **Documentation publiée** = les fiches de la version d'api-mail en service. Le merge humain vaut validation.
- **R8** — Les vérifications de la QA ne sont pas dans les fiches (décision humaine du 2026-12-29). Elles restent dans
  `Docs/qa/`.

## Ce qui est établi

- Les deux fiches existent en brouillon dans le plan de contrôle : `Docs/produit/`. Elles ont été écrites depuis le code
  (api-mail `a816cb3e`, client-angular `b0b19c53`, client-mobile `8c9bcec`), sans lancer l'application.
- L'essai du 2026-12-29 montre qu'une IA répond juste avec elles : `Docs/audits/aide-ia/essai-2026-12-29/rapport.md`.
- api-mail a déjà un dossier `docs/`, technique. Les fiches d'aide ont leur propre dossier pour ne jamais s'y mêler.

## Périmètre

- Un dossier de fiches dans api-mail (proposé : `docs/aide/`), présent dans l'image livrée.
- Un en-tête par fiche : titre, applications concernées, fiches liées, scénarios e2e décrits avec leur version.
- Les deux fiches déplacées depuis le plan de contrôle, relues contre les règles, R5 en particulier.
- Un guide d'écriture court pour la forge (`conventions/aide.md`, plan de contrôle), tiré des règles R1 à R8.

**Hors de la task** : la réponse de l'IA et l'écran (task-634), les autres fiches (task-632 et 633), le contrôle par la
forge (task-631).

## Definition of Done

- [ ] Build et suite complète d'api-mail verts.
- [ ] Les deux fiches sont dans api-mail et retirées de `Docs/produit/`.
- [ ] Test : toute fiche a un en-tête complet, au moins un sous-titre en forme de question, et des fiches liées qui
      existent. Vu rouge sur une fiche fautive.
- [ ] Test : aucune fiche ne contient d'image, de numéro de task ou d'EPIC. Vu rouge.
- [ ] Test : chaque scénario cité existe au catalogue `e2e/scenarios.yml`. Vu rouge.
- [ ] Preuve au `## Develop log` que les fiches sont dans la sortie publiée et dans l'image Docker.
- [ ] `conventions/aide.md` écrit, et lu par `/develop` avant toute fiche.
- [ ] Aucune route ajoutée : règle 1b et scénario e2e sans objet, dit au `## Develop log`.

## Manual Test Plan

1. Ouvrir la PR et lire les deux fiches.
2. **Attendu** : un médecin les comprend sans aide, et rien n'y parle de code ou de task.
3. Prendre trois affirmations au hasard et les vérifier dans l'application, sur le web et sur le mobile.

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
> **Pré-flight** : bascule de `api-mail` et `client-mobile` fix/hpf-task-628-… (task-628 en archived-) → develop @a816cb3e et @8c9bcecf ;
> `client-angular` fix/hpf-task-628-… → feature/nova-mss-weda-integration @72f48c74, **non mis à jour** (branche locale divergée d'origin, réécrite à distance).

- `api-mail` (pushed) : feat/hpf-task-630-aide-fiches-de-documentation-livrees — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-630-aide-fiches-de-documentation-livrees

## Timings

*(généré par `tools/timing/report.sh --task task-630 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 49 s | — | — | — | — |
| **Total cycle** | | **49 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
