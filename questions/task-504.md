> **Résolu** le 2026-12-09 : `/develop task-504 --reprise` relancé par l'humain (reprise 2), correctifs 1 à 3 appliqués.
> Le point « délai de la bascule » n'a pas été tranché : l'option A (recommandée) est appliquée, et le point voyage
> dans la PR comme arbitrage ouvert (A3).

# task-504 — /e2e rouge : 3 parcours de la voie Angular (régression), corrigeables par une reprise

**Étape** : /e2e (2026-12-09). **Nature du blocage : régression** — 3 tests rouges aux deux essais sur la voie Angular.
La parité est verte, l'outillage a fonctionné, la voie mobile est verte (91 verts, 0 flaky).

La chaîne est arrêtée : aucune PR n'est ouverte, la task reste en `wip-*`. Le `## E2E log` du task file porte le
verdict de la porte.

## Constat

| Scénario | Test | Échec (extrait Playwright) |
|---|---|---|
| E2E-SETTINGS-007 | « paramètres — la page d'arrivée choisie ouvre la messagerie à l'entrée suivante, puis le tableau de bord au retour » (`functional.e2e.ts:11190`, test **neuf** de la task) | `Error: le tableau de bord est rendu` — `getByTestId('patient-widget')` : `element(s) not found`, 20 s (ligne 11211) |
| E2E-WEDA-004 | « weda — embarqué, la messagerie s'ouvre sur la page d'arrivée choisie par le praticien » (`functional.e2e.ts:11294`, test **neuf** de la task) | même assertion dans le cadre embarqué (ligne 11356) |
| E2E-MAILBOX-007 | « messagerie — après un changement de boîte, l'onglet Patients ne montre plus rien de la précédente » (`functional.e2e.ts:6303`, test **existant**, task-417) | `TimeoutError: locator.click` — le dossier INBOX du menu est introuvable, 15 s (`support/weda.ts:82`) |

Traces : `Client/Angular/front/e2e/mss-e2e/out/test-results/…/trace.zip` et `error-context.md` (vidés au prochain
run de la voie). Copie locale des `error-context.md`, des captures et du rapport :
`C:\Users\pasca\AppData\Local\Temp\claude\0206db1786f2c114\17723ffd-cc9b-487d-9d0d-0b4c2778b6c3\scratchpad\t504\e2e-angular-rouge1\`.

## Cause établie

### 1. E2E-SETTINGS-007 et E2E-WEDA-004 — défaut des tests, pas du produit

- L'écran est le bon : l'assertion d'URL (`/messagerie/dashboard`) passe, et l'instantané de page montre le tableau
  de bord complet.
- Le marqueur choisi pour dire « le tableau de bord est rendu », `patient-widget`, n'est rendu que s'il reste des
  **patients avec mails non lus** (`patient-widget.component.html` : `patient-widget-loading`, `patient-widget-empty`
  ou `patient-widget`). En suite complète, les parcours précédents ont tout lu : le widget affiche son état vide.
- Ces deux tests ont été vus verts, et prouvés rouges par mutation, **joués seuls** sur un banc neuf, où le seed
  laisse des non lus. Ils n'avaient jamais tourné dans la suite complète avant ce run.
- **Récidive d'une consigne existante** : `conventions/e2e.md`, `ancre-conditionnelle` (« une ancre est un élément
  rendu sans condition »), et `widget-patients-non-lus-trois-conditions`. Règle d'or 3 : la consigne n'a pas été
  appliquée au moment d'écrire le test.

### 2. E2E-MAILBOX-007 — course née du code de la task

- Avant la task, `MailboxSwitcherComponent` naviguait vers la page d'accueil de l'hôte dès la bascule faite.
- Depuis la task, il attend d'abord le réglage de la personne : `await this.landingPage.resolve()`, un appel HTTP
  sans cache, borné à 3 s (`LANDING_PAGE_READ_TIMEOUT_MS`), puis il navigue vers la page d'arrivée.
- Le test clique la seconde boîte puis navigue **aussitôt** vers `/messagerie/mail`, sans attendre la navigation de
  la bascule. Celle-ci arrive désormais après, et ramène au tableau de bord : le dossier INBOX n'y est pas.
  L'instantané de l'échec montre bien le tableau de bord de la seconde boîte.
- La consigne `accueil-selon-l-hote` demandait déjà d'« attendre d'avoir quitté l'écran de départ, puis naviguer
  explicitement ». Le test ne le faisait pas ; le délai ajouté par la task a rendu la course perdante à chaque fois.

## Correctifs proposés (reprise)

1. **E2E-SETTINGS-007 et E2E-WEDA-004** : remplacer `patient-widget` par une ancre rendue sans condition sur le
   tableau de bord (par exemple `bio-ack-kpi-tile`, déjà utilisé par le test du tableau de bord), aux trois endroits
   (lignes 11209, 11284, 11354). Rejouer les mutations de la preuve rouge, puis les deux scénarios **dans la suite
   complète**, pas seuls.
2. **E2E-MAILBOX-007** : après le clic sur la seconde boîte, attendre la page d'arrivée (`/messagerie/dashboard` en
   weda2 autonome sans choix) avant `spaNavigate('/messagerie/mail')`. Vérifier le même geste dans l'autre test qui
   change de boîte (`functional.e2e.ts:4627`), vert à ce run.
3. **Prévention (règle d'or)** : incrémenter `ancre-conditionnelle` et `accueil-selon-l-hote` dans
   `conventions/e2e.md` (récidives task-504), et y ajouter la leçon de ce run : un scénario neuf se rejoue au moins
   une fois **après** les autres, parce qu'un banc neuf porte des données que la suite complète a consommées.

## Point à trancher par l'humain (ne bloque pas la reprise)

Le correctif 2 répare le test. Il laisse un effet visible du produit : entre le clic sur une boîte et la navigation,
l'écran de l'ancienne boîte reste affiché le temps de lire le réglage (quelques dixièmes de seconde en général, 3 s
au plus si la lecture traîne), et une navigation faite par la personne pendant ce délai est écrasée.

- **Option A (recommandée)** : garder ce comportement, le test attend la page d'arrivée. Le délai normal est
  imperceptible, et la bascule mène bien à la page choisie.
- **Option B** : naviguer aussitôt vers la page de l'hôte, puis corriger vers la page choisie une fois le réglage lu.
  Pas de délai, mais un passage visible par le tableau de bord quand la personne a choisi la messagerie — ce que le
  scénario E2E-SETTINGS-007 interdit à l'entrée.

## Pour relancer

`/develop task-504 --reprise` avec les correctifs 1 à 3 pour périmètre, puis la boucle courte (`/review --code`) et
la chaîne (`/sonar` et les lints skipperont ou réutiliseront leur vert, `/e2e` rejouera la voie Angular ; la voie
mobile est réutilisée si api-mail et client-mobile ne changent pas).
