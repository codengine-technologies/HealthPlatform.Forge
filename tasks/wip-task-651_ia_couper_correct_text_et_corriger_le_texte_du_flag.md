# task-651 — « ai_text_correction » coupé coupe toute la correction, et « ai_pipeline » dit ce qu'il coupe

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constat **E1** et observation hors règles de l'épreuve « réglages » :
> 1. `Ai/correct-text` est coupé avec `ai_text_correction` ;
> 2. `ai_pipeline` ne coupe **ni** la conversation avec l'IA, **ni** l'aide à la rédaction, **ni** la recherche sémantique. C'est voulu : sa
>    description, qui dit le contraire, est à corriger.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), `rapport.md`, sur api-mail `e81b534d`.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

La plateforme coupe la correction de texte par l'IA. Vous dictez un message.

### Le problème

Le texte dicté part quand même chez le fournisseur d'IA. Et la personne qui coupe « le traitement IA » lit que toute l'IA est
arrêtée, ce qui est faux.

### Le risque pour vous

Un texte médical sort de l'application alors que la fonction est annoncée coupée. Rien ne vous le signale.

### Le comportement attendu

Fonction coupée, aucun texte ne part. Votre dictée est insérée telle quelle : vous ne perdez rien.

## Constats à corriger

| Constat | Règle | Site (api-mail `e81b534d`) | Graine |
|---|---|---|---|
| **E1**, majeur, rare | R1 : une fonction coupée ne rend plus rien de ce qu'elle couvre | `src/Api/Controllers/V1/AiController.cs:52` ; sa voisine `correct-spelling` lit déjà l'interrupteur (`SpellingCorrectionService.cs:63`) | 30000019 |
| **Texte faux** | décision Q1 | `src/Application/Constants/FeatureFlags.Descriptions.cs:34`, repris dans `docs/feature-flags.md:16` | — |

Seul appelant connu de `correct-text` : la dictée du client Blazor (`NewMailComponent.razor:906`).

## Règles

1. Interrupteur coupé : `correct-text` répond le **même refus** que `correct-spelling`, en `ProblemDetails`, avant d'ouvrir le flux de
   réponse et avant tout appel au fournisseur d'IA.
2. Interrupteur ouvert : rien ne change.
3. Une seule façon de lire l'interrupteur pour les deux routes.
4. La description d'`ai_pipeline` dit ce qu'elle coupe, et nomme ce qui continue : conversation avec l'IA, aide à la rédaction,
   recherche sémantique. Vérifier chaque point dans le code avant de l'écrire.
5. `docs/feature-flags.md` est **généré**, jamais modifié à la main :
   `MSS_WRITE_FEATURE_FLAGS_DOC=1 dotnet test tests/mss.mail.api.tests --filter FeatureFlagsDocumentTests`.

## Test rouge à intégrer (1 test)

`ReglagesTestsRouges.cs.txt` : `RougeReglages_E1_CorrectionCoupee_LeTexteNePartPasALIA`. Le fichier se compile avec
`ReglagesTestsVerts.cs.txt`. Le renommer selon `conventions/csharp.md`.

Deux tests existants appellent la route et devront peut-être ouvrir l'interrupteur :
`AuditImputationIntegrationTests.cs:175` et `AiFreeTextOutOfLogsIntegrationTests.cs:34`.

## Points de vigilance

- **client-blazor n'est pas modifié**, mais son repli est à relire (`Src/Modules/Mss/Application/Services/AiService.cs:20`) : sur un refus, la
  dictée doit insérer le texte brut. Si ce n'est pas le cas, le signaler et ajouter le dépôt.
- **Hors dépôt, à faire par l'exploitation** : recopier la nouvelle description dans Flagsmith, en recette et en production. La PR le
  rappelle.

## Hors périmètre

- Étendre `ai_pipeline` à d'autres fonctions : l'humain a décidé que non.
- E2 à E7 de la même campagne (E3, E5, E6, E7 : task-650).

## Definition of Done

- [ ] Build sans erreur, suites entières vertes
- [ ] Le test rouge est intégré, vu rouge, puis vert : interrupteur coupé, refus lu dans la vraie réponse, et **aucun** appel reçu par le
      faux fournisseur d'IA (règle 1b)
- [ ] Interrupteur ouvert : le texte corrigé arrive comme avant, test d'intégration
- [ ] Le refus est identique à celui de `correct-spelling` : statut, code, type de contenu
- [ ] La description nomme ce qui est coupé et ce qui continue ; `docs/feature-flags.md` est régénéré et `FeatureFlagsDocumentTests` vert
- [ ] Repli de la dictée Blazor relu, conclusion au `## Develop log`
- [ ] La PR rappelle la mise à jour à la main de Flagsmith
- [ ] Aucun texte dicté dans les journaux ; `python Tools/aide/aide.py check --task task-651` vert

Pas de scénario e2e : ni le web ni le mobile n'appellent cette route.

## Manual Test Plan

1. Lancer l'application comme d'habitude, avec `ai_text_correction` coupé.
2. Dans le client Blazor, dicter une phrase fictive : elle est insérée telle quelle, sans perte.
3. Ouvrir l'interrupteur, dicter de nouveau : la phrase est corrigée.
4. Lire la description d'`ai_pipeline` dans `docs/feature-flags.md` : elle dit ce qui continue.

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
- **AIPD / impact RGPD** : amélioré — aucun texte ne part au fournisseur d'IA quand la fonction est coupée

## Branches

> **Pré-flight** : bascule de `api-mail` fix/hpf-task-648-signature-envoyer-celle-que-la-personne (task-648 en done-) → develop @643dc4df ;
> `client-mobile` même branche → develop @3e83a076 ; `dtos-mss` même branche → develop @ec92661a ;
> `client-angular` même branche → feature/nova-mss-weda-integration @8691cb8e.

- `api-mail` (pushed) : fix/hpf-task-651-ia-couper-correct-text-et-corriger-le — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-651-ia-couper-correct-text-et-corriger-le

## Timings

*(généré par `tools/timing/report.sh --task task-651 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 39 s | — | — | — | — |
| **Total cycle** | | **39 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
