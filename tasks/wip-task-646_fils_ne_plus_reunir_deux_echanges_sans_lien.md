# task-646 — Deux échanges sans lien ne sont plus réunis dans la même conversation

**Repos**: api-mail
**Couloir**: forge-1
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute
**Epic**: E009

> Décision humaine du 2026-12-31 : corriger les constats **E1 à E4** de l'épreuve « fils de conversation ».
> **Source** : `Docs/audits/epreuves/2026-12-31-fils-conversation/` (commit `99efbf4a`), `rapport.md`, sur api-mail `e81b534d`.
> Un seul dépôt : ni écran, ni contrat ne change. Le correctif est côté serveur, les deux clients en profitent.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Deux confrères vous écrivent pour deux patients différents. Leur logiciel numérote ses messages à la suite : 12, puis 112.

### Le problème

L'application croit reconnaître « 12 » dans « 112 ». Elle réunit alors les deux échanges en un seul.

### Le risque pour vous

Votre réponse pour un patient part aussi au correspondant de l'autre patient. Un message envoyé ne se rattrape pas. L'échange
peut aussi disparaître de la liste, ou un message jamais ouvert passer pour lu.

### Le comportement attendu

Deux échanges sans lien restent deux échanges, à la lecture, dans la liste et à la réponse.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E1**, critique, rare | R7 : la réponse part à tous les participants, et à eux seuls | la réponse part aussi aux correspondants d'un autre échange | `src/Infrastructure/Repositories/MailDb/ThreadMessageIds.cs:45` | 40000022, 40000028, 40000005 |
| **E2**, majeur, rare | R4 : le même échange, quel que soit le message ouvert | les messages de deux correspondances se suivent sans séparation | même site | 40000022, 30000009 |
| **E3**, majeur, rare | R1 : un échange tient sur une ligne | l'échange entier est invisible en mode Conversation ; le nombre de la ligne est faux (R2) | `src/Infrastructure/Repositories/MailDb/MailRepository.cs:2621` et, connecté, `OnlineMailDataProvider.cs:274` | 20000030, 40000005 |
| **E4**, majeur, rare | R3 : ouvrir l'échange le marque lu, et lui seul | un message d'un autre correspondant perd son gras sans avoir été ouvert | `ThreadMessageIds.cs:45` | 40000022, 40000005 |

**Cause unique** : l'identifiant d'un message est cherché comme un **morceau de texte** dans les en-têtes des autres.

**Fréquence** : inconnue, donc « rare ». Il faut un logiciel qui numérote ses messages sans zéros devant. Aucun n'a été identifié.
La gravité d'E1 justifie le correctif à elle seule.

## Règles

1. Un message appartient à un échange seulement si un identifiant **entier** correspond. Un identifiant contenu dans un autre ne
   suffit jamais.
2. La règle vaut aux trois endroits : ouverture et réponse, liste en mode hors ligne, liste en mode connecté. Les deux listes
   restent identiques entre elles (`ThreadCountConvergenceTests`).
3. Un échange réel n'est pas coupé. Un identifiant écrit avec ou sans chevrons, et des identifiants séparés par des espaces ou des
   retours à la ligne, restent reconnus.
4. « Traité » compare déjà les identifiants exacts (`ThreadMessageIds.Roots`). Même façon de faire, sans seconde version de la règle.

**Piste** : garder la recherche par morceau comme premier tri en base, puis comparer les identifiants exacts en mémoire. Le nombre
de requêtes par page ne doit pas augmenter (task-247).

## Tests rouges

**La campagne n'en a publié aucun** : ces constats sont prouvés par le générateur (`EpreuveFils.cs.txt`) et ses graines. Ils sont
donc à écrire ici, un par constat, sur un cas réduit (« 12@labo » dans « 112@labo »), et à voir rouges avant le correctif.

## Points de vigilance

- task-641 intègre les tests verts de la même épreuve. Si elle n'est pas encore mergée, ne pas refaire ses tests.
- `GET thread/{id}` est aussi lu par api-mcp. La forme de la réponse ne change pas : `contract_impact.py check` doit rendre 0.
- Les numéros de ligne valent pour `e81b534d`. Si `develop` a avancé, retrouver le code par la cause.

## Hors périmètre

- E5 à E8, accusés et brouillons dans la liste : task-653, qui suit celle-ci dans les mêmes fichiers.
- E9 et E10, échange partagé en plusieurs lignes quand un logiciel cite mal : au registre.
- Séparer après coup des réponses déjà parties ou des messages déjà marqués lus.

## Definition of Done

- [ ] Build sans erreur, suites entières vertes
- [ ] E1 : test d'intégration de bout en bout, la réponse à l'échange « 112 » n'a que ses propres destinataires, lus dans le message
      réellement envoyé ; vu rouge sur le code actuel (règle 1b)
- [ ] E2 : test d'intégration, l'échange ouvert depuis l'un ou l'autre message ne contient que les siens ; vu rouge
- [ ] E3 : test d'intégration, les deux échanges ont chacun leur ligne et leur nombre juste, en mode connecté **et** hors ligne ; vu rouge
- [ ] E4 : test d'intégration, le message non lu de l'autre échange le reste après l'ouverture, relu en base et sur le serveur ; vu rouge
- [ ] Un échange réel de trois messages reste entier : identifiants avec et sans chevrons, en-tête sur plusieurs lignes
- [ ] Les graines 40000022, 40000028, 40000005, 30000009 et 20000030, rejouées avec le générateur publié, ne donnent plus d'écart
      de cette cause ; résultat noté au `## Develop log`
- [ ] Le nombre de requêtes d'une page de liste n'augmente pas
- [ ] Aucune donnée de santé ni adresse réelle dans les tests, les journaux ou la PR

Pas de scénario e2e : aucun parcours ne change, et le cas demande des identifiants fabriqués. La preuve est l'intégration.

## Manual Test Plan

1. Depuis `Api/Mail`, Docker démarré : `dotnet test tests/mss.mail.integration.tests`, filtré sur les tests ajoutés (noms dans la PR).
2. Lancer l'application comme d'habitude, sur une boîte de test, en mode Conversation.
3. Avec l'équipe de test, déposer deux messages d'objets différents, de deux expéditeurs, d'identifiants `12@test` et `112@test`,
   puis une réponse à chacun.
4. La liste montre deux lignes de deux messages. Ouvrir chacune : seuls ses messages s'affichent.
5. Répondre dans la seconde : seul son correspondant figure dans les destinataires.
6. Ouvrir un échange ordinaire : il est complet, comme avant.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : amélioré — un message ne part plus au correspondant d'un autre patient ; aucune donnée nouvelle

## Branches

> **Pré-flight** : bascule de `api-mail` chore/hpf-task-641-tests-de-l-epreuve-fils-de-conversation (task-641 en done-) → develop @4c898ea3.

- `api-mail` (pushed) : fix/hpf-task-646-fils-ne-plus-reunir-deux-echanges-sans — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-646-fils-ne-plus-reunir-deux-echanges-sans

## Timings

*(généré par `tools/timing/report.sh --task task-646 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 34 s | — | — | — | — |
| **Total cycle** | | **34 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
