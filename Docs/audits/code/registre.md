# Registre des findings de code

Tenu par les campagnes d'audit de code (`/audit-code`, task-577). Chaque défaut trouvé dans le code y a une ligne et un
identifiant `CODE-NNN`, **jamais réattribué**. Le registre sert de liste des **déjà connus** : chaque campagne le
reçoit, et un défaut qui y figure est cité par son identifiant, pas recompté.

- **Statut** : `ouvert` (aucune task), `task` (l'humain a demandé une task : `task-NNN`), `corrigé` (task mergée),
  `écarté` (pas un défaut, ou réfuté à la contre-vérification), `doublon de CODE-NNN`.
- **Verdict / contre** : le verdict de l'auditeur, puis celui de la contre-vérification (`maintenu`, `requalifié`,
  `réfuté`). Les lignes amorcées le 2026-12-20 portent `audit Claude` : ces audits n'avaient pas de contre-vérification
  par un second modèle.
- **Le statut se met à jour à la main**, par celui qui le change : `/po` passe une ligne en `task` à la création du task
  file, `/merge` en `corrigé` au merge, l'humain en `écarté`. Les lignes des campagnes sont ajoutées par
  `Tools/audit/audit.py finalize`, avant le marqueur de fin.
- **Amorçage** (2026-12-20) : les trois audits passés, tous faits par Claude, une ligne par groupe de constats traité
  par une même task, et une ligne par constat resté sans task. Gravité reprise de la source ou, à défaut, estimée à
  l'amorçage. Le détail de chaque constat reste dans sa source.

## Findings

| Id | Date | Périmètre | Dépôt | Site | Titre | Gravité | Verdict / contre | Statut | Source |
|---|---|---|---|---|---|---|---|---|---|
| CODE-001 | 2026-11-13 | audit E025 | api-mail, client-mobile, client-angular | — | Une anomalie de biologie signalée par le laboratoire perdue ou masquée ; une panne présentée comme « rien à signaler » | critique | audit Claude | corrigé (task-467, task-537) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-002 | 2026-11-13 | audit E025 | api-mail | — | Un compte rendu HPRIM ou son PDF rattaché au mauvais patient sur une identité incertaine | critique | audit Claude | corrigé (task-468) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-003 | 2026-11-13 | audit E025 | client-angular, client-mobile | — | Du script venu d'une citation, d'un brouillon, d'un modèle ou d'une signature s'exécute dans la rédaction | critique | audit Claude | corrigé (task-469) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-004 | 2026-11-13 | audit E025 | client-angular, client-mobile, api-mail | — | Une pièce jointe ou un message exécuté dans l'application, ou une ressource distante chargée sans geste | critique | audit Claude | corrigé (task-470) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-005 | 2026-11-13 | audit E025 | api-mail | — | Un accès à l'API qui survit à la session, et des données de santé dans les journaux techniques | critique | audit Claude | corrigé (task-471, task-541) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-006 | 2026-11-13 | audit E025 | api-mail | — | Boîte partagée : un acte sans son auteur réel, une donnée de la personne visible des autres (règle 14) | critique | audit Claude | corrigé (task-472) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-007 | 2026-11-13 | audit E025 | api-mail | — | Un courrier envoyé deux fois quand la trace sature ; des messages perdus pendant une synchronisation ; des heures hors fuseau de Paris | critique | audit Claude | corrigé (task-473) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-008 | 2026-11-13 | audit E025 | api-mail | — | Saisies non bornées, erreurs avec détail technique, assistant IA qui prend le contenu d'un mail pour une consigne | majeur | audit Claude | corrigé (task-474) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-009 | 2026-11-13 | audit E025 | client-mobile, api-mail | — | Mobile : liste d'un autre dossier ou d'une autre boîte, panne silencieuse, action perdue ou appliquée ailleurs | majeur | audit Claude | corrigé (task-476) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-010 | 2026-11-13 | audit E025 | client-angular | — | La recherche de patients se bloque après une erreur, et part dès la première lettre | majeur | audit Claude | corrigé (task-538) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-011 | 2026-11-13 | audit E025 | api-mail, client-blazor | — | Des pages de diagnostic exposées, capables de montrer des documents médicaux | critique | audit Claude | corrigé (task-530) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-012 | 2026-11-13 | audit E025 | client-mobile | — | Mobile : session et stockage qui survivent à la fin de session, données de santé visibles hors de l'application | majeur | audit Claude | ouvert (task-477 abandonnée, décision humaine du 2026-12-13) | Docs/epics/E025-audit-2026-11-securite-et-fiabilite.md |
| CODE-013 | 2026-10-13 | audit client-angular | client-angular, api-mail, interop-cda | — | Du script s'exécute depuis un contenu reçu : pièce jointe HTML, CDA, document patient, synthèse IA (ANG-01 à 04, 38, 39) | critique | audit Claude | corrigé (task-368) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-014 | 2026-10-13 | audit client-angular | client-angular, devops | — | `mssApiUrl` non surchargeable au déploiement : weda2 de production envoie le jeton à l'api-mail de dev (ANG-05) | critique | audit Claude | ouvert (task-369 abandonnée le 2026-11-01) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-015 | 2026-10-13 | audit client-angular | client-angular, devops | — | Configuration de déploiement : `embeddedHostOrigins`, amorçage sur clé manquante, `frame-ancestors` (ANG-65) | majeur | audit Claude | ouvert (task-369 abandonnée le 2026-11-01) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-016 | 2026-10-13 | audit client-angular | client-angular | — | `withDevtools` actif hors production (ANG-70) | mineur | audit Claude | corrigé (montée Angular 22 de `next`, PR 8817) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-017 | 2026-10-13 | audit client-angular | client-angular | — | Jeton jamais rafraîchi, déconnexion pour inactivité inopérante, temps réel coupé (ANG-06, 07, 22–24, 66, 67, 69, 71) | critique | audit Claude | corrigé (task-370) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-018 | 2026-10-13 | audit client-angular | client-angular | — | Le contenu d'un mail affiché sous l'en-tête d'un autre : import, biologie, CDA pour le mauvais patient (ANG-08, 21, 40, 41, 55, 73) | critique | audit Claude | corrigé (task-371) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-019 | 2026-10-13 | audit client-angular | client-angular | — | Import Weda et identito-vigilance : présélection sur identités discordantes, compte rendu mal rattaché (ANG-09, 47–49, 63, 64) | critique | audit Claude | corrigé (task-372) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-020 | 2026-10-13 | audit client-angular | client-angular, api-mail | — | La chronologie patient montre les documents d'autres patients ; biologie et opposition infidèles (ANG-20, 50–54) | critique | audit Claude | corrigé (task-373) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-021 | 2026-10-13 | audit client-angular | client-angular | — | Après un changement de messagerie, une suppression part sur le mail de même UID de l'autre boîte (ANG-10, 11, 25, 27, 77) | critique | audit Claude | corrigé (task-374) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-022 | 2026-10-13 | audit client-angular | client-angular | — | Actions groupées appliquées aux mauvais messages : identité par UID seul (ANG-12, 13, 30, 34, 36, 74) | critique | audit Claude | corrigé (task-375) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-023 | 2026-10-13 | audit client-angular | client-angular, api-mail | — | Rédaction : double envoi sur remise incertaine, brouillon perdu, pièces jointes perdues sans le dire (ANG-14–19, 26, 42–46, 75) | critique | audit Claude | corrigé (task-376) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-024 | 2026-10-13 | audit client-angular | client-angular, api-mail | — | Liste, recherche et puce biologie incohérentes ; pannes invisibles (ANG-31–33, 35, 37) | majeur | audit Claude | corrigé (task-377) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-025 | 2026-10-13 | audit client-angular | client-angular, api-mail | — | Entrée des messageries : une erreur affichée comme zéro boîte, « Ré-essayer » sans effet (ANG-28, 29, 76) | majeur | audit Claude | corrigé (task-378) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-026 | 2026-10-13 | audit client-angular | client-angular, api-mail | — | Contacts et annuaire : liste tronquée, adresses non MSSanté proposées (ANG-56–58) | majeur | audit Claude | corrigé (task-379) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-027 | 2026-10-13 | audit client-angular | client-angular | — | Journal d'audit dédoublonné à tort, réglages écrasés sur échec (ANG-59–62, 78) | majeur | audit Claude | corrigé (task-380) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-028 | 2026-10-13 | audit client-angular | client-angular | — | Messages d'erreur et petits défauts (ANG-68, 72) | mineur | audit Claude | corrigé (task-381) | Docs/audits/client-angular-audit-bugs-20261013.md |
| CODE-029 | 2026-11-09 | recherche | api-mail | — | R1 — un accent oublié fait perdre presque tous les résultats | majeur | audit Claude | corrigé (task-438, task-439, task-440) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-030 | 2026-11-09 | recherche | api-mail | — | R2 — l'objet du message n'est pas cherché | majeur | audit Claude | corrigé (task-438, task-439) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-031 | 2026-11-09 | recherche | api-mail | — | R3 — l'historique ancien d'un patient est invisible | majeur | audit Claude | corrigé (task-438, task-439) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-032 | 2026-11-09 | recherche | api-mail | — | R4 — plusieurs mots cherchés en OU au lieu de ET | mineur | audit Claude | corrigé (task-439) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-033 | 2026-11-09 | recherche | api-mail | — | R5 — la ponctuation fait échouer la recherche | majeur | audit Claude | corrigé (task-438, task-439) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-034 | 2026-11-09 | recherche | api-mail | — | R6 — un mot absent ramène 50 résultats sans rapport (seuil bas) | mineur | audit Claude | corrigé (task-438, task-440) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-035 | 2026-11-09 | recherche | client-mobile, client-angular | — | R7 — le même médecin n'obtient pas les mêmes résultats selon le client | mineur | audit Claude | corrigé (task-438, task-440, task-445) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-036 | 2026-11-09 | recherche | client-mobile | `mail-state.service.ts` | R8 — le mobile retrie les résultats par date et enterre les plus pertinents | mineur | audit Claude | ouvert | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-037 | 2026-11-09 | recherche | client-mobile, client-angular | — | R9 — la troncature et la panne d'un moteur ne sont jamais signalées au médecin | mineur | audit Claude | corrigé (task-438, task-445) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-038 | 2026-11-09 | recherche | client-mobile | — | Recherche mobile : une réponse lente écrase la plus récente (pas de `switchMap`) ; lu dans le code, non exercé | mineur | audit Claude | ouvert (non revérifié depuis) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-039 | 2026-11-09 | recherche | client-angular | — | Recherche weda2 : un échec n'affiche rien et laisse l'ancienne liste ; lu dans le code, non exercé | mineur | audit Claude | ouvert (non revérifié depuis) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-040 | 2026-11-09 | recherche | client-mobile, client-angular | — | Résultats rattachés par UID dans le dossier courant : deux messages de même UID confondus sur un dossier d'étiquette ; lu dans le code | majeur | audit Claude | ouvert (non revérifié depuis) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
| CODE-041 | 2026-11-09 | recherche | client-angular | `mail-list.component.ts` | Recherche weda2 sans dossier sélectionné : les résultats ne s'affichent pas ; lu dans le code, à confirmer à l'écran | mineur | audit Claude | ouvert (non revérifié depuis) | Docs/audits/recherche-campagne-bugs-weda2-mobile-20261109.md |
<!-- campagnes:fin -->

## Campagnes

Une ligne par campagne, ajoutée par `/audit-code` à la publication du rapport final. La mesure (règle d'or 5) se lit
ici : findings par verdict, part maintenue après contre-vérification, part devenue task (à relire dans la table
ci-dessus, statut `task` ou `corrigé`).

| Date | Périmètre | VM | Rapport | Findings (confirmé / plausible / écarté) | Maintenus | Déjà connus | Durée |
|---|---|---|---|---|---|---|---|
