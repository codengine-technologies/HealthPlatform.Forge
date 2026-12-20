---
description: Campagne d'audit de code par Codex sur une VM libre, en cage, contre-vérifiée par Claude, sans task rédigée
argument-hint: "{perimetre} [--on forge-N] [--timeout-min N]"
---

# /audit-code — Campagne d'audit de code par Codex

Usage (poste seulement, hors chaîne autonome) :
- `/audit-code envoi-brouillons` : Codex cherche des défauts dans le périmètre `Tools/audit/perimetres/envoi-brouillons.md`,
  sur la première VM libre.
- `--on forge-N` : cette VM seulement. `--timeout-min N` : borne de Codex (120 par défaut).

Read `agents/audit-code.md` and execute the full playbook :

0. Pré-vol : plan de contrôle à jour, outils et périmètre sur `origin/develop`, `step.sh start --task audit-{date}-{p} --step audit`.
1. VM libre (`orca environment list`, puis `nightly.py busy`, `codex login status`, `bwrap`, verrou), comme `/pilote`.
2. Lancer `Tools/audit/run.sh` par `ssh`, détaché, depuis un `git archive origin/develop` : clones neufs, restauration
   hors cage, **preuve d'isolement** (réseau compris), Codex **dans la cage bubblewrap** (réseau propre, sortie par le
   seul mandataire HTTPS vers OpenAI, `.git` en lecture seule), collecte désarmée, contrôle.
3. Attendre `STATUS` en arrière-plan, **2 h 15 au plus**.
4. Rapatrier, rejouer `audit.py check --shas` sur le poste. Refus → `refus.md`, rien n'est publié.
5. Publier le rapport brut (`à contre-vérifier`), `shas.json` et les `tests-*.diff` par `lane.sh sync`.
6. Contre-vérification par l'agent `reviewer` : maintenu, requalifié ou réfuté, avec la raison.
7. `audit.py finalize --shas` (bilan, contrôle final, registre), ligne de campagne, `lane.sh sync`.
8. Telegram `🔎` (périmètre, compteurs, chemin : rien d'autre), `step.sh end`, clones jetables effacés.
9. Table des findings à l'humain. **Aucune task rédigée** : l'humain choisit, puis `/po`.

## ⏱️ Instrumentation (obligatoire)

```bash
Tools/timing/step.sh start --task audit-{AAAA-MM-JJ}-{perimetre} --step audit
Tools/timing/step.sh end --task audit-{AAAA-MM-JJ}-{perimetre} --step audit --status ok --note "{n} findings, {m} maintenus"
```

`--status skipped` si aucune VM n'est libre, `--status failed` si l'isolement n'est pas prouvé ou si Codex échoue.

## Rules

- Jamais depuis une VM ni par `/pilote` : Orca lance Codex hors cage, avec les secrets du couloir lisibles.
- Rien ne se pousse depuis la VM. Aucun correctif, aucune task. HAG inchangé.
- Telegram : périmètre, compteurs et chemin du rapport. Jamais d'extrait ni de description de défaut.
