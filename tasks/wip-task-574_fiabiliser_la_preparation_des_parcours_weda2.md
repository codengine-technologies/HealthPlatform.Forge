# task-574 — Fiabiliser la préparation des parcours weda2

**Repos**: client-angular
**Couloir**: forge-2
**Single frontend**: true
**Dependencies**: aucune

## Objectif

En tant que responsable de la recette, je veux que les préparatifs du banc weda2 permettent de
vérifier le parcours demandé et qu’une vraie indisponibilité reste visible. Seul le harnais de
test Angular est concerné. Ni parcours métier, ni contrat, ni application mobile à modifier.

Le 20 décembre sur forge-1, pendant task-556, les deux essais de E2E-INBOX-002 v1 ont échoué
dans OtherDevice.userSettings avant la première action au clavier. Playwright signale
`apiRequestContext.get: socket hang up` sur `GET /api/v1/Settings/getsettings`, sans réponse HTTP.
Le montage partagé attend la disponibilité de la racine weda2. Les préparatifs passent ensuite
par le proxy HTTPS de développement sur 4200 vers le serveur local sur 5052. La voie mobile et
les autres parcours weda2 passent. Le journal AppHost ne permet pas de localiser la coupure.
Le registre de conventions/e2e.md signale des coupures semblables sur d’autres préparatifs,
y compris en voie seule. Ne pas présumer que la concurrence explique à elle seule le défaut.

## Gherkin

Voir `tests/Features/Mss/BrowserTestPreparation.feature`.

## Definition of Done

- [ ] Localiser la rupture entre préparation Playwright, serveur de développement et backend
  local sur une reproduction instrumentée. Comparer le premier appel aux réglages en montage
  commun et seul. Consigner les observations sans en-têtes sensibles.
- [ ] Corriger le harnais commun de préparation, avec test déterministe vu rouge avant correction
  puis vert. Couvrir une coupure pendant la préparation et une indisponibilité persistante.
  Une erreur réelle reste bloquante et compréhensible. Ne pas répéter une écriture à l’aveugle.
- [ ] Garder le trajet réel du navigateur, les identités de test distinctes, les assertions et
  les délais métier. Aucune quarantaine, aucun contournement, aucun relèvement des retries.
- [ ] Build et suite weda2 verts. Socle vert sur les deux voies. Rejouer explicitement
  E2E-INBOX-002 v1 sur montage commun puis seul, observer les assertions clavier et le
  rétablissement des réglages. Vérifier la parité et le démontage à chaque passage.
- [ ] Aucun changement de comportement exposé par le serveur ni de parcours médecin,
  donc aucun nouvel identifiant de catalogue ni changement de version.
- [ ] Aucun secret ni donnée de santé dans le rapport ou les journaux ajoutés.

## Manual Test Plan

1. Sur un banc libre avec les seules identités synthétiques, lancer les deux clients avec le
   socle et E2E-INBOX-002. Vérifier que la préparation aboutit, que la sélection au clavier
   s’exécute et que les réglages initiaux sont rétablis. Refaire le contrôle avec weda2 seul.
2. Sur le double de test prévu, simuler une coupure puis une indisponibilité persistante.
   Vérifier le résultat explicite de la préparation, sans faux vert ni action dupliquée.
3. Vérifier la libération des ports et des conteneurs et l’absence de secret dans le diagnostic.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** — hors couloir, outillage interne de recette.
- **Vague Ségur** — hors Ségur, aucun acte clinique.
- **Exigences DSR honorées** — non applicable, pas de modification produit.
- **INS** — non applicable, aucune identité patient réelle.
- **Authentification PS** — non applicable, banc isolé avec comptes synthétiques, aucun changement PSC ou eIDAS.
- **Habilitations** — non applicable, droits et délégations inchangés.
- **Interop CI-SIS** — non applicable, aucun échange clinique modifié.
- **MSSanté** — banc local uniquement, aucun envoi à une boîte réelle.
- **Tracé PGSSI-S** — aucun événement métier ajouté, accès et conservation des traces inchangés.
- **Consentement patient** — non applicable, aucun partage patient.
- **Référentiels métier** — aucun.
- **Hébergement HDS** — non applicable, aucune donnée de santé personnelle.
- **Sécurité et confidentialité** — conserver la protection des échanges et masquer secrets, identifiants et contenus.
- **AIPD / impact RGPD** — inchangé, aucun nouveau traitement de données personnelles.

## Timings

*(généré par `tools/timing/report.sh --task task-574 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 1 min 41 s | — | — | — | — |
| **Total cycle** | | **1 min 41 s** | **0 (0.0 s)** | **0 (0.0 s)** | **0 (0.0 s)** | |

## Branches
- `client-angular` (pushed, TFS) : fix/hpf-task-574-fiabiliser-la-preparation-des-parcours — depuis feature/nova-mss-weda-integration @54f54a75
