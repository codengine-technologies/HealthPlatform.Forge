Résolu — B (décision humaine du 2026-12-15)

client-blazor sort de task-530 ; la PR api-mail + dtos-mss part seule. Une task séparée remettra client-blazor à niveau
(DTO, identité d'expéditeur par boîte, retrait de la page de gestion). Les changements client-blazor faits avant la
décision sont gardés sur la branche locale non poussée `local/task-530-blazor-hors-perimetre` (forge-1).

---

# task-530 — client-blazor ne compile pas sur le paquet DTO publié par la task

**Étape** : `/develop`, Step 5a (client-blazor), couloir forge-1, 2026-12-15.

## Constat

La task demande de publier `dtos-mss` sans `ManagementDtos.cs` et de monter client-blazor sur cette version (règle 4,
DOD). C'est fait côté DTO (665.0.0) et api-mail (662 → 665, poussé). client-blazor, lui, était sur **533.0.0** :

1. **533.0.0 n'existe plus sur le flux GitHub Packages.** `develop` de client-blazor ne restaure déjà plus (NU1603 en
   erreur : 654 est résolu à la place), indépendamment de cette task.
2. Monté sur 665, client-blazor ne compile pas : `UserSettingsDto.SenderIdentity` a été retiré par **task-404** (l'identité
   d'expéditeur devient une donnée de la boîte : `MailboxSenderIdentityDto`, `GET|PUT api/v1/account/mailboxes/current/sender-identity`,
   code `MAILBOX_SENDER_IDENTITY_HOLDER_ONLY`). client-blazor n'a jamais été adapté : 5 erreurs dans
   `SettingsComponent.razor` (section « Identité expéditeur ») et `NewMailComponent.razor` (nom d'affichage et gabarits).
3. Une alerte de sécurité (GHSA-rqwp-67g9-2w53, `Microsoft.Extensions.Validation` 10.0.3) bloque aussi la restauration ;
   corrigée localement par un pin 10.0.16 (même voie que les pins existants), non commitée.

Adapter client-blazor à l'identité d'expéditeur par boîte change un comportement visible (écran de réglages, envoi), avec la
règle « titulaire seul ». C'est hors du périmètre de task-530 (règle 6) : la forge ne l'élargit pas seule.

## Décision attendue

- **A.** Élargir task-530 : la forge adapte client-blazor à l'identité d'expéditeur par boîte (lecture et modification
  par la nouvelle route, refus `MAILBOX_SENDER_IDENTITY_HOLDER_ONLY` affiché), avec tests, en plus du retrait de la page.
- **B.** Retirer client-blazor de task-530 (et la règle 4 pour lui) : la PR api-mail + dtos-mss part seule ; une task
  séparée remet client-blazor à niveau (DTO, identité par boîte, retrait de la page de gestion). Conséquence : tant que
  cette task n'est pas mergée, la page `/Management` de client-blazor appelle des routes qui rendent 404.
- **C.** Autre (par exemple : client-blazor n'est plus maintenu et sort de la forge).

## État des dépôts

- dtos-mss : `fix/hpf-task-530-…` poussée (f1463d2), paquet 665.0.0 publié.
- api-mail : `fix/hpf-task-530-…` poussée (23d4a5b, 5bcfb53). Build vert ; suite complète verte avant le bump DTO.
- client-blazor : `fix/hpf-task-530-…`, **changements non commités** dans l'arbre de travail (retrait de la page, bump,
  pin de sécurité, test `ManagementPageRemovedTests`). Build rouge (point 2).
- Task en `wip-` ; relance après décision : `/pilote --reprendre task-530` ou `/develop task-530 --reprise`.
