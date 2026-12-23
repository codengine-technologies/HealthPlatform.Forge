# BugHunter • État initial au 23 décembre 2026

Lecture avant migration, copie SQLite par backup, trois bilans des 21 et 22, preuves et références Git locales. 61 investigations, 53 identifiants dont 32 confirmés (8 majeurs, 23 mineurs, 1 cosmétique). Parmi les 19 attentes, 3 majeures et 13 mineures confirmées, 2 majeures et 1 mineure probables. Les lignes ci-dessous sont des hypothèses de tri, jamais des décisions de publication.

| Dossier | Classe principale | Vérification demandée |
|---|---|---|
| BH-096b351ad308fcb6 | Indéterminé | Refus sans motif enregistré, reprendre la revue de l'envoi refusé |
| BH-1ba1cc24bb0fe623 | Recette | Séparer appel observé et état supposé dans Envoyés |
| BH-2532aa9864cf043f | Montage | Précondition rouge, rapprocher des deux autres suppressions |
| BH-2897a605e4802233 | Preuve | Compter les annonces dans les deux dossiers |
| BH-2c9eabbc7767c211 | Montage | Double fidèle à l'auteur du traitement, contrôle du collègue |
| BH-2cb7f79823376216 | Preuve | Relire la Corbeille après compensation, comparer au témoin |
| BH-3185fd709591137c | Doublon possible | Étoiles, comparer au correctif du lot lu, task-587 |
| BH-3c1193a725ad0112 | Recette | Respecter le moment du retrait dans E2E-MAIL-005 |
| BH-3ef4f58e36fe3da6 | Déjà connu possible | CODE-063 ouvert, comparer les effets sur le rattachement |
| BH-4f07d9365ff58d1d | Recette | Distinguer lecture vide et en échec |
| BH-785bc5bba88d8db9 | Preuve | Vérifier le témoin en Réception et la reprise du même message |
| BH-7b9148af1f21921d | Doublon possible | Proximité avec task-587, confirmation prématurée distincte à vérifier |
| BH-7cb3d54a71e0cdc0 | Environnement | Rejeu Angular du changement de messagerie |
| BH-831edfc28ad8c443 | Doublon possible | Comparer les deux annulations après action d'un collègue |
| BH-9df8be686a24021c | Montage | Désimbriquer les assertions et isoler l'expiration |
| BH-af8d7558ec066881 | Preuve | Vérifier une nouvelle consultation après le délai |
| BH-b2bde527528fbbba | Recette | Garantir le témoin dans la même demande |
| BH-d285080752cc8529 | Environnement | Rejeu Angular de l'ouverture après délégation |
| BH-f4f7c701d5e14495 | Recette | Distinguer Réception et Envoyés, contrôler la route et E2E-MAIL-006 |

Les 16 dossiers api-mail ont changé de SHA, huit de fichier cité. Le commit local 6a6ab174 couvre explicitement suivi et non suivi. Il faut vérifier l'effet sur la variante étoiles. Aucune conclusion de correction à partir du titre. Le refus vide ne démontre aucune ambiguïté métier.

## Chemins V2

- night.wave2 réserve via hunter.claim et ledger.select sous verrou local, transaction immédiate, jeton et bail. Unités interrompues rendues partielles, rejeux récupérés par SHA, empreinte du diff et campagne. Délais de 45 minutes, marge de 15 minutes, 60 unités par session, deux chercheurs au plus et une VM de revue. Deux reprises transitoires avec délai initial de 120 secondes, quatre visites et deux réparations de montage au maximum. Isolement, configuration et erreur du coordinateur bloquent immédiatement.
- worker et Tools/audit préparent des clones jetables, vérifient l'isolement bubblewrap, masquent Git et le corpus, protègent les sources et tests suivis. Seul un ajout xUnit est rejouable. Le verdict TRX exige la dernière assertion du Fact, son message, sa ligne et une précondition. Une assertion antérieure en échec sans réparation disponible produit TEST_SETUP_FAILED. Le seul correcteur initial vise StringSetAsync. Les deux clients sont TypeScript, Angular Nx avec Vitest et Ionic Angular avec Karma. Aucun Flutter.
- validation.review exige un récit valable approuvé, une approbation motivée, aucun diff ni finding. Sinon REVIEW_REFUSED. routing.plan envoie ce refus, la gravité inconnue, la limite de visites et le client sans rejeu vers l'humain. routing.settle ajoute les blocages de conformité, publication, doublon ou contrôle. La migration réapplique la politique. Une simple relance ne corrige jamais le dossier.
- L'empreinte V2 dépend du texte, parfois sans dépôt. Le seuil des titres est 0,86, la fenêtre de proximité 30 lignes. Les titres, tâches locales, archivées, distantes et PR, le SHA, la conformité, le récit, la revue et les rejeux conditionnent le todo atomique. Les preuves sont réparties entre history, fichiers par jeton et bh_attempts. Le dernier refus peut appartenir à un autre jeton que la découverte.
- observe.bilan additionnait les événements PUBLISHED. BH-f77d3aa91b3f40ee a connu task-582, REPUBLISH puis task-584. Le numéro 582 avait déjà servi à une tâche humaine supprimée. Cela explique 16 événements pour 15 références SQLite. Séparément, le commit a8d12294 a supprimé task-590 comme doublon de task-587. Ne jamais recréer une tâche disparue sur cette seule base.

## Résultats de la simulation après implémentation

L'état actif reste celui du diagnostic. La copie a été migrée deux fois et les six tables frontier, history, bh_jobs, bh_attempts, bh_events et bh_anomalies comparées avant inscription. Les empreintes de leur contenu sont identiques. La restauration du backup dans un fichier distinct retrouve le schéma 2 et les mêmes empreintes. PRAGMA integrity_check renvoie ok avant et après préparation. Les 19 inscriptions sont suivies de zéro inscription supplémentaire lorsque la commande est répétée dans la même copie.

| Indicateur | V2 observée | V3 simulée |
|---|---:|---|
| Dossiers bloqués | 19 en attente humaine | 19 orientés, 0 résolution exécutée |
| Objections techniques réparables | 15 refus textuels et 1 montage en échec | 12 candidats estimés, dont 5 recettes, 4 preuves et 3 montages |
| Décisions humaines nécessaires | 19 attentes, besoin réel non qualifié | 0 décision métier certaine au tri, total final indéterminé |
| Doublons identifiés | 1 signal de publication et 3 refus évoquant un rapprochement | 4 à comparer, 0 fusion |
| Tâches potentiellement éligibles | 0 immédiatement transmissible dans le lot | 0 immédiatement transmissible, potentiel après revue inconnu |
| Investigations encore indécidables | 19 | 1 motif absent et 2 clients à éprouver, les 19 restent à valider |

Les catégories se recoupent avec le contrôle des versions. 16 RELEVANCE_PENDING, 2 REMEDIATION_PENDING côté client, 1 REVIEW_PENDING. Les cinq majeures sont retrouvées par le filtre. Plafond de 57 corrections si chaque dossier allait au bout de trois cycles. Cette borne ne mesure ni le temps de VM ni la probabilité de réussite. En mémoire et avec la politique ASSISTED simulée, le premier couple de réservations donne une découverte et une reprise majeure côté client. Les 19 paquets préparés passent le filtre des données sortantes sans envoi. Les 16 confirmations bloquées ont chacune des résultats d'assertion concordants sur deux VM au SHA d'origine. Le contrôle n'atteste aucune exécution sur un nouveau SHA.

Les 14 tâches dont le marqueur correspond encore au dossier résident dans six archives et huit fichiers actifs. Les 16 événements et 15 références SQLite restent consultables. La couverture courante passe de 37/298 à 37/304 fonctionnalités en distinguant le dépôt. 39/15 986 unités sont vues, 13 validées. Onze unités historiques sont périmées. Les instantanés d'évolution démarrent à la première vague V3.

### Vérifications exécutées

Suite complète indiquée dans README.md, 140 tests réussis dont 46 nouveaux en 29,204 secondes au dernier passage. Les tests Git de la V2 utilisent leurs dépôts temporaires. Aucun envoi vers les dépôts de la forge. Simulations de migration, tri complet, filtre majeur, consultation de dossier et double réservation sur copie. Pas de campagne, de revue par un agent distant, d'installation de paquets ni de rejeu applicatif. La chaîne réelle de transport, l'exécution des tests générés sous bubblewrap et les rapports Vitest et Karma des VM restent à éprouver en recette isolée. Aucun taux de résolution réelle n'est extrapolé.

### Fichiers et amélioration continue

- .gitignore limite la visibilité des ajouts aux sources, tests et documents V3. Les preuves et la base restent privées.
- Dans Tools/bughunter, config.json et night.py portent les modes et commandes. ledger.py, validation.py, flow.py et routing.py portent la file, les décisions et la publication. review3.py et V3-protocol.md définissent le contrat. worker.py et clients.py pilotent les appels isolés.
- backlog.py, observe.py et metrics3.py préparent la reprise, rapprochent les marqueurs et mesurent les cohortes. test_v3.py capture les régressions. README.md, V3.md et V3-audit.md décrivent l'exploitation, l'audit et la recette.
- Les régressions à prévenir sont le double comptage après republication, la perte du contexte d'une revue, l'acceptation d'un test affaibli et la confusion entre preuve de fonctionnement et preuve d'affichage. Les tests les rendent vérifiables. Le contrôle sémantique du scénario reste confié à la contre-expertise indépendante.

## Recette sur les VM du 2026-12-23

Script hors dépôt, appels directs du worker par `night.dispatch` (protocole 2, `v3`), données fictives, aucune écriture dans state/ ni publication. Contrôle de parité des outils avec origin/develop (aad127b9) passé à chaque appel. SHA joués : api-mail a0d42a62, client-angular 9c4a59cf, client-mobile cf4ec4d8.

| Cas | VM | Attendu | Observé |
|---|---|---|---|
| Rejeu xUnit rouge | forge-1, forge-2 | échec sur la dernière assertion, ligne et message lus dans le TRX | conforme (ligne 12), 129 s et 140 s |
| Test qui écrit dans src/ | forge-3 | écriture refusée, clone intact | conforme, 118 s |
| Diff qui modifie un fichier existant | forge-4 | refusé, rien n'est exécuté | refusé, mais classé CONFIGURATION et après 52 s de préparation des clones |
| Deux rejeux simultanés | forge-5 | un seul passe | conforme : LOCKED en 1 s, l'autre rouge attendu |
| Spec Vitest (libs/mss) | forge-6 | échec sur le dernier expect | conforme (ligne 7), 203 s |
| Spec Karma (client-mobile) | forge-1 | échec sur le dernier expect | DEPENDENCY, aucun rapport ; après correctif (95007368) : conforme (ligne 5), 88 s |
| Rejeu coupé à 95 s, puis relancé | forge-2 | coupure propre, reprise normale | conforme : TIMEOUT 124, puis rouge attendu en 123 s |
| Codex en mode relevance, dossier fictif | forge-3 | {relevant, justification}, aucun fichier | conforme : relevant=false, justification exacte, aucun diff, 101 s |

Défaut trouvé et corrigé (clients.browser, test test_karma_cage_mounts_browser_and_dist) : la cage d'audit monte /opt en tmpfs vide et efface l'environnement. Angular ne pouvait pas créer dist/test-out (ENOENT), puis Karma ne trouvait pas Chrome (/opt/google/chrome). Correctif vérifié à la main dans la cage sur forge-1 : dist/ inscriptible, dossier du navigateur en lecture seule, CHROME_BIN vers un lanceur --no-sandbox (bubblewrap tient lieu de sandbox), clone intact. Rejeu après le push (95007368) sur forge-1 : conforme. La recette passe sur les dix cas.

Remarque non bloquante : un diff non conforme pourrait être refusé avant la préparation des clones, avec une catégorie propre plutôt que CONFIGURATION. Le coordinateur n'en produit pas lui-même (les diffs viennent de proposal).
