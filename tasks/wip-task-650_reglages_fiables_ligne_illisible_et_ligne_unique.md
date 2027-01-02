# task-650 — Des réglages illisibles ou en double ne bloquent plus rien

**Repos**: api-mail
**Couloir**: forge-2
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E3, E5, E6 et E7** de l'épreuve « réglages » :
> 1. une ligne illisible redonne les **valeurs par défaut annoncées**, et ne retient plus les avis de biologie anormale ;
> 2. **une seule ligne** de réglages par personne et par boîte ;
> 3. parmi des lignes en double déjà en base, on garde **la plus récemment modifiée** (tranché par l'owner le 2027-01-01).
>
> **Source** : `Docs/audits/epreuves/2026-12-31-reglages-flags/` (commit `00d45ac4`), `rapport.md`, sur api-mail `e81b534d`. Aucun écran ni contrat ne change.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous réglez l'application pour la première fois, sur deux appareils à la fois. Ou bien, après un retour à une version précédente,
un de vos choix n'est plus reconnu.

### Le problème

Dans le premier cas, vos changements semblent enregistrés, puis l'ancienne valeur revient. Dans le second, la page des réglages est
en erreur et vous ne pouvez pas la réparer.

### Le risque pour vous

L'avis de biologie anormale n'arrive plus, et rien ne vous le dit.

### Le comportement attendu

Un réglage enregistré est gardé. Si vos réglages sont illisibles, l'application reprend les valeurs par défaut, vous prévient des
résultats anormaux et vous laisse régler de nouveau.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site | Graines |
|---|---|---|---|---|
| **E3**, majeur, rare | R3 : un réglage enregistré est relu | deux premières lignes créées ensemble : l'ancienne valeur revient, pour toujours | URS:223 ; lu dans le code, même chose pour l'identité (URS:193) | 10000033 (geste simultané, rejeu non garanti) |
| **E5**, majeur, rare | R6 : un réglage illisible redonne les valeurs par défaut | page des réglages en erreur, avis de biologie anormale retenus | URS:137 ; `src/Api/Helpers/SseSubscriberPreferences.cs:33` | 30000032, 20000005, 20000041, 20000039 |
| **E6**, mineur, théorique | R6 | une ligne sans contenu donne d'autres valeurs que celles annoncées | URS:138 | 10000023 |
| **E7**, mineur, rare | R6 | identité de boîte illisible : page en erreur, remplacement impossible, accusé de lecture non envoyé | URS:177 et :200 ; `MdnService.cs:80` | 30000021, 30000039 |

URS = `src/Infrastructure/Repositories/MailDb/UserSettingsRepository.cs`.

## Règles

1. Une ligne illisible, vide, ou qui porte un choix inconnu rend les valeurs par défaut servies à une personne **sans** réglage. Une
   seule source pour ces valeurs.
2. L'avis de biologie anormale part alors comme par défaut.
3. La lecture n'écrit rien : la ligne illisible n'est remplacée que lorsque la personne enregistre. Ce premier enregistrement réussit.
4. Des valeurs par défaut de secours ne restent pas en cache à la place d'une ligne redevenue lisible.
5. Une ligne illisible laisse un avertissement technique au journal du serveur, sans son contenu ni l'adresse.
6. L'identité de boîte suit les mêmes règles : lue par défaut, remplaçable, et l'accusé de lecture part.
7. La base refuse une seconde ligne pour la même personne dans la même boîte. Deux premiers enregistrements simultanés réussissent
   tous les deux, et la dernière écriture gagne. Même chose pour l'identité de la boîte, rangée dans la même table.
8. Doubles déjà en base : la ligne modifiée le plus récemment (`UpdatedAt`) est gardée, les autres sont supprimées. À date égale, un
   ordre fixe décide, le même à chaque passage. Même règle pour l'identité de la boîte.

## Lignes en double déjà présentes — tranché par l'owner le 2027-01-01

Rendre la ligne unique oblige à **supprimer les doubles existants**. Ce sont des réglages que voit le médecin (règle 7c.5) :
cette suppression est **décidée par l'owner le 2027-01-01**, pour les seuls doubles, selon la règle 8. Plus d'accord à demander avant
le merge.

La migration ne fusionne pas le contenu des lignes : les choix présents seulement dans une ligne plus ancienne sont perdus. Elle écrit
au journal le nombre de lignes retirées, sans leur contenu.

## Tests rouges à intégrer (4 tests, 7 cas)

`ReglagesTestsRouges.cs.txt` : `RougeReglages_E3_…`, `E5_…` (3 cas), `E6_…`, `E7_…` (2 cas). Le fichier se compile avec
`ReglagesTestsVerts.cs.txt`. Les renommer selon `conventions/csharp.md`.
**À écrire** : la campagne n'a pas de test pour l'avis de biologie retenu (E5) ni pour l'accusé de lecture (E7).

## Points de vigilance

- La migration tourne sur **chaque base de boîte**. La relire en entier (règle 7c), avec ses fichiers associés.
- La suppression des doubles et l'index unique vont ensemble, dans la même migration.
- task-655 ajoute des tests dans les mêmes classes. Les deux sont indépendantes : la seconde se synchronise.

## Hors périmètre

- E4 (une valeur hors liste enregistrée) : au registre. E2 (assistant en lecture seule) : non retenu ici.
- E1 et le texte d'`ai_pipeline` : task-651.
- Prévenir la personne à l'écran que ses réglages sont repartis des valeurs par défaut.

## Definition of Done

- [ ] Build sans erreur, suites entières vertes
- [ ] Les 4 tests rouges sont intégrés, vus rouges, puis verts (règle 1b)
- [ ] Test d'intégration : ligne illisible, un résultat anormal arrive, l'avis **part** dans le vrai flux ; vu rouge
- [ ] Test d'intégration : identité illisible, l'accusé de lecture part ; vu rouge
- [ ] Test d'intégration : ligne illisible, enregistrer réussit, et la relecture rend le nouveau choix, cache compris
- [ ] Test de migration sur une base avec doubles, réglages **et** identité : une seule ligne reste, la plus récemment modifiée, avec son
      contenu intact, même si elle n'a pas été créée en dernier ; à dates égales, le résultat est le même à chaque passage
- [ ] Une base sans double ne change pas, et les lignes des autres personnes non plus
- [ ] La base refuse une seconde ligne ; deux premiers enregistrements simultanés, réglages **et** identité, rendent deux succès
- [ ] Deux personnes de la même boîte gardent chacune leurs réglages
- [ ] Migration relue, fichiers associés présents, aucun écart de modèle en attente (règle 7c)
- [ ] La PR cite la décision du 2027-01-01 et dit ce que la migration supprime
- [ ] Fiche d'aide `reglages` relue ; `python Tools/aide/aide.py check --task task-650` vert

Pas de scénario e2e : ces états ne se fabriquent pas depuis un écran.

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test. Changer un réglage, fermer, rouvrir : il est gardé.
2. Avec l'équipe de test, rendre illisible la ligne de réglages de cette boîte de test.
3. Ouvrir « Paramètres » : la page s'affiche avec les valeurs par défaut. Changer un réglage : il est gardé.
4. Recommencer l'étape 2, puis déposer un résultat anormal fictif : l'avis arrive.
5. Avec l'équipe de test, sur une base de test d'avant la migration, créer deux lignes de dates différentes, puis mettre à jour :
   l'application montre les réglages de la plus récente.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : inchangé
- **Tracé PGSSI-S** : inchangé — les changements de réglages gardent leur trace, au nom de la personne
- **Consentement patient** : non applicable
- **Référentiels métier** : code d'interprétation posé par le laboratoire (règle existante)
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle
