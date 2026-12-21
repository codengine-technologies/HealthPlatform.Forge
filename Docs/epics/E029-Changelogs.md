# E029 — Changelogs (vue ingénierie)

> **Audience** : équipes techniques, responsables du suivi et de la maintenance
> **Vue produit** : [Vue messagerie de weda2](E029-vue-messagerie-de-weda2-charte-clavier.md)
> **Dernière mise à jour** : 2026-12-21

---

## Historique détaillé des changelogs

### v0.1 — task-552 — Sélecteur de boîte en tête des dossiers

[api-mail #419](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/419) et [client-angular #12692](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12692) portent le label `awaiting-human-merge`. Recetter séparément de task-549, qui intervient sur les mêmes styles.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/features/mail/`, `mss-mail.component.html` projette le sélecteur dans `mail-folder-list`. Suppression de l’en-tête et de sa règle de style. À 1 440 × 900 px, la hauteur utile de chaque panneau de liste et de lecture passe de 777,31 à 812 px.
- Dans `ui/mailbox-switcher/`, le bouton natif affiche l’adresse et le chevron. Le titre et le nom accessible conservent l’adresse complète à 240 px de largeur de colonne. Les boutons d’actualisation et de création restent visibles.
- La carte suit le bouton quand un bandeau apparaît. Après rendu, `afterEveryRender` mesure la carte ouverte pour limiter ses dimensions à l’espace restant. Le défilement interne donne accès à la dernière action.
- Seul `Api/Mail/e2e/scenarios.yml` change côté API. Aucun changement de contrat, de dépendance NuGet, de route ou d’habilitation. Contrôle sans impact sur les trois consommateurs.

#### Preuves et limites

- Trois tests de composant rouges avant modification, puis 19 tests ciblés réussis. Build weda2 et suite Angular verts sur 12 cibles, dont 9 en cache. ESLint sans erreur ni nouvel avertissement sur les lignes ajoutées.
- Côté API, 9 106 tests réussis, dont 1 582 d’intégration, 19 ignorés. Sonar ignoré car seul le catalogue YAML change.
- `front/e2e/mss-e2e/specs/functional.e2e.ts` adapte le repère d’écran de `E2E-SETTINGS-007` et `E2E-WEDA-004`. Le nouveau scénario `E2E-MAILBOX-008` v1 est requis sur Angular. La présentation mobile ne comporte pas cette colonne.
- Deux reprises après revue. Sur la première version, un bandeau tardif décale le bouton de 41 px. Avec le premier correctif privé de la règle `@supports`, seuls 75,39 % de la carte restent visibles à 400 px de haut. Les deux contrôles passent sur la version corrigée. Prévention consignée dans `conventions/e2e.md`.
- Socle et nouveau scénario exécutés sur api-mail `33483ace`, Angular `7302e007` et mobile `6bae283b`. Trois tests Angular et un test mobile réussis au premier essai, parité verte et aucune quarantaine.
- Après synchronisation sans conflit, empreintes des correctifs identiques. Builds, 20 tests du catalogue, TypeScript E2E et suite Angular vérifiés sur `955b6567` et `f1f2aeb8`. Les parcours E2E n’ont pas été rejoués après cette synchronisation.

### v0.2 — task-546 — Liste des messages au clavier

[api-mail #420](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/420) et [client-angular #12693](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12693) portent le label `awaiting-human-merge`. Recette humaine des deux PR avant intégration du catalogue puis du client.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/features/mail/`, `mail-list` et `mail-header` rendent une seule ligne et ses actions accessibles par Tab. Les flèches changent de ligne. Le retour sans volet attend le rendu de la liste et respecte un éventuel déplacement du focus.
- Noms explicites contrôlés sur 25 commandes dans 13 gabarits, dont 8 icônes seules. Contour de focus rétabli dans six feuilles de style. En recette, vérifier avec un lecteur d’écran le rôle et l’état coché, les libellés dynamiques et les flèches dans la recherche.
- Seul `Api/Mail/e2e/scenarios.yml` change côté API. Aucun changement de route, de contrat ou de dépendance NuGet. Aucun impact sur les trois consommateurs. Sonar sans fichier à analyser.

#### Preuves et limites

- Sept tests rouges avant correction, puis 58/58 réussis sur les deux fichiers ciblés. `mail-list.thread-indicator.spec.ts` vérifie la cible réelle du focus. `mail-button-names.spec.ts` vérifie les noms accessibles. Lint sans erreur, 36 avertissements sur les fichiers ciblés, dont 23 fichiers ignorés.
- API 30cea5fa, 9 106 réussites et 19 tests ignorés. Angular ed0c2a20, 12 cibles vertes sans cache. Socle et `E2E-INBOX-002` v1 dans `front/e2e/mss-e2e/specs/functional.e2e.ts`, trois tests Angular et un mobile réussis au premier essai, parité verte. La mutation qui rend les actions de toutes les lignes accessibles par Tab échoue sur la cible attendue en sortie de liste.
- Synchronisation sans conflit, empreintes des correctifs identiques. Sur 9eb1985a et bb038fb2, builds API et weda2 verts, 20 tests de catalogue réussis, TypeScript E2E valide, 12 cibles Angular vertes dont 9 en cache. Pas de rejeu de la suite API complète ni des parcours après synchronisation.
- Dérogation humaine du 19/12/2026 limitée à `mss:build:production`. Le paquet initial dépasse la limite inchangée de 1 Mo avec 2,36 Mo sur f711f3a4 et 2,37 Mo sur ed0c2a20 puis bb038fb2. Correction prévue séparément.

### v0.3 — task-549 — Repères visuels de Weda dans la messagerie

[client-angular #12694](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12694) attend la recette humaine sous le label `awaiting-human-merge`.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/`, 20 des 21 feuilles de la liste, des dossiers, de la recherche et des bandeaux ont changé. Le séparateur était déjà conforme. Les tailles de 11 et 13 px passent à 12 et 14 px.
- Le test `design-tokens.spec.ts` compare les références aux définitions du système de design. Le test rouge recensait 108 usages de 32 noms inconnus. Le contrôle final des 21 feuilles trouve 481 références définies, sans repli, couleur hexadécimale, rgba ou taille fixe. Les 55 fichiers en attente ont des plafonds individuels. Aucun fichier nouveau n’est admis.
- Après une reprise, `front/e2e/mss-e2e/specs/functional.e2e.ts` vérifie le fond inverse du compteur en retard. La substitution du fond ordinaire fait échouer E2E-RING-004 v1. Le scénario passe après restauration. Prévention dans `conventions/angular.md` et `conventions/e2e.md`.
- Synchronisation de `c359bef8` avec `a5445194` dans `1a0c418a`. La résolution retire la règle de l’ancien en-tête dans `mss-mail.component.scss`. Le sélecteur reste dans la colonne des dossiers. Aucun changement de contrat, de dépendance ou de parcours.

#### Preuves et limites

- Build weda2 et contrôle TypeScript E2E verts. Suite complète de 13 364 tests réussis, neuf cibles sur douze en cache. Parmi eux, 5 463 tests rejoués sans cache avec couverture. ESLint relève 109 avertissements et aucune erreur. Sonar sans objet.
- Dérogation humaine du 19 décembre limitée à l’échec de `mss:build:production`. Budget de 1 Mo inchangé. Le paquet initial atteint 2,36 Mo sur `a5445194` et 2,37 Mo sur `1a0c418a`. La correction relève de task-555.
- Socle et E2E-MAILBOX-008 v1 apporté par la synchronisation, sur api-mail `e5dba884`, Angular `1a0c418a` et mobile `6bae283b`. Trois tests Angular et un test mobile réussis au premier essai, parité verte.
- Contraste minimal de 6,29:1 sur 34 variantes isolées dans Chromium. Comparer les couleurs, la lisibilité et la position des éléments sur la page entière en recette.

### v0.4 — task-557 — Fiche patient et biologie

[client-angular #12698](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12698) mergée le 2026-12-20 après la recette humaine : squash `253f6f42` dans `feature/nova-mss-weda-integration`, task archivée.

#### Implémentation

- Sur `d0fa9887`, les 12 feuilles de `front/libs/mss/src/features/patient`, `ui/biology` et `ui/biology-value` utilisent 429 références Weda définies et 97 tailles de texte sur l’échelle. Aucun repli, hexadécimal, rgba ou taille fixe. Aucun changement de contrat, de dépendance ou de parcours.
- La grille et les jauges utilisent les nuances 800 pour les textes. Les points et la barre emploient success-800, warning-700 et error-600. La petite courbe reçoit seulement un indicateur binaire. Vérifier en recette la distinction entre la gravité dans la cellule et le sens de l’écart dans l’infobulle quand l’interprétation est fournie.

#### Preuves et limites

- Après les 12 retraits de `design-tokens.spec.ts`, le test a relevé 204 références inconnues avant migration, puis aucune. Contrastes vérifiés sur 38 cas isolés dans Chromium. Sur fond teinté, les textes biologiques atteignent au moins 5,80:1. Vérifier la page entière en recette.
- Build weda2 et 12 cibles de tests verts dont 9 en cache. 5 481 tests rejoués avec couverture. ESLint conserve deux erreurs import/no-duplicates préexistantes dans `mss-mail.component.ts` et 109 avertissements hors diff. Sonar sans objet.
- Socle sur api-mail `0b49c09f`, mobile `ad2d91ca` et Angular `d0fa9887`. Un test mobile et deux tests Angular verts au premier essai, parité verte.
- **Synchronisation 1 du 2026-12-20 (poste)**, après l’arrêt de `/merge` (#12698 en conflit avec task-550 et task-551) : fusion de `feature/nova-mss-weda-integration` dans `a78ed9d1`. Seul conflit, la liste d’attente de `design-tokens.spec.ts`, résolue en gardant les retraits de tous les lots (19 entrées restantes, chacune égale au compte réel). Build weda2 et 13 389 tests verts, revue de la résolution APPROVED, ESLint MSS 0 erreur, socle E2E vert (voie Angular rejouée, voie mobile réutilisée). `**Synchronisations**: 1`.

### v0.5 — task-558 — Indicateurs du tableau de bord

[client-angular #12699](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12699) mergée le 2026-12-20 après la synchronisation 1 (fusion `252f56bb`, liste d’attente des jetons résolue en gardant les retraits de tous les lots, 13 389 tests verts, socle E2E vert) : squash `54f54a75`, task archivée.

#### Implémentation

- Dans `front/libs/mss/src/`, sept feuilles de `features/dashboard/` et des widgets `ui/` emploient 175 références Weda définies. Aucun repli, hexadécimal, rgba ou corps fixe. Aucun changement de contrat, de dépendance ou de parcours.
- `0e9a33e4` garde la barre critique opaque et distingue les nuances des traits et des textes. Les résultats critiques et anormaux suivent les mêmes couleurs que la fiche patient. Les styles internes de la valeur relèvent de task-557.

#### Preuves et limites

- Six exceptions retirées de `design-tokens.spec.ts`, 31 usages inconnus avant migration puis zéro. Sur les exemples isolés dans Chromium, contraste minimal de 3,04:1 pour les traits et 5,17:1 pour les textes contrôlés. Comparer les écrans complets en recette.
- Une reprise, `fe1305e5`. Le contrôle du trait « Non lus » voit l’ambre à la place du bleu Weda, puis passe sur les deux fonds à 6,47:1 et 6,70:1. Prévention dans `conventions/angular.md`.
- Build weda2 et suite complète verts, 9 cibles sur 12 en cache. Builds affectés verts, 5 481 tests rejoués sans cache. Lint MSS inchangé, deux erreurs import/no-duplicates préexistantes et 109 avertissements hors diff. Stylelint sans erreur. Sonar sans objet.
- Socle sur api-mail `0b49c09f`, mobile `ad2d91ca` et Angular `fe1305e5`. Un test mobile et deux tests Angular réussis au premier essai, parité verte.

### v0.6 — task-550 — Rédaction, conversation, assistant et fenêtres

[client-angular #12700](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12700) mergée le 2026-12-20 après la recette humaine : squash `0a787292` dans `feature/nova-mss-weda-integration`, task archivée.

#### Implémentation

- Sous `front/libs/mss/src`, neuf feuilles de style et cinq messages d’erreur dans quatre fichiers TypeScript utilisent les jetons Weda. La rédaction partage `ui/html-editor` avec Signatures et Modèles. Aucun contrat, paquet ou parcours ne change.
- `design-tokens.spec.ts` détectait 113 usages inconnus avant correction. Les onze dérogations présentes ont été retirées. Les 13 fichiers ne contiennent plus de jeton inconnu, repli, couleur hexadécimale, rgba ou taille de texte fixe.
- La reprise `94cbca9f` distingue les boutons désactivés et renforce les fonds du format actif et de la suppression groupée. La sonde Chromium échouait avant correction. Prévention dans `conventions/angular.md`. Le lint a regroupé deux imports dans `061b4d2f`.

#### Preuves et limites

- Builds weda2 et mss verts, 12 cibles de tests vertes dont neuf en cache, 5 481 tests rejoués sans cache avec couverture. ESLint MSS sans erreur, 109 avertissements. Sonar sans objet.
- Socle E2E vert, deux tests Angular et un mobile au premier passage, parité verte. Aucun nouveau scénario.
- Sur 38 variantes isolées, contraste minimal de 6,29:1. Le rouge foncé des erreurs donne 7,46:1 avec du blanc. Vérifier en recette le rendu complet, les voiles, les pointillés et le survol qui masque le format actif dans l’éditeur.

### v0.7 — task-551 — Détail du message, biologie et signaux

[client-angular #12701](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12701) mergée le 2026-12-20 après la recette humaine et la synchronisation 1 : squash `f15554ef` dans `feature/nova-mss-weda-integration`, task archivée.

#### Implémentation

- Dans `front/libs/mss/src/`, le détail, les étiquettes, les dossiers, les pièces jointes et la biologie utilisent les couleurs Weda. Le document isolé garde une palette locale et la taille de son texte. Aucun changement de contrat, de dépendance ni de parcours.
- `054ed307` et `cf8022f5` remplacent 170 usages de 28 noms absents. Dans `design-tokens.spec.ts`, les 13 dérogations existantes sont retirées. Deux des 15 fichiers étaient déjà contrôlés. L’audit ne trouve plus de jeton inconnu, de repli, de taille fixe ou de couleur en dur en dehors des exceptions prévues.
- Après une reprise, `629a7494` et `91bdb0c0` préservent la gravité avant le suivi et à la confirmation. Le panneau et l’anneau partagent `ui/mail-ring/_step-colors.scss`, y compris en contraste renforcé.

#### Preuves et limites

- Le test de contraste échoue avec `--ds-color-icon-warning` sur blanc (1,98:1). Les traits opaques dépassent 3:1 et les initiales 4,5:1 sur les quatre fonds. Chromium a vérifié 39 combinaisons isolées. Les écrans complets restent à comparer et le libellé de confirmation préexistant est à arbitrer séparément.
- Build weda2 et 13 389 tests verts, 9 cibles sur 12 en cache. 5 488 tests affectés rejoués sans cache. Lint MSS inchangé, 2 erreurs import/no-duplicates hors lot et 109 avertissements. Stylelint sans erreur. Sonar sans objet.
- **Synchronisation 1 du 2026-12-20 (poste)**, après l’arrêt de `/merge` (#12701 en conflit avec task-550) : fusion de `feature/nova-mss-weda-integration` dans `402e0e48`. Seul conflit, la liste d’attente de `design-tokens.spec.ts` : les deux lots y retiraient chacun leurs fichiers, la résolution garde les deux retraits (31 entrées restantes, aucune revenue). Build weda2 et 13 389 tests verts, revue de la résolution APPROVED, ESLint MSS 0 erreur (les deux `import/no-duplicates` résorbés par task-550), socle E2E vert sur les deux voies, aucun scénario apporté. PR #12701 mise à jour. `**Reprises**` reste à 1 (`**Synchronisations**: 1`).
- Socle joué sur api-mail `0b49c09f`, mobile `ad2d91ca` et Angular `91bdb0c0`. Un test mobile et deux tests Angular verts au premier essai, parité verte.

### v0.8 — task-560 — Carnet de contacts et Annuaire santé

[client-angular #12702](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12702) mergée le 2026-12-20 après la synchronisation 1 (fusion `2c554cef`, liste d’attente des jetons résolue, 13 389 tests verts, socle E2E vert) : squash `e1199e09`, task archivée.

#### Implémentation

- Sur `7ad1b840`, `front/libs/mss/src/features/contacts/mss-contacts.component.scss` utilise 218 références Weda définies, dont 55 tailles de texte. Aucun repli, hexadécimal, rgba ou corps fixe. Aucun changement de gabarit, de parcours, de contrat ni de dépendance.
- Retrait de la seule dérogation Contacts dans `front/libs/mss/src/design-tokens.spec.ts`. Le test signale 72 usages de neuf noms absents avant migration, puis zéro. Prévention dans `conventions/angular.md`.

#### Preuves et limites

- Dans Chromium, les textes contrôlés sur éléments isolés atteignent au moins 6,29:1. Le vert de sélection contraste à 8,72:1 avec son liseré sombre. Comparer les écrans complets en recette, y compris les commandes vCard.
- Builds weda2 et mss verts. Feuille de style de 22,86 ko pour un avertissement à 20 ko et une erreur à 40 ko. Suite complète verte, neuf cibles sur douze en cache. 5 481 tests affectés réussis sans cache. Stylelint propre. ESLint conserve deux erreurs d’import préexistantes et 109 avertissements hors diff. Sonar sans objet.
- Socle et parité verts sur api-mail `0b49c09f`. Deux tests Angular rejoués, preuve mobile de task-558 réutilisée sur `ad2d91ca`. Le lanceur a attendu trois minutes sur un processus terminé. Ports et conteneurs vérifiés après démontage.

### v0.9 — task-559 — Journal d’audit

[client-angular #12703](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12703) mergée le 2026-12-20 sans synchronisation (fusion propre) : squash `cf085f15`, task archivée.

#### Implémentation

- Les commits `a9303d45` et `4eb1d121` migrent les cinq feuilles de `front/libs/mss/src/features/audit/`. Le contrôle relève 169 références à 41 jetons définis, sans repli, couleur littérale ni taille de police fixe. Les 44 sélecteurs compilés respectent l’échelle Weda.
- Retrait des cinq exceptions dans `design-tokens.spec.ts`. Le test a détecté 89 usages de dix noms absents avant migration, puis zéro. La convention Angular couvre le contraste d’un bouton actif survolé.

#### Preuves et limites

- Chromium a vérifié 66 combinaisons sur des fragments isolés. Le contraste du bouton « Erreurs » actif au survol passe de 1:1 à 7,46:1. Vérifier en recette le trait vertical de la chronologie, la loupe et les mentions système et assistant sur les lignes en erreur. La couleur indique le résultat de l’acte. Le libellé distingue les types d’action.
- Builds weda2 et mss verts. Suite complète verte, neuf cibles sur douze en cache. 5 481 tests affectés sans échec, rejoués sans cache. Deux erreurs d’import et 109 avertissements ESLint hors diff, deux avertissements Stylelint existants. Sonar sans objet.
- Socle et parité verts sur api-mail `0b49c09f`. Deux tests Angular rejoués, un test mobile réutilisé sur `ad2d91ca` depuis task-557. Délai de démontage de trois minutes sur un processus terminé, ports et conteneurs vérifiés.

### v0.10 — task-561 — Réglages, signatures, modèles, boîtes et envois en attente

[client-angular #12706](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12706) attend la recette humaine sous le label `awaiting-human-merge`.

#### Implémentation

- Le commit `9132da94` migre onze feuilles de `front/libs/mss/src/features/` et `ui/`. Les 381 références utilisent 57 jetons définis. Les 64 tailles fixes suivent l’échelle Weda. Aucun repli, hexadécimal ou appel à rgba ne subsiste dans le lot.
- `front/libs/mss/src/design-tokens.spec.ts` perd ses sept dernières dérogations. Le contrôle strict a relevé 67 usages de 16 jetons absents. Le second contrôle a détecté 136 couleurs littérales avant migration et les deux valeurs injectées dans `error-reference.component.scss`. Les deux tests passent après migration. La prévention figure dans `conventions/angular.md`.
- Aucun changement de gabarit, de parcours, d’API ou de paquet NuGet.

#### Preuves et limites

- Dans Chromium, le remplissage critique de la jauge atteint 4,07:1 sur la piste. Le trait vert de sélection atteint 8,72:1 contre son liseré et reste visible au survol sur les fragments contrôlés. Vérifier l’ombre de la piste et les badges sur les écrans complets en recette.
- Suite Angular verte sur 13 cibles, dont neuf en cache. Deux builds affectés réussis et 5 493 tests sans échec avec couverture sans cache. Stylelint propre. ESLint ignore les douze fichiers de la tâche et conserve 109 avertissements hors diff, sans erreur. Sonar sans objet.
- Socle rejoué sur les deux clients avec api-mail `1f414286` et mobile `6369af5b`. Deux tests Angular et un test mobile réussis, parité verte et aucun nouvel identifiant.

### v0.11 — task-562 — Mesures de la liste, des dossiers et de la recherche

[client-angular #12707](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12707) attend la recette humaine sous le label `awaiting-human-merge`.

#### Implémentation

- Le commit `ca2b4462` migre les espacements, arrondis, graisses et interlignes de 21 feuilles de `front/libs/mss/src/features/mail/`, `features/layout/` et `ui/` vers les jetons Weda. La demi-largeur de la poignée conserve son centrage.
- `front/stylelint.config.mjs` bloque les mesures fixes. Les 60 feuilles à migrer sont nommées individuellement. Les lots suivants retirent leurs fichiers de cette liste. La cible de `front/libs/mss/project.json` et la convention `mesure-hors-charte` de `conventions/angular.md` documentent le contrôle.
- Aucun changement de gabarit, de parcours, d’API ou de paquet NuGet. Aucun impact sur les trois consommateurs du contrat.

#### Preuves et limites

- Stylelint détecte 329 écarts avant migration et rend 0 erreur, 30 avertissements après migration. Grep confirme l’absence de mesure fixe hors exceptions dans le lot. ESLint MSS conserve 109 avertissements hors diff, sans erreur. Sonar sans objet.
- Les [six comparaisons avant et après](../audits/task-562/) sous Chromium à 1 440 × 900 montrent des lignes plus hautes de 1 à 4 px. Les états des bandeaux ont été simulés pour les captures. Vérifier en recette l’écart entre l’anneau et le texte, passé de 13 à 16 px.
- Build weda2 et suite Angular verts sur 13 cibles, dont neuf en cache. Douze cibles de tests affectées rejouées avec couverture sans cache, 11 473 tests sans échec. Socle rejoué sur api-mail `1f414286` et mobile `6369af5b`. Deux tests Angular et un test mobile réussis, parité verte.
- Quatre builds affectés réussis. Seul `prescription:build:production` échoue. Le 20 décembre sur forge-2, l’intégration seule à `c36ec06e` et la branche à `ca2b4462` produisent chacune 1,40 Mo, soit 395,79 ko au-dessus de 1 Mo. Dérogation humaine limitée à task-562, budget inchangé. Suivi par task-576.

### v0.12 — task-566 — Mesures du tableau de bord et du journal d’audit

[client-angular #12709](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12709) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `55cefc86`, après la recette humaine et deux synchronisations.

#### Implémentation

- Le commit `b538a1a4` remplace les espacements, arrondis, graisses et interlignes fixes par les jetons Weda dans onze feuilles de `front/libs/mss/src/` sous `features/dashboard/`, `features/audit/` et `ui/`. Dans la chronologie, le trait reste centré sur les pastilles.
- La liste d’attente de `front/stylelint.config.mjs` passe de 60 à 49 feuilles sur cette branche. Aucun gabarit, parcours, contrat ou paquet NuGet modifié. Les trois consommateurs du contrat restent inchangés.

#### Preuves et limites

- Stylelint passe de 215 à 0 erreur, avec 30 avertissements. La recherche des mesures fixes confirme la migration des propriétés visées. ESLint MSS rend 0 erreur et 57 avertissements hors du diff.
- Les [six captures avant et après](../audits/task-566/) sous Chromium à 1 920 × 1 080 montrent des pastilles élargies de 4 à 5 px et des lignes du journal de 44 à 48 px. Aucun nouveau défilement, chevauchement ni texte coupé observé à cette taille. Les actes sont simulés et le composant de détail est aussi vérifié isolément.
- Douze projets affectés testés avec couverture sans cache, 11 474 tests sans échec. Sur `b538a1a4`, le socle mobile passe au premier essai. Sur Angular, un scénario passe au premier essai et E2E-COMPOSE-001 au second après un délai dépassé au clic de suppression. Parité verte. Dixième occurrence consignée dans le registre des tests instables. Sonar non joué, api-mail inchangé.
- Sur forge-4, `prescription:build:production` dépassait de 395,79 ko le budget de 1 Mo sur `f8779f84` et sur `b538a1a4` (1,40 Mo chacun). Après synchronisation avec [task-576, !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708), le total initial passe à 445,64 ko sur `65402f4d`. La dérogation tombe. Les cinq builds et les treize cibles de tests passent, dont quatre builds et douze cibles de tests en cache.
- Le 20 décembre, après l’intégration de task-563 (!12712), la PR entrait en conflit sur la liste d’attente de `front/stylelint.config.mjs`. Chaque task y retirait ses propres feuilles, et task-566 réécrivait la nouvelle dernière entrée sans virgule. La synchronisation `7cb76bd7` garde les deux retraits (38 entrées restantes). Après elle, stylelint MSS ne relève aucune erreur, la build `weda2` et les treize cibles de tests passent, et le socle e2e est vert (voie Angular rejouée, voie mobile réutilisée). Parité verte.
- Après les intégrations de task-564 (!12710, squash `1f9d490e`) et task-565 (!12711, squash `f85f7193`), nouveau conflit sur la même liste. La synchronisation 2 `d6323a7a` retire en plus les 27 feuilles migrées par ces deux lots (11 entrées restantes). Stylelint MSS sans erreur, build `weda2` et treize cibles de tests verts, socle e2e vert, parité verte.

### v0.13 — task-564 — Mesures du détail du message et des panneaux de suivi

[client-angular #12710](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12710) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `1f9d490e`, après la recette humaine et la synchronisation 1.

#### Implémentation

- Le commit `e80d3f7f` applique les jetons Weda aux espacements, arrondis, graisses et interlignes de 15 feuilles dans `front/libs/mss/src/features/mail/components/`, `ui/mail-summary/` et `ui/mail-ring/`. Ces feuilles sortent de la liste d’attente de `front/stylelint.config.mjs`.
- Aucun gabarit, parcours, contrat ou paquet NuGet modifié. Aucun impact sur les trois consommateurs. Sonar sans objet, api-mail inchangé.

#### Preuves et limites

- Stylelint passe de 355 à 0 erreur. Les 22 avertissements Stylelint et les 109 avertissements ESLint MSS sont hors diff. La recherche des mesures littérales retrouve uniquement trois positions relatives en pourcentage.
- Les [sept paires de captures](../audits/task-564/) à 1 920 × 1 080 montrent un rayon de carte de 10 à 12 px et un défilement inchangé en lecture seule. La synthèse utilise un texte de démonstration. Pour comparer le même message non lu, les styles de référence ont été appliqués puis retirés sur la même page du tableau de bord. Vérifier en recette la barre d’outils (+4 px), la marge du panneau patient (+2 px) et l’alignement de l’anneau.
- Sur forge-2, `prescription:build:production` atteignait 1,40 Mo sur `f8779f84` et sur `e80d3f7f`, soit 395,79 ko au-dessus de 1 Mo. Après synchronisation avec [task-576, !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708), le total passe à 445,64 ko au commit `02ca4109`. Budget inchangé, aucune dérogation nécessaire.
- Les cinq builds affectés et les treize cibles de tests passent, dont quatre builds et douze cibles en cache. Couverture sur douze cibles, onze en cache après le passage à froid et la synchronisation, 11 476 tests sans échec. Le socle sur `02ca4109`, api-mail `e31d4d17` et mobile `cf4ec4d8` passe au premier essai, deux tests Angular et un mobile. Parité verte.
- Le 20 décembre, après l’intégration de task-563 (!12712), la PR entrait en conflit sur la liste d’attente de `front/stylelint.config.mjs` : chaque task y retirait ses propres feuilles. La synchronisation `8a92a040` garde les deux retraits. Après elle, stylelint MSS ne relève aucune erreur, la build `weda2` réussit, 13 401 tests passent sans échec et le socle e2e est vert sur les deux clients.

### v0.14 — task-565 — Mesures de la fiche patient et de la biologie

[client-angular #12711](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12711) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `f85f7193`, après la recette humaine, sans synchronisation.

#### Implémentation

- `e385cec6` remplace les espacements, arrondis, graisses et interlignes fixes par les jetons Weda dans douze feuilles de `front/libs/mss/src/features/patient/`, `ui/biology/` et `ui/biology-value/`. Ces feuilles sortent de la liste d’attente de `front/stylelint.config.mjs`. Aucun gabarit, contrat, parcours ou paquet NuGet modifié.

#### Preuves et limites

- Stylelint passe de 284 à 0 erreur, avec 30 avertissements. La vérification des décalages couvre aussi les propriétés de position. ESLint MSS rend 0 erreur et 109 avertissements hors diff. Sonar sans objet.
- Les [sept comparaisons avant et après](../audits/task-565/) à 1 440 × 900 montrent des résultats de recherche plus hauts de 4 px et un retrait de document de 46 à 48 px. Aucun nouveau défilement, chevauchement ni texte coupé observé à cette taille. Synthèse simulée et antécédents montés isolément, sans appelant.
- Douze cibles affectées avec couverture sans cache, 11 474 tests sans échec. Sur forge-3, prescription atteignait 1,40 Mo sur la base et la branche. Après intégration de [task-576, !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708) dans `1152f5a6`, le total initial revient à 445,64 ko. Les cinq builds et les treize cibles de tests passent, dont quatre builds et douze cibles en cache. Aucune dérogation retenue.
- Socle vert sur les deux clients. Après synchronisation, les deux tests Angular ont été rejoués et le résultat mobile réutilisé à empreinte identique. Parité verte, aucun test instable. Alerte de délai au démontage Angular, ports et conteneurs vérifiés.

### v0.15 — task-563 — Mesures de la rédaction, des conversations et des fenêtres

[client-angular #12712](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12712) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `37816018`, après la recette humaine.

#### Implémentation

- Le commit `54b7cea0` applique les jetons Weda aux espacements, arrondis, graisses et interlignes de onze feuilles sous `front/libs/mss/src/features/mail/components/` et `front/libs/mss/src/ui/html-editor/`. La liste d’attente de `front/stylelint.config.mjs` passe de 60 à 49 feuilles.
- Dans `mail-compose.component.scss`, la barre de rédaction autorise le retour à la ligne et limite la largeur de l’infobulle au bouton. Réexaminer ce point si le lot composants remanie cette commande.
- Aucun changement de gabarit, de parcours, de contrat ou de paquet NuGet. Aucun impact sur les trois consommateurs. Sonar sans objet.

#### Preuves et limites

- Stylelint passe de 281 à 0 erreur, avec 29 avertissements. La recherche des mesures fixes ne retrouve que les pourcentages commentés. ESLint MSS rend 0 erreur et 109 avertissements hors diff.
- Les [dix comparaisons avant et après](../audits/task-563/) sous Chromium à 1 440 × 900 montrent une barre de rédaction plus haute de 23 px. Le chevauchement mesuré à 1 366 et 1 440 px disparaît. Contrôle également vert à 1 600 px. Assistant, doublons et rattachement manuel simulés pour les captures. Import via le faux hôte Weda.
- Sur forge-1, `prescription:build:production` échouait à 1,40 Mo sur la base `f8779f84` et sur `54b7cea0`, soit 395,79 ko au-dessus de 1 Mo. Après synchronisation avec [task-576, !12708](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12708), le total initial revient à 445,64 ko sur `6820f359`. Budget inchangé, aucune dérogation nécessaire.
- Les cinq builds affectés passent, dont quatre en cache. Les treize cibles de tests passent sans cache. La couverture sur douze cibles, dont onze en cache, compte 11 476 tests réussis.
- Socle vert sur api-mail `e31d4d17`, mobile `cf4ec4d8` et Angular. Après synchronisation, les deux tests Angular sont rejoués et le résultat mobile réutilisé à empreinte identique. Parité verte, aucun test instable. Au démontage Angular, le lanceur attend trois minutes sur un processus déjà terminé. Ports libres et aucun conteneur résiduel.

---

### v0.16 — task-567 — Mesures des formulaires et fin de la liste d’attente

[client-angular #12713](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12713) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `45aede97`, après la recette humaine, sans synchronisation.

#### Implémentation

- Le commit `ea0eab07` remplace 546 valeurs dans onze feuilles sous `front/libs/mss/src/`. Les contacts, les réglages, les signatures, les modèles, les boîtes, les envois en attente et les widgets utilisent 27 jetons Weda.
- `front/stylelint.config.mjs` applique la règle des mesures à tout `libs/mss`. La liste d’attente et la dérogation associée disparaissent. La convention `mesure-hors-charte` précise comment vérifier les décalages et les graisses en mots, que la règle laisse passer.
- Aucun changement de contrat, de parcours ou de paquet NuGet. Aucun impact sur les trois consommateurs. Sonar sans objet.

#### Preuves et limites

- Les [douze comparaisons sous Chromium](../audits/task-567/) à 1 920 × 1 080 montrent des lignes de navigation plus hautes dans les contacts et des sections plus espacées dans les réglages. Le défilement existant des réglages augmente de 116 px. Pour la gestion et le rattachement, les styles de base ont été recompilés et appliqués à la même page après chargement.
- Dans la fiche de contact, le dépassement de l’en-tête passait de 11 à 15 px avec les nouveaux espacements. Le titre et le groupe de boutons peuvent désormais revenir à la ligne. Le dépassement mesuré est nul à cinq largeurs de 768 à 1 920 px.
- Stylelint passe de 364 à 0 erreur, avec 21 avertissements hors diff. ESLint MSS rend 0 erreur et 109 avertissements hors diff. Build weda2 et treize cibles de tests verts. Cinq builds affectés réussis et 11 476 tests JUnit sans échec sur douze projets sans cache.
- Socle et parité verts sur api-mail `e31d4d17`. Deux scénarios Angular joués et un résultat mobile réutilisé à empreinte identique sur `cf4ec4d8`. Le lanceur a signalé un arrêt forcé après trois minutes au démontage. Ports libres et aucun conteneur de test résiduel.

---

### v0.17 — task-568 — Commandes de la liste, des dossiers et des bandeaux

[client-angular #12715](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12715) porte le label `awaiting-human-merge`. La recette doit comparer les écrans à la branche d’intégration et vérifier au clavier le déplacement des messages, la gestion des dossiers, les étiquettes et le changement de boîte.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/`, 69 des 70 boutons natifs du lot, deux champs et une case passent aux composants Weda. Les trois menus utilisent `ds-dropdown-menu`. Le sélecteur conserve un bouton multiligne pour que le motif de refus reste lisible.
- Les directives `ui/mss-control.directive.ts` et `ui/mss-menu.directive.ts` reportent les noms et la navigation clavier sur les commandes internes et relient les menus à leur déclencheur. Les sélecteurs Playwright de `functional.e2e.ts` et `live-ai.e2e.ts` suivent ces contrôles.
- `native-controls.spec.ts` compte les boutons, saisies et listes natives par fichier. Les lots suivants retireront les fichiers migrés de la liste d’attente. Seule la ligne de boîte bénéficie d’une exception motivée. Voir aussi la convention `composant-natif`.
- Aucun changement de contrat, d’habilitation, de dépendance NuGet ni de catalogue. Les trois consommateurs sont sans impact. SonarQube hors périmètre pour cette évolution Angular.

#### Vérifications et limites

- Avant migration, le contrôle des gabarits a échoué sur 13 fichiers et les tests d’action ont produit 33 échecs. Une mutation temporaire des événements a révélé 72 liaisons manquantes dans 12 gabarits. Les tests vérifient les noms accessibles, le clavier et la désactivation.
- Build weda2 et suite Angular verts sur 13 projets. Pour les quatre projets affectés, 5 519 tests avec couverture sans cache dont 2 827 dans mss-lib. Aucun avertissement ESLint sur les lignes ajoutées. Les 109 avertissements des trois projets MSS et les 21 avertissements Stylelint subsistent.
- Sur 53 parcours Angular ciblés, 51 avaient réussi au premier passage. Après correction du faux fournisseur dans la [PR api-mail #424](https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/424), E2E-AI-001 et E2E-AI-002 ont réussi sur les deux clients au premier essai. Le socle a utilisé la branche de cette PR à `301ef3ae`, hors develop. Deux tests Angular et un test mobile verts, parité verte et démontage complet.
- La synchronisation avec `45aede97` conserve le diff approuvé à l’identique. La revue propose de vérifier les rôles des options, le coût de `ngAfterViewChecked`, la stabilité de `_IdGenerator`, les espaces dans les identifiants, le nom de l’hôte de `ds-input` et le positionnement de la carte dans le conteneur CDK.

---

### v0.18 — task-569 — Commandes de recherche et actions groupées

[client-angular #12717](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12717) — intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `71953529`, après la recette humaine, sans synchronisation. Commits `3e2140bb` et `119b444b`.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/features/mail/components/mail-search*/`, migration de 18 boutons, sept champs, une liste et une case vers Weda. Les six gabarits quittent la liste d’attente de `native-controls.spec.ts`. Du et Au conservent le calendrier natif, les flèches par segment et la gestion des saisies incomplètes.
- `SearchFieldDirective` cible le champ intérieur pour le raccourci de recherche et les listes de suggestions. `MssControlDirective` propage les noms et états. Le premier Échap ferme les types de document, le suivant les critères. Les tests de `mail-list` et `front/e2e/mss-e2e/specs/functional.e2e.ts` utilisent les contrôles intérieurs.
- Aucun changement de contrat, de dépendance NuGet, de catalogue ni d’habilitation. Les trois consommateurs sont sans impact. Sonar hors périmètre, api-mail inchangé.

#### Vérifications et limites

- 41 échecs sur 166 tests ciblés avant migration, puis 166 réussites. Les débranchements temporaires ont fait échouer les assertions attendues, dont E2E-SEARCH-012 sur la sélection. Treize parcours ciblés verts, E2E-SEARCH-002 au rejeu après un délai de réponse dépassé.
- Build weda2 et suite de 13 projets verts. Sur quatre projets affectés, 5 525 tests avec couverture sans cache dont 2 833 dans mss-lib. ESLint sans erreur, 109 avertissements sur les trois projets MSS, aucun sur les lignes ajoutées. Socle exécuté sur mobile (1/1) et Angular (2/2), parité verte.
- À vérifier en recette, une entrée longue de l’historique et la fermeture par clic extérieur lorsque les types de document sont ouverts. Les deux dates restent des exceptions explicites au contrôle des gabarits.

### v0.19 — task-570 — Commandes de lecture et de biologie

[client-angular #12719](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12719) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `c77cbb36`, après la recette humaine, la synchronisation 1 et la reprise 2.

#### Implémentation

- Dans `Client/Angular/front/libs/mss/src/`, 56 boutons passent aux composants Weda. Les commandes du détail, des pièces jointes, des synthèses, des panneaux de suivi et des résultats de biologie utilisent le bouton intérieur pour la tabulation et les noms accessibles. Le menu « Plus d’actions » utilise `ds-dropdown-menu`.
- `native-controls.spec.ts` retire les 11 fichiers migrés sans exception nouvelle. La note de confirmation conserve sa zone de texte native. `ui/mss-control.directive.ts` transmet aussi `aria-controls`. Les sélecteurs de `e2e/mss-e2e/` attendent les boutons intérieurs.
- Une reprise après la première revue de `d0e1738d`. Dans `features/mail/components/mail-detail/`, `c869ee05` ferme le menu quand le focus sort du panneau et du déclencheur et borne les libellés de rattachement à la largeur utile du bouton.
- **Synchronisation 1 du 2026-12-20 (poste)**, après l’arrêt de `/merge` (#12719 en conflit avec task-569) : fusion de `feature/nova-mss-weda-integration` dans `51e5f0e6`. Seul conflit, la liste d’attente de `native-controls.spec.ts`, résolue en gardant les retraits des deux lots. La revue de la résolution a trouvé une fusion sémantique : `MssControlDirective` retirait `aria-controls` des champs Patient, Expéditeurs et De de la recherche, que task-569 posait sur la saisie intérieure. Reprise 2 (`c1b44354`) : `SearchFieldDirective` porte l’attribut sur l’hôte, test vu rouge puis vert, consigne `mss-control-recopie-l-hote` ajoutée. Build weda2 et 13 458 tests verts sans cache, ESLint MSS 0 erreur, socle E2E vert sur les deux clients. `**Synchronisations**: 1`, `**Reprises**: 2`.
- Aucun changement de contrat, de dépendance NuGet, de catalogue ou d’habilitation. Les trois consommateurs sont sans impact. SonarQube hors périmètre.

#### Vérifications et limites

- 20 échecs avant migration et 88 échecs lors de la neutralisation des clics en copie isolée. 393 tests ciblés verts avant la reprise. 48 scénarios Angular distincts verts après correction du sélecteur de réponse collective. E2E-DETAIL-002 et E2E-PATIENT-005 renforcés échouent sur le premier commit puis passent après correction.
- Build weda2 et suite de 13 projets verts, dont neuf résultats repris du cache Nx. Les quatre projets affectés passent sans cache avec couverture, soit 5 548 tests dont 2 856 dans mss-lib. Stylelint et ESLint sans erreur, 109 avertissements ESLint sur les trois projets MSS, aucun sur les lignes ajoutées.
- Socle joué sur mobile (1/1) et Angular (2/2), parité verte et démontage vérifié. Le lanceur du banc ciblé signale deux arrêts forcés après trois minutes. Aucun port ni conteneur résiduel. La revue propose de vérifier que le jeu du scénario E2E-PATIENT-005 continue de provoquer une troncature effective.
- Pour la recette, vérifier les états de chargement, l’accès au menu dans les deux sens, le téléchargement des pièces jointes et l’acquittement dans le panneau et la fenêtre.

---

### v0.20 — task-572 — Commandes de la fiche patient, de la biologie et du tableau de bord

[PR client-angular #12720](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12720) a été intégrée le 20 décembre 2026 dans `feature/nova-mss-weda-integration`, par le squash `40d21121`, après la recette humaine et la synchronisation 1.

#### Implémentation

- `2b2c1185` remplace 37 boutons, deux champs texte, deux cases et une liste dans 13 gabarits de `front/libs/mss/src/`. Le garde-fou `native-controls.spec.ts` les retire sans exception. Réemploi de `mss-control` et `mss-menu`. `598e460f` regroupe les règles de disposition de la tuile À traiter.
- Après une reprise, `d3690c4a` filtre les répétitions d’Espace sur les cases, conserve les raccourcis de la liste de période fermée et permet aux boutons de suivre la hauteur de leur contenu. Aucun changement de contrat, paquet NuGet, habilitation ou catalogue. Aucun impact sur les trois consommateurs. Sonar hors périmètre.
- Synchronisation 1 (2026-12-20) : la fusion `a31df03a` rattrape task-569 et task-570. Le seul conflit, la liste d’attente de `native-controls.spec.ts`, garde les retraits des deux côtés (13 de ce lot, 17 de la recherche et du détail du message). La revue de la résolution est APPROVED, sans retouche de code. Build et 13 suites verts, socle e2e vert, et E2E-DASH-002 et E2E-SHARED-005 rejoués sur le code fusionné, parce qu’ils traversent le panneau latéral migré par task-570.

#### Vérifications et limites

- 21 échecs avant migration. Les tests de reprise reproduisent deux enregistrements et une période inchangée. Les 145 tests ciblés passent après correction. Dans Chromium, quatre libellés longs dépassaient de 48 à 96 px puis tiennent dans leur bouton. La sonde de mise en page était temporaire.
- Build weda2 et 13 cibles de tests verts dont neuf en cache. 5 530 tests avec couverture sans cache sur quatre projets, dont 2 838 dans mss-lib. Stylelint et ESLint sans erreur, aucun avertissement sur les ajouts.
- 19 scénarios Angular ciblés verts. Socle joué sur mobile (1/1) et Angular (2/2), parité verte. Le lanceur ciblé signale un arrêt forcé après trois minutes sous Linux. Les contrôles confirment les ports libres et l’absence de conteneur résiduel.
- Comparer les écrans et le focus à la recette. Les icônes de courriel et de détail des résultats anormaux restent sans action, comme avant. La période conserve la valeur sélectionnée sans libellé séparé.

---

### v0.21 — task-571 — Commandes de rédaction, conversations, assistant et fenêtres

[PR client-angular #12721](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12721) en attente de recette humaine, label `awaiting-human-merge`.

#### Implémentation

- `67f11985` migre les commandes de 11 gabarits et adapte les sélecteurs Playwright. La directive `mss-control` transmet les noms et états au contrôle intérieur. Le garde-fou conserve deux champs de fichiers et une carte de pièce jointe multiligne.
- `4f5b5c5b` rétablit l’avertissement de mise de côté sans carte. `45e119ab` conserve le choix au clavier dans la liste fermée et élimine les répétitions d’Espace sur l’acquittement des doublons. `ffe0549a` vérifie la case par `aria-checked`.
- Aucun changement de contrat, de paquet, de catalogue ou d’habilitation. Aucun impact sur les trois consommateurs. Sonar hors périmètre.

#### Vérifications et limites

- 79 puis 15 échecs sous mutations de liaisons. En reprise, un échec sur l’état hors ligne, six sur les gestes clavier et un diagnostic TS2445 corrigé. La vérification facultative de `tsconfig.spec.json` conserve les 257 diagnostics de la base.
- Build weda2 et 13 cibles de tests verts. 5 562 tests avec couverture sans cache sur quatre projets. ESLint et Stylelint sans erreur.
- 44 parcours Angular ciblés verts. Deux préconditions n’étaient plus remplies sur le banc réutilisé. Les six parcours rejoués sur banc neuf puis les quatre parcours d’attribution passent au premier essai. Socle vert sur mobile et Angular, parité verte. Le lanceur isolé attend trois minutes sur un processus terminé sous Linux. Aucun port ni conteneur résiduel.
- Bouton hors ligne mesuré à 132 × 76 px aux largeurs de 1 024 et 1 440 px. Vérifier en recette le focus, le survol, l’indicateur de progression et l’attribution groupée.

---

### v0.22 — task-573 — Journal, contacts, réglages, signatures et modèles

[PR client-angular #12731](https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/12731) en attente de recette humaine, label `awaiting-human-merge`.

#### Implémentation

- `9a31c7ef` remplace 51 contrôles dans huit gabarits et retire la liste d’attente de `native-controls.spec.ts`. Trois dates et le sélecteur de fichier vCard gardent leur fonctionnement natif. Aucun contrôle à remplacer dans les écrans de boîtes, où les mentions étaient en commentaire.
- `4a8fdc8e` rétablit le contraste du texte sélectionné et la sélection par frappe dans le journal. Le choix de l’adresse suit sa ligne, même pendant la saisie d’un doublon. Les tests de suppression et d’annulation cliquent sur le bouton intérieur.
- Aucun changement de contrat, de DTO ou de règle d’accès. Aucune publication NuGet. Sonar sans objet pour ce lot Angular.

#### Vérifications et limites

- 37 fichiers relus, quatre constats corrigés, aucun bloquant. Build weda2 et suite complète verts, 13 527 tests dont 2 932 dans mss-lib. Quatre projets affectés sous couverture sans cache, 5 624 tests réussis. ESLint sans erreur, 10 avertissements sur des lignes préexistantes et 27 fichiers ignorés.
- 26 parcours Angular ciblés verts après rejeu. Sur MAILBOX-008, écart initial de 0,18 px puis succès au même seuil. Neuf parcours rejoués après la reprise. La sonde Playwright temporaire a confirmé le blanc des trois libellés sur le fond sélectionné. Aucun scénario autonome de modèles au catalogue.
- Socle exécuté sur les deux clients, 1/1 mobile et 2/2 Angular. Parité verte, aucun nouvel essai. La recette reste à faire sur les écrans et le focus à la souris et au clavier.

---

## Annexe A — Cartographie des briques applicatives

- Dans la bibliothèque MSS, les pages de gestion vivent dans `features/audit/`, `features/contacts/`, `features/settings/`, `features/signatures/` et `features/templates/`. Les groupes de choix partagent `ui/mss-radio.directive.ts`. La référence d’erreur est dans `ui/error-reference/`.

- La rédaction, la conversation, l’assistant et les fenêtres utilisent `features/mail/components/` et `ui/html-editor/` dans la bibliothèque MSS.
- Dans `Client/Angular/front/libs/mss/src/`, `features/patient/components/`, `features/dashboard/components/` et `ui/` portent la fiche, les indicateurs et les vues de biologie.

- `features/mail/components/` et `ui/mail-summary/` dans la bibliothèque MSS regroupent les commandes de lecture et de biologie.
- `Client/Angular/front/libs/mss/src/features/mail/` regroupe la liste, ses actions et ses dossiers. Les contrôles partagés vivent dans `ui/` et le contrôle des gabarits dans `native-controls.spec.ts`.
- `Client/Angular/front/e2e/mss-e2e/specs/` porte les parcours Angular qui vérifient la messagerie avec le backend de test.

---

## Annexe B — Inventaire fonctionnel

Au 21 décembre 2026, 21 évolutions sont intégrées sur 22 réalisées. La PR #12731 attend la recette. Sur cette branche, la liste d’attente a disparu. Le garde-fou de MSS recense dix contrôles natifs dans huit fichiers, avec une justification par fichier.

---

## Annexe C — Tâches contribuant à cet EPIC

| Tâche | Contribution | État et références | Règles clôturées |
|---|---|---|---|
| task-546 | Navigation, ouverture et sélection au clavier, noms accessibles et focus visible | Intégrée, api-mail #420 et client-angular #12693 | Aucune |
| task-549 | Charte Weda pour la liste, les dossiers et la structure de page, contrôle des jetons | Intégrée, client-angular #12694 | Aucune |
| task-550 | Charte Weda des éditeurs, des échanges et des fenêtres | Intégrée, client-angular #12700 | Aucune |
| task-551 | Détail, contraste de l’anneau et distinction des niveaux de gravité | Intégrée, client-angular #12701 | Aucune |
| task-552 | Sélecteur en tête des dossiers et scénario E2E-MAILBOX-008 v1 | Intégrée, api-mail #419 et client-angular #12692 | Aucune |
| task-557 | Charte Weda de la fiche patient et des signaux biologiques | Intégrée, client-angular #12698 | Aucune |
| task-558 | Couleurs, indicateurs et typographie du tableau de bord | Intégrée, client-angular #12699 | Aucune |
| task-559 | Repères du journal d’audit, contraste du filtre actif et sélection | Intégrée, client-angular #12703 | Aucune |
| task-560 | Charte Weda du carnet et de l’annuaire, contraste du repère de sélection | Intégrée, client-angular #12702 | Aucune |
| task-561 | Réglages, signatures, modèles, boîtes, envois en attente et contrôle strict des couleurs | Intégrée, client-angular #12706 | Aucune |
| task-562 | Mesures de la liste, des dossiers et de la recherche, contrôle Stylelint des feuilles migrées | Intégrée, client-angular #12707 | Aucune |
| task-563 | Mesures de la rédaction, de l’éditeur, des conversations, de l’assistant et des fenêtres, retour à la ligne des options d’envoi | Intégrée, client-angular #12712 | Aucune |
| task-564 | Mesures du détail, des pièces jointes, des panneaux patient et biologie, des étiquettes et des signaux | Intégrée, client-angular #12710 | Aucune |
| task-565 | Mesures de la fiche patient, de la chronologie, des documents et des jauges de biologie | Intégrée, client-angular #12711 | Aucune |
| task-566 | Mesures du tableau de bord, des widgets et du journal d’audit, onze feuilles couvertes par Stylelint | Intégrée, client-angular #12709 | Aucune |
| task-567 | Mesures des formulaires, adaptation du titre de contact et suppression de la liste d’attente Stylelint | Intégrée, client-angular #12713 | Aucune |
| task-568 | Boutons, saisie, sélection et menus Weda de la liste et des dossiers, contrôle des gabarits | Intégrée, client-angular #12715 | Aucune |
| task-569 | Recherche, historique, choix du patient et des expéditeurs, résultats et actions groupées avec les commandes Weda | Intégrée, client-angular #12717 | Aucune |
| task-570 | Commandes de lecture, pièces jointes, synthèses, panneaux et acquittement de biologie | Intégrée, client-angular #12719 | Aucune |
| task-571 | Commandes de rédaction, éditeur, conversations, assistant, attribution, rattachement, import et doublons | Intégrée, client-angular #12721 | Aucune |
| task-572 | Fiche patient, période de biologie et commandes du tableau de bord | Intégrée, client-angular #12720 | Aucune |
| task-573 | Commandes de gestion, copie de la référence d’erreur et retrait de la liste d’attente des composants natifs | Recette en attente, client-angular #12731 | Aucune |
