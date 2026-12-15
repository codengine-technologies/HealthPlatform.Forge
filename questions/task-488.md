Résolu — correction du scénario E2E-QUOTE-002 (décision humaine du 2026-12-15)

> L'humain demande la relance avec la correction proposée ci-dessous : une seconde adresse nouvelle, distincte de la
> première, pour la seconde réponse d'E2E-QUOTE-002, dans les deux clients. Le code applicatif ne change pas.
> Reprise par `/develop task-488 --reprise` sur le couloir forge-1.

# task-488 — /e2e rouge : E2E-QUOTE-002 (mobile et Angular)

**Étape** : `/e2e` (porte bloquante) · **Couloir** : forge-1 · **Nature du blocage** : régression du **scénario**, pas du produit (diagnostic ci-dessous)

## Constat

La porte `gate` rend **E2E : ROUGE**, 2 motifs, parité verte :

- [mobile] rouge : « réponse — vers un confrère absent de l'échange, la citation est retirée, puis remise à la demande » (E2E-QUOTE-002)
- [angular] rouge : même scénario, même pas

Socle, E2E-QUOTE-001 et E2E-QUOTE-003 : verts sur les deux clients. Démontage complet.

Extrait d'erreur (identique sur les deux clients, après `retries: 1`) :

```
expect(getByTestId('compose-quote-removed')).toBeVisible() — element(s) not found (15 000 ms)
```

Traces : `Client/Mobile/e2e/headless/out/test-results/` et `Client/Angular/front/e2e/mss-e2e/out/test-results/`.

## Diagnostic (lecture seule, rien corrigé)

L'échec est dans la **seconde** réponse du scénario (`Client/Mobile/e2e/specs/functional.spec.ts` vers la ligne 6993, et
son équivalent dans `Client/Angular/front/e2e/mss-e2e/specs/functional.e2e.ts`). La première partie est verte : l'avis
« Citation retirée » s'affiche et la réponse part sans citation.

Cette première réponse a mis en copie l'adresse « nouvelle » du scénario. Cette adresse **fait donc désormais partie de
l'échange**. Quand la seconde réponse la remet en copie, le produit, conformément à la règle de la task, ne la traite plus
comme un destinataire nouveau : aucun avis ne s'affiche. Le scénario réutilise la même adresse pour les deux réponses.

Cause côté forge : le scénario neuf n'a pas été vu vert seul en `/develop` (`--serve-only` + `--grep E2E-QUOTE`). Ce jeu
l'aurait montré avant la chaîne.

## Correction proposée (corrigeable par la forge)

Dans les deux clients, utiliser une **seconde adresse nouvelle**, distincte de la première, pour la seconde réponse
d'E2E-QUOTE-002. Ensuite, rejouer les seuls scénarios E2E-QUOTE en `--serve-only`, puis relancer `/e2e` et `/review`. Le code
applicatif ne change pas.

## Ce qu'il faut décider

Relancer la task pour cette correction : `/pilote --reprendre task-488`, ou `/develop task-488 --reprise` sur le couloir
forge-1. Le playbook `/e2e` interdit à la forge de corriger à cette étape et lui impose de s'arrêter sur un rouge.

État : `/develop` fait, `/review --code` APPROVED, `/sonar` QG new code OK, lint Angular et lint mobile propres.
Branches poussées sur les cinq dépôts. Aucune PR ouverte.
