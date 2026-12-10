# task-473 — Archivage dans « Envoyés » persisté : « rejoué au démarrage » demande de persister des secrets

**Étape** : /develop (2026-12-10). **Nature du blocage : la règle 2 de la task contredit les règles de sécurité en
place.** Une décision humaine est requise sur ce seul point.

Tout le reste de la task est fait, testé (chaque correctif vu rouge) et poussé sur
`feat/task-473-envoi-et-synchronisation-jamais-deux` (voir le `## Develop log`) : double envoi, connexion SMTP, file des
drapeaux, purge bornée à `UIDNEXT`, `UIDVALIDITY` au premier plan, état de synchro Redis, verrou à jeton, client IMAP sous
verrou, contacts uniques (migration), heures de Paris, règle 14. La task reste en `wip-*`, aucune PR n'est ouverte.

## Le point bloquant

Règle 2 de la task : « L'intention d'archiver est enregistrée avant la réponse au client, et **rejouée au démarrage**
jusqu'à réussite ; un APPEND réussi n'est jamais rejoué. » DoD : « l'hôte s'arrête pendant l'archivage ; au
redémarrage, le message est dans « Envoyés », une seule fois. »

Rejouer un `APPEND` dans « Envoyés » exige d'ouvrir la boîte **au nom de la personne** : la messagerie MSSanté n'accepte
que son jeton PSC (XOAUTH2). Or, au démarrage, aucune requête ne porte ce jeton, et le code l'interdit par conception :

- le jeton PSC n'est gardé qu'**en mémoire** (`PscTokenProvider`, `IMemoryCache`), jamais dans Redis ni en base ;
- l'obtenir auprès du proxy exige la paire (`ProxySessionId`, **jeton Keycloak** de la personne) : contrôle de liaison
  RG-L1. Le jeton Keycloak est un porteur de quelques minutes ;
- `UserContextInfo.CopyIdentityTo`, ce que la file de fond recopie aujourd'hui, transporte justement le jeton Keycloak,
  le mot de passe et les chaînes de connexion. Le persister reviendrait à ranger des secrets en clair dans Redis
  (convention `cle-a-cote-du-secret`).

## Options

1. **Recommandée — l'intention persistée sans aucun secret, rejouée à la première session de la boîte après le
   redémarrage.** Le message (MIME) et son Message-ID sont enregistrés dans la base de la boîte avant la réponse au
   client. Au redémarrage, rien n'est perdu ; le rejeu part dès la première activité authentifiée de la boîte (une
   requête de la personne, ou la synchro de fond qu'elle lance), avec une garde d'idempotence : le Message-ID est
   cherché dans « Envoyés » avant tout `APPEND`, et l'intention est effacée après un `APPEND` réussi. Écart avec la
   lettre de la task : « au démarrage » devient « à la première session après le redémarrage ». Le test de la DoD
   devient : arrêt pendant l'archivage, redémarrage, première requête de la personne, message dans « Envoyés » une fois.
2. **Persister aussi de quoi s'authentifier** (`ProxySessionId`, sous de Keycloak, jeton Keycloak), chiffrés dans Redis,
   pour rejouer vraiment au démarrage. Contraire aux règles actuelles (jetons en mémoire seulement), et fragile : le
   jeton Keycloak aura souvent expiré au redémarrage, le rejeu échouerait et retomberait sur l'option 1.
3. **Garder l'archivage en mémoire** et signaler au médecin un « Envoyés » incomplet (bandeau, liste des envois non
   archivés). Le message n'est jamais copié automatiquement.

## Second point, à confirmer (fait, pas bloquant)

Règle 5 de la task : « la génération entre dans les clés de cache du contenu et du résumé ». J'ai obtenu la même
protection autrement : la `UIDVALIDITY` est confrontée sur les deux chemins avant toute adoption, et la purge d'une
génération évince le contenu et le résumé en cache de chaque UID purgé. Mettre la génération dans la clé exigerait une
lecture en base à chaque ouverture de message et dans les huit sites d'éviction, pour la même garantie (la génération
connue ne change qu'à la confrontation). Prouvé par `UidValidityForegroundEndToEndTests` (mutation de l'éviction rouge).
Dites-moi si vous voulez quand même la génération dans la clé.

## Ce qui débloque

Répondre 1, 2 ou 3 (et oui/non sur le second point), puis relancer `/develop task-473` : la reprise n'implémente que
l'archivage persistant, puis la chaîne continue (`/review --code`, `/sonar`, `/e2e`, `/review`).
