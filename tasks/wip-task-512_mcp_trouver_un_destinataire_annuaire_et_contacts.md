# todo-task-512 — Serveur MCP messagerie : trouver un destinataire (Annuaire Santé, contacts)

**Repos**: api-mcp
**Couloir**: forge-3
**Dependencies**: done-task-507
**Epic**: E026
**Single frontend**: true

> **Origine.** Analyse du 2026-12-10, `Docs/analyse-mcp-messagerie-ecriture-2026-12.md` (§ 4). Besoins B3 (écrire à
> un confrère) et B4 (transférer).
>
> **Vague 2** : démarre quand task-507 est **mergée**. Fichiers propres (C7) : `Tools/DirectoryTools.cs`,
> `Tools/Views/DirectoryViews.cs`, `Integration/DirectoryToolsTests.cs`, `Infrastructure/Stubs.Directory.cs`.

## Objectif

« Écris à la cardiologue de Vannes » : le modèle trouve l'adresse MSSanté du bon professionnel dans l'Annuaire
Santé, ou dans les contacts de la boîte, et la fait choisir au médecin quand il y en a plusieurs. Il ne devine
jamais une adresse.

## Règles métier

1. **`search_directory(lastName?, firstName?, specialty?, city?, postalCode?, organization?)`** interroge l'Annuaire
   Santé par api-mail (`GET api/v1/Directory/practitioners/search`).
   - Ne rend que les professionnels qui ont une adresse MSSanté (`HasMssAddress = true`).
   - Au moins un critère parmi `lastName`, `organization` et `city`, pour ne pas parcourir l'annuaire.
   - 20 résultats au plus.
   - Chaque résultat porte : nom, prénom, profession, spécialité, structure d'exercice, ville, et les adresses
     MSSanté avec leur type (personnelle ou organisationnelle) quand l'annuaire le donne.
2. **`specialty` est un texte libre** (« cardiologue ») rapproché des libellés de spécialité rendus. Le modèle n'a
   pas à connaître les codes de nomenclature. Le résultat dit quand ce rapprochement a été fait.
3. **`search_contacts(mailbox, query)`** cherche dans les contacts de la boîte (`GET api/v1/Contact/search?q=`),
   20 résultats au plus.
4. **Le RPPS n'est jamais un critère ni un champ rendu par ces outils.** Le nom suffit au médecin pour choisir.
5. **Description et instructions** : en cas d'homonymes ou de plusieurs adresses, le modèle présente les choix au
   médecin et attend sa réponse. Une adresse n'est jamais construite ni devinée.
6. Ces outils sont de **lecture** (niveau « lecture » au moins) : trouver une adresse n'envoie rien.

## Definition of Done

- [ ] Build et tests d'api-mcp verts
- [ ] Test d'intégration de bout en bout de `search_directory` (`lastName` + `city`) : la requête envoyée à
      api-mail porte les critères et `HasMssAddress=true` ; nom, spécialité, ville et adresses MSSanté sont lus dans
      la sortie structurée ; aucun RPPS n'y figure. Vu rouge (règle 1b) *(règles 1, 4)*
- [ ] Test d'intégration : `specialty: "cardiologue"` ne garde que les résultats dont la spécialité correspond, et
      le dit *(règle 2)*
- [ ] Test d'intégration : sans aucun des trois critères obligatoires → erreur claire, aucun appel à api-mail
      *(règle 1)*
- [ ] Test d'intégration de bout en bout de `search_contacts` : résultats lus, 20 au plus. Vu rouge *(règle 3)*
- [ ] Test d'intégration : annuaire indisponible (503 d'api-mail) → « indisponible », jamais une liste vide
      présentée comme « aucun résultat »
- [ ] Annotations : `ReadOnly`, `Idempotent`. `search_directory` est `OpenWorld` (annuaire externe) ;
      `search_contacts` ne l'est pas
- [ ] README d'api-mcp : les deux outils marqués « livré »

## Manual Test Plan

Prérequis : tasks 507 et 508 mergées, flag actif, réglage « Lecture seule » ou plus, Annuaire Santé de test joignable.

1. « Trouve l'adresse MSSanté d'un cardiologue à Vannes » : liste de professionnels avec spécialité et adresses,
   sans RPPS.
2. Chercher un nom porté par plusieurs professionnels : l'assistant demande lequel, il ne choisit pas.
3. « Cherche le secrétariat dans mes contacts » : résultats des contacts de la boîte.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — canal MCP
- **Vague Ségur** : hors Ségur
- **Exigences DSR honorées** : non applicable
- **INS** : non applicable — aucun patient
- **Authentification PS** : inchangée (PSC / e-CPS)
- **Habilitations** : niveau « lecture » au moins ; l'annuaire est public. Le RPPS n'est pas exposé à l'assistant
  (minimisation)
- **Interop CI-SIS** : Annuaire Santé (ANS) via le service existant d'api-mail ; aucun nouveau format
- **Tracé PGSSI-S** : annuaire exempt de trace (public), comme dans l'application ; recherche de contacts exempte
  comme dans l'application
- **Consentement patient** : non applicable
- **Référentiels métier** : nomenclature des spécialités de l'annuaire (libellés), rapprochement textuel seulement
- **Hébergement HDS** : api-mcp dans l'environnement HDS
- **AIPD / impact RGPD** : inchangée — données publiques de l'annuaire ; contacts de la boîte déjà exposés à
  l'application. Les contacts sortent vers l'éditeur du client IA : couvert par l'arbitrage DPO / RSSI de l'EPIC

## Notes techniques (orientations pour /develop, non contractuelles)

- `PractitionerSearchQueryDto` n'accepte que des codes de spécialité : le rapprochement du texte se fait sur les
  libellés des résultats (une page plus large, puis un filtre).
- Routes posées par task-507 (C6). Le type d'adresse vient de `PractitionerDto.Emails` si l'annuaire le distingue ;
  sinon, ne pas l'inventer.

## Branches
- `api-mcp` (pushed) : feat/task-512-mcp-trouver-un-destinataire-annuaire-et — https://github.com/codengine-technologies/HealthPlatform.Api.Mcp/tree/feat/task-512-mcp-trouver-un-destinataire-annuaire-et

## Timings

*(généré par `tools/timing/report.sh --task task-512 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 48 s | — | — | — | branche api-mcp |
| **Total cycle** | | **48 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
