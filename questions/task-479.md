> **Résolu** le 2026-11-30 : option A retenue par l'humain (délai d'analyse au lieu de la réécriture), 8e reprise
> autorisée ; décision écrite dans le task file, `/develop task-479 --reprise` relancé.

# task-479 — Remplacer la réécriture des balises par un délai d'analyse ?

**Étape** : /review --code, passage 8. La 7e reprise, autorisée le 2026-11-30, est consommée.

> Questions précédentes de cette task, tranchées le 2026-11-30 : périmètre du filtrage (option A, prévenir plutôt que
> filtrer), puis 7e reprise autorisée. Les décisions sont écrites dans le task file.

## Constat

La reprise 7 a fermé la fuite SVG du passage 7. La suite api-mcp est verte (206 tests). La revue du passage 8 trouve
trois bloquants, **tous nés du même mécanisme** : pour neutraliser la « bombe d'éléments » (des balises de mise en
forme clonées par milliers, 634 Mo pour 20 000 caractères), le HTML est réécrit avant l'analyse (`b` → `span`, `a` et
`font` → `x-f`). Chaque réécriture s'écarte de la spécification HTML5, et chaque écart rouvre un cas :
- `<svg><text><font>…</font></text></svg>` rend un texte qu'un client n'affiche pas ;
- `<svg><font color="red">Allergie pénicilline</font></svg>` ne rend plus un texte qu'un client affiche, et un `<svg>`
  non fermé fait disparaître tout le reste du message ;
- le repliement de casse Unicode (`ſtrong`) peut faire sortir du SVG un texte masqué.

## Alternative mesurée

Avec un jeton d'annulation de 250 ms, AngleSharp interrompt la bombe en **~260 ms**, avec un pic de **6 à 16 Mo**
(contre 1,9 s et 634 Mo sans garde). Script isolé, AngleSharp 1.8.5.

## Décision attendue de l'humain

- **A — délai d'analyse au lieu de la réécriture** (recommandation de la forge). On retire la réécriture des balises
  de mise en forme : le HTML est analysé tel quel, fidèle à la spécification, et B1 à B3 disparaissent avec elle.
  L'analyse a un délai (environ 250 ms). Au-delà, le corps n'est pas rendu : texte vide, `bodyTruncated` vrai, et un
  message dit à l'assistant que le contenu est trop complexe et doit être lu dans le logiciel. Les cas de bord et les
  tests de bombe restent le contrat. On profite de la reprise pour masquer le texte des conteneurs SVG non rendus
  (`defs`, `symbol`, `mask`, `pattern`), et pour rendre ASCII seule la regex de `<isindex>`. C'est une 8e reprise, à
  autoriser.
- **B** — accepter B1 à B3 comme risque résiduel de l'option A, couvert par `contentWarning`, et relancer à `/sonar`.
- **C** — revenir à l'option B du premier arbitrage : ne rendre que la partie texte des messages. Il n'y a plus aucun
  HTML à analyser, mais un message en HTML seul n'est pas lisible par l'assistant.
