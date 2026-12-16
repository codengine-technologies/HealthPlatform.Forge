Résolu — A, avec mesure du surcoût et réponse rapide pour l'utilisateur (décision humaine du 2026-12-16)

> Le délai devient la seule garantie : l'estimateur et l'écriture d'un élément passent sous le délai, et
> l'invariant n'est plus promis. Reprise 5, la dernière, avec preuves rouges. Deux exigences en plus :
> - mesurer le temps de nettoyage avant et après, sur des mails courants ;
> - surcoût imperceptible sur un mail courant, mail pathologique servi en texte au plus tôt, et aucune
>   ouverture au-delà du plafond de 2 s.

# task-470 — Arbitrage : l'estimation de profondeur passe une quatrième fois sous la pile réelle

**Étape** : `/review task-470 --code`, passage 5, après la reprise 4.
**Couloir** : forge-3. **Reprises** : 4 sur 5.
**État** : la task est en `wip-`. Rien n'a été mergé et aucune PR n'est ouverte. api-mail est à `c70d188a`, avec
la suite complète verte.

## Pourquoi la chaîne s'arrête

La décision du 2026-12-15 (option A) dit : « si l'estimation repasse une quatrième fois sous la pile réelle, la
chaîne s'arrête de nouveau ». Le passage 5 trouve ce cas.

## Ce que la reprise 4 a réglé

- **B8 est corrigé.** Les attributs sont écrits sans modifier l'arbre. Le coût est linéaire : 300 000 attributs
  passent en moins d'une seconde, contre 26 à 39 s avant. Les preuves rouges (unitaire et intégration) sont
  consignées dans le Develop log.
- **Les formes de B7 du passage 4 sont corrigées.** La forge a confronté l'estimateur au vrai analyseur par
  fuzzing, et corrigé une douzaine de causes. Son banc ne trouvait plus aucune sous-estimation sur 24 graines.
- **Rien n'a régressé.** Sur 100 000 entrées aléatoires, la sortie est identique à l'ancien code, et aucune fuite
  XSS n'est apparue.

## Ce qui reste

Le relecteur utilise un banc au vocabulaire plus large (`optgroup`, `template`, `form`, points d'intégration SVG
et MathML). Il trouve 16 sous-estimations, déjà présentes avant la reprise. Exemple vérifié par la forge :
`<optgroup>` répété 600 fois est estimé à 1, pour une profondeur réelle de 600.

- **Le coût reste borné.** Le délai de 2 s coupe l'analyse et le contenu est servi en texte : 4 Mo de
  `<optgroup>` sont servis en 2,4 s.
- **Ce qui est faux, c'est l'invariant** « jamais plus bas que la pile réelle ».
- **Deux points ouverts, même famille :**
  - l'estimateur tourne hors de ce délai (jusqu'à 4 s pour un corps, 11 s pour 10 Mo en mode document médical) ;
  - un élément seul aux millions d'attributs n'est pas soumis au délai (coût linéaire).

Quatre passages montrent que recopier l'analyseur règle par règle ne converge pas : chaque banc trouve la famille
suivante. L'estimateur de `9e5ca5d3`, cité au passage 4 comme « prudent », sous-estimait lui aussi (`<em>` répété).

## Décision demandée

- **A — le délai devient la seule garantie** (recommandé).
  - L'estimateur passe sous le même délai que l'analyse et le parcours, puis l'écriture d'un élément aussi.
  - Il ne sert plus qu'à écarter vite les formes évidentes, et sa doc et la convention ne promettent plus
    l'invariant.
  - Effet : le coût de tout message est borné à environ 2 s, quoi que l'estimateur manque.
  - Reprise 5, la dernière, avec preuves rouges sur les deux points ouverts.
- **B — une borne simple et sûre** : par exemple, le nombre d'ouvrantes non vides.
  - Elle ne sous-estime jamais.
  - Effet : du HTML de messagerie profond mais légitime est servi en texte (faux positifs).
  - Reprise 5.
- **C — corriger ces familles et poursuivre**, en sachant qu'une cinquième famille est probable. Il ne reste
  qu'une reprise avant le plafond de 5.

Pour relancer après la décision : `/pilote --reprendre task-470`, ou `/develop task-470 --reprise`, en indiquant
l'option retenue dans le task file.
