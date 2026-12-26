# task-614 — Tests manquants du rattachement patient

**Repos**: api-mail
**Couloir**: forge-3
**Dependencies**: task-613
**Epic**: E009
**Type**: chore

> Demande humaine du 2026-12-25. Section « Tests à ajouter » de l'épreuve « rattachement d'un document au bon patient » :
> `Docs/audits/epreuves/2026-12-24-rattachement-patient/rapport.md`.

## Constat

L'application se comporte bien dans les trois cas ci-dessous, mais **aucun test ne le vérifie** : une modification future
pourrait casser ces comportements sans que rien ne rougisse. Joué sur api-mail `c878088b` : chaque défaut a été introduit
dans une copie, et les suites `application`, `infrastructure`, `api` et `integration` sont restées vertes. Relu le
2026-12-25 sur la branche de task-612 : le code et les trous sont toujours là.

| Défaut introduit | Code | Effet si le code casse |
|---|---|---|
| **S10** : le message d'un patient remplace l'adresse déjà connue de sa fiche, ou ne complète plus une adresse absente | `MailRepository`, `else if (string.IsNullOrEmpty(patient.Email))` | la fiche perd l'adresse connue du patient |
| **R6** : un document à l'INS refusée n'est plus compté « à intégrer » quand le message est lu seul | `MailRepository.PopulateMailContentAsync` | voir ci-dessous |
| **S1** : une clé d'INS faite d'un chiffre et d'une lettre passe le premier contrôle | `PatientIdentityCheck.HasValidControlKey` | une erreur technique au lieu d'un refus |

**Portée de R6, précisée le 2026-12-25.** Le compteur est calculé à deux endroits. Celui des listes et de la lecture
courante est déjà testé. Celui du message lu seul n'atteint l'écran que par un chemin : quand une nouvelle version d'un
document ou une demande de suppression arrive, le message **d'origine** est renvoyé aux écrans ouverts par l'événement
`EmailsEnriched`. Un compteur faux y effacerait la pastille « à rattacher » de ce message, jusqu'au rechargement.

## Objectif

Les trois comportements actuels sont gardés par des tests permanents. **Aucun code de production ne change.**

## Règles vérifiées

1. Le message d'un patient complète l'adresse absente de sa fiche. Il ne remplace jamais une adresse déjà connue.
2. Un document qui n'est dans aucune fiche est compté « à intégrer », qu'il porte ou non une INS, et quel que soit le chemin
   de lecture du message.
3. Une INS dont la clé n'est pas faite de deux chiffres est refusée, sans erreur.

**Hors périmètre** : réunir les deux calculs du compteur ; les 42 autres erreurs de Stryker non rejouées contre les tests
d'intégration ; les tests de propriété, portés par task-612 et task-613.

## Definition of Done

- [ ] S1, test unitaire : deux cas ajoutés à `PatientIdentityCheckTests.HasValidControlKey_AWrongKeyOrShape_IsFalse`
      (`18504751234561A` et `1850475123456A1`)
- [ ] R6, test de dépôt : `GetMailAsync` d'un message dont le document porte une INS refusée et n'a pas de fiche rend
      `PendingIntegrationsCount` = 1
- [ ] R6, test d'intégration de bout en bout : un document à l'INS refusée est reçu, puis sa nouvelle version ;
      l'événement `EmailsEnriched` du message d'origine porte `PendingIntegrationsCount` = 1. Cas contraire : document d'origine
      rangé dans une fiche → 0
- [ ] S10, test d'intégration de bout en bout : le message d'un patient arrive ; l'adresse lue par la route patient est
      l'adresse déjà connue si la fiche en avait une, celle du message si la fiche n'en avait pas (chaîne vide et valeur nulle)
- [ ] Chaque test **vu rouge** en introduisant le défaut correspondant, puis le code restauré ; preuve au `## Develop log`.
      Les défauts S1 et S10 sont ceux du tableau ; R6 : ne compter que les documents sans fiche **et sans INS**
- [ ] `git diff` sur `src/` vide. Si un test révèle un vrai défaut : ne pas le corriger ici, écrire `questions/task-614.md`
- [ ] Données fictives, aucune INS réelle, aucun nouveau paquet
- [ ] Build et suite complète d'api-mail verts

## Manual Test Plan

Aucun écran ne change : la validation se fait sur les tests.

1. Dans `Api/Mail`, lancer `dotnet test HealthPlatform.Api.Mail.sln` : tout est vert.
2. Dans la PR, vérifier que seuls des fichiers sous `tests/` sont modifiés.
3. Lire au `## Develop log` la preuve rouge de chacun des trois défauts.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (réception des documents et messages de patients)
- **Vague Ségur** : V2 — intégration des documents au dossier patient, comportement inchangé
- **Exigences DSR honorées** : non applicable — aucun comportement nouveau, tests seulement
- **INS** : contrôle de la clé vérifié ; INS de test fictives
- **Authentification PS** : non applicable — inchangée
- **Habilitations** : non applicable — inchangées (règle 14)
- **Interop CI-SIS** : CDA R2 en lecture, inchangé
- **Tracé PGSSI-S** : non applicable — aucun acte nouveau
- **Consentement patient** : non applicable — aucun envoi
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — données de test fictives
- **AIPD / impact RGPD** : inchangé — aucun traitement nouveau

## Notes pour la chaîne

- Point de départ : `Docs/audits/epreuves/2026-12-24-rattachement-patient/RattachementTestsAjoutes.cs.txt`. Ces tests jouent
  sur une base en mémoire : ils ne remplacent pas les tests d'intégration demandés.
- task-613 change le code du message de patient, juste à côté de S10 : d'où la dépendance.
- Pas de scénario e2e : aucun parcours n'est créé ni modifié.

## Branches
> **Pré-flight** : bascule de `api-mail`, `client-mobile`, `dtos-mss` fix/hpf-task-613-patient-connu-par-son-message-nom-entier (task-613 en done-) → develop @229d86c6, @647253e7, @db403b16 ;
> `client-angular` même branche (task-613 en done-) → feature/nova-mss-weda-integration @f9d14b31.

- `api-mail` (pushed) : chore/hpf-task-614-tests-manquants-du-rattachement-patient — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/chore/hpf-task-614-tests-manquants-du-rattachement-patient

## Timings

*(généré par `tools/timing/report.sh --task task-614 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 40 s | — | — | — | — |
| **Total cycle** | | **40 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |
