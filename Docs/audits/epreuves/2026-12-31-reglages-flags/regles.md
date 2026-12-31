# Règles — paramètres de l'application et feature-flags

Campagne `2026-12-31-reglages-flags`, api-mail `e81b534d`. Statut : `écrite` (déjà énoncée, source citée), `validée`
(confirmée par l'humain), `proposée` (déduite par Claude). **Les sept règles sont validées par l'humain le 2026-12-31**, R1, R3,
R4 et R6 recadrées par ses réponses (section « Décisions de l'humain »).

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Quand la plateforme coupe une fonction, plus aucune porte ne rend **ce que cette fonction couvre** : ni l'écran, ni un appel direct, ni l'assistant IA relié, ni une tâche de fond. `ai_pipeline` couvre le traitement IA des messages reçus (résumé, étiquettes, indexation) ; la conversation IA, l'aide à la rédaction et la recherche sémantique marchent toujours. `ai_text_correction` couvre aussi `Ai/correct-text` | `FeatureFlags.Descriptions.cs` ; task-508, règle 1 ; task-634 pour l'aide ; décisions Q1 et Q2 | validée |
| R2 | L'assistant IA relié ne fait jamais plus que le niveau choisi par la personne pour cette boîte : rien si « Désactivé », aucune modification si « Lecture seule » ; et il ne change jamais ce niveau lui-même | task-508, règles 2 à 5 | validée |
| R3 | Un réglage enregistré est relu à l'identique et appliqué dès l'action suivante ; un réglage impossible ou hors liste (taille de page négative, filtre inconnu) est refusé avec un motif, et l'ancien reste en place | task-504 (valeur inconnue refusée) et task-498, règle 4 (seuils) ; décision Q4 | validée |
| R4 | Changer un réglage n'en modifie aucun autre depuis un même écran. Deux écrans ouverts en même temps : le dernier qui enregistre l'emporte (`voulu`) | task-504, règle 12, et task-508, règle 6 ; décision Q3 | validée |
| R5 | Un réglage de la personne ne vaut que pour elle, dans la boîte ouverte ; un réglage de la boîte est le même pour toutes ses personnes, et son changement est tracé au nom de son auteur | `CLAUDE.md`, règle 14 ; task-466, task-498, règle 4, task-504, règle 1, task-508, règle 3 | validée |
| R6 | Un réglage jamais choisi, vide ou illisible en base redonne la valeur par défaut annoncée, sans bloquer l'application ; pour l'assistant IA, ce défaut est toujours « Désactivé » | fiche d'aide `reglages.md` ; task-498, règle 3 ; task-508, A1 ; task-635, R7 ; décision Q5 | validée |
| R7 | La date de début du suivi, les seuils d'ancienneté et les choix de notification donnent le même résultat partout où ils comptent : liste, compteurs, tableau de bord, avis | task-466 (« Ce que le suivi gouverne ») ; task-498 ; task-499 (`OverdueRule`) ; task-635, R1 à R3 et R8 | validée |

## Décisions de l'humain (2026-12-31)

- **Q1** : `ai_pipeline` coupé, la conversation IA sur les messages, l'aide à la rédaction et la recherche sémantique
  fonctionnent toujours. Un texte qui dit le contraire est un constat de texte, pas un défaut de ces routes.
- **Q2** : `ai_text_correction` coupé, la route `Ai/correct-text` doit l'être aussi.
- **Q3** : deux écrans ouverts, le dernier qui enregistre l'emporte.
- **Q4** : une valeur hors liste est refusée avec un motif, comme la page d'arrivée.
- **Q5** : un réglage illisible en base redonne les valeurs par défaut annoncées.

## Carte des portes d'entrée

graphify est absent de la VM (`epreuve.py prepare`, code 4) : carte faite par lecture du code et `git grep`, donc sans le
compte des tests par méthode.

- **Réglages de la personne** : `GET Settings/getsettings`, `POST Settings` (`SettingsController`) →
  `UserSettingsRepository`. Le `POST` remplace l'objet entier. Relus par les deux flux d'avis
  (`NotificationsController`, `MailEventsController`, via `SseSubscriberPreferences`) et par `BackgroundSyncManager`.
- **Réglages de la boîte** : `GET|PUT account/mailboxes/current/tracking-start` (`MailboxTrackingService`),
  `…/aging-thresholds` (`MailboxAgingThresholdsService`), `…/sender-identity` (`MailboxSenderIdentityService`, lu par
  `SmtpService` et `MdnService`). Date et seuils servent aussi aux compteurs, aux listes et à `OverdueRule`.
- **Assistant IA relié (MCP)** : `GET|PUT assistant/access` (`AssistantController` → `AssistantAccessService`) ; le niveau
  et le flag sont appliqués à chaque requête du canal par `AssistantAccessGuardMiddleware`.
- **Flags** : `GET FeatureFlag` (évalué pour la personne) et `GET FeatureFlag/{nom}` (évalué globalement) →
  `FlagsmithFeatureFlagService` (mémoire, puis Redis, puis repli déclaré).
- **Portes où un flag est vérifié** : résumé d'un message (`MailController`), correction orthographique
  (`SpellingCorrectionService`), aide (`HelpService`), garde de l'assistant relié, message reçu (`AddNewMailConsumer`),
  reprise des étiquettes (`AiTaggingRecoveryService`).
- **Portes IA sans vérification de flag trouvée** (décision Q1 : `voulu`, sauf `correct-text`, décision Q2) : conversation sur les messages (`AiChatController`), aide à la rédaction
  (`AiController` : `correct-text`, `generate-template`, `improve-text`, `detect-placeholders`), recherche sémantique
  (`SearchController`, qui envoie la question au fournisseur d'embeddings). Lu dans le code, non exécuté.
- **Flags sans effet côté serveur** : les tuiles `dashboard_widget_*` et `weda_integration` sont appliquées par les clients.

## Générateur prévu

**Gestes**, sur la vraie API et la vraie base PostgreSQL : deux personnes, deux boîtes, deux écrans ouverts, flags basculés
entre deux gestes, valeurs limites, réglages enregistrés par une version plus ancienne. Pour R7, les filtres purs
(`NotificationPreferencesFilter`, `OverdueRule`) sont aussi éprouvés par **valeurs**.

Défauts plausibles : une fonction IA coupée mais
encore servie par une autre route ; une taille de page ou un filtre hors liste accepté sans refus ; un choix enregistré
mais appliqué seulement plus tard.

## Formes jugées théoriques

- Une valeur hors liste envoyée par l'API : les deux clients n'offrent que des choix fermés.
- Un réglage illisible en base (JSON abîmé, énumération inconnue) : il faut une écriture hors application ou un retour à une
  version antérieure.
- Deux premiers réglages enregistrés à la même milliseconde par la même personne.
- Un nom de flag inconnu ou une casse différente : les noms sont fixés dans le code des clients.
- Flagsmith et Redis injoignables ensemble dès le démarrage : les replis déclarés s'appliquent, déjà testés.

## Déjà connu ou voulu

- CODE-063 : une date de suivi refusée est enregistrée et laisse le cache inchangé (ouvert). Non recompté.
- CODE-058 : trace d'un réglage perdue sur double panne, écarté par décision humaine du 2026-12-21.
- Annoncés sans effet par l'aide : densité d'affichage, son, sensibilité de la recherche, retour haptique.
- Un changement de flag n'est vu qu'au rafraîchissement suivant de l'état local (300 s d'après le commentaire de
  `FlagsmithExtensions`) : R1 se juge après ce délai.

## Ce que ces règles ne couvrent pas

- Les écrans, donc la page d'arrivée réellement ouverte : le serveur garde le choix, chaque client l'applique.
- Le cache : les réglages, l'identité et le niveau de l'assistant passent par le vrai service de cache, sur un vrai Redis. Le
  reste du banc garde un substitut sans mémoire.
- L'interface et la disponibilité de Flagsmith, api-mcp, les signatures et les modèles.
