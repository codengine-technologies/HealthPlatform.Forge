# task-652 — Une pièce jointe listée s'ouvre, et le ZIP n'est jamais incomplet en silence

**Repos**: api-mail, client-angular, client-mobile
**Couloir**: forge-4
**Dependencies**: task-647
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: normale
**Epic**: E009

> Décisions humaines du 2026-12-31, constats **E3, E4, E6 et E7** de l'épreuve « pièces jointes » :
> 1. un message joint se télécharge en `.eml`, **d'un bloc** ;
> 2. une pièce sans nom est listée et s'ouvre avec un **nom de remplacement** ;
> 3. un ZIP incomplet est **refusé, ou livré avec un avertissement**, jamais incomplet en silence.
>
> **Source** : `Docs/audits/epreuves/2026-12-31-pieces-jointes-mime/` (commit `ea255ecf`), `rapport.md`, sur api-mail `e81b534d`.
> **Dépendance** : task-647 change la liste des pièces, dans le même code. À démarrer après son merge.

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Un confrère vous transfère un message en pièce jointe, avec deux comptes rendus. Vous choisissez de tout télécharger.

### Le problème

Le message joint est dans la liste, mais ne s'ouvre jamais. Le ZIP s'enregistre normalement, avec une pièce de moins.

### Le risque pour vous

Vous croyez avoir tout archivé, et il manque un document.

### Le comportement attendu

Chaque pièce de la liste s'ouvre. Si une pièce ne peut pas être lue, l'application vous le dit au lieu de l'oublier.

## Constats à corriger

| Constat | Règle | Effet pour le médecin | Site (api-mail `e81b534d`) | Graines |
|---|---|---|---|---|
| **E3**, majeur, occasionnel | R2 : toute pièce listée s'ouvre et donne le fichier envoyé | un message joint ne s'ouvre jamais : rien sur le mobile, erreur générale sur le web ; le transfert est refusé | `ImapService.cs:3838` et `:3757` | 40000055 |
| **E7**, majeur, occasionnel | R3 : « Tout télécharger » contient tout, ou prévient | le ZIP a une pièce de moins, parfois aucune, sans avertir | `src/Api/Controllers/V1/MailController.cs:1076` ; `src/Application/ServiceImplementation.cs:210` | 40000055, 40000011, 20000087 |
| **E4**, majeur, rare | R1 : chaque fichier reçu est listé, avec son nom | une ligne sans nom, impossible à ouvrir | `src/Application/Helpers/EmailAddressHelper.cs:111` | 20000014 |
| **E6**, mineur, rare | R2 | une pièce vide donne une erreur ; le médecin réessaie sans fin | `ImapService.cs:3757` | 40000011 |

`ImapService.cs` est dans `src/Application/Services/Implementation/`.

## Règles

1. Un message joint se télécharge entier, en un seul fichier `.eml`, avec ses propres pièces. Son nom vient de la pièce, ou à défaut d'un
   nom de remplacement. Il n'est pas ouvert dans l'application.
2. Une pièce sans nom reçoit un nom de remplacement stable, le même dans la liste, le téléchargement, le ZIP et le transfert. Reprendre
   celui de l'envoi depuis task-579 (« piece-jointe »), avec l'extension du type quand il est connu.
3. Plusieurs pièces sans nom s'ouvrent chacune avec leur contenu.
4. Une pièce de 0 octet est un fichier vide, pas une erreur. Une lecture ratée reste une erreur.
5. **ZIP** : si une pièce ne peut pas être lue, soit le téléchargement est refusé avec un motif lisible, soit il est livré et l'**écran**
   dit quelle pièce manque. Un simple fichier d'avertissement dans le ZIP ne suffit pas.
6. Pièce illisible parce que la messagerie est coupée : la réponse dit que la messagerie ne répond pas (503), pas « erreur inattendue ».
7. Un transfert accepte les messages joints, les pièces sans nom et les pièces vides.

**Piste pour le ZIP** : aujourd'hui, les en-têtes partent avant la lecture des pièces, donc l'erreur ne peut plus être dite. Le ZIP est
pourtant déjà préparé en entier avant d'être envoyé (`FileBufferingWriteStream`). Le préparer avant de répondre permet de refuser,
sans tout garder en mémoire. `/develop` choisit entre refus et avertissement, et l'écrit dans la PR.

## Tests rouges à intégrer (4 tests)

`PiecesJointesTestsRouges.cs.txt` : `Constat_E3_…`, `Constat_E4_…`, `Constat_E6_…`, `Constat_E7_…`. Ils utilisent les aides de
`PiecesJointesTestsVerts.cs.txt`.
- Deux tests existants fixent l'erreur d'E3 (`…WhenDownloadedEntityIsNotAMimePart_ReturnsError`) : à adapter.
- `Constat_E10` (le PDF ne cite pas une pièce sans nom) a la même origine qu'E4 et passera sans doute au vert. Il est au registre :
  l'intégrer s'il passe, ne rien élargir sinon.

## Hors périmètre

- **Non retenus par l'humain** : E5 (nom avec « %20 ») et E12 (homonymes dans la conversation).
- Au registre : E9 (nom avec une barre), E11, E13, E14.
- Lire un message joint dans l'application.

## Definition of Done

- [ ] Build et tests verts sur chaque dépôt touché
- [ ] Les 4 tests rouges sont intégrés, vus rouges, puis verts (règle 1b)
- [ ] Le `.eml` téléchargé se relit comme un message : objet, texte et pièces d'origine
- [ ] Deux pièces sans nom dans le même message : deux noms affichés, deux contenus justes, ZIP compris
- [ ] ZIP avec une pièce illisible : refus ou avertissement lu dans la vraie réponse ; messagerie coupée : 503 et son code
- [ ] ZIP complet : même contenu qu'avant, pièces de même nom comprises ; mémoire bornée sur de grosses pièces
- [ ] Transfert d'un message joint, d'une pièce sans nom et d'une pièce vide : reçus par le destinataire
- [ ] Web et mobile, tests unitaires vus rouges : un `.eml` se télécharge, et un ZIP refusé ou incomplet s'annonce en clair
- [ ] Scénario **E2E-ATTACH-005** ajouté, `mobile: requis`, `angular: requis`, vu rouge : un message porte un message joint et un PDF ; le
      `.eml` se télécharge, et le ZIP contient les deux
- [ ] Fiche d'aide `pieces-jointes.md` : la phrase « elle manque dans le ZIP sans avertissement » est remplacée ;
      `python Tools/aide/aide.py check --task task-652` vert
- [ ] Aucun nom de fichier ni donnée de santé dans les journaux

## Manual Test Plan

1. Lancer l'application comme d'habitude, sur une boîte de test, sur le web puis sur le mobile.
2. Depuis un autre logiciel, envoyer un message fictif avec un message transféré « en pièce jointe » et un PDF.
3. Télécharger le message joint : un fichier `.eml` arrive et s'ouvre dans un logiciel de messagerie.
4. Choisir « Tout télécharger (ZIP) » : les deux fichiers y sont.
5. Avec l'équipe de test, recevoir une pièce sans nom et une pièce vide : les deux ont un nom et s'ouvrent.
6. Avec l'équipe de test, couper la messagerie puis demander le ZIP : l'écran dit que la messagerie ne répond pas.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — correctif de fiabilité d'une fonction existante
- **Vague Ségur** : hors Ségur — aucune exigence nouvelle
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucune identité de patient lue ni modifiée
- **Authentification PS** : inchangée — PSC (e-CPS ou CPS)
- **Habilitations** : inchangées — personnes rattachées à la boîte, accès ouvert par l'opérateur (règle 14)
- **Interop CI-SIS** : lecture inchangée des documents CDA, HPRIM et XDM
- **Tracé PGSSI-S** : inchangé — chaque acte est tracé au nom de la personne qui l'a fait (règle 14)
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : inchangé — aucun nouvel emplacement de données
- **AIPD / impact RGPD** : inchangé — aucune donnée nouvelle

## Branches
> **Pré-flight** : bascule de `api-mail` chore/hpf-task-643-tests-de-l-epreuve-actions-groupees (task-643 en archived-) → develop @0b3ce618.
- `api-mail` (pushed) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et — https://github.com/nova-weda/HealthPlatform.Api.Mail/tree/fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et
- `client-mobile` (pushed) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et
- `client-angular` (pushed, TFS) : fix/hpf-task-652-pieces-jointes-qui-ne-s-ouvrent-pas-et — depuis feature/nova-mss-weda-integration

## Timings

*(généré par `tools/timing/report.sh --task task-652 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 57 s | — | — | — | — |
| **Total cycle** | | **57 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
