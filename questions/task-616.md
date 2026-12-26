**Résolu (2026-12-26, décision humaine) : développer, élargie au constat voisin weda2.** Le constat voisin entre dans la fiche (`**Repos**: api-mail, client-angular`) : un déplacement par le menu qui échoue doit le dire au médecin. Relancer `/correctif task-616` ; si une condition du mode tombe, basculer en `/develop` comme le dit le playbook.

# task-616 — contre-analyse : registre (mineur, rare)

**Étape** : /correctif, étape 1 (contre-analyse BugHunter, `start.md` étape 1b).

**Verdict** : registre — mineur × rare.

**Raison** : le défaut de code est réel, mais il faut à la fois un dossier affiché encore absent de la table et une coupure pendant la seule lecture de contrôle. Pour le déplacement d'un message, aucun client n'affiche « introuvable » : corriger api-mail seul ne changerait rien à l'écran pour ce geste. Détail dans la section « Contre-analyse (2026-12-26) » du task file.

**Décision attendue** : ajouter au champ `**Contre-analyse**:` du task file
`; décision humaine du {AAAA-MM-JJ} : développer` (puis relancer `/correctif task-616`), `: registre` ou `: écarter`.

**Constat voisin, à décider à part** : dans weda2, un déplacement par le menu qui échoue n'affiche rien au médecin, quelle que soit la cause codée par api-mail. C'est plus fréquent que le défaut de cette fiche ; une task par `/po` est conseillée.

Aucune branche créée, aucune réservation : la task reste en `todo-`.
