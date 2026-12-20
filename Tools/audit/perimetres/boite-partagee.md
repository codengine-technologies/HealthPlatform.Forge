# Périmètre `boite-partagee` — rattacher une boîte, y accéder, imputer chaque acte (api-mail)

**Dépôts**: api-mail

Deuxième campagne (décision humaine du 2026-12-20). C'est la règle 14 : une base par boîte, l'opérateur MSSanté ouvre
l'accès, tout acte est imputé à son auteur réel. Un défaut ici ouvre les données de santé d'une boîte à une personne qui
n'y a plus droit, écrit ces données dans la mauvaise base, ou attribue un acte à quelqu'un qui ne l'a pas fait. C'est
une faute de confidentialité ou d'imputabilité (PGSSI-S), pas un simple bogue d'affichage.

## Ce qui est dans le périmètre

Dans `Api/Mail`, au commit audité :

- **Routes** de `AccountController` (`api/v1/account`) :
  - `GET mailboxes`, `GET mailboxes/directory` : la liste des boîtes rattachées et « Mes boîtes » publiées par l'Annuaire
    Santé ;
  - `POST mailboxes` : rattacher une boîte, par la liste de l'Annuaire ou par saisie libre (délégation) ;
  - `DELETE mailboxes/{tenantId}`, `POST mailboxes/{tenantId}/reauthenticate`, `PUT mailboxes/{tenantId}/default` ;
  - les routes `account/mailboxes/current/…` (`MailboxSenderIdentityController`, `MailboxTrackingStartController`,
    `MailboxAgingThresholdsController`) : réglages de la boîte courante.
- **Services** (`src/Application/Services/Mailboxes/`) : `MailboxManagementService`, `MailboxSelectionService`,
  `MailboxAccessGate`, `OperatorAccessProbe`, `OperatorVerdicts`, `SessionMailboxGuard`, `RedisSessionBindingStore`,
  `RequestIdentityServices`, `MailboxStreamAccessWatch`, `OnBehalfSender`, `AssistantAccessService` et
  `AssistantAccessRule` ; le domaine `MailboxAccessPolicy` (`src/Domain/Entities/TenantDb/`).
- **Registre et base de la boîte** : `TenantRegistrySynchronizer`, `PostgresTenantRegistryClient`, le nommage de la base
  par adresse, et le middleware `UserContextEnricherMiddleware`, qui fixe la boîte et l'identité de la requête.
- **Traçabilité** : `AuditService`, `AuditBackgroundService`, `PostgresAuditSink`, `MssAuditTrace`, et le chemin par
  lequel un acte (lecture, envoi, suppression, déplacement, étiquette, rattachement patient, réglage) reçoit son auteur.
- **Tests existants** sous `tests/` qui couvrent ces routes et services (`Services/Mailboxes/*`, `TenantRegistry/*`,
  `TenantDb/MailboxAccessPolicyTests`) : à lire pour savoir ce qui est déjà affirmé. Les doublures
  `PermissiveSessionMailboxGuard` et `StubMailboxSelectionService` de `mss.mail.api.tests` montrent ce que les tests
  d'API **ne** vérifient **pas**.

## Questions de fiabilité

1. **Une boîte, une base** : deux personnes rattachées à la même adresse (titulaire, délégataire, membre d'une adresse
   organisationnelle) obtiennent-elles toujours la même base ? Une variante d'écriture de l'adresse (casse, espaces,
   alias) peut-elle créer une seconde base, donc une copie des données de santé ? Une clé Redis ou un cache indexé
   autrement que par l'adresse peut-il mélanger deux boîtes ?
2. **Le verdict de l'opérateur** : chaque lecture ou écriture de la base d'une boîte passe-t-elle par un verdict favorable
   et **récent** de l'opérateur pour cette personne sur cette adresse ? Un refus, un `AuthFailing` ou une révocation
   ferment-ils tout, y compris un flux déjà ouvert (SSE, synchronisation, tâche de fond lancée par la personne) ? Un
   verdict en cache peut-il survivre à la révocation au-delà de la fenêtre prévue ?
3. **Le rôle** : le rôle de titulaire ne s'ouvre-t-il que par la liste de l'Annuaire Santé, jamais par la saisie libre ?
   Le rôle est-il requalifié à chaque ré-authentification ? Une adresse organisationnelle peut-elle obtenir un titulaire ?
4. **Le hors-ligne** : seul le titulaire, sur son adresse personnelle, lit-il hors ligne ? Un délégataire ou un membre
   peut-il lire sans session PSC valide, par un chemin qui ne passe pas par `MailboxAccessGate` ?
5. **L'auteur réel** : chaque acte est-il tracé au nom de la personne (RPPS, nom PSC, rôle, boîte, instant, action,
   objet), jamais au nom de la boîte ni du titulaire ? Un acte sans personne est-il tracé comme **acte système**, sans
   jamais emprunter l'identité de la dernière session ? Une trace peut-elle être perdue (canal plein, panne de la base
   d'audit) sans que l'acte échoue ?
6. **Ce qui appartient à la personne** : réglages et signatures restent-ils propres à la personne, sans fuite vers les
   autres personnes rattachées à la même boîte ? À l'inverse, une donnée de la boîte (message, document, patient,
   étiquette) peut-elle être écrite dans une base par personne ?
7. **Le détachement** : détacher une boîte, ou en changer la boîte par défaut, laisse-t-il une session, une liaison Redis
   ou une connexion IMAP de fond ouvertes sur l'ancienne boîte ?
8. **Règle 12** : chaque refus (boîte non rattachée, verdict défavorable, rôle insuffisant) sort-il en `ProblemDetails`
   typé, sans adresse d'un tiers, sans RPPS d'un tiers, sans donnée de santé ?

## Déjà connu

CODE-006 (audit E025, 2026-11-13 : acte sans auteur réel, donnée de la personne visible des autres) est **corrigé** par
task-472. Un finding qui le recoupe doit montrer que le défaut revient au commit audité, ou qu'il reste un chemin que
task-472 n'a pas fermé. Sinon, il est écarté comme déjà connu.

## Hors périmètre

L'envoi et les brouillons (campagne `envoi-brouillons`), la recherche, l'IA (hors `AssistantAccessRule`), la réception et
l'extraction CDA, les clients (mobile, Angular), le banc de charge, psc-auth-proxy et Keycloak (hors forge). Un défaut vu
en passant hors du périmètre se note en une ligne dans « Zones examinées », sans finding.
