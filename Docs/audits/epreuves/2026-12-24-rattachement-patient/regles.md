# Règles — rattachement d'un document au bon patient

Campagne `2026-12-24-rattachement-patient`, api-mail `c878088b`. Statut : `écrite` (déjà énoncée, source citée),
`validée` (confirmée par l'humain), `proposée` (déduite par Claude, à confirmer).

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Un document dont le nom ou la date de naissance contredit une fiche n'y est jamais rangé automatiquement | task-468, point 5 (INS et NIA seulement) | écrite |
| R2 | La règle R1 vaut aussi quand le document porte un numéro sans dire de quel type il est | décision humaine du 2026-12-24 | validée |
| R3 | Un document sans INS n'est jamais rattaché automatiquement et ne crée aucune fiche | task-176, `MailRepository.cs:485` | écrite |
| R4 | Pour un même patient, le classement final est le même quel que soit le document arrivé en premier | décision humaine du 2026-12-24 | validée |
| R5 | Un rattachement fait à la main reste, avec son auteur, quand le message est déplacé, relu ou reçu à nouveau ; un détachement aussi | task-453, `DocumentWorkStateRelinker.cs` | écrite |
| R6 | Un document reçu est soit dans le dossier d'un patient, soit dans la file « à intégrer », jamais nulle part | task-176, task-331 ; décision humaine du 2026-12-24 | validée |
| R8 | Un document dont le prénom contredit celui de la fiche n'y est jamais rangé automatiquement ; un prénom absent, ou une partie d'un prénom composé, ne contredit pas | décision humaine du 2026-12-24 (comparer le prénom) ; tolérance proposée par Claude | validée |
| R7 | Un geste fait sur un écran périmé est refusé et ne change rien ; un geste accepté porte le nom de son auteur | task-331, task-405, règle 14 | écrite |

## Générateur

**Gestes**, sur la vraie base PostgreSQL et la vraie API : recevoir un document (six formes d'identité : INS juste, clé
fausse, numéro sans type, identité provisoire, sans INS, message envoyé par le patient lui-même), recevoir à nouveau,
déplacer, rattacher, détacher, changer de patient, agir depuis un écran périmé. Deux personnes sur la même boîte. Défauts
plausibles d'un émetteur : numéro d'un proche, nom d'usage au lieu du nom de naissance, prénom et nom inversés, date
absente.

## Ce que ces règles ne couvrent pas

- L'extraction de l'identité depuis le fichier CDA ou HPRIM (HPRIM : task-611).
- Les écrans, et le choix que fait le médecin parmi les patients proposés.
- La vérification de l'INS auprès du téléservice national, absente de l'application.
