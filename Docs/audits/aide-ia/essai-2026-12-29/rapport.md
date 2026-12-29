# Essai de l'aide par IA — 2026-12-29

**Question** : une IA peut-elle répondre au médecin avec les seules fiches de documentation et un simple sommaire ?

**Montage** : deux fiches (depuis dans `Api/Mail/docs/aide/`), 50 questions posées deux fois, sans donnée de santé. L'IA choisit d'abord les
fiches dans un sommaire fait de leurs titres et de leurs sous-titres, puis répond avec ces seules fiches.
Rejouer : `python essai.py gpt-4.1-mini` (lit la clé dans `Api/Mail/.env`).

| Modèle | Réponses justes | Défaut principal |
|---|---|---|
| `gpt-4o-mini` | 55 / 100 | répond « non couvert » alors que la fiche dit la réponse |
| `gpt-5.4-mini` | 80 / 100 | même défaut, moins fréquent |
| `gpt-4.1-mini` | 94 / 100 | mauvaise fiche choisie (questions 11 et 15) |

- Le contrôle automatique cherche des mots. Il compte aussi quelques faux échecs (« NON_COUVERT. » avec un point, question 50).
- Les réponses de `gpt-4.1-mini` ont été lues une à une : aucune fonction inventée, aucun conseil médical, quelques
  inexactitudes (« Accueil » cité pour le web en 29, applications mélangées en 1, condition d'activation omise en 42).
- Durée médiane 2,1 s, maximum 29,1 s. Environ 1 770 jetons lus et 50 écrits par réponse.

**À retenir pour la construction**
- Désigner les fiches par un numéro : recopié, leur nom est parfois mal écrit et la fiche est perdue.
- Mettre les sous-titres dans le sommaire : un résumé seul fait manquer des fiches.
- Dire à l'IA qu'une limite ou une fonction absente est une réponse, pas un « non couvert ».

**Limites** : deux fiches seulement ; fiches et questions écrites par le même auteur ; modèle local non essayé.
