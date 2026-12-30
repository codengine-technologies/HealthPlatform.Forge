# Règles — contacts, annuaire santé, ajout et modification d'un contact

Campagne `2026-12-30-contacts-annuaire`, api-mail `2ab636e0`. Statut : `écrite` (déjà énoncée, source citée), `validée`
(confirmée par l'humain), `proposée` (déduite par Claude). R1 à R7 validées par l'humain le 2026-12-30.

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Ce que le médecin saisit dans une fiche est enregistré tel quel, ou refusé avec un motif ; jamais effacé en silence | task-474 (texte gardé tel que saisi) ; étendue au téléphone, au RPPS et aux adresses par Claude | validée |
| R2 | Une modification du médecin n'est jamais effacée sans signal, ni par un document reçu, ni par une autre personne qui modifie la même fiche | `PractitionerContactService.cs:124` pour le document (il complète, ne remplace pas) ; « autre personne » laissé hors périmètre par task-379 | validée |
| R3 | Un praticien ou un patient cité par plusieurs documents, ou déjà importé de l'annuaire, n'a qu'une fiche, quelle que soit l'écriture de son numéro | task-473 (une fiche par numéro) ; RPPS à 11 ou 12 chiffres ajouté par Claude | validée |
| R4 | Deux personnes au RPPS différent ne deviennent jamais une seule fiche, même si elles partagent une adresse | déduite ; la fiche d'aide « contacts » décrit aujourd'hui le contraire pour l'import vCard | validée |
| R5 | Refaire deux fois ne change rien : relire le même document ou réimporter le carnet exporté laisse les fiches identiques | task-086 pour l'import (`VCardService.cs:14`) ; étendue aux documents par Claude | validée |
| R6 | La recherche du carnet trouve un contact par son nom, son prénom ou les deux, dans n'importe quel ordre, avec ou sans accents | déduite ; la fiche d'aide « contacts » décrit aujourd'hui le contraire | validée |
| R7 | Dans l'annuaire, chaque critère rempli compte ou est refusé avec un motif ; un praticien qui correspond est trouvé, avec toutes ses adresses, ou la recherche se dit incomplète | task-386 (recherche incomplète annoncée, boîtes de toutes les activités) ; critère mal écrit ajouté par Claude | validée |

## Générateurs

- **Gestes** (R1 à R5), sur la vraie base PostgreSQL et la vraie API : créer, modifier, mettre en favori, supprimer,
  importer et exporter le carnet, recevoir un document. Deux personnes sur la même boîte, écran périmé et gestes simultanés
  compris. Le document est joué à l'entrée du service de contacts, sans le bus de messages.
- **Textes** (R6), contre la vraie base : noms composés, particules, apostrophes, accents.
- **Annuaire simulé** (R7) : `FakeAnnuaireSante`, fidèle aux comportements mesurés sur l'annuaire réel (task-386). Aucun
  appel à l'annuaire national.

Défauts plausibles : RPPS écrit avec des espaces ou précédé de « 8 », adresse en majuscules, téléphone suivi de « poste 12 »,
adresse avec un accent, secrétariat partagé, praticien qui exerce dans deux lieux.

## Ce que ces règles ne couvrent pas

- L'import depuis l'annuaire vers le carnet : la fusion est faite par chaque client, pas par api-mail.
- La création à la main d'un contact déjà présent : l'application l'accepte aujourd'hui.
- Les groupes, l'adresse par défaut à la rédaction, les écrans.
- L'exactitude des données publiées par l'annuaire national.
- Le journal des actes (qui a modifié la fiche).
