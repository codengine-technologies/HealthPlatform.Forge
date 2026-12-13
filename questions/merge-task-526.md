# Résolu — task-526, attestation reçue

Le 2026-12-13, le premier contrôle de /merge a arrêté la commande. Le paramètre reçu `—i-tested` commence par un tiret cadratin. La règle 10 et le contrôle 1 de `agents/merge.md` exigent `--i-tested`.

La commande humaine `/merge 526 --i-tested` a levé le blocage. PR #16 fusionnée après contrôles.
