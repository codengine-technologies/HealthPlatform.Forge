> **Résolu le 2026-12-20 par l'humain** (via pilote-forge) : oui, correction du faux fournisseur IA (`Api/Mail/tests/mss.mail.e2e/FakeAi/FakeAiScript.cs`) dans une task dédiée à api-mail, rédigée par /po et lancée sur une VM libre. task-568 reprend une fois la PR de cette task ouverte, en synchronisant api-mail sur sa branche ; ses changements applicatifs restent en attente sur forge-3 d'ici là.

# task-568 — Corriger le comptage des questions du banc avant la reprise

**Étape** : `/develop` — 5b, contrôle des scénarios Angular du lot sur forge-3.

Faut-il prévoir une correction du faux fournisseur dans une tâche dédiée à `api-mail` avant de reprendre task-568 ?

## Constat

Sur deux montages indépendants, les scénarios E2E-AI-001 et E2E-AI-002 échouent à la première question. La sélection, l’ouverture du panneau et le résumé initial passent. Le fournisseur scripté renvoie le numéro 2 au lieu du numéro 1. Les attentes de `Client/Angular/front/e2e/mss-e2e/specs/live-ai.e2e.ts` aux lignes 148 et 386 sont celles de la branche d’intégration.

- Depuis `f65d8ad3`, `Api/Mail/src/Application/Services/Implementation/AiConversationService.cs` ajoute dans `BuildChatHistory` le contexte délimité comme un message de rôle `user` avant les tours de dialogue.
- `Api/Mail/tests/mss.mail.e2e/FakeAi/FakeAiScript.cs` compte tous les contenus distincts de ce rôle, y compris le contexte. Le client mobile attend également le numéro 1 à la première question.
- Reproduction sur le banc Angular neuf avec `npx playwright test --config e2e/mss-e2e/playwright.config.ts --grep 'E2E-AI-00[12]' --retries=0` après montage en mode `--serve-only` et chargement de la session. Traces locales dans `Client/Angular/front/e2e/mss-e2e/out/test-results/*/trace.zip`. Les rapports locaux sont `/tmp/568-extra.json` et `/tmp/568-fresh.json`.

## Proposition

Faire distinguer le contexte des vraies questions par le faux fournisseur partagé et prouver le décompte sur deux tours. Conserver la séparation du contexte en production et les assertions de dialogue des deux clients. Cette correction sort du périmètre de task-568, limité à client-angular.

## État de reprise

Le build et les tests Angular passent. Sur 53 scénarios ciblés, 51 sont verts après rejeux. Le socle de la chaîne n’a pas été lancé. Les 57 fichiers applicatifs restent locaux sur `feat/hpf-task-568-composants-de-la-charte-lot-1-liste-et`. La branche distante est à `55cefc86`, sans commit applicatif ni PR. Le dépôt api-mail est inchangé sur develop à `e31d4d17`. Reprendre sur ce couloir après décision, vérifier les deux scénarios puis poursuivre la chaîne.
