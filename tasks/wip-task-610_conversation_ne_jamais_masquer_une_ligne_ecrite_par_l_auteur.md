# task-610 — Conversation et réponse : ne jamais masquer une ligne écrite par l'auteur

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Epic**: E024
**Type**: fix

> Décision humaine du 2026-12-24 : une task de correction, plutôt que le registre. Défaut trouvé par l'essai de tests par
> propriétés : `Docs/audits/tests/essais-2026-12-24/rapport.md`, « Défaut trouvé ».

## Constat

`ConversationQuoteSplitter` prend une ligne de l'auteur pour un en-tête de citation quand elle commence par « De : »,
« Date : », « Objet : », « A : »… près du message cité. Elle est repliée avec la citation, et le découpage se dit sûr.
Vérifié sur `67267b03` :

| Message écrit (« / » = retour à la ligne) | Texte retenu |
|---|---|
| Bonjour, / Traitement à réduire. / **De : 10 mg à 5 mg par jour** / *(ligne vide)* / en-tête Outlook et message cité | Bonjour, / Traitement à réduire. |
| Bonjour, / **Le patient a écrit : / Objet : arrêt du traitement** / *(ligne vide)* / attribution et message cité | Bonjour, |
| Bonjour, / attribution / **Date : contrôle le 12 mars** / message cité avec « > » | Bonjour, |

Deux effets :

1. **Vue conversation** (weda2 et mobile) : la ligne manque dans la bulle. Elle reste lisible en dépliant « Texte cité et
   signature », mais rien ne dit qu'elle est de l'auteur.
2. **Réponse** : `ReplyQuotes` cite le message avec le même découpage. Premier cas rejoué : la citation est « Bonjour, /
   Traitement à réduire. », avec `IsWholeMessage` faux. La ligne manque dans la citation envoyée, sans rien à déplier.

**Cause** : `SkipMarks` saute les lignes d'en-tête placées en tête de l'historique sans les comparer à rien. Seul le texte
qui suit est cherché dans le message parent. `FindQuoteStart` s'arrête aussi à la première marque apparente, même quand
une vraie marque suit.

**Fréquence** : estimée rare, non comptée. Gravité : une posologie ou une date de contrôle peut être masquée.

## Objectif

Une ligne écrite par l'auteur est toujours dans la bulle et dans la citation d'une réponse. Au doute, tout le message est
montré, comme la règle de task-487 le veut déjà.

## Règles

1. **Aucune ligne n'est repliée sans preuve.** Une ligne repliée est soit retrouvée dans le message parent, soit un
   élément d'un véritable en-tête de citation (attribution, séparateur, bloc d'en-têtes d'un logiciel).
2. **Au doute, `IsSafe` est faux** et le message entier s'affiche. Montrer une citation de trop est acceptable ; masquer une
   ligne de l'auteur ne l'est pas.
3. **Les réponses ordinaires se replient toujours** : le corpus existant (Outlook, Gmail, Apple Mail, Thunderbird,
   Mailiz, plateforme, chevrons) garde exactement ses découpages.
4. La correction vit dans la règle partagée, `ConversationQuoteSplitter`. Aucun client ne change.

Pistes, à éprouver par `/develop` : un bloc d'en-têtes est fait de lignes contiguës, chaque libellé une seule fois ; une
attribution porte une date ou une adresse ; après une attribution, une ligne « Libellé : » non citée est un texte de
l'auteur ; plusieurs marques qui se suivent valent un doute.

## Definition of Done

- [ ] Les trois messages du constat, en tests de la règle, sont **vus rouges** puis verts : la ligne est dans `NewText`
- [ ] Tests ajoutés aussi pour « De : … » suivi de « Date : … » écrits par l'auteur juste au-dessus de la citation, et pour
      une ligne « Objet : … » écrite par l'auteur sous la citation
- [ ] `ReplyQuotes` : la ligne de l'auteur est dans la citation du premier cas, vu rouge
- [ ] Test d'intégration de bout en bout dans `ConversationEndToEndTests`, **vu rouge** (règle 1b) : la route de
      conversation rend la ligne dans le texte de la bulle, et la route de citation d'une réponse la rend aussi
- [ ] `ConversationCorpusTests` vert sans modifier un attendu
- [ ] Propriété P1 rejouée dans une copie jetable avec `EssaiProprietesTests.cs.txt` : aucun contre-exemple sur 200 000
      messages, ou contre-exemple restant expliqué au `## Develop log`. P2 à P5 vertes. CsCheck n'entre pas dans api-mail
- [ ] Aucun champ ni route du contrat modifié ; `contract_impact.py check` sans impact
- [ ] Build et suite complète d'api-mail verts

## Manual Test Plan

- Lancer l'application comme d'habitude sur le poste, avec deux boîtes de test A et B.
- Depuis A, écrire à B : « Cher confrère, que pensez-vous de la dose ? ».
- Depuis un logiciel de messagerie qui laisse éditer librement le texte (Outlook, Thunderbird), répondre depuis B, au-dessus
  de la citation, avec trois lignes : « Bonjour, », « Traitement à réduire. », « De : 10 mg à 5 mg par jour ».
- Dans A, ouvrir le fil en vue conversation, sur weda2 puis sur le mobile : **les trois lignes sont dans la bulle**.
- Répondre à ce message : la citation porte aussi les trois lignes.
- Ouvrir un fil ordinaire : la citation reste repliée comme avant.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir. Affichage d'un message reçu.
- **Vague Ségur** : hors Ségur.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable. Aucune identité lue ni écrite.
- **Authentification PS** : inchangée.
- **Habilitations** : inchangées (règle 14).
- **Interop CI-SIS** : non applicable.
- **Tracé PGSSI-S** : inchangé. Aucun texte de message dans les journaux.
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun.
- **Hébergement HDS** : inchangé. Données de test fictives.
- **AIPD / impact RGPD** : minimisation de la citation conservée (task-488). Au doute, le message entier est cité, règle
  déjà en vigueur.

## Notes pour la chaîne

- Pas de nouveau scénario e2e : le parcours ne change pas, et la preuve de bout en bout est le test d'intégration.
- Indépendante de task-609.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-594-bug-la-trace-d-ajout-d-une-boite (task-594 en archived-) → develop @c878088b.

- `api-mail` (pushed) : fix/hpf-task-610-conversation-ne-jamais-masquer-une-ligne — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-610-conversation-ne-jamais-masquer-une-ligne

## Timings

*(généré par `tools/timing/report.sh --task task-610 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 43 s | — | — | — | — |
| **Total cycle** | | **43 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
