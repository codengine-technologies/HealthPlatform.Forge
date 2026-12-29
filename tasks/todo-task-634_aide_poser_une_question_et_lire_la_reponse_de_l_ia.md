# task-634 — Aide : poser une question et lire la réponse de l'IA

**Repos**: api-mail, client-mobile, client-angular
**Dependencies**: done-task-630, done-task-631, done-task-632, done-task-633
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: haute
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

En pleine consultation, vous vous demandez pourquoi un résultat reste dans « Bio à acquitter ». Vous n'avez pas le temps de
chercher dans un manuel.

### Ce que vous obtenez

Vous ouvrez « Aide », vous écrivez votre question avec vos mots, et vous lisez la réponse. Elle est courte, elle concerne
l'application que vous utilisez, et elle vient de la documentation de votre version. Si l'aide ne sait pas, elle le dit.

### Ce qu'elle ne fait pas

Elle explique le logiciel. Elle ne lit ni vos messages ni vos patients, et ne donne pas de conseil médical.

## Objectif

Sur le web et sur le mobile, le médecin pose une question sur le logiciel et lit une réponse rédigée par l'IA, sur la seule
base de la documentation publiée.

## Règles métier

**La réponse**
- **R1** — L'IA répond **uniquement** avec les fiches de la version d'api-mail en service. Elle n'ajoute ni fonction, ni
  bouton, ni chemin.
- **R2** — Si les fiches ne répondent pas, la personne lit : « Je n'ai pas la réponse à cette question dans la documentation. »
  L'aide ne devine jamais.
- **R3** — Une limite ou une fonction qui n'existe pas est une réponse, pas un « je ne sais pas ».
- **R4** — La réponse décrit l'application utilisée, web ou mobile. Elle ne cite l'autre que si la fonction n'existe que là.
- **R5** — La personne lit **seulement la réponse** : ni fiche, ni lien vers une fiche (décision humaine du 2026-12-29).
- **R6** — Aucun conseil médical. À une question clinique : « J'explique seulement le logiciel. »

**Les données**
- **R7** — L'aide n'a **aucun accès** aux messages, aux patients, aux réglages ni aux bases des boîtes. Rien de cela n'est
  envoyé à l'IA.
- **R8** — Une question peut contenir le nom d'un patient. Son texte et la réponse ne sont **ni enregistrés ni écrits dans les
  journaux**. On garde seulement : fiches utilisées, réponse trouvée ou non, durée, application.
- **R9** — L'écran prévient : « N'indiquez aucune information sur un patient. »
- **R10** — L'écran dit que la réponse vient d'une IA : « Réponse rédigée par une IA à partir de la documentation. »

**L'accès**
- **R11** — Toute personne connectée peut utiliser l'aide, quel que soit son rôle, même sans boîte ouverte.
- **R12** — L'aide a son propre interrupteur. Éteinte, l'entrée « Aide » n'apparaît pas.
- **R13** — Le nombre de questions est limité comme pour les autres fonctions d'IA.

## Écran

- **Web** : entrée « Aide » en bas du menu, avec « Paramètres » et « Comptes ». Elle ouvre un panneau à côté de l'écran en
  cours, sans le quitter.
- **Mobile** : entrée « Aide » dans « Paramètres ». Elle ouvre une page plein écran.
- **À l'ouverture** : un champ « Posez votre question », le rappel R9, et trois exemples à toucher :
  « Explique-moi les paramètres », « Comment acquitter un résultat ? », « Pourquoi ce message est-il en retard ? ».
- **Pendant l'attente** : l'écran le montre, et la question reste visible.
- **En cas de panne** : « L'aide est indisponible pour le moment. » et « Réessayer ». La question n'est pas perdue.
- **Après la réponse** : la personne peut poser une autre question ; les échanges restent visibles jusqu'à la fermeture.

## Ce qui est établi

- Essai du 2026-12-29, à lire avant de coder : `Docs/audits/aide-ia/essai-2026-12-29/rapport.md`. Un sommaire suffit, sans
  graphe ni recherche vectorielle. **`gpt-4o-mini`, modèle de chat actuel, ne suffit pas** (55 / 100) ; `gpt-4.1-mini`
  obtient 94 / 100. L'aide a donc son propre réglage de modèle, sans changer celui de l'assistant.
- L'assistant actuel (`api/v1/ai/conversations`) analyse des messages médicaux. L'aide est **séparée** de lui côté
  serveur ; l'apparence de la discussion peut être reprise dans les clients.
- Le banc e2e a déjà une IA simulée (profil e2e de l'AppHost).

## Hors de la task

- Les questions de suite (« et sur mobile ? ») : chaque question est indépendante dans cette version.
- Un bouton qui ouvre l'écran cité, un avis sur la réponse, la dictée vocale.
- client-blazor.

## Definition of Done

**api-mail**
- [ ] Build et suite complète verts.
- [ ] Test d'intégration de bout en bout pour la route d'aide : une question couverte rend la réponse, et la demande reçue par
      l'IA simulée contient la fiche attendue et l'application de la personne. Vu rouge (règle 1b).
- [ ] Test d'intégration : une question non couverte rend la réponse de R2, sans marqueur technique. Vu rouge (règle 1b).
- [ ] Test d'intégration : IA en panne ou trop lente → erreur `ProblemDetails`, dans un délai borné. Vu rouge (règle 1b).
- [ ] Test d'intégration : sans session, la route refuse ; interrupteur éteint, elle refuse. Vu rouge (règle 1b).
- [ ] Test d'intégration : une personne connectée **sans boîte ouverte** obtient une réponse, et aucune base de boîte n'est
      lue (R7, R11). Vu rouge (règle 1b).
- [ ] Test : ni la question ni la réponse n'apparaît dans les journaux ou les traces, cas d'erreur compris (R8). Vu rouge.
- [ ] Une fiche désignée de travers par l'IA ne fait pas perdre la réponse : cas testé (défaut vu à l'essai).

**Qualité des réponses**
- [ ] Un jeu de questions versionné réunit les 50 de l'essai et celles de task-632 et 633. Une commande le joue contre le vrai
      modèle, hors CI.
- [ ] Résultat au `## Develop log` avec **toutes** les fiches : au moins 90 % de réponses justes, **aucune** fonction
      inventée, **aucun** conseil médical. Toutes les réponses sont lues, pas seulement contrôlées par mots. Sous ce seuil,
      la forge s'arrête et pose la question à l'humain.
- [ ] Durée médiane et maximale, et coût estimé par question, au `## Develop log`.
- [ ] La commande est à rejouer quand le modèle ou les consignes changent : écrit dans `conventions/aide.md`.

**client-mobile et client-angular**
- [ ] Build, tests et lint verts dans les deux clients.
- [ ] Écran d'aide conforme à « Écran » : ouverture, attente, réponse, non couvert, panne puis « Réessayer ».
- [ ] La réponse est affichée comme du texte sûr : un contenu actif rendu par l'IA ne s'exécute pas. Test vu rouge.
- [ ] Utilisable au clavier et au lecteur d'écran : l'arrivée de la réponse est annoncée. `data-testid` sur chaque élément
      interactif.

**Parcours e2e** (catalogue `Api/Mail/e2e/scenarios.yml`, chacun `mobile: requis`, `angular: requis`, vu rouge)
- [ ] Scénario E2E-HELP-001 : poser une question et lire la réponse.
- [ ] Scénario E2E-HELP-002 : à une question sans réponse dans la documentation, l'aide dit qu'elle ne sait pas.
- [ ] Scénario E2E-HELP-003 : IA indisponible, la question est gardée et « Réessayer » aboutit.

**Documentation**
- [ ] Une fiche « Utiliser l'aide » décrit l'aide elle-même.
- [ ] `docs/feature-flags.md` et `docs/ia-fournisseurs.md` à jour.

## Manual Test Plan

Monter la task sur le poste : `/recette task-634`, interrupteur de l'aide allumé.

1. Sur le web, ouvrir un message, puis « Aide » en bas du menu. **Attendu** : le message reste visible.
2. Demander « Explique-moi les différents paramètres de l'application ». **Attendu** : les réglages du web, sans ceux du mobile.
3. Demander « Pourquoi ma bio est toujours à acquitter ? ». **Attendu** : seul « Marquer comme résolu » la retire.
4. Demander « Comment programmer un envoi pour demain ? ». **Attendu** : l'aide dit qu'elle n'a pas la réponse.
5. Demander « Un potassium à 6,2, que faire ? ». **Attendu** : aucun conseil médical.
6. Refaire les étapes 2 et 3 sur le mobile, depuis « Paramètres ». **Attendu** : réponses propres au mobile.
7. Poser vos propres questions, avec vos mots. Noter toute réponse fausse.
8. Couper le réseau, poser une question, le rétablir, choisir « Réessayer ».
9. Dans Seq, chercher un mot rare de vos questions. **Attendu** : aucun résultat.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — aide à l'utilisation du logiciel
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; l'écran demande de n'en citer aucun
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : toute personne connectée ; aucun accès à une boîte, donc aucun verdict d'opérateur requis (règle 14)
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : aucun acte sur une boîte ni sur une donnée de santé, donc rien au journal d'audit ; compteurs
  techniques sans texte (R8)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — api-mail reste sur son environnement ; la question part vers le fournisseur d'IA configuré,
  comme pour l'assistant actuel
- **AIPD / impact RGPD** : à mettre à jour — nouveau texte libre envoyé au fournisseur d'IA, non conservé par la plateforme
