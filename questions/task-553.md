> **Résolu** — Le 19 décembre 2026, l’humain a relu `bcd830dd` et autorisé son envoi sous condition de deux passages complets sur une VM libre. Le coordinateur a confirmé les deux passages depuis le poste sur forge-3, libre après task-549, sans fiche wip ni review dans ce couloir. Le fichier joué par `ssh forge-3 'bash -s' < provision.sh` a pour SHA-256 `d6672fbf903466a767012c3ce6c92863cdbe17bc13492b52f4fef3c12613a45c`.

| Passage complet | Code | Bilan | Fin du script | SHA-256 de /etc/apparmor.d/bwrap (préfixe transmis) |
|---|---|---|---|---|
| 1 | 0 | `bwrap ok` | `PROVISION_OK` | `a8233a819d4e29aa…` |
| 2 | 0 | `bwrap ok` | `PROVISION_OK` | `a8233a819d4e29aa…` |

Le coordinateur confirme que les deux empreintes du profil sont identiques. Après le second passage, `bwrap --ro-bind / / --dev /dev --proc /proc --unshare-all true` a rendu 0 et `cd ~/HealthPlatform && codex sandbox -- sh -c "echo inside"` a affiché `inside`. La condition d’envoi est remplie.

---

# task-553 — Relecture du correctif et validation sur une VM libre

**Étape** : `/review` (validation finale, 19 décembre 2026, forge-5)

Pouvez-vous relire le diff local et confirmer l’autorisation d’envoi après les deux passages complets sur une VM libre ? Merci d’indiquer la VM disponible depuis le poste ou de consigner ici les résultats des deux passages.

Sur forge-5, la commande de relecture est `git -C ~/relecture-task-553 show bcd830dd -- Tools/devvm/provision.sh`. Le commit reste local sur la branche de relecture. Le script a pour SHA-256 `d6672fbf903466a767012c3ce6c92863cdbe17bc13492b52f4fef3c12613a45c`.

La revue anticipée est approuvée. Le bilan a donné KO puis ok et les deux écritures ciblées ont laissé le même profil. Le test bwrap et le bac à sable Codex fonctionnent sur la VM déjà corrigée. Le chargement du profil reste obligatoire. Seul un échec du contrôle au bilan est informatif.

La fiche wip de cette tâche occupe forge-5. Aucune autre VM libre n’est accessible ici par SSH avec une clé d’hôte vérifiée. Le script complet reste donc à jouer deux fois depuis le poste avec le fichier relu, après contrôle de disponibilité par /status. Vérifier à chaque passage bwrap ok, PROVISION_OK et le SHA-256 de /etc/apparmor.d/bwrap. Après le second passage, rejouer les deux contrôles du plan de test. La mesure sur VM neuve reste prévue à la prochaine création.

Aucun changement de chaîne envoyé. Conserver la fiche en wip jusqu’à la validation et à l’accord humain.
