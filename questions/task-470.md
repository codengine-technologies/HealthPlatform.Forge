Résolu — A, sixième reprise limitée à B9 (décision humaine du 2026-12-16)

> L'humain autorise une sixième reprise au-delà du plafond de 5 (règle 13), limitée à B9 : normaliser les fins de
> ligne comme le navigateur avant le décodage, avec un test unitaire et une variante du test d'intégration, vus
> rouges, et resserrer la borne du test 4723 (S3). Rien d'autre n'entre dans cette reprise. La chaîne va ensuite au
> bout.

# task-470 — Arbitrage : plafond de 5 reprises atteint, un constat de sécurité corrigeable reste ouvert (B9)

**Étape** : `/review task-470 --code`, passage 6, après la reprise 5.
**Couloir** : forge-3. **Reprises** : 5 sur 5 (plafond de la règle 13).
**État** : la task est en `wip-`. Rien n'a été mergé et aucune PR n'est ouverte. api-mail est à `344627ca`, avec la
suite complète verte.

## Ce que la reprise 5 a réglé

La décision du 2026-12-16 (option A, avec ses deux exigences) est tenue, et la revue l'a vérifiée :
- **Le délai de 2 s couvre tout** : estimation, analyse, parcours, et écriture des attributs d'un élément.
  - La revue a rejoué six formes pathologiques : toutes sont servies entre 1,15 et 2,2 s.
  - Une imbrication évidente est servie en texte en 38 ms.
  - Aucun trou hors délai n'a été trouvé.
- **L'estimateur n'est plus présenté comme une garantie.**
- **Surcoût mesuré sur des mails courants** (newsletter, Outlook, mail simple, six comptes rendus CDA) : +0,5 à
  +1 ms. La sortie est identique à `develop`.
  - Le détail est dans le `## Develop log`, section « Reprise 5 ».
  - Un budget proportionnel à la taille a été essayé, puis retiré : le premier mail après un démarrage partait en
    texte.
- **Défaut trouvé grâce à la mesure, et corrigé** : la mise en forme des comptes rendus CDA était perdue. La
  feuille de style de la transformation était rejetée à tort.

## Le constat ouvert

**B9** : en mode document médical, un échappement CSS suivi d'un retour chariot et d'un saut de ligne passe le
filtre. La revue l'a vérifié dans un vrai navigateur : une image distante est alors chargée à l'ouverture d'un
compte rendu.
- Ce défaut existait déjà avant la task. Le correctif de la reprise 5 l'a réduit sans le fermer.
- Le correctif est identifié et court : normaliser les fins de ligne comme le navigateur avant le décodage. Il
  s'accompagne d'un test unitaire et d'une variante du test d'intégration existant, vus rouges.
- Il est corrigeable par la forge, mais la task a atteint le plafond de 5 reprises.

## Décision demandée

- **A — autoriser une sixième reprise, limitée à B9** (recommandé). La forge corrige B9, avec la preuve rouge, et
  resserre la borne du test 4723 (suggestion S3). Puis la task repasse en revue et la chaîne va au bout : Sonar,
  lint, e2e, PR.
- **B — laisser la chaîne finir sans B9.** Les PR s'ouvrent, et B9 devient une task séparée, à merger avec
  celle-ci ou juste après. La faille, déjà présente sur `develop`, reste ouverte jusque-là.
- **C — corriger B9 vous-même** sur la branche, puis relancer `/review task-470 --code`.

Pour relancer après la décision : `/pilote --reprendre task-470`, ou `/develop task-470 --reprise`, en indiquant
l'option retenue dans le task file.
