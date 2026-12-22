# Résolu — synchronisation demandée par l'humain le 2026-12-22

Branche synchronisée avec develop (5aecde1f, sans conflit), build et suite complète verts sur le poste, CI de la PR verte (run 51052621592). Reste à rejouer /merge task-584 --i-tested.

# task-584 — CI rouge et branche en retard sur develop (PR api-mail #432)

Attestation --i-tested reçue. Nuit e2e du 2026-12-22 verte. PR #432 ouverte, label awaiting-human-merge, aucune demande de changements.

Blocage (gardes 4 et 5) :
- CI rouge (run 51047448327) : même NU1903 YamlDotNet 18.1.0 (GHSA-r5w3-c3gf-w53h) que task-586, sans lien avec le code de la task.
- La branche a 1 commit de retard sur develop : 5fbf340b (task-586), qui porte YamlDotNet 18.1.2.
- La fusion d'origin/develop dans la branche est sans conflit (git merge-tree).

Rien n'a été mergé ni supprimé. La task reste en done.

Décision attendue : synchroniser la branche fix/hpf-task-584-bug-apres-une-panne-un-message-remis-en par `git merge origin/develop` (règle 4), build + suite complète, push, CI verte, puis rejouer /merge task-584 --i-tested.
