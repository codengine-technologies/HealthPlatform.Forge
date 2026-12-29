# task-631 — Aide : la forge tient la documentation complète et à jour

**Repos**: forge
**Couloir**: desktop-dev-x2c
**Dependencies**: done-task-630
**Type**: feat
**Catégorie**: FEATURE
**Priorité**: haute
**Epic**: E030

## 🩺 Explication métier — Point de vue du médecin

Une aide périmée est pire que pas d'aide : elle vous donnerait une réponse fausse avec assurance. La forge doit donc
mettre la documentation à jour en même temps que l'application, et savoir ce qui n'est pas encore documenté.

## Objectif

Un outil dit quelles fiches manquent et lesquelles sont périmées. Une task qui change un comportement met sa fiche à jour
dans la même livraison. Sans cela, `/review` refuse la PR.

## Règles métier

- **R1 — Complète, mesurée.** La documentation est complète quand chaque élément suivant est couvert par une fiche ou
  écarté avec une raison écrite :
  - chaque écran et chaque action visible du web et du mobile (bouton, menu, case, onglet), **relevés dans le code des
    clients** ;
  - chaque scénario e2e du catalogue ;
  - chaque réglage des écrans « Paramètres » du web et du mobile ;
  - chaque message d'erreur que le médecin peut lire.
  Les scénarios seuls ne suffisent pas : le 2026-12-29, plus de vingt fonctions accessibles n'avaient aucun scénario
  (documents en double, oppositions du patient, envois en attente, export du carnet…).
- **R2 — Périmée.** Une fiche est périmée si :
  - un scénario cité a changé de version ;
  - un libellé cité entre guillemets n'existe plus dans l'application qu'elle décrit.
- **R3 — Une task, sa fiche.** Une task qui ajoute ou monte un scénario, ou change un libellé cité, met la fiche à jour dans
  la même livraison. `/develop` le fait, `/review` le vérifie.
- **R4 — Blocage limité à la task.** `/review` refuse pour les fiches que **cette** task rend périmées et pour les
  scénarios qu'**elle** ajoute. Un manque plus ancien est listé, jamais bloquant.
- **R5 — Un comportement qui change monte la version de son scénario.** C'est déjà la règle ; `/review` la vérifie, car
  un changement sans nouvelle version échapperait à R2.
- **R6 — Une fiche seule reste légère.** Une task limitée à un client reçoit une branche api-mail pour sa fiche. Si api-mail
  ne change que dans le dossier des fiches : pas de `/sonar`, de `/mutation` ni de rejeu e2e pour cette raison ; seuls le
  build et les tests des fiches sont joués.
- **R7 — La nuit constate.** Le compte rendu de la nuit e2e donne le nombre de fiches périmées et de manques. Il ne bloque
  rien et ne modifie rien.

## Périmètre

- Outil `Tools/aide/` : `check` (périmé), `couverture` (manques), avec ses tests. Il lit api-mail et les deux clients.
- Playbooks `/po`, `/develop`, `/review`, `/correctif`, compte rendu de nuit, `CLAUDE.md`.
- Une liste d'éléments écartés, avec leur raison.

**Hors de la task** : écrire les fiches manquantes (task-632 et 633). Pas de graphe (décision humaine du 2026-12-29).

## Definition of Done

- [ ] Tests de l'outil verts, chacun vu rouge : version de scénario changée, libellé disparu, scénario sans fiche, écran ou
      action sans fiche, réglage sans
      fiche, message d'erreur sans fiche, élément écarté sans raison.
- [ ] Un libellé composé à l'affichage (nombre, nom) ne donne pas de fausse alerte : cas testé.
- [ ] Une source introuvable est une **erreur d'outil**, jamais un feu vert.
- [ ] L'outil passe sur les deux fiches de task-630 sans fausse alerte.
- [ ] Contrôle de l'inventaire : il retrouve toutes les fonctions listées sous « Fonctions sans scénario » dans task-632 et
      task-633, sans qu'elles soient écrites dans l'outil. Une fonction non retrouvée est un défaut de l'outil.
- [ ] La liste des fonctions sans scénario e2e est publiée : c'est aussi un trou du filet, à trier par l'humain.
- [ ] `couverture` publie le premier état : nombre d'éléments couverts, écartés, manquants, par domaine.
- [ ] `/develop`, `/review` et `/correctif` portent la règle et sa trace : une ligne `Aide : fiche mise à jour | sans objet`.
- [ ] Preuve à blanc : une branche d'essai qui monte un scénario sans toucher la fiche est refusée ; avec la fiche, elle passe.
- [ ] Mesure : durée du contrôle, et nombre de refus pour fiche oubliée, relus après 10 tasks (règle d'or 5).
- [ ] Relecture humaine avant le push : plan de contrôle (règle d'or 7).

## Manual Test Plan

1. Lancer la commande de couverture : elle liste les manques par domaine.
2. Changer un libellé cité dans une fiche, relancer le contrôle : la fiche et le libellé sont nommés.
3. Annuler le changement : le contrôle repasse au vert.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : hors couloir — documentation du logiciel
- **Vague Ségur** : hors Ségur — aucune exigence visée
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non applicable — aucun patient manipulé ; les exemples sont fictifs
- **Authentification PS** : non applicable — aucun accès nouveau
- **Habilitations** : non applicable — aucune donnée de boîte lue ni écrite
- **Interop CI-SIS** : non applicable — aucun échange
- **Tracé PGSSI-S** : non applicable — aucun acte sur une boîte
- **Consentement patient** : non applicable
- **Référentiels métier** : aucun
- **Hébergement HDS** : non — aucune donnée de santé dans les fiches
- **AIPD / impact RGPD** : inchangé — aucun traitement de donnée personnelle
