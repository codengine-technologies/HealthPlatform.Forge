# Essais de techniques de test sur `Domain` — 2026-12-24

> Demande humaine : essayer chaque technique une par une, voir ce qu'elle révèle, puis décider comment l'insérer dans la
> forge. Code mesuré : api-mail `67267b03`. Tout a tourné dans une copie jetable ; api-mail n'a pas été modifié.

## Essai 1 — mutation (Stryker.NET 5.2.0)

| Mesure | Avant | Après 7 tests ajoutés |
|---|---|---|
| Tests de `Domain` seuls | 82,4 % | 84,4 % |
| Les quatre projets de tests unitaires réunis | 86,7 % (81 mutants non détectés sur 608) | 88,7 % (69) |

Durées sur le poste : 31 s (`domain.tests`), 280 s (`application.tests`), 78 s (`infrastructure.tests`), 186 s
(`api.tests`).

Trous comblés par `EssaiMutationDomainTests.cs.txt` :

| Risque | Site | Ce qui pouvait casser sans test unitaire rouge |
|---|---|---|
| critique | `MailboxCompatibility.cs:124` | `CanUseImap` vrai avec le jeton d'un autre professionnel |
| critique | `DocumentAnchor.cs:64,91,99` | la formule de la clé d'ancrage, enregistrée en base, changée sans changer `v1:` |
| important | `SystemTagRule.cs:179` | « Pour info » absent quand la boîte est en copie avec d'autres |
| important | `MailReplySummaries.cs:43` | `References` pris avant `In-Reply-To` |
| moyen | `MailReplySummaries.cs:149-150` | l'emplacement d'archivage montré à la place de l'emplacement actuel |
| mineur | `MailThreadHandlingRule.cs:26`, `BiologyAckProgressRule.cs:99-101` | deux messages ou deux actions au même instant |

Leçons pour task-602 et task-608 :

- **Mesurer contre tous les projets de tests.** `MailThreadHandlingRule` sort à 0 % avec `domain.tests` seul, alors que
  `application.tests` la couvre.
- **Les listes et champs statiques donnent de faux survivants.** Le mutant ne s'active plus après l'initialisation, et le
  verdict change d'une mesure à l'autre (« brouillons », « corbeille », pourtant testés). À sortir du calcul.
- **Le tri est indispensable** : 6 trous utiles pour 81 mutants non détectés.
- Reste à examiner : `ConversationQuoteSplitter` (`mutants-restants.txt`).

Limite : la couverture par les tests d'intégration a été cherchée et lue, pas prouvée par mutation.

## Essai 2 — propriétés (CsCheck 5.0.2)

Sept propriétés, 200 000 messages ou jeux de réponses chacune, environ 3 s en tout. Code : `EssaiProprietesTests.cs.txt`.

| Propriété | Résultat |
|---|---|
| P1 — ce que l'auteur a écrit n'est jamais masqué | **échoue** : défaut ci-dessous |
| P2 — au moindre doute, le message entier | tient |
| P3 — la bulle n'est jamais vide | tient |
| P4 — fins de ligne et espaces insécables sans effet | tient |
| P5 — une réponse ordinaire se replie sur le texte écrit | tient |
| P6 — le bandeau « répondu » ne dépend pas de l'ordre de lecture | échoue, sans gravité : deux copies de la même réponse, l'une ou l'autre est désignée |
| P7 — une réponse compte une fois | tient |

### Défaut trouvé — une ligne écrite par le médecin est masquée avec la citation

`ConversationQuoteSplitter` prend pour un en-tête de citation une ligne de l'auteur qui commence par « De : », « Date : »,
« Objet : », « A : », juste avant ou après la marque de citation. `SkipMarks` (lignes 175-201) la saute sans la comparer
au parent. Le découpage se dit sûr, donc rien n'avertit le lecteur.

Trois messages plausibles sur six échouent (`EssaiCasPlausiblesTests.cs.txt`) :

| Message écrit | Bulle affichée |
|---|---|
| « Bonjour, / Traitement à réduire. / **De : 10 mg à 5 mg par jour** », puis l'en-tête Outlook | « Bonjour, / Traitement à réduire. » |
| « Bonjour, / **Le patient a écrit : / Objet : arrêt du traitement** », puis la citation | « Bonjour, » |
| « Bonjour, », l'attribution, **« Date : contrôle le 12 mars »**, puis la citation | « Bonjour, » |

- **Effet** : la règle de task-487 dit que masquer à tort une information médicale est le risque principal. Le texte
  reste accessible en dépliant « Texte cité et signature ». `ReplyQuotes` se sert du même découpage pour citer un message
  dans une réponse : la ligne y manquerait aussi. À confirmer.
- **Fréquence** : estimée **rare** (il faut une ligne en « Libellé : » collée à la citation). Non comptée sur des données.
- **Preuve** : au niveau de la règle seulement, ni par l'API ni à l'écran.
- **Statut** : à trancher par l'humain, task de correction ou registre. Aucune correction faite.

Stryker avait signalé des survivants dans cette classe, mais pas ce défaut : les deux techniques se complètent.

## Fichiers

Les `.cs.txt` se copient dans `tests/mss.mail.domain.tests/Rules/`. `EssaiProprietesTests` demande le paquet `CsCheck`.
Son test `Diagnostic_EveryKindOfHiddenLine` échoue toujours : il liste les lignes masquées.
