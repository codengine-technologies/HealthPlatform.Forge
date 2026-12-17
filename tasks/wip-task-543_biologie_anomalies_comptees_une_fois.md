# todo-task-543.md — Biologie : les anomalies comptées une fois

**Repos**: api-mail, client-angular
**Couloir**: forge-2
**Dependencies**: aucune
**Epic**: E028

> **Origine.** Demande humaine du 2026-12-17, même analyse que task-542 : **« une information ne s'affiche qu'une
> fois »**. Décision du même jour : trois tâches, la biologie à part (celle-ci), à côté de la vue email du poste
> (task-542) et du mobile (task-544).
>
> **Cadre fixé par l'humain le 2026-12-17** : « On ne doit rien perdre comme fonctionnalité, ce n'est que de
> l'optimisation de l'affichage pour réduire la charge visuelle et permettre au médecin de se concentrer sur
> l'information médicale. » Et : « Pour le reste on ne change rien » — la barre d'un document PDF garde son nom de
> fichier et son téléchargement.
>
> Analyse : `Docs/audits/messagerie-ux-vue-email-une-information-une-fois-20261217.md`, § 3.4.

## Objectif

En tant que médecin qui lit un compte rendu de biologie dans weda2, je veux que le nombre d'anomalies soit écrit une
seule fois là où je regarde, pour aller droit aux valeurs.

Aujourd'hui, sur l'onglet Biologie ouvert, ce nombre est écrit sur l'onglet, dans la barre et sur chaque section, à
côté d'un bouton « Hors norme » qui porte la même icône d'alerte, alors que les lignes anormales sont déjà
surlignées.

**Aucune fonctionnalité ne disparaît** : le filtre « Hors norme », « Tout déplier », le pliage des sections et des
documents, les valeurs et leur mise en évidence ne changent pas. Aucune règle du serveur ne change.

### Ce qui est établi (code relu le 2026-12-17, branche `feature/nova-mss-weda-integration`)

- `ui/biology/biology.component.html`, barre d'outils :
  - « N analyses » (`biology-stat-total`) ;
  - le nombre de valeurs anormales suivi d'une icône d'alerte (`biology-stat-abnormal`), affiché s'il est supérieur
    à zéro ;
  - le bouton « Hors norme » (`biology-toggle-abnormal`, `aria-pressed`), toujours affiché, avec la même icône ;
  - le bouton « Tout déplier » / « Réduire » (`biology-toggle-expand-all`).
- Chaque section (`biology-section-toggle`) écrit son nom, son nombre d'analyses, et son nombre d'anomalies avec
  l'icône d'alerte, qu'elle soit pliée ou dépliée.
- `mail-body.component.html` : l'onglet Biologie (`mail-tab-biology`) porte « N anomalies »
  (`mail-tab-biology-abnormal-count`), qu'il soit actif ou non.
- Aucun parcours e2e ne lit ces compteurs ni le filtre « Hors norme », sur aucun des deux clients.

### Règles

1. **« N analyses » quitte la barre.** Chaque section donne son nombre d'analyses ; le total n'aide pas à lire.
2. **Le nombre d'anomalies et le filtre deviennent un seul bouton : « Hors norme · N ».**
   - N est le nombre affiché aujourd'hui par `biology-stat-abnormal`. Sans anomalie, le bouton s'écrit « Hors
     norme », comme aujourd'hui.
   - Le bouton garde son `data-testid` (`biology-toggle-abnormal`), son `aria-pressed` et son comportement.
   - Nom accessible : « Afficher seulement les N valeurs hors norme » ; une fois actif, « Afficher toutes les
     valeurs ».
   - La pastille `biology-stat-abnormal` disparaît.
3. **L'onglet Biologie n'écrit « N anomalies » que lorsqu'un autre onglet est affiché.** Sur l'onglet Biologie
   ouvert, le bouton de la barre le dit. Sur un autre onglet, la pastille de l'onglet est le seul repère : elle reste.
4. **Une section dépliée n'écrit plus son nombre d'anomalies** : ses lignes surlignées le montrent. Une section pliée
   le garde, c'est alors le seul repère. Le nombre d'analyses de la section reste dans les deux cas.
5. **Ne changent pas** : « Tout déplier » / « Réduire » ; l'en-tête de chaque document quand il y en a plusieurs
   (titre, patient, date) ; « Résultats partiels » ; les lignes de résultat (nom, code, « partiel », valeur, valeur
   secondaire, interprétation) ; la mise en évidence des seules valeurs signalées par le laboratoire (task-392) et
   la distinction anomalie / critique (task-467) ; la mention « Rattaché » d'un onglet de document ; la barre d'un
   document PDF (nom du fichier, bascule PDF / vue structurée, « Télécharger ») ; la vue HPRIM.
6. Le libellé du patient au-dessus des résultats est traité par task-542 (règle 17). Cette tâche n'y touche pas.

### Rien n'est perdu

| Aujourd'hui | Après |
|---|---|
| Barre : « N analyses » | retiré : chaque section donne son nombre d'analyses |
| Barre : nombre d'anomalies et icône | dans le bouton « Hors norme · N » |
| Barre : bouton « Hors norme » | gardé, il porte le nombre |
| Barre : « Tout déplier » / « Réduire » | gardé |
| Onglet Biologie : « N anomalies » | gardé quand un autre onglet est affiché ; retiré sur l'onglet ouvert |
| Section : nom, nombre d'analyses | gardé |
| Section : nombre d'anomalies | gardé pliée ; retiré dépliée |
| Documents, « Résultats partiels », lignes de résultat, « Rattaché », barre PDF, HPRIM | gardé |

Identifiants de test retirés avec leur élément : `biology-stat-total`, `biology-stat-abnormal`.

### Parcours e2e (catalogue `Api/Mail/e2e/scenarios.yml`)

- **E2E-BIO-011, v1, nouveau** — « Le filtre « Hors norme » compte les anomalies une fois ». Sur `cr-bio-hprim`
  (un potassium signalé « H » par le laboratoire, une glycémie hors de ses bornes sans indicateur, une créatinine
  partielle) : la barre de la vue Biologie porte « Hors norme · 1 », et n'écrit ce nombre nulle part ailleurs sur
  l'onglet ouvert. Le bouton ne laisse que le potassium ; un second clic rend toutes les valeurs.
- Clients : `angular: requis`, `mobile: requis`.

> **Arbitrage humain à confirmer avant `/start`** (décision de l'humain seul, catalogue e2e). Le mobile ne reçoit ce
> bouton qu'avec task-544. E2E-BIO-011 porte donc une **divergence temporaire `mobile`** : raison « le mobile adopte
> le bouton « Hors norme · N » avec task-544 », tâche `task-544`. Sans cet accord écrit ici, `/develop` n'écrit
> aucune divergence et s'arrête (`questions/task-543.md`).

Restent verts sans changer de version : E2E-BIO-003, E2E-BIO-008, E2E-BIO-009, E2E-BIO-010.

### Travail en parallèle de task-542

Les deux tâches peuvent tourner en même temps. Elles touchent le même gabarit `biology.component.html` à des endroits
différents (task-542 : le libellé du patient ; celle-ci : la barre et les sections), et le même catalogue e2e.

### Hors périmètre

- Le reste de la vue email : task-542. L'application mobile : task-544.
- Le contenu médical, son ordre, ses seuils, sa mise en évidence.

## Definition of Done

- [ ] Build passes : `nx build weda2` (0 erreur) ; api-mail inchangé hors catalogue e2e.
- [ ] Tests pass : `nx test mss-lib`, `nx test weda2` (0 échec) ; `ScenarioCatalogTests` d'api-mail verts.
- [ ] Aucun fichier modifié sous `Api/Mail/src`.
- [ ] Tests de composant de la vue Biologie, chacun vu rouge :
      - plus de « N analyses » dans la barre ;
      - le bouton s'écrit « Hors norme · 3 » pour 3 anomalies, « Hors norme » sans anomalie ; plus de pastille
        `biology-stat-abnormal` ;
      - le bouton filtre comme aujourd'hui, `aria-pressed` suit, et son nom accessible change avec son état ;
      - une section pliée porte son nombre d'anomalies, la même section dépliée ne le porte plus ; son nombre
        d'analyses est présent dans les deux cas ;
      - « Tout déplier » et le pliage d'un document fonctionnent comme aujourd'hui.
- [ ] Tests de composant du corps, chacun vu rouge : sur l'onglet Biologie ouvert, pas de « N anomalies » sur
      l'onglet ; sur un autre onglet, « N anomalies » est sur l'onglet Biologie.
- [ ] **Rien n'est perdu** : un test par ligne « gardé » de la table trouve l'élément à sa place.
- [ ] Les identifiants de test retirés sont exactement `biology-stat-total` et `biology-stat-abnormal`.
- [ ] Libellés en français, écrits comme les libellés existants du module MSS (pas de ngx-translate).
- [ ] Scénario E2E-BIO-011 ajouté dans `Api/Mail/e2e/scenarios.yml`, et implémenté dans chaque client où il est requis
      (weda2), vu rouge puis vert ; divergence temporaire `mobile` déclarée vers `task-544`, **si l'humain l'a
      accordée**.
- [ ] E2E-BIO-003, E2E-BIO-008, E2E-BIO-009 et E2E-BIO-010 verts sur weda2.
- [ ] Mesure (règle d'or 5), dans le `## Develop log`, sur le compte rendu de référence, avant et après : nombre de
      fois où le nombre d'anomalies est écrit sur l'onglet Biologie ouvert, sections dépliées.

## Manual Test Plan

- Backend : `cd Api/Mail && dotnet run --project src/AppHost` (profil de développement habituel).
- weda2 : `cd Client/Angular/front && npm run start:weda2`.
- Données : un compte rendu de biologie de plusieurs sections, avec au moins 3 valeurs anormales dans deux sections ;
  un compte rendu sans anomalie ; un mail qui porte un compte rendu de biologie et un autre document.

1. Ouvrir le compte rendu aux 3 anomalies, onglet Biologie. La barre porte « Hors norme · 3 » et « Tout déplier » ;
   elle n'écrit plus « N analyses ». L'onglet Biologie ne porte pas « 3 anomalies ».
2. Cliquer « Hors norme · 3 » : seules les 3 valeurs anormales restent. Recliquer : toutes reviennent.
3. Plier une section qui contient des anomalies : son en-tête affiche leur nombre. La déplier : le nombre disparaît,
   les lignes surlignées restent.
4. Passer sur l'onglet de l'autre document : l'onglet Biologie porte « 3 anomalies ». Revenir : il ne le porte plus.
5. Ouvrir le compte rendu sans anomalie : le bouton s'écrit « Hors norme », sans nombre.
6. Ouvrir un document PDF : sa barre montre toujours le nom du fichier, la bascule et « Télécharger ».

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : biologie médicale reçue en médecine de ville, par la messagerie MSSanté du cabinet.
- **Vague Ségur** : hors Ségur — ergonomie de la lecture, aucune exigence DSR nouvelle.
- **Exigences DSR honorées** : non applicable.
- **INS** : non applicable — aucune identité affichée, ajoutée ni retirée par cette tâche.
- **Authentification PS** : inchangée — session PSC (e-CPS) de la messagerie.
- **Habilitations** : inchangées.
- **Interop CI-SIS** : aucune — les résultats (CDA, HPRIM) sont lus comme aujourd'hui, rien n'est transformé.
- **Tracé PGSSI-S** : aucun acte nouveau (affichage seul).
- **Consentement patient** : non applicable.
- **Référentiels métier** : aucun changement — les codes d'interprétation du laboratoire et les codes LOINC sont
  lus comme aujourd'hui, et le calcul du nombre d'anomalies ne change pas.
- **Hébergement HDS** : inchangé — aucune donnée nouvelle.
- **AIPD / impact RGPD** : inchangée.

## Branches
> **Pré-flight** : bascule de `api-mail` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → develop @23b8a5ce ;
> `client-mobile` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → develop @2c1bc227 ;
> `client-angular` fix/hpf-task-538-recherche-de-patients-deux-lettres-au (task-538 en archived-) → feature/nova-mss-weda-integration @e5cd65be.

- `api-mail` (pushed) : feat/hpf-task-543-biologie-anomalies-comptees-une-fois — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/feat/hpf-task-543-biologie-anomalies-comptees-une-fois
- `client-angular` (pushed, TFS) : feat/hpf-task-543-biologie-anomalies-comptees-une-fois — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-543 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 53 s | — | — | — | — |
| **Total cycle** | | **53 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
