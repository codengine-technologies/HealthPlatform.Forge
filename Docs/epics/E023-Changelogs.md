# E023 — Expérience de recherche — Changelogs

> **Audience** : équipes techniques (ingénierie, backlog, dette)
> **Vue produit** : [E023-experience-de-recherche.md](E023-experience-de-recherche.md)
> **Dernière mise à jour** : 2026-12-02

---

## Historique détaillé des changelogs

### v0.1 — task-442 : formulaire de critères à un seul niveau (weda2)

- **État** : `done`, PR en attente de merge humain (HAG).
- **PR** : api-mail [#358](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/358)
  (catalogue e2e seul). client-angular en code-only : non commité sur `feature/nova-mss-weda-integration`, PR TFS à la
  main de l'humain.
- **Fichiers (client-angular)** : `libs/mss/src/features/mail/components/mail-search/mail-search.component.{ts,html,scss,spec.ts}`,
  `e2e/mss-e2e/specs/functional.e2e.ts`.
- **Comportement** :
  - panneau « Recherche avancée » retiré (`showAdvanced`, `openAdvanced`, `closeAdvanced`, `applyAdvancedAndSearch`) ;
  - les bascules ne lancent plus `executeSearch` ;
  - `launch()` lance puis ferme, et `canLaunch` le désactive sans critère ; Entrée appelle `launch()` ;
  - `resetParameters()` vide sans fermer ni lancer ;
  - l'instantané `appliedCriteria` (`SearchCriteria`) est restauré par `closeDropdown()` : le brouillon est abandonné ;
  - les requêtes persistées passent par la fonction pure `criteriaFromRequest` ;
  - pied collant avec deux `ds-button` (`mail-search-reset`, `mail-search-launch`) ; `aria-pressed` sur les puces.
- **Tests** : spec du composant 18 tests ; mutations M1–M7 toutes rouges. Les totaux sont pris en `/review`, avec le
  code de la task.

  | Suite | Tests verts |
  |---|---|
  | weda2 | 2 683 |
  | mss-lib | 1 497 |
  | api-mail domain | 210 |
  | api-mail application | 4 054 |
  | api-mail infrastructure | 737 |
  | api-mail api | 1 375 |
  | api-mail intégration | 1 232 (+16 ignorés) |

- **E2E** : `E2E-SEARCH-001` passe en version 2 (« Composer ses critères puis lancer la recherche »).
  - Divergence temporaire `mobile` jusqu'à task-450 : le test mobile reste en v1.
  - Voie mobile : 60 tests verts. Voie Angular : 73 tests verts, au 2ᵉ passage. Le 1ᵉʳ passage s'est arrêté en code 2
    au montage du backend ; la cause est perdue, car le rejeu a écrasé `backend.log`.
  - Parité verte. Quarantaine : E2E-COMPOSE-002 (task-350).
- **Sonar** (api-mail) :
  - Quality Gate OK, 0 issue nouvelle ou ancienne.
  - Couverture 97,8 %, nouveau code 96,0 %, duplication 0,4 %, notes A/A/A.
  - L'analyse coûte 11 min 25 s alors que le scanner ne voit pas `scenarios.yml`.
- **Lint** : 0 erreur, aucune itération ; `max-lines` sur le composant (723 → 789 lignes, déjà au-dessus de 500).
- **Prévention** : `conventions/angular.md` § `formulaire-qui-lance-avant-son-bouton`.
- **Règle 1b** : aucun comportement d'endpoint modifié ; le parcours est prouvé par `E2E-SEARCH-001` v2.

---

### v0.2 — task-443 : critères médicaux du formulaire (api-mail, dtos-mss, weda2)

- **État** : `archived`, mergée le 2026-11-11 :
  - dtos-mss [#60](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/60) → `96db8c7` ;
  - api-mail [#359](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/359) → `291f7d3b` ;
  - client-angular en code-only, non commité sur `feature/nova-mss-weda-integration`.
- **Contrat** : `HealthPlatform.Dtos.Mss` 584 puis 585 :
  - `SearchFilterFieldDto.FromAddresses` (20 au plus, OU) et `AttachmentName` ;
  - `SearchFilterContentTypeDto.HasAbnormalBiology` ;
  - `SearchSenderDto` ;
  - `SearchFilterDto.HasAnyCriterion()`, seule définition de « au moins un critère ».

  Trois copies avaient divergé : 400 sur une recherche sans texte portant un critère nouveau, et un patient seul jamais
  enregistré dans l'historique.
- **api-mail** :
  - `SemanticSearchRepository.Criteria.cs` : expéditeurs choisis (`lower(FromAddress) = ANY`), nom de pièce jointe
    (`search_normalize(FileName) LIKE` par mot), biologie anormale (`IsFlagged`), `PatientExistsAsync`,
    `ListSendersAsync` ;
  - `MailDataContext.Search.cs` : `search_normalize` déclarée à EF ;
  - patient inconnu → `NotFoundException` (`search_patient_unknown`, 404) ;
  - `GET /api/v1/search/senders` (`[Audited(MailSearch)]`) ;
  - dépendances : Aspire.Hosting 13.6.5 (GHSA-f7vh-h5g3-7jrh), WebUtilities 2.3.14 (GHSA-6527-9fp8-r4x6).
- **weda2** :
  - `mss-mail-search-patient-picker` : `GET /Patients/search` après 300 ms de frappe, Entrée seulement sur un seul
    patient proposé ;
  - `mss-mail-search-sender-picker` ;
  - date du document, nom de pièce jointe, puce « Biologie anormale » ;
  - rejeu avec relecture du nom du patient (`getPatientById`) ;
  - `_mail-search-combobox.scss`.
- **Tests** :
  - `SearchMedicalCriteriaIntegrationTests` : 9 tests, mutations B1–B11 rouges ;
  - `MailboxAccessLockIntegrationTests` : refus de `/search/senders` sans verdict ;
  - unitaires `SearchFilterCriterionTests`, `SemanticSearchServiceMedicalCriteriaTests`, `SearchHistoryServiceTests`,
    `SemanticSearchRepositoryCriteriaTests` ;
  - weda2 : spec du formulaire 42, spec du libellé du patient 5, mutations A1–A11 rouges.

  | Suite | Tests verts |
  |---|---|
  | api-mail domain | 210 |
  | api-mail application | 4 098 |
  | api-mail infrastructure | 743 |
  | api-mail api | 1 375 |
  | api-mail intégration | 1 242 (+16 ignorés) |
  | weda2 | 2 683 |
  | mss-lib | 1 526 |

- **E2E** : `E2E-SEARCH-008` v1, divergence mobile task-451. Voie mobile 60, voie angular 74, parité verte. Deux passages
  rouges corrigés dans le test :
  - lignes CDA et HPRIM désignées par l'objet du message (récidive de `ligne-de-cda`) ;
  - hypothèse fausse sur le seed : le CDA de `PAT-TROIS` porte une thyroxine marquée.
- **Sonar** : 2 itérations, 4 issues de nouveau code corrigées (CA1862, xUnit1045 ×3). Quality Gate OK, couverture
  97,8 %, nouveau code 96,0 %.
- **Restes** :
  - la recherche de patients ne porte que sur le nom ;
  - le nom de pièce jointe ne lit pas l'index trigramme (à mesurer) ;
  - « De » et « Expéditeurs » se combinent en ET (question produit).
- **Préventions** :
  - `conventions/csharp.md` : `critere-de-recherche-sur-toutes-les-sources` ; CA1862 variante EF ; xUnit1045 (3) ;
  - `conventions/e2e.md` : `ligne-de-cda` élargie au HPRIM (3).

---

### v0.3 — task-444 : réponse enrichie — extraits, endroit trouvé, patients trouvés (api-mail, dtos-mss)

- **État** : `archived`, PRs mergées : dtos-mss [#61](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/61),
  api-mail [#360](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/360).
- **Contrat** : `HealthPlatform.Dtos.Mss` 588, rétrocompatible :
  - `SearchHitDto.Locations` (`SearchMatchLocation`), `Excerpt` (≤ 200), `ExcerptLocation`, `Highlights`
    (`SearchHighlightDto`, unités UTF-16) ;
  - `SearchResponseDto.Patients` (`SearchFoundPatientDto`, ≤ 5, sans INS, `IsInsQualified`) et `IsPatientsTruncated`.
- **api-mail** :
  - `SearchExcerpts`, `SearchHitEnrichment` : endroit et extrait en un passage par texte, positions tolérantes
    (repli caractère par caractère avec position source) ;
  - `PatientQuery` : correspondance exacte (nom/prénom, nom + date, INS) ;
  - `SemanticSearchRepository.Explain.cs` : textes de la page (filtre exact dossier + UID), candidats patients (nom
    plié par `regexp_replace(search_normalize(…))`, `MailDataContext.RegexpReplace`), INS comparée sans être lue ;
  - `SemanticSearchService` : étape 6, politique unique de mode dégradé (`excerpts`, `patients`) ; une INS n'est jamais
    envoyée au fournisseur d'embeddings ; `SearchHistoryService` ne garde jamais une requête INS ;
  - `SearchResultHelper.ToResponse` ; `MailKey` sorti du service vers les modèles.
- **Tests** : `SearchEnrichedResponseIntegrationTests` (8, mutations B1–B11 rouges, rejouées après la passe qualité) ;
  unitaires `SearchExcerptsTests`, `PatientQueryTests`, `SearchHitEnrichmentTests`,
  `SemanticSearchServiceEnrichmentTests`, `SearchHistoryServiceTests`.

  | Suite | Tests verts |
  |---|---|
  | api-mail domain | 210 |
  | api-mail application | 4 193 |
  | api-mail infrastructure | 743 |
  | api-mail api | 1 375 |
  | api-mail intégration | 1 250 (+16 ignorés) |

- **Coût** (`Docs/audits/findings/plans/20261111-task-444/`) : page de 50 sur la copie `srch_lab` (11 291 messages) :
  +21,4 ms au p50, +45,9 ms au p95.
- **E2E** : aucun parcours modifié. Voie mobile 60, voie angular 74, parité verte.
- **Sonar** : 2 itérations ; SYSLIB1045 et hotspot S6444 (regex dans une requête EF) corrigés par la fonction
  PostgreSQL déclarée à EF. Quality Gate OK, couverture 97,8 %, nouveau code 96,2 %.
- **Restes** :
  - nom de naissance et nom d'utilisation non distingués (un seul champ `LastName`) ;
  - clients : extrait à rendre en texte, `isDegraded` pas encore lu ;
  - `MailCount` compte la Corbeille.
- **Préventions** : `conventions/csharp.md` § `identite-patient-exacte` ; SYSLIB1045 variante EF (5).

---

### v0.4 — task-445 : mode « Résultats de recherche » (weda2, api-mail)

- **État** : `archived`, PR api-mail [#361](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/361)
  mergée ; weda2 code-only (commit TFS par l'humain).
- **weda2** (`libs/mss/src/features/mail/`) :
  - `services/mail-search-session.ts` : `MailSearchSession` tenue par `MailStateService` — requête, lignes dans l'ordre
    du serveur, rattachement par dossier et UID (`hits`, messages lus dans leur dossier), parties par `matchGroup`,
    « N+ » (`isTruncated`), « Voir plus » (`offset` = résultats rendus par le serveur, dédoublonné), `isDegraded`,
    erreur qui vide la liste, réponse dépassée abandonnée, squelette > 300 ms ;
  - `services/mail-search-tags.ts` : étiquettes lues dans la requête, retrait, affinage ;
  - `components/mail-search-results/` : étiquettes, filtres d'affinage, bandeaux, parties, « Voir plus » ;
  - `mail-list` : en-tête du mode, « Fermer la recherche » (filtre, page, position rendus, sans rechargement) ;
  - `mail-search` : plus de croix, lance la session, suit la recherche affichée ; `minSimilarity` n'est plus envoyé ;
  - Paramètres : section « Avancé » (sensibilité) retirée.
- **api-mail** : catalogue `E2E-SEARCH-004` à `007` et `009` v1 (angular requis, mobile en divergence task-450) ; seed
  du patient fictif cherché et son test.
- **Tests** : `mail-search-session.spec.ts`, `mail-search-tags.spec.ts`, `mail-list.search-mode.spec.ts` ; mutations
  M1–M16 (composants) et E1–E6 (parcours) rouges sur l'assertion prévue.

  | Suite | Tests verts |
  |---|---|
  | weda2 `mss-lib` | 1 573 |
  | weda2 `weda2` | 2 683 |
  | api-mail (toutes suites) | 7 788 (+16 ignorés) |

- **E2E** : voie mobile 60, voie angular 79, parité verte.
- **Sonar** : 0 itération, Quality Gate OK, couverture 97,8 %, nouveau code 96,3 %.
- **Restes** (revue, non bloquants) : l'annulation d'un glisser vers la Corbeille n'est pas reportée dans les
  résultats ; position rendue au dossier suivant dans un cas limite ; enrichissement en direct ignoré hors du dossier
  affiché ; deux assertions de test à durcir ; étiquette de période approximative au rejeu.
- **Préventions** : `conventions/angular.md` § `liste-ordonnee-par-le-serveur`, § `retrait-optimiste-dans-chaque-liste`.

---

### v0.5 — task-446 : lire un résultat — extrait surligné, endroit, dossier, patients trouvés (weda2, api-mail)

- **État** : `archived`, mergée le 2026-11-11 : api-mail [#362](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/362)
  → `5134e1e1`. weda2 code-only, encore non commité sur TFS au moment du merge (`functional.e2e.ts` compris) : un
  `/e2e` joué sur un clone weda2 sans ces specs sort en parité rouge jusqu'au push.
- **weda2** (`libs/mss/src/`) :
  - `core/utils/text-highlight.util.ts` : `highlightSegments` (positions → segments rendus comme du texte),
    `findTermRanges` (repli accents et casse, accents décomposés inclus), `searchTermsOf`, `highlightHtml` (nœuds de
    texte d'un document inerte, forme d'origine gardée), `hasDocumentHead` (test de forme partagé avec
    `medical-html-frame`) ;
  - `mail-search-results` : dossier d'origine, endroit trouvé, extrait surligné aux positions du serveur ; rangée
    « Patients » (≤ 5, sans INS) vers `/messagerie/mail?patient=…` ;
  - `mail-detail` / `mail-body` : objet et corps (texte, HTML) surlignés pendant une recherche ;
  - `MailSearchSession` : `hit` porté par chaque ligne, `patients` de la première page.
- **api-mail** : catalogue `E2E-SEARCH-010` v1 (angular requis, mobile en divergence task-451).
- **Revue** : deux CHANGES REQUESTED corrigés dans la task — style de tête d'un fragment HTML perdu (A), puis enveloppe du
  cadre perdue pour un `<html><body>` sans `<head>` (A1) ; mutations R1–R6 rouges.
- **Tests** : mutations N1–N11 (composants), F1–F4 (parcours), R1–R6 (correctifs de revue), rouges sur l'assertion
  prévue.

  | Suite | Tests verts |
  |---|---|
  | weda2 `mss-lib` | 1 610 |
  | weda2 `weda2` | 2 683 |
  | api-mail (toutes suites) | 7 788 (+16 ignorés) |

- **E2E** : voie mobile 60, voie angular 80, parité verte.
- **Sonar** : Quality Gate OK, nouveau code 96,2 %, 0 issue.
- **Restes** : nom d'utilisation non affiché (un seul nom par patient côté serveur) ; défaut antérieur, `hasDocumentHead`
  reconnaît `<header>` (fragment jamais enveloppé), task de suivi recommandée.
- **Préventions** : `conventions/angular.md` § `surlignage-par-positions`.

### v0.6 — task-448 : sélectionner tous les résultats et actions groupées (api-mail, dtos-mss, weda2)

- **État** : `done`, PRs ouvertes (label `awaiting-human-merge`) : dtos-mss [#62](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/62),
  api-mail [#363](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/363). weda2 code-only, à
  pousser sur TFS. **Arbitrages ouverts au merge** : S1 (« lu » groupé tracé comme accès `MailRead`), S4 (résultats
  proches par le sens inclus dans « tous ») — `questions/task-448.md`.
- **dtos-mss** (593) : `MailKeyDto`, `BulkMailActionType`, `BulkMailActionRequestDto` (`MaxItems` 2 000),
  `BulkMailActionResultDto` / `BulkMailActionFailureDto` (`not_found`, `already_in_trash`, `folder_type_unknown`,
  `failed`), `SearchKeysResponseDto`.
- **api-mail** :
  - `POST /api/v1/search/keys` : clés de la recherche affichée, rejouée sans explication, dans son ordre ; `IsOverLimit` ;
  - `POST /api/v1/mail/bulk-actions` (`BulkMailActionService`) : liste confirmée regroupée par dossier, chaque message
    par le geste unitaire (trace par message, règle 14) ; Corbeille refusée depuis la Corbeille ou un dossier au type
    inconnu ; plafond vérifié dans le contrat et le service ;
  - `EmailFlagService.UpdateEmailUnReadStatusAsync` trace un `MailFlagChange` (défaut antérieur, revue B1).
- **weda2** : `MailSearchBulkService` (décompte, choix, confirmation liée à la recherche, morceaux de 100, progression,
  compte rendu, nouvel essai), `MailSearchBulkComponent`, « sans étoile » dans la barre de sélection.
- **Revue** : passage 1 CHANGES REQUESTED (B1 « non lu » sans trace, B2 Corbeille et drapeaux non prouvés sur la vraie
  pile ; S5, S6, S8), corrigés par la reprise ; passage 2 APPROVED.
- **Tests** : mutations B1–B5, K1–K2, C1–C7 (intégration), F1–F14 (composants), E1–E2 (parcours servi), rouges.

  | Suite | Tests verts |
  |---|---|
  | weda2 `mss-lib` | 1 627 |
  | weda2 `weda2` | 2 683 |
  | api-mail (toutes suites) | 7 817 (+16 ignorés) |

- **E2E** : voie mobile 60, voie angular 81 (`E2E-SEARCH-012` v1, mobile en divergence task-451), parité verte.
- **Sonar** : Quality Gate OK, nouveau code 96,3 %, 0 issue.
- **Restes** : routes `…/emails/bulk/status/*` sans trace par message (antérieur, task de suivi recommandée) ;
  suggestions S2, S3, S7, S9.
- **Préventions** : `conventions/csharp.md` § `action-groupee-tracee-par-objet` (complété à la reprise),
  § `canal-d-audit-borne-de-la-fixture`.

### v0.7 — task-449 : suggestions pendant la frappe, préfixes et recherche exacte — ABANDONNÉE, non livrée

- **Abandonnée par l'humain le 2026-11-12** (résultat non convaincant) : PRs fermées sans merge, branches supprimées
  (api-mail `3f81df39`, dtos-mss `bb45953`), code weda2 jamais commité. Rien de ce qui suit n'est sur `develop` ; le
  détail est gardé comme historique du cycle.
- **État avant abandon** : `done`, PRs : dtos-mss [#65](https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/65),
  api-mail [#367](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/367). weda2 code-only, à
  pousser sur TFS. Arbitrages humains tranchés pendant le cycle : S11 (pas d'« Effacer »), S4/S5 (aligner sur les
  suggestions), S1 (mots dans n'importe quel ordre, ordre strict entre guillemets), S6, S7.
- **dtos-mss** (600) : `SearchInputPrefix`, `SearchCorrespondentDto`, `SearchSuggestionsResponseDto`.
- **api-mail** :
  - `GET /api/v1/search/suggestions` (`SearchSuggestionService`) : patients (début de mot, jamais une INS),
    correspondants, types de document, recherches récentes de la personne ; tracé `MailSearch` quand des patients sont
    proposés ;
  - `SearchInput` / `SearchPhrases` : préfixes de critère, expressions entre guillemets (recherche exacte bornée,
    `ExactCandidatesCheckedMax` 1 000, sans embeddings) ;
  - `TypedCriterion` : critère tapé lu en mots (préfiltre normalisé + début de mot, `search_normalize` des deux côtés),
    ordre strict entre guillemets, adresse entière comparée exactement, **une seule borne** des conditions SQL posée
    dans `WhereHoldsEveryPart` (400 au-delà) ;
  - historique des recherches propre à la personne (`SearchHistoryOwner`) : défaut règle 14 antérieur corrigé.
- **weda2** : `MailSearchSuggestions` (une règle : liste fermée = aucune demande, aucun affichage, aucun choix),
  `MailSearchSuggestionsComponent` (choix au clic principal sans modificateur), composant d'historique retiré.
- **Revue** : 8 passes, 7 reprises ; plusieurs bloquants nés du correctif précédent (B3→B4, S4→B1, S1→B2, S5→B1).
  Origine de la **revue anticipée** et du **marqueur vert** de la forge (CLAUDE.md, 2026-11-12). Passe 8 APPROVED.
- **Tests** : preuves rouges sur le code d'avant ou par mutation à chaque reprise (Develop log).

  | Suite | Tests verts |
  |---|---|
  | weda2 `mss-lib` | 1 650 |
  | weda2 `weda2` | 2 683 |
  | api-mail (toutes suites) | 8 011 (+16 ignorés) |

- **E2E** : voie mobile 61, voie angular 84 (`E2E-SEARCH-013`, `014` v1, mobile en divergence task-451), parité verte.
- **Sonar** : Quality Gate OK, nouveau code 96,3 %, 0 issue.
- **Changement assumé** : `%`, `_`, `\` séparent les mots d'un critère tapé ; un mot est un début de mot (`50` → « 500 »).
- **Restes** : message du refus « trop long » à préciser pour une adresse dans « Objet » ; test du préfiltre dédoublonné.
- **Préventions** : `conventions/csharp.md` (route d'identité jamais exemptée ; motif normalisé par la même fonction
  SQL ; critère choisi exact ; regex de paire vide ; deux lectures d'un critère ; borne de coût SQL unique ; S3776,
  CA1862), `conventions/angular.md` § `suggestions-de-saisie-choisies-visibles`.

### v0.8 — task-485 : surlignage, les mots cherchés et pas les mots ignorés (weda2, api-mail)

- **PR** : api-mail [#376](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/376) (catalogue e2e
  seul), label `awaiting-human-merge`. weda2 : code-only, non commité sur `feature/nova-mss-weda-integration`.
- **weda2 — `core/utils/text-highlight.util.ts`** : `searchTermsOf` garde les mots de 3 caractères ou plus, hors mots
  vides (`SEARCH_STOP_WORDS`, recopiée de `SearchQueryHelper.StopWords`, identité vérifiée : 144 mots) ;
  `findTermRanges` lie d'un bloc deux mots cherchés **différents** séparés par au plus 3 mots ignorés
  (`bridgesTerms`, comme `SearchTextSchema.AdjacentPattern`). Un même mot répété reste deux surlignages ; un vrai mot
  coupe le bloc. Objet, corps texte, corps HTML et document médical passent par ces deux fonctions ; les extraits de la
  liste de résultats (positions du serveur) ne changent pas.
- **Preuves** : 24 tests de l'utilitaire (9 nouveaux), tests de composant du corps et du détail, rouges sur l'utilitaire
  d'avant ; 6 mutations tuées (dont une qui survivait et a fait ajouter le cas « un seul vrai mot »). Suite mss-lib
  1 889/1 889, weda2 vert, `nx build weda2` OK.
- **E2E** : `E2E-SEARCH-015` v1 (angular requis, mobile non-applicable) : rouge sur le code d'avant (7 surlignages),
  vert deux fois. Voie angular verte (98) ; voie mobile tombée en **panne d'outillage** (relais e2e qui ne démarre pas,
  builds parallèles de l'AppHost) : **bypass humain** du 2026-11-19, correctif en task-489.
- **Sonar** : non joué (catalogue YAML seul) — le playbook `/sonar` saute désormais quand aucun fichier analysé ne
  change (décision humaine du 2026-11-19).
- **Revue** : APPROVED (relecteur indépendant) ; suggestions retenues : ligatures (task-490), plafond de 10 mots,
  saisie décomposée, garde d'écart non testée, bloc à travers deux nœuds HTML.
- **Leçons** : Vitest de weda2 rouge en bloc lancé depuis Git Bash, vert via PowerShell (mémoire) ;
  `conventions/e2e.md` : `attendre-le-rendu-apres-la-reponse`, `relais-non-demarre-build-concurrent`, trou du filet.

### v0.9 — task-490 : surlignage, ligatures œ et æ comme la recherche (weda2, api-mail)

- **PR** : api-mail [#390](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/390) (catalogue e2e
  seul), mergée le 2026-12-02 (squash `fbbf9a47`), CI `develop` verte. weda2 : code-only, trois fichiers non commités sur
  `feature/nova-mss-weda-integration`, à commiter sur TFS **avant** le merge de la PR api-mail.
- **weda2 — `core/utils/text-highlight.util.ts`** : table `SEARCH_LIGATURES`, recopiée de `SearchTerms.Ligatures`
  (identité vérifiée par script : 11 lettres, même ordre — œ Œ æ Æ ß ø Ø ł Ł đ Đ). `foldChar` décompose (`NFD`), puis
  écrit chaque lettre de la table en toutes lettres, comme `SearchTerms.Normalize`. `foldText` tenait déjà la position
  d'origine de chaque lettre repliée : la ligature se surligne en entier. Objet, corps texte, corps HTML et document
  médical passent par ce repliement ; les extraits de la liste (positions du serveur) ne changent pas.
- **api-mail** : aucun fichier C#. `e2e/scenarios.yml` : `E2E-SEARCH-015` en version 2.
- **Preuves** : 19 tests ajoutés à l'utilitaire (43 au total), rouges sur le code d'avant ; 5 mutations tuées (lettre
  retirée de la table ×2, table faussée, table lue avant la décomposition, fin de plage calculée sur le texte replié).
  Suite mss-lib 2 434/2 434, weda2 2 684/2 684, `nx build weda2` OK ; api-mail : suite complète verte, totaux inchangés.
- **E2E** : `E2E-SEARCH-015` v2 (angular requis, mobile non-applicable) : rouge par mutation sur l'assertion visée,
  vert sur le code restauré. Voies complètes : mobile 89 verts, angular 112 verts, 0 flaky, parité verte.
- **Sonar** : sauté (catalogue YAML seul, aucun fichier analysé).
- **Revue** : APPROVED au premier passage (relecteur indépendant), 0 bloquant ; suggestions laissées au merge : coût
  du repliement par caractère (88 ms pour 200 000 caractères, contre 11,6 ms), JSDoc de `searchTermsOf` et
  `isIgnoredWord` à mettre à jour, aucune garde contre la dérive de la table (trois copies).
- **Leçons** : Vitest de weda2 tombe en bloc depuis Git Bash quand le répertoire courant est en `d:` minuscule ;
  lancé depuis `/D/…`, il passe (mémoire). `lane_cache.py` mesure déjà sa voie : pas de `measure.sh` autour (mémoire).

---

## Annexe A — Cartographie des briques applicatives

| Brique | Rôle dans E023 |
|---|---|
| `Client/Angular/front/libs/mss/src/features/mail/components/mail-search/` | Barre et formulaire de recherche de weda2 (task-442), sélecteurs patient et expéditeurs (task-443) |
| `Api/Mail/src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Criteria.cs` | Critères médicaux et liste des expéditeurs (task-443) |
| `Api/Mail/src/Api/Controllers/V1/SearchController.cs` | `GET /api/v1/search/senders` (task-443) |
| `Dtos/SearchFilter*.cs`, `Dtos/SearchSenderDto.cs` | Contrat des critères, `HasAnyCriterion` (task-443) |
| `Api/Mail/src/Application/Helpers/{SearchExcerpts,SearchHitEnrichment,PatientQuery}.cs` | Extraits, endroits trouvés, patients désignés (task-444) |
| `Api/Mail/src/Infrastructure/Repositories/MailDb/SemanticSearchRepository.Explain.cs` | Textes de la page, candidats patients (task-444) |
| `Dtos/SearchMatchLocation.cs`, `Dtos/SearchHighlightDto.cs`, `Dtos/SearchFoundPatientDto.cs` | Contrat de la réponse enrichie (task-444) |
| `Client/Angular/front/libs/mss/src/features/mail/services/mail-search-{session,tags}.ts` | Mode « Résultats de recherche » : session, étiquettes (task-445) |
| `Client/Angular/front/libs/mss/src/features/mail/components/mail-search-results/` | Espace des résultats : étiquettes, affinage, parties, « Voir plus » (task-445) |
| `Client/Angular/front/libs/mss/src/core/utils/text-highlight.util.ts` | Surlignage par positions, test de forme partagé avec le cadre (task-446) ; mots cherchés seulement, mots vides recopiés du serveur, bloc d'une phrase (task-485) ; ligatures repliées comme la recherche (task-490) |
| `Api/Mail/src/Application/Services/Implementation/BulkMailActionService.cs`, `Api/Mail/src/Api/Controllers/V1/BulkMailActionsController.cs` | Actions groupées (task-448) |
| `Client/Angular/front/libs/mss/src/features/mail/services/mail-search-bulk.service.ts`, `components/mail-search-bulk/` | Tous les résultats et actions groupées dans weda2 (task-448) |
| `Api/Mail/e2e/scenarios.yml` | Catalogue des parcours : `E2E-SEARCH-001` v2, `004` à `010`, `012`, `015` v2 |

---

## Annexe B — Inventaire fonctionnel daté (2026-11-11)

*À compléter au fil des tasks.*

---

## Annexe C — Tasks ayant contribué à cet EPIC

| Task | État | Contribution |
|---|---|---|
| task-442 | archived (PR #358 mergée) | Formulaire de critères à un seul niveau dans weda2 ; `E2E-SEARCH-001` v2 ; « De » choisi parmi les contacts |
| task-443 | archived (PRs dtos-mss #60, api-mail #359 mergées) | Critères médicaux : patient, date du document, biologie anormale, expéditeurs, nom de pièce jointe ; `E2E-SEARCH-008` v1 |
| task-444 | archived (PRs dtos-mss #61, api-mail #360 mergées) | Réponse enrichie : endroit trouvé, extrait surligné, patients trouvés par correspondance exacte |
| task-445 | archived (PR api-mail #361 mergée) | Mode « Résultats de recherche » dans weda2 ; `E2E-SEARCH-004` à `007`, `009` v1 |
| task-446 | archived (PR api-mail #362 mergée ; weda2 à pousser sur TFS) | Lire un résultat : extrait surligné, endroit, dossier, patients trouvés ; `E2E-SEARCH-010` v1 |
| task-447 | supprimée (2026-11-11) | Portée « tous les dossiers » et tri, écartés par l'humain : recherche dans le dossier sélectionné seulement ; tri par date sans gain sur l'ordre du serveur |
| task-448 | archived (PRs dtos-mss #62, api-mail #363 mergées ; weda2 à pousser sur TFS) | Sélectionner tous les résultats et actions groupées ; `E2E-SEARCH-012` v1 ; « non lu » tracé |
| task-449 | abandonnée le 2026-11-12 (PRs dtos-mss #65, api-mail #367 fermées sans merge ; rien de livré) | Suggestions pendant la frappe, préfixes `de :` / `à :` / `objet :`, recherche exacte entre guillemets ; `E2E-SEARCH-013`, `014` v1 |
| task-452 | supprimée (2026-11-11) | Mesure anonyme de l'expérience : reportée par l'humain |
| task-485 | archived (PR api-mail #376 mergée ; weda2 à pousser sur TFS) | Surlignage du détail : mots cherchés seulement, phrase d'un bloc ; `E2E-SEARCH-015` v1 |
| task-490 | archived (PR api-mail #390 mergée ; weda2 à pousser sur TFS) | Surlignage des ligatures (« oedeme » → « œdème ») ; `E2E-SEARCH-015` v2 |
