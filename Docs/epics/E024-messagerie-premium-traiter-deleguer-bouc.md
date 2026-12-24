# E024 — Messagerie premium : traiter, déléguer, boucler

> **Statut** : 🟡 Les 12 fonctionnalités retenues et leurs correctifs sont validés, sauf un : le correctif qui garde
> toujours visible une ligne écrite par l'auteur près d'une citation attend la validation du praticien (task-610).
> La relance sans réponse et les notes internes ont été retirées du périmètre.
> Le 2026-11-12, toutes les features prévues avaient
> été retirées du backlog ; une partie y est revenue le 2026-11-13.
> **Version** : 0.19
> **Auteur** : PO forge (task-453)
> **Modèle** : task-driven
> **Dernière mise à jour** : 2026-12-24
> **Vue ingénierie** : [E024-Changelogs.md](E024-Changelogs.md)

---

<!-- toc:start — section générée par /tech-writer ; ne pas éditer manuellement -->

## Sommaire

- [1. Vision](#1-vision)
- [2. Objectifs métier](#2-objectifs-métier)
- [3. Acteurs concernés](#3-acteurs-concernés)
- [4. Features de l'EPIC](#4-features-de-lepic)
- [5. Workflow entre Features](#5-workflow-entre-features)
- [6. Règles métier transverses](#6-règles-métier-transverses)
- [7. Contraintes et hypothèses](#7-contraintes-et-hypothèses)
- [8. Critères d'acceptation de l'EPIC](#8-critères-dacceptation-de-lepic)
- [9. Hors périmètre](#9-hors-périmètre)
- [État de couverture (2026-12-24)](#état-de-couverture-2026-12-24)
- [Synthèse fonctionnelle des changelogs](#synthèse-fonctionnelle-des-changelogs)

<!-- toc:end -->

---

## 1. Vision

La messagerie ne se contente plus de recevoir et d'envoyer. Elle aide le cabinet à **traiter** ce qui arrive, à
**déléguer** ce qui revient à quelqu'un d'autre, et à **boucler** chaque échange jusqu'au bout : un résultat de
biologie acquitté puis communiqué au patient, un courrier envoyé dont on sait qu'il est arrivé et a été lu.

Tout ce que le cabinet décide sur un message — acquittement, « traité », report, attribution, note, suivi — est une
trace de travail. Ces traces appartiennent à la boîte, portent le nom de la personne qui les a posées, et ne
disparaissent jamais parce que le message a été rangé ailleurs, depuis la plateforme ou depuis un autre logiciel.

*Source : analyse fonctionnelle des manques de la messagerie du 2026-11-11.*

---

## 2. Objectifs métier

- Le praticien voit ce qui **reste à traiter**, pas seulement ce qui n'est pas lu.
- Le cabinet se **répartit** le travail d'une même boîte sans échange hors de la messagerie.
- Aucun résultat de biologie ne se perd entre sa lecture et sa communication au patient.
- Le praticien sait si son message est **arrivé**, a été **lu**, ou pourquoi il a **échoué**.
- Une trace de travail posée sur un message n'est **jamais perdue**, quoi qu'il arrive au message.

---

## 3. Acteurs concernés

- **Le médecin titulaire** de la boîte.
- **Les confrères membres** d'une boîte organisationnelle.
- **La secrétaire ou l'assistante délégataire**, qui travaille dans la boîte du médecin.
- **Le patient**, destinataire d'un envoi par Mon espace santé.
- **L'équipe produit**, qui suit la charge de la messagerie sans voir aucune donnée de santé.

---

## 4. Features de l'EPIC

> Le bilan d'avancement par feature (statut, couverture, tasks contributives) est consigné en fin de document, dans
> la section *État de couverture*.

| Fonctionnalité | Ce que le praticien peut faire | Tasks | Statut |
|---|---|---|---|
| Un acquittement ne disparaît jamais | Retrouver l'acquittement d'un compte rendu, sa note, son auteur et le patient rattaché à la main, même après que le message a été rangé depuis un autre logiciel, supprimé puis restauré, ou relu après un incident de la messagerie | task-453 | ✅ Livrée et validée |
| Le suivi commence à une date | Choisir, pour toute la boîte, la date à partir de laquelle les messages arrivés réclament un acquittement. Les comptes rendus anciens ramenés par une première synchronisation se consultent et s'acquittent sans rien réclamer, marqués « Antérieur au suivi » | task-466 | ✅ Livrée et validée |
| « Vous avez répondu à ce message le… » | Savoir, en ouvrant un message, qu'on y a déjà répondu, ou qu'un collègue de la boîte l'a fait, quand et combien de fois ; ouvrir la réponse ; repérer d'une icône les messages répondus dans la liste | task-459 | ✅ Livrée et validée |
| Saisie des tags | Poser un tag en quelques touches : la liste propose les tags de la boîte dès qu'on commence à taper, sans tenir compte des majuscules ni des accents ; un nom de plusieurs mots est accepté, jusqu'à 40 caractères ; « Créer le tag » quand aucun tag ne porte ce nom | task-486 | ✅ Livrée et validée |
| Tags système et vues par tag | Retrouver d'un coup d'œil la biologie, les patients, les professionnels de santé et les messages reçus pour information, par des tags posés à l'arrivée | task-456 | ✅ Livrée et validée |
| Marquer un message traité | Voir ce qui reste à traiter, pas seulement ce qui n'est pas lu : un compteur et un filtre « À traiter », un bouton « Traité » (ou un balayage sur mobile), « Annuler » pendant 6 secondes, « Remettre à traiter ». Répondre, ranger ou rattacher un message le traite aussi. Traiter plusieurs messages d'un coup, sans jamais acquitter une biologie. Voir qui a traité et quand. La puce « À traiter » en tête de liste porte le nombre du dossier ou du tag affiché et n'apparaît que s'il y a quelque chose à traiter. « Traité » sur un message d'une conversation traite aussi les messages précédents du fil, jamais un plus récent | task-454, task-492, task-493 | ✅ Livrée et validée |
| « À traiter par » | Confier un message à une personne de la boîte : la choisir dans la liste des personnes rattachées et actives, avec leur rôle ; la retrouver sur la ligne (initiales) et dans le détail ; attribuer une sélection d'un coup. La personne le trouve sous la puce « Pour moi » de la liste, qui porte son compteur et n'apparaît que si un message lui est attribué, et en est avertie ; traiter le message clôt l'attribution | task-457, task-492 | ✅ Livrée et validée |
| Conversation en chat | Lire un fil comme une conversation : bulles dans l'ordre, les siennes à droite, auteur réel et rôle, pièces jointes, texte cité et signature repliés seulement quand c'est sûr. Voir l'état de chaque envoi (envoyé, distribué, non distribué, lu à l'heure) sans que les accusés encombrent le fil. Répondre en une ligne à tous les participants, avec un fichier joint (et, sur mobile, un document du dossier patient) ; être averti si les destinataires ont changé | task-487 | ✅ Livrée et validée |
| Réponse : ne citer que le message d'origine | Répondre en ne citant que ce que le correspondant vient d'écrire, sans tout l'historique ; la citation est retirée, avec un avertissement, vers un destinataire qui n'était pas dans l'échange ; une case « Inclure le message d'origine », dans la rédaction et dans la vue chat | task-488 | ✅ Livrée et validée |
| Notes internes | Laisser sur un message une note visible des seules personnes de la boîte | task-458 | ❌ Abandonnée (décision humaine du 2026-12-13) |
| Liste en conversation plus sobre | En vue Conversation, voir chaque fil sur une seule ligne, avec une petite bulle et le nombre de messages du fil à côté de l'objet. La ligne reste en gras tant qu'un message du fil est non lu dans le dossier affiché, même si le dernier message est lu. Le fil s'ouvre en conversation au lieu de se déplier sous la ligne ; l'ouvrir lit ses messages reçus, et la ligne perd son gras. La vue Liste ne change pas : une ligne par message | task-494 | ✅ Livrée et validée |
| Lecture des réponses envoyées à sa propre boîte | Ouvrir le fil pour marquer la copie reçue comme lue. La réponse apparaît une seule fois dans la conversation. | task-556 | ✅ Livrée et validée |
| Une ligne du correspondant n'est jamais masquée | Lire dans la bulle, et retrouver dans la citation d'une réponse, une ligne comme « De : 10 mg à 5 mg par jour » ou « Date : contrôle le 12 mars » écrite près du message cité. Au moindre doute, tout le message s'affiche | task-610 | 🟡 Correctif en attente de validation |
| Assistant ou conversation : le dernier geste l'emporte | Sur l'application web, en vue Conversation, demander l'assistant sur des messages sélectionnés alors qu'un fil est ouvert : l'assistant remplace la conversation et travaille sur la sélection. Le fermer ramène le volet habituel. Ouvrir ensuite un fil remplace l'assistant, qui ne revient pas quand on quitte le fil | task-591 | ✅ Livrée et validée |
| Page d'arrivée au choix | Choisir, dans ses paramètres, la page sur laquelle la messagerie s'ouvre : le tableau de bord ou la liste des messages. Le choix se fait par deux cartes illustrées, s'enregistre d'un geste et vaut à la prochaine entrée, sur l'application web, dans Weda et sur l'application mobile (onglets « Accueil » et « Messages »). Il est propre à la personne, dans la boîte ouverte. Tant que rien n'est choisi, rien ne change. Un lien direct vers un message ou l'envoi d'un document depuis Weda l'emporte toujours | task-504 | ✅ Livrée et validée |
| Actions de dossier | Dans le menu ⋯ du dossier, marquer tous les messages comme lus ou traités, ou afficher les résultats à acquitter. Le compteur choisi détermine la première action proposée. « Annuler » permet de revenir sur la lecture ou le traitement juste après le geste. La pastille du dossier suit le geste aussitôt. Quand rien ne peut être marqué comme traité, la fenêtre dit pourquoi et mène aux résultats à acquitter. Sur l'application mobile comme sur le web, les traitements de la liste (« Traiter les messages de la vue », « Traiter les résultats sans anomalie ») sont dans le « ⋯ » au bout de la rangée des filtres | task-524, task-532, task-601 | ✅ Livrée et validée (task-601) |

---

## 5. Workflow entre Features

> ⚠️ Vision d'origine. Sont au backlog : notes. Restent retirés depuis le 2026-11-12 : « À revoir le », suivi d'acheminement, suivi de biologie. Relance sans réponse : retirée le 2026-11-21.

Le parcours d'un message dans le cabinet, tel que l'EPIC l'envisageait :

```mermaid
flowchart LR
    A[Un message arrive] --> B{Sa nature}
    B -->|Biologie| C[Lire le résultat<br/>et l'acquitter]
    B -->|Courrier, patient, pour info| D[Le lire]
    C --> E[Décider : rien à faire,<br/>revoir le patient]
    E --> F[Suivi daté jusqu'au<br/>résultat communiqué]
    D --> G{Qui le traite ?}
    G -->|Moi| H[Répondre, noter,<br/>marquer traité]
    G -->|Un autre| I[À traiter par…]
    G -->|Plus tard| J[À revoir le…]
    H --> K[Suivi d'acheminement]
    F --> L[Traces de travail<br/>conservées, jamais perdues]
    H --> L
    I --> L
    J --> L
```

Toutes les traces de travail de ce parcours reposent sur le socle posé par la première feature (task-453) : elles
restent attachées au document ou au message, même quand celui-ci est déplacé, purgé puis relu, ou supprimé puis
restauré.

La **nature** d'un message se lit par ses tags. Quatre tags système sont posés à l'arrivée : Biologie, Patient,
Professionnel de santé, Pour info (task-456). Le praticien ouvre la vue d'un tag, ou de plusieurs combinés, en
« Tous » ou « Non lus ». Il pose ses propres tags en quelques touches, la saisie proposant les tags de la boîte
(task-486).

Le praticien suit ce qui **reste à traiter** (task-454). Un message sort de « À traiter » quand la personne fait le
geste naturel : elle y répond, le transfère, le range hors de la Boîte de réception ou le rattache à un patient. Le
bouton « Traité » sert au reste. Un compte rendu de biologie à acquitter reste à traiter tant qu'il n'est pas acquitté.
Sur un message d'une conversation, « Traité » clôt l'échange jusque-là : les messages précédents du même fil, encore à
traiter, sortent avec lui ; une réponse plus récente reste à traiter (task-493).

Quand un message revient à **quelqu'un d'autre**, la personne qui le lit indique « À traiter par » et choisit une
personne de la boîte : le médecin titulaire, un confrère membre, la secrétaire délégataire (task-457). Le message
apparaît dans la vue « Pour moi » de cette personne, qui en est avertie ; quand elle le traite, il en sort, et le
détail garde « Attribué à … — traité par … ».

Pour **répondre**, le praticien ouvre le fil en conversation (task-487) : il lit les échanges comme dans une
messagerie instantanée, voit si ses envois ont été distribués et lus, et répond en une ligne à tous les participants.
La réponse part comme un vrai courrier (objet « RE: », historique cité, signature), et répondre traite le message
(task-454) et le signale « répondu » (task-459). Ouvrir le fil marque ses messages lus, au nom de la personne qui l'ouvre.

Dans la **liste en vue Conversation**, un fil tient sur une seule ligne (task-494). Une petite bulle suivie d'un
nombre, à côté de l'objet, dit combien de messages compte le fil. La ligne est en gras tant qu'un message du fil reste
non lu dans le dossier affiché : un message ancien non lu n'est jamais caché derrière une réponse déjà lue. Le
praticien sélectionne la ligne, lit le fil en conversation, et la ligne perd son gras. Pour agir sur un seul message
d'un fil (le supprimer, le ranger, le rattacher), il passe en vue Liste, où chaque message a sa ligne.

Si la boîte reçoit une copie de sa propre réponse, le praticien voit une seule bulle du côté des envois.
Si la copie était non lue, le compteur baisse sans avoir à actualiser la liste (task-556).

Le parcours commence par la **page d'arrivée** que chacun a choisie (task-504). Le médecin qui vient d'abord lire ses
messages ouvre directement la liste, sans traverser le tableau de bord ; celui qui pilote sa journée par le tableau de
bord le retrouve partout, y compris dans Weda. Le choix se fait dans les paramètres, section « Organisation », et
s'applique à l'entrée suivante et après un changement de boîte sur l'application web. Si le réglage ne peut pas être
lu, la messagerie s'ouvre comme avant, sans message d'erreur.

Seuls les messages arrivés depuis la **date de début du suivi** de la boîte entrent dans ce parcours comme travail à
faire (task-466). L'historique ramené par une première synchronisation reste consultable et s'acquitte si le
praticien le souhaite, mais il n'encombre ni « Bio à acquitter » ni le tableau de bord.

---

## 6. Règles métier transverses

| Règle | Énoncé | Statut |
|---|---|---|
| Une trace de travail ne disparaît jamais | Un acquittement, un rattachement manuel ou un état de travail survit à tout ce qui fait disparaître puis revenir un message ; il est conservé, même invisible, tant que le même document ne revient pas | ✅ Implémenté pour l'acquittement et le rattachement manuel (task-453) |
| Rien d'inventé | Une trace n'est rendue à un message que si l'identité du document est certaine ; dans le doute (deux copies du même document), rien n'est rendu et la décision est tracée | ✅ Implémenté (task-453) |
| Une nouvelle version est un nouveau document | Une nouvelle version d'un compte rendu n'hérite pas des acquittements de l'ancienne | ✅ Implémenté (task-453) |
| Tout acte est imputé à son auteur réel | Chaque trace porte la personne qui l'a posée (titulaire, membre, délégataire), y compris quand elle revient sur un message rangé ailleurs ; ce que la plateforme fait seule est tracé comme acte système | ✅ Implémenté pour l'acquittement et le rattachement manuel (task-453) |
| Seul le nouveau réclame une action | Un message ne réclame une action (acquitter aujourd'hui, traiter demain) que s'il est arrivé depuis la date de début du suivi de la boîte, comparée à sa date d'arrivée réelle ; l'historique reste consultable et actionnable sans rien réclamer, même s'il revient après un incident de la messagerie | ✅ Implémenté pour l'acquittement (task-466) |
| Lire ne traite pas, traiter ne résout pas | Un message est « à traiter » s'il est suivi et n'est pas classé « Pour info ». Traiter un message le marque aussi comme lu ; le lire ne le traite pas. Marquer traité n'acquitte jamais un compte rendu de biologie : un message qui porte un compte rendu à acquitter reste à traiter, et le traitement groupé l'écarte. « Traité » peut être annulé pendant 6 secondes, et « Annuler » rend l'état d'avant | ✅ Implémenté (task-454) |
| Un message traité l'est pour toute la boîte | L'état « traité » appartient à la boîte : traité par une personne, il l'est pour toutes. Chacun voit « Traité par {Prénom NOM} ({rôle}) le … » avec le geste (répondu, rangé, rattaché, résultats acquittés) ; la pose et le retrait sont tracés au nom de la personne réelle. Il n'est visible que dans la plateforme, pas d'un autre logiciel de messagerie | ✅ Implémenté (task-454) |
| On confie un message à une personne, jamais à un nom saisi | « À traiter par » ne propose que les personnes rattachées à la boîte et actives, avec leur rôle ; une seule personne à la fois, réattribuable ou retirée. Une personne qui perd l'accès n'est plus proposée, et ses attributions en cours affichent « (accès retiré) ». Traiter le message clôt l'attribution | ✅ Implémenté (task-457) |
| Chaque attribution est imputée et ne prévient que la personne visée | Attribuer, réattribuer ou retirer est tracé au nom de la personne réelle, avec la personne attribuée ; l'avis « … vous a attribué un message » ne parvient qu'à la personne attribuée, sans contenu clinique | ✅ Implémenté (task-457) |
| Traiter un message, c'est traiter l'échange jusque-là | « Traité » sur un message d'une conversation traite aussi les messages du même fil envoyés avant lui et encore à traiter, dans tous les dossiers sauf la Corbeille. Un message plus récent n'est jamais clos : le praticien ne l'a peut-être pas vu. Un message attribué à une autre personne reste dans son « Pour moi », un compte rendu de biologie à acquitter reste à acquitter, et l'avis le dit. Chaque message traité porte sa propre trace au nom de la personne, « avec le fil » ; « Annuler » les remet tous | ✅ Implémenté (task-493) |
| La page d'arrivée est le choix de la personne, jamais imposé | Tant que la personne n'a rien choisi, la messagerie s'ouvre comme avant : tableau de bord sur l'application web, boîte de réception dans Weda, « Accueil » sur l'application mobile. Une fois choisie, la page vaut partout. Chaque personne d'une même boîte a son propre choix. La page non retenue n'est jamais affichée, même brièvement, et l'entrée n'est jamais bloquée par ce réglage | ✅ Validé (task-504) |
| Limites du traitement d'un dossier | Si le message existe aussi hors du dossier confirmé, toutes ses copies restent intactes et le message est compté parmi les éléments ignorés. Les résultats à acquitter et les messages confiés à un collègue restent à traiter. | ✅ Implémenté (task-524) |
| Une réponse ne recopie pas l'historique | Répondre ne cite que ce que le correspondant vient d'écrire ; le fil reste relié pour le logiciel du correspondant. Dans le doute sur la citation, c'est le message entier qui est cité, jamais un texte tronqué. Vers un destinataire qui n'était pas dans l'échange, la citation ne part pas sans que le praticien l'ait voulu (minimisation, secret partagé) | ✅ Validé (task-488) |
| Au moindre doute, le message se montre en entier | En conversation, un texte n'est replié que s'il est retrouvé dans le message auquel il répond, et une signature seulement si son début et sa fin sont connus ; sinon la bulle montre tout le message. Masquer à tort une information médicale est pire qu'afficher un historique en trop | ✅ Implémenté (task-487) |
| Une ligne n'est repliée que si elle est reconnue | Un début de citation n'est reconnu que s'il est complet, tel qu'un logiciel de messagerie l'écrit ; toute autre ligne est comparée au message d'origine. Une citation peut donc rester affichée en trop. Cas restant : une phrase écrite à la main sous la forme exacte « Le {date}, … a écrit : », juste au-dessus d'une citation, peut encore être repliée | 🟡 En attente de validation (task-610) |
| La copie reçue compte pour la lecture | Ouvrir la conversation marque aussi la copie reçue d’une réponse envoyée à sa propre boîte. La lecture est attribuée à la personne qui ouvre le fil. | ✅ Validé (task-556) |
| Un accusé n'est jamais un message | Les rapports de distribution et les accusés de lecture se rattachent au message envoyé et en donnent l'état (distribué, non distribué, lu à l'heure) ; ils ne deviennent jamais une bulle de la conversation | ✅ Implémenté (task-487) |
| La date de suivi est une donnée de la boîte | Toute personne rattachée à la boîte (titulaire, membre, délégataire) peut changer la date de début du suivi ; la date ne peut pas être dans le futur, et chaque changement est tracé au nom de son auteur, avec l'ancienne et la nouvelle date | ✅ Implémenté (task-466) |

---

## 7. Contraintes et hypothèses

- Les traces de travail appartiennent à la **boîte** : toutes les personnes rattachées à la boîte les voient (règle de
  la boîte partagée, EPIC E020).
- Le rattachement à la main d'un document à un patient n'est possible que pour un document **sans INS** ; un document
  porteur d'une INS suit l'identité de référence.
- Les traces sont conservées aussi longtemps que le journal d'accès aux données de santé.

---

## 8. Critères d'acceptation de l'EPIC

- [x] Les douze fonctionnalités retenues sont livrées et validées par l’humain.
- [x] Le praticien confirme la lecture de la copie reçue sur le web et sur mobile (task-556).
- [x] Le praticien retrouve sur mobile les mêmes textes et les mêmes nombres que sur le web pour « Tout marquer
      comme traité » et les traitements de la liste (task-601).
- [ ] Le praticien lit dans la bulle, et retrouve dans la citation de sa réponse, toutes les lignes écrites par son
      correspondant au-dessus du message cité (task-610).
- [x] Un acquittement de biologie et un rattachement manuel survivent au rangement d'un message depuis un autre
      logiciel (vérifié automatiquement sur l'application mobile et sur l'application web, task-453).
- [x] Le praticien voit, en ouvrant sa boîte, ce qui reste à traiter et par qui.

---

## 9. Hors périmètre

- **La mesure de la charge et de l'usage de la messagerie** (volumes, délais, personnes connectées, boîtes et
  délégataires, plages horaires) : abandonnée dans l'application le 2026-11-12, sur décision humaine. Elle sera
  produite plus tard **hors de l'application**, par un traitement planifié qui établit un rapport journalier.
- Les étiquettes d'un message : elles se recalculent lorsqu'il revient.
- Les marques « lu » ou « signalé » posées depuis un autre logiciel : sujet distinct.
- Les acquittements et rattachements manuels posés **avant** la mise en service de cette protection ne sont pas
  protégés : seuls les comptes rendus reçus ensuite le sont.

---

## État de couverture (2026-12-24)

| Feature | Statut | Couverture | Tasks contributives |
|---|---|---|---|
| Un acquittement ne disparaît jamais | ✅ Livrée et validée | 100 % | task-453 |
| Le suivi commence à une date | ✅ Livrée et validée | 100 % livré | task-466 |
| « Vous avez répondu à ce message le… » | ✅ Livrée et validée | 100 % | task-459 |
| Saisie des tags | ✅ Livrée et validée | 100 % | task-486 |
| Tags système et vues par tag | ✅ Livrée et validée | 100 % | task-456 |
| Marquer un message traité | ✅ Livrée et validée | 100 % | task-454, task-492, task-493 |
| « À traiter par » | ✅ Livrée et validée | 100 % | task-457, task-492 |
| Conversation en chat | ✅ Livrée et validée | 100 % (joindre un document du dossier depuis l'application web : en arbitrage) | task-487 |
| Réponse : ne citer que le message d'origine | ✅ Livrée et validée | 100 % livré | task-488 |
| Notes internes | ❌ Abandonnée (décision humaine du 2026-12-13) | — | task-458 |
| Liste en conversation plus sobre | ✅ Livrée et validée | 100 % | task-494 |
| Lecture des réponses envoyées à sa propre boîte | ✅ Livrée et validée | 100 % | task-556 |
| Une ligne du correspondant n'est jamais masquée | 🟡 Correctif en attente de validation | 100 % livré | task-610 |
| Assistant ou conversation : le dernier geste l'emporte | ✅ Livrée et validée | 100 % | task-591 |
| Page d'arrivée au choix | ✅ Livrée et validée | 100 % | task-504 |
| Actions de dossier | ✅ Livrée et validée | 100 % livré | task-524, task-532, task-601 |

**12 fonctionnalités validées sur 12 retenues.** Reste la recette du correctif des lignes masquées près d'une
citation, sur le web et sur mobile (task-610).

---

## Synthèse fonctionnelle des changelogs

### Fonctionnalités métier

- **v0.1 — Un acquittement ne disparaît jamais.** Quand un compte rendu de biologie acquitté est rangé depuis le
  webmail de l'opérateur, purgé puis relu après un incident de la messagerie, ou supprimé puis restauré, il revient
  avec son acquittement intact : action, note, auteur et heure d'origine. Il ne revient plus « à acquitter ». Le
  patient rattaché à la main à un document sans INS est retrouvé de la même façon (task-453).
- **v0.2 — Le suivi commence à une date.** Seuls les comptes rendus de biologie arrivés depuis la date de début du
  suivi de la boîte réclament un acquittement. Une première synchronisation qui ramène deux ans d'historique ne fait
  plus monter « Bio à acquitter » à plusieurs centaines. Un compte rendu ancien s'ouvre sur « Antérieur au suivi » et
  peut toujours être acquitté, sans jamais redevenir « à acquitter ». Le réglage « Suivre les messages arrivés depuis
  le … » est sur le web et sur le mobile (task-466).
- **v0.3 — « Vous avez répondu à ce message le… ».** En ouvrant un message, le praticien voit s'il y a déjà été
  répondu : « Vous avez répondu… », « {Prénom NOM} ({rôle}) a répondu… » quand c'est un collègue de la boîte, ou
  « Une réponse a été envoyée… » quand la réponse est partie d'un autre logiciel. Le bandeau donne la date, l'heure et
  le nombre de réponses, et « Voir la réponse » ouvre l'envoi. Une icône signale les messages répondus dans la liste,
  avec la même information au survol ou à l'appui long. Les accusés de lecture et les rapports de distribution ne
  comptent pas comme des réponses. Sur l'application web et sur l'application mobile (task-459).
- **v0.4 — Saisie des tags.** En ouvrant la saisie d'un tag, le praticien voit la liste des tags de la boîte
  (système, posés par l'IA, puis les siens). Il tape le début d'un nom, sans se soucier des majuscules ni des
  accents : la liste se filtre, le nom exact en tête, et Entrée le pose. Un nom de plusieurs mots est accepté
  (« Avis cardio »), jusqu'à 40 caractères ; s'il n'existe pas, la dernière ligne propose « Créer le tag ».
  « courrier URGENT » et « Courrier urgent » désignent le même tag, jamais un doublon. Sur l'application web et sur
  l'application mobile, sous le champ, au toucher (task-486).
- **v0.5 — Tags système et vues par tag.** La Boîte de réception se classe toute seule :
  - **Biologie** : un compte rendu de biologie ;
  - **Patient** : un message envoyé par un patient ;
  - **Professionnel de santé** : un message d'un confrère de la messagerie de santé ;
  - **Pour info** : un message reçu en copie seulement, ou un message automatique.

  Les messages déjà présents dans la boîte sont classés à la première ouverture qui suit la mise à jour. Les tags
  système sont affichés en tête de la section « Tags », avec leur nombre de non lus. Un tag, système ou non, qui ne
  porte aucun message n'est pas affiché. Le praticien ouvre la vue
  d'un tag, en combine plusieurs pour ne voir que les messages qui les portent tous, et choisit « Tous » ou
  « Non lus ». Ce choix lui est propre et revient à la réouverture. Un tag système retiré à la main ne revient
  jamais. Sur l'application mobile, des puces de l'Accueil mènent aux vues. Disponible sur l'application web et sur
  l'application mobile (task-456).
  Les tags de classification des documents reçus (Consultation, Imagerie, Lettre de liaison…) restent posés
  automatiquement et ont aussi leur vue. Seule la biologie n'a plus de tag de classification : le tag « Biologie »
  la porte (task-456).

- **v0.6 — Marquer un message traité.** Le praticien voit ce qui reste à traiter, pas seulement ce qui n'est pas
  lu. Un message est « à traiter » quand il est suivi et qu'il n'est pas classé « Pour info ». Un sélecteur en tête de
  la liste des dossiers fait afficher les compteurs en « À traiter » (par défaut) ou en « Non lus », et un troisième
  filtre « À traiter » s'ajoute à « Tous » et « Non lus », dans la Boîte de réception comme dans les vues par tag. Le
  message sort de « À traiter » par un geste naturel (répondre, répondre à tous, transférer, ranger, rattacher à un
  patient, résoudre ses comptes rendus de biologie) ou par le bouton « Traité » (dans la ligne, le détail, le panneau
  « Actions & dossier », et en premier balayage sur mobile). « Annuler » reste proposé 6 secondes et rend l'état d'avant ;
  « Remettre à traiter » est possible sur n'importe quel message. Traiter un message le marque aussi comme lu. Le
  traitement groupé (« Traiter les N messages affichés ») ne touche que ce qui est à traiter ; dans la vue Biologie,
  « Traiter les résultats sans anomalie » laisse les résultats anormaux. **Marquer traité n'acquitte jamais une
  biologie** : un compte rendu à acquitter reste à traiter, avec l'avis « Ce compte rendu de biologie reste à acquitter ».
  Chacun voit « Traité par {Prénom NOM} ({rôle}) le … » et le geste ; l'état est partagé par toute la boîte et se met à jour
  en direct chez les autres personnes connectées. Une tuile « À traiter » est disponible sur le tableau de bord. Sur
  l'application web et sur l'application mobile (task-454).

- **v0.7 — « À traiter par ».** Sur n'importe quel message, une personne de la boîte choisit qui le traitera : le
  médecin titulaire, un confrère membre, la secrétaire délégataire, dans la liste des personnes rattachées et actives,
  avec leur rôle. La ligne porte les initiales de la personne attribuée, et le détail dit « À traiter par … — attribué
  par … le … ». On peut réattribuer, retirer l'attribution, ou attribuer une sélection d'un coup. La personne attribuée
  retrouve le message dans sa vue **« Pour moi »**, avec un compteur, quel que soit le dossier où il a été rangé (hors
  Envoyés, Brouillons et Corbeille) ; sur weda2 dans l'arborescence, sur mobile en puce et en tuile d'Accueil. Elle est
  avertie « … vous a attribué un message », en direct si elle est connectée, sinon à sa prochaine ouverture. Quand le
  message est traité, il sort de « Pour moi » et le détail garde « Attribué à … — traité par … ». Une personne qui a
  perdu l'accès n'est plus proposée ; ses attributions en cours affichent « (accès retiré) ». Sur l'application web
  et sur l'application mobile (task-457).

- **v0.8 — Conversation en chat.** Le praticien ouvre un fil en conversation (« Voir en conversation » sur un message,
  bouton « ouvrir en conversation » dans la liste web, toucher du fil sur mobile). Les messages s'affichent en bulles,
  du plus ancien au plus récent, les siens à droite, avec l'auteur réel et son rôle, les séparateurs de jour, les pièces
  jointes et les comptes rendus. Le texte cité et la signature sont repliés quand c'est sûr ; au moindre doute, la bulle
  montre tout. « Lire le message complet » et « Vue email » restent à portée. Chaque envoi indique « envoyé »,
  « distribué », « non distribué » ou « lu à {heure} », d'après les accusés reçus, qui n'apparaissent jamais comme des
  messages. La saisie montre les destinataires (tous les participants du fil) et avertit s'ils ont changé ; sur le web,
  Entrée envoie et Maj+Entrée va à la ligne ; sur mobile, la flèche envoie. On joint un fichier, ou sur mobile un
  document du dossier patient. Ouvrir le fil marque ses messages lus. Sur l'application web et sur l'application
  mobile (task-487).

- **v0.9 — « Pour moi » et « À traiter » : la puce porte son compteur.** En tête de la liste, la puce « À traiter »
  porte le nombre de messages à traiter du dossier (ou sous-dossier) affiché, ou du tag dans une vue par tag ; la puce
  « Pour moi » porte le nombre de messages attribués à la personne et non traités, pour toute la boîte. À zéro, la puce
  ne s'affiche pas. Si le praticien traite le dernier message pendant qu'il est sur la puce, elle reste affichée avec 0
  (« Annuler » peut remettre le message sous ses yeux) et disparaît dès qu'il change de filtre ou de dossier. Ouvrir un
  filtre dont il n'y a rien à afficher montre « Tous », sans toucher au filtre retenu des vues par tag ; un nombre que
  le serveur ne fournit pas (combinaison de tags, vue « Mails du patient ») laisse la puce sans chiffre. Sur weda2,
  l'entrée « Pour moi » du menu de gauche disparaît : la puce est sa seule entrée. Sur l'application web et sur
  l'application mobile (task-492).

- **v0.10 — « Traité » sur un message d'un fil traite aussi ses précédents.** Quand le praticien marque « Traité » un
  message d'une conversation, les messages précédents du même fil, encore à traiter, sortent avec lui de « À traiter » ;
  une réponse plus récente reste à traiter. L'avis dit « Traité — 3 messages du fil », et « Annuler » les remet tous
  dans leur état d'avant. Un message du fil attribué à une autre personne reste dans son « Pour moi » ; un compte rendu
  de biologie à acquitter reste à acquitter, et l'avis le dit. Le détail d'un message traité ainsi dit « Traité par …
  le … (avec le fil) ». Partout où « Traité » se propose : ligne, détail, conversation, balayage sur mobile, sélection ;
  « Traiter les N messages affichés » garde sa règle. Sur l'application web et sur l'application mobile (task-493).

- **v0.11 — La liste en conversation est plus sobre.** En vue Conversation, la ligne d'un fil ne se déplie plus :
  les messages du fil ne s'affichent plus une seconde fois sous la ligne. À côté de l'objet, une petite bulle et un
  nombre disent combien de messages compte le fil, tous dossiers confondus ; le libellé « 3 messages » est lu au survol
  et par le lecteur d'écran. Ce nombre remplace les autres mentions du compte sur la ligne. La ligne est en gras tant
  qu'un message du fil est non lu dans le dossier affiché, même si le dernier message est lu. Sélectionner la ligne
  ouvre le fil en conversation, ce qui lit ses messages reçus ; de retour à la liste, la ligne n'est plus en gras. Le
  compteur de non-lus du dossier continue de compter des messages, et la vue Liste garde une ligne par message, sans
  indicateur. Sur l'application web et sur l'application mobile (task-494).

- **v0.12 — La page d'arrivée au choix.** Dans ses paramètres, section « Organisation », le praticien choisit la page
  sur laquelle la messagerie s'ouvre, par deux cartes illustrées : « Tableau de bord » ou « Messagerie » sur
  l'application web, « Accueil » ou « Messages » sur l'application mobile. Un geste enregistre aussitôt, sans déplacer
  la personne ; le choix vaut à la prochaine entrée, sur les deux applications et dans Weda. Tant que rien n'est
  choisi, rien ne change, et la carte sélectionnée est celle de la page réellement ouverte. Un lien direct vers un
  message, une adresse demandée avant la connexion ou l'envoi d'un document depuis Weda l'emportent toujours. La page
  non retenue n'est jamais affichée, même brièvement. Les cartes se choisissent aussi au clavier, et la carte retenue
  porte une coche (task-504).

- **v0.13 — Agir sur tout un dossier.** Après une absence, ouvrez le menu ⋯ de la Réception.
  Dans une boîte partagée, la lecture vaut pour toute l'équipe. Vérifiez le nombre de messages avant
  de confirmer. Ceux qui arrivent ensuite restent intacts. Pour examiner les résultats en attente,
  choisissez « Voir les résultats à acquitter ». Vous gardez la main sur chaque acquittement (task-524).

- **v0.14 — La pastille du dossier suit le geste.** Après « Tout marquer comme lu », « Tout marquer comme traité »
  ou « Vider », la pastille du dossier change aussitôt, sans recharger la page, même si la liste des dossiers
  était affichée depuis un moment. « Annuler » la rend tout aussi vite. Auparavant, l'application web pouvait
  garder l'ancien nombre jusqu'à cinq minutes (task-532).

- **v0.15 — Répondre sans recopier tout l'échange.** « Répondre » et « Répondre à tous » ne citent plus que ce que le
  correspondant vient d'écrire, même quand son logiciel a recopié tout l'historique. Le fil reste rangé chez lui.
  Ajouter en copie un confrère qui n'était pas dans l'échange retire la citation, avec l'avertissement « Citation
  retirée » ; la retirer de la copie la rend, et « Remettre la citation » la rétablit sur décision du praticien. Une
  case « Inclure le message d'origine », dans la rédaction et sous la saisie de la vue chat, permet de répondre sans
  aucune citation, sans toucher au texte saisi ni à la signature. Dans le doute, c'est le message entier qui est cité.
  Le transfert est inchangé. Sur l'application web, dans Weda et sur l'application mobile (task-488).

- **v0.16 — Une réponse à sa propre boîte se lit en ouvrant le fil.** Sur le web et sur mobile, la réponse
  apparaît une seule fois. Si sa copie reçue était le dernier message non lu, la ligne perd le gras et la barre
  bleue dès le retour à la liste. Le compteur du dossier baisse sans rechargement (task-556).

- **v0.17 — L'assistant ne reste plus caché derrière la conversation.** Sur l'application web, en vue Conversation,
  le dernier geste décide de ce que montre le volet de lecture. Demander l'assistant sur des messages sélectionnés
  pendant qu'un fil est ouvert affiche l'assistant, qui travaille sur ces messages ; le fermer ramène le volet
  habituel. Ouvrir un fil pendant que l'assistant est ouvert affiche la conversation, et l'assistant ne réapparaît
  plus quand on la quitte. Un parcours automatique vérifie les deux sens (task-591).

- **v0.18 — L'application mobile traite la liste comme le web.** « Tout marquer comme traité » ne propose plus de
  « marquer 0 message » : quand rien ne peut l'être, la fenêtre dit pourquoi (par exemple, un résultat reste à
  acquitter), ne propose que « Fermer » et « Voir les résultats à acquitter », qui ouvre leur file sans rien acquitter.
  Le raccourci « Voir les N résultats à acquitter » passe en tête du menu quand ces résultats font la majorité du
  compteur « À traiter ». Les traitements de la liste quittent le haut de la liste pour le « ⋯ » de la rangée des
  filtres, et la vue d'une seule étiquette se traite comme le menu de cette étiquette : la confirmation dit ce qui
  sera traité et ce qui reste. Deux parcours automatiques le vérifient sur les deux applications (task-601).

- **v0.19 — Une ligne écrite par le correspondant ne disparaît plus près d'une citation.** Une ligne comme « De : 10 mg
  à 5 mg par jour », écrite juste au-dessus du message cité, était prise pour un début de citation : elle manquait dans
  la bulle, et dans la citation de la réponse. Elle s'affiche désormais aux deux endroits, sur le web et sur mobile.
  Les réponses des logiciels de messagerie courants se replient comme avant (task-610).

### Conformité réglementaire

- **v0.1 — Imputabilité.** Un acquittement qui revient garde l'auteur réel qui l'avait posé, délégataire compris. Le
  fait de le rendre au message est tracé au journal comme acte de la plateforme, sans personne, sans INS ni nom de
  patient, et conservé aussi longtemps que les autres accès aux données de santé (task-453).
- **v0.2 — Changer la date de suivi est un acte tracé.** Le journal de la boîte dit qui a changé la date de début du
  suivi, quand, et de quelle date à quelle date, délégataire compris (task-466).
- **v0.3 — La réponse est imputée à la personne qui l'a écrite.** En boîte partagée, le bandeau nomme le délégataire
  ou le membre qui a répondu, jamais la boîte ni le titulaire à sa place (task-459).
- **v0.4 — Une seule liste de tags par boîte.** Toutes les personnes de la boîte partagent les mêmes tags ; poser
  un tag reste tracé au nom de la personne qui l'a posé (task-486).
- **v0.5 — Le classement automatique est un acte de la plateforme.** Une pose de tag système est tracée au journal
  comme acte système, sans personne. Retirer un tag système reste tracé au nom de la personne qui l'a retiré,
  délégataire compris, et toute la boîte voit ce retrait (task-456).

- **v0.6 — Traiter est un acte tracé.** Marquer traité ou remettre à traiter est inscrit au journal au nom de la
  personne réelle, avec le geste, délégataire compris ; le journal de la boîte est lisible de toutes les personnes
  rattachées (task-454).

- **v0.7 — Attribuer est un acte tracé.** Attribuer, réattribuer ou retirer une attribution est inscrit au journal au
  nom de la personne réelle, avec la personne attribuée en objet (task-457).

- **v0.8 — Lire et répondre en conversation sont des actes tracés.** Chaque message lu à l'ouverture d'un fil est
  inscrit au journal au nom de la personne qui l'a ouvert ; la réponse est tracée au nom de la personne qui l'a écrite,
  et sa bulle porte son nom et son rôle chez les autres personnes de la boîte (task-487).

- **v0.10 — Une trace par message traité avec le fil.** Chaque message du fil traité par le même geste a sa propre
  trace au journal, au nom de la personne réelle et de son rôle, délégataire compris, avec la mention « avec le fil » ;
  « Annuler » est tracé de même, message par message (task-493).

- **v0.12 — Un réglage par personne, tracé à son nom.** Dans une boîte partagée, le titulaire, le délégataire et le
  membre règlent chacun leur page d'arrivée, sans effet sur les autres. Chaque enregistrement des réglages reste
  inscrit au journal au nom de la personne réelle. Le réglage n'ouvre aucun accès : il ne s'applique qu'après une
  connexion réussie (task-504).

- **v0.15 — Minimisation des données dans les réponses.** Une réponse ne transporte plus l'historique complet du fil,
  données de santé comprises, vers chaque destinataire (RGPD art. 5.1.c). Un professionnel absent de l'échange ne
  reçoit la citation que si le praticien le décide (secret partagé, CSP L.1110-4) (task-488).

### Sécurité

- **v0.1 — Aucune perte silencieuse.** Un message supprimé pour de bon ne détruit plus la trace de prise de
  connaissance d'un résultat. Dans le doute sur l'identité d'un document, la plateforme ne rattache rien et le trace
  (task-453).
- **v0.6 — La biologie n'est jamais résolue par erreur.** Aucun « Traité », seul ou en groupe, n'écrit d'acquittement :
  un résultat jamais lu ne peut pas être clos en masse (task-454).
- **v0.7 — L'avis ne parvient qu'à la personne visée.** Dans une boîte partagée, l'avis d'attribution n'atteint que
  la personne attribuée, jamais les autres personnes de la boîte, et ne porte aucun contenu clinique. Seules les
  personnes actives de la boîte voient la liste des personnes et peuvent attribuer (task-457).
- **v0.8 — Rien ne part vers le mauvais fil.** Si le praticien change de fil pendant la relecture qui précède l'envoi,
  la réponse ne part pas ; aucune réponse ne demande d'accusé de lecture au correspondant (task-487).
- **v0.10 — Rien n'est clos sans avoir pu être vu.** Traiter un fil ne clôt jamais un message plus récent que celui
  sur lequel le praticien agit, ne touche pas un message confié à une autre personne et n'acquitte jamais une biologie
  (task-493).
- **v0.11 — Aucun message non lu ne reste caché.** En vue Conversation, un message ancien non lu, masqué derrière une
  réponse plus récente déjà lue, garde la ligne de son fil en gras jusqu'à ce qu'il soit lu (task-494).
- **v0.4 — Refus lisibles.** Un nom de tag refusé (vide, trop long, caractère interdit) l'est avec un
  message en français, affiché sous le champ (task-486).

- **v0.13 — Vider la Corbeille ou les Indésirables.** Le titulaire ou un membre de la boîte
  organisationnelle peut confirmer cette suppression définitive. Un délégataire ne peut pas vider
  ces dossiers. Le journal indique qui a agi et quels messages ont été touchés (task-524).

- **v0.19 — Aucune information médicale masquée sans preuve.** Une posologie ou une date de contrôle écrite près d'une
  citation n'est plus repliée sur la foi de son seul libellé ; dans le doute, tout le message s'affiche (task-610).

### Technique / observabilité (sans impact utilisateur direct)

- **v0.1 — Socle commun des traces de travail.** Le modèle qui protège l'acquittement est celui que suivront tous les
  états de travail de l'EPIC (traité, report, attribution, notes, suivis). Un parcours automatique supplémentaire
  vérifie désormais ce cas sur les deux applications (task-453).
- **v0.2 — Date d'arrivée réelle.** La plateforme retient la date d'arrivée de chaque message sur le serveur de
  messagerie : un message ancien relu après un incident reste ancien. Un parcours automatique vérifie, sur les deux
  applications, qu'un compte rendu antérieur au suivi ne réclame rien et s'acquitte quand même (task-466).
- **v0.3 — Drapeau « répondu » sur le serveur de messagerie.** Une réponse envoyée par la plateforme pose le drapeau
  standard « répondu » sur le message d'origine, visible des autres logiciels. Un parcours automatique vérifie le
  bandeau sur les deux applications (task-459).
- **v0.4 — Tags plus longs, sans doublon en cas de clic répété.** Les noms de tag passent de 20 à 40 caractères en
  base, et deux poses simultanées du même tag (double clic, deux personnes de la boîte) donnent un seul tag. Un
  parcours automatique vérifie la saisie sur les deux applications (task-486).
- **v0.5 — Classement sûr en cas d'accès simultanés.** Le classement des messages existants travaille par lots, en
  tâche de fond, sans bloquer l'ouverture de la boîte ni la lecture d'un message en cours d'analyse. Deux parcours
  automatiques vérifient les vues par tag sur les deux applications (task-456).

- **v0.6 — L'état « traité » suit le message.** Il survit à un déplacement ou à un rangement depuis un autre logiciel ;
  un parcours automatique vérifie sur les deux applications le traitement, l'annulation, la biologie laissée à
  acquitter, la réponse et le traitement par un délégataire (task-454).

- **v0.7 — L'attribution suit le message.** Elle survit à un déplacement ou à un rangement depuis un autre logiciel ;
  un message en double copie ne compte qu'une fois dans « Pour moi ». Deux parcours automatiques vérifient
  l'attribution et la vue « Pour moi » sur les deux applications (task-457).

- **v0.8 — La réponse est composée par le serveur.** Objet « RE: », chaînage des références, historique cité et
  signature sont posés par la plateforme, de sorte que la réponse se range dans le bon fil chez le correspondant,
  quel que soit son logiciel. Deux parcours automatiques vérifient, sur les deux applications, la lecture du fil, la
  réponse à tous les participants et l'envoi d'une pièce jointe (task-487).

- **v0.9 — Les compteurs des puces viennent du serveur.** Ce sont les nombres déjà calculés pour le menu des dossiers
  et des tags : aucun calcul local, aucun changement de contrat. Trois parcours automatiques vérifient, sur les deux
  applications, le nombre porté par les puces, leur disparition à zéro et la puce active qui reste à 0 (task-492).

- **v0.10 — Le fil est retrouvé par le serveur.** Les messages d'un fil sont réunis d'après les en-têtes de réponse
  standard de la messagerie de santé, dans tous les dossiers, en une seule lecture pour toute une sélection. Un parcours
  automatique vérifie, sur les deux applications, le traitement d'un fil de quatre messages et son annulation ; le
  parcours de la vue Conversation, qui échouait par intermittence, a été stabilisé (task-493).

- **v0.11 — L'état non lu d'un fil est calculé par le serveur.** La liste reçoit, pour chaque ligne, l'information
  « un message de ce fil est non lu dans ce dossier », sans temps de chargement supplémentaire. Après un geste de
  lecture, l'écran se met à jour par une seule relecture, y compris quand plusieurs personnes de la boîte traitent des
  messages au même moment. Un parcours automatique vérifie, sur les deux applications, la ligne unique, son gras,
  l'ouverture du fil et la lecture des trois messages (task-494).

- **v0.12 — Le choix est retenu par le serveur, sans valeur imposée.** La page d'arrivée est rangée avec les autres
  réglages de la personne ; tant qu'elle n'a rien choisi, le serveur ne retient rien et chaque application garde son
  comportement d'origine. Une valeur inconnue est refusée, et le réglage précédent est conservé. Si le réglage ne peut
  pas être lu en quelques secondes, l'entrée se fait comme avant. Deux parcours automatiques vérifient le choix, son
  effet à l'entrée suivante et le retour au tableau de bord, sur les deux applications et dans Weda (task-504).

- **v0.14 — Les compteurs des dossiers sont relus après chaque action de dossier.** Le serveur ne sert plus une
  liste des dossiers gardée en mémoire après un geste qui en change les nombres, même quand ce geste n'aboutit
  qu'en partie. Le parcours automatique « Tout marquer comme lu » charge désormais la liste avant le geste, comme
  le fait un praticien, et vérifie la pastille sur les deux applications. C'est ce cas que la vérification de nuit
  du 2026-12-15 avait trouvé (task-532).

- **v0.15 — Jamais une citation vide à la place du message.** Quand le texte du message cité n'est pas encore prêt, le
  serveur l'attend quelques secondes au lieu de citer un texte vide. S'il ne vient pas, la réponse avec citation est
  refusée avec un message clair, et rien ne part. Hors connexion, le message propose de répondre sans citation. Trois
  parcours automatiques vérifient la citation, son retrait et la case, sur les deux applications (task-488).

---

*Document vivant, reconstruit par la forge à chaque fin de cycle d'une task de l'EPIC.*
