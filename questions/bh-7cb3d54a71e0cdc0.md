# BugHunter BH-7cb3d54a71e0cdc0 — anomalie majeure à confirmer

**Étape**: `/bughunter`
**Catégorie**: BUG_CONFIRMATION
**Urgence**: normale (P1)
**Gravité supposée**: MAJOR
**Confiance**: PROBABLE (ISOLATED)
**Dépôt**: client-angular
**Anomalie**: BH-7cb3d54a71e0cdc0 — investigation 4694239f34db4e45b39177c007d298a1

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Vous passez de votre boîte personnelle à celle du cabinet dans « Mes messageries », puis vous revenez à votre boîte.

### Le problème

Hypothèse à confirmer. Le changement de boîte pourrait se faire sans que la fermeture de la précédente soit signalée.

### Le risque pour vous

En consultant le journal, vous pourriez avoir du mal à savoir quand vous avez quitté chaque boîte.

### Le comportement attendu

Chaque changement doit laisser une trace de fermeture avant l’ouverture de la boîte suivante.

### Comment vérifier la correction

1. Ouvrez une première boîte de test, puis une seconde et revenez à la première.
2. Avec l’équipe de test, relisez le journal dans l’ordre des opérations.
3. Vérifiez que chaque départ correspond à une fermeture suivie de la bonne ouverture.

### Niveau de preuve

Un essai isolé a relevé les changements sans demande de fermeture. Le contenu réel du journal reste à contrôler. La reproduction indépendante reste à faire. Le résultat à l’écran reste à vérifier.

## Demande de confirmation

Hypothèse non confirmée. Ce document n’est pas une tâche de la forge : il ne doit déclencher aucune correction. Il décrit ce qu’il reste à établir avant toute décision.

Pour trancher : confirmer (la tâche passe par /po) ou écarter, puis écrire « Résolu » en tête.

## Hypothèse du chercheur (non vérifiée par le coordinateur)

- Titre proposé : Weda2 change de messagerie sans demander la fermeture de la précédente
- Déclencheur supposé : Depuis la messagerie A ouverte, sélectionner B dans Mes messageries, puis revenir à A.
- Symptôme supposé : Dans l’essai en mémoire, la boîte courante passe à B puis à A sans aucune requête de fermeture.
- Comportement attendu selon le contrat cité : Un POST /api/v1/sync/logout pour A avant le passage à B, puis un pour B avant le retour à A. Le journal doit indiquer, dans l’ordre, ouverture A, fermeture A, ouverture B, fermeture B, ouverture A.

## Ce qui manque pour confirmer

- Deux reproductions indépendantes de l’assertion cible (acquises : 0).
- Motif actuel : ISOLATED. Prochaine action : rejeu client indisponible, confirmation humaine.

Preuves conservées : state/proofs/4694239f34db4e45b39177c007d298a1.json.
