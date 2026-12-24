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
  dans une réponse : la ligne y manque aussi (`IsWholeMessage` faux), sans rien à déplier. Confirmé sur la règle.
- **Fréquence** : estimée **rare** (il faut une ligne en « Libellé : » collée à la citation). Non comptée sur des données.
- **Preuve** : au niveau de la règle seulement, ni par l'API ni à l'écran.
- **Statut** : task-610 (décision humaine du 2026-12-24).

Stryker avait signalé des survivants dans cette classe, mais pas ce défaut : les deux techniques se complètent.

## Essai 3 — fichiers et messages abîmés (fuzzing)

Trois campagnes à graine fixe, sur les vrais lecteurs, 38 s en tout en parallèle. Code : `EssaiFuzz-*.cs.txt`.

| Lecteur | Cas | Plantage | Cas le plus long | Contenu actif passé |
|---|---|---|---|---|
| HPRIM (`HprimReader`, `HprimMedicalDocuments`) | 200 000 | 0 | 24 ms | — |
| HTML (`HtmlBodySanitizer`) | 60 000 | 0 | 15 ms | 0 |
| CDA (archive IHE_XDM entière, 6 exemples ANS) | 2 057 | 0 | 398 ms | — |

### Informations perdues sans que le médecin le sache

Rejoué sur des cas lisibles (`EssaiFuzz-CasDiriges.cs.txt`). F1, F2 et F3 : task-611 (demande humaine du 2026-12-24). Les autres ne sont ni corrigés ni en task.

| Id | Cas | Résultat | Avis |
|---|---|---|---|
| F1 | Fichier HPRIM de deux patients, finissant par `****FIN****` sans `****FINFICHIER****` | Le **dernier patient disparaît** ; seul un compteur technique le dit | majeur |
| F2 | HPRIM avec `****FINFICHIER****` après chaque patient (fichiers mis bout à bout) | Tout ce qui suit le premier disparaît, **sans aucun signal** | majeur |
| F3 | HPRIM avec une ligne vide en tête, ou entre deux patients | L'en-tête se décale : le patient s'appelle « LABO DU CENTRE Dupont », sans date de naissance | majeur |
| F4 | Message HTML dont le texte est dans un `<form>` (ou `<button>`) | Ce texte est retiré ; tout le message dans un formulaire donne un **corps HTML vide** | majeur |
| F5 | HTML imbriqué sur plus de 512 niveaux, avec « Hb < 12 … TSH > 4 » non échappé | Le repli en texte efface tout entre « < » et « > » | théorique |
| F6 | CDA où un seul code est hors nomenclature (`moodCode`, `typeCode`, `xsi:type`…) | Le **document entier** n'est pas affiché ; une ligne de journal | à trancher |
| F7 | `METADATA.XML` sans la déclaration du document | Document non affiché, **sans journal** | rare |
| F8 | HPRIM dont le `****FIN****` du premier patient manque ou est mal écrit | Les résultats du second patient sont sous le nom du premier | majeur, déclencheur rare |

- **Ce qui atténue F1 à F3 et F8** : le fichier `.hpm` reste en pièce jointe, lisible tel quel (task-535). Pour F1, le code
  reprend volontairement une règle de Weda (« la dernière ligne du fichier n'est jamais lue ») ; le test existant ne couvre
  que des données parasites, pas un vrai second patient.
- **Fréquence : inconnue.** Aucun de ces cas n'a été compté sur de vrais fichiers. C'est la première chose à faire.
- **Preuve** : au niveau des lecteurs, ni par l'API ni à l'écran. Pour F4, l'affichage éventuel de la version texte du message
  n'est pas vérifié. Les valeurs du corps `<button>`, `<svg>` et `<math>` perdues relèvent du choix de sécurité actuel.

### Limites

- CDA : un exemplaire par chemin et par geste, un échantillon de 8 % à la totalité des gestes selon le fichier.
- Les fichiers HPRIM sont fabriqués ; aucun fichier de laboratoire réel n'a servi.
- « Sans plantage » vaut pour ces trois lecteurs, pas pour l'extraction des PDF ni l'analyse MIME.

## Essai 4 — suites de gestes au hasard, comparées à un modèle

Deux personnes sur la même boîte (titulaire A, délégataire B) et un autre logiciel de messagerie. Gestes : traiter,
annuler, remettre à traiter, déplacer, supprimer, attribuer, agir depuis un écran périmé, agir en même temps. Vraie API,
vraie base, vrai serveur IMAP. Après chaque geste, tous les messages sont relus par les deux personnes. Code :
`EssaiModele.cs.txt`. **142 suites, 1 019 gestes**, quatre graines, 45 à 70 s chacune.

**Ce qui tient** : aucun message perdu, aucun en double, aucune erreur 500, A et B voient toujours la même chose, « À
traiter » est toujours cohérent avec l'état, et un geste ne change jamais un autre message.

| Id | Écart | Vu | Avis |
|---|---|---|---|
| M1 | B a traité un message. A le range dans un dossier : l'écran dit « Traité par A — rangé ». L'auteur, le geste et la date de B sont remplacés | 25 fois | mineur, **courant** : ranger un message déjà traité est un geste ordinaire |
| M2 | « Annuler » efface tout état « traité », même posé par une autre personne ou avant le geste annulé | 21 fois | moyen, rare (fenêtre de 6 s). Déjà signalé par la revue de task-454 ; la documentation du service dit le contraire |
| M3 | « Annuler » après un déplacement du message : réponse 200, mais rien n'est annulé | 11 fois | moyen, rare : le message reste « traité » |
| M4 | Supprimer depuis un écran périmé un message déjà déplacé : réponse 200, le message reste dans son nouveau dossier | 12 fois, message déjà en Corbeille compris | mineur, rare ; réponse voulue par le code quand le message n'est plus dans le dossier |

- **M1 en détail** : `PrepareMoveGestureAsync` puis `RecordGestureAsync` écrivent l'état sans regarder s'il est déjà
  « traité ». Le traitement groupé, lui, garde l'auteur (task-454, B1 ; task-493, règle 3). Le journal d'audit garde les
  deux gestes : seul l'affichage est faux. Même cause : une attribution ouverte sur un message déjà traité se ferme quand
  quelqu'un le range (2 fois).
- **M2 et M3** ont une correction commune : « Annuler » ne défait que l'état posé par ce geste (auteur et heure), retrouvé
  par le Message-ID et non par le dossier. L'annulation d'une action de dossier vérifie déjà l'heure
  (`RestoreFolderHandlingAsync`).
- Écarts restants (4 cas) : conséquences de M2 et M3, ou règle du modèle plus stricte que celle de l'application.

**Limites** : le cache Redis du banc est un substitut sans mémoire, donc les défauts de cache échappent à l'essai. Les
messages sont simples : ni fil, ni biologie. Les écrans ne sont pas joués.

## Fichiers

Les `.cs.txt` se copient dans `tests/mss.mail.domain.tests/Rules/`, et les `EssaiFuzz-*` dans
`tests/mss.mail.application.tests/EssaiFuzz/`, et `EssaiModele` dans `tests/mss.mail.integration.tests/UseCases/` sous le
nom `FolderOperationsEndToEndTests.EssaiModele.cs` (`ESSAI_SEED`, `ESSAI_SECONDES`) (autres variables `ESSAI_OUT`, `ESSAI_CDA`, `ESSAI_MAX`). `EssaiProprietesTests` demande le paquet `CsCheck`.
Son test `Diagnostic_EveryKindOfHiddenLine` échoue toujours : il liste les lignes masquées.
