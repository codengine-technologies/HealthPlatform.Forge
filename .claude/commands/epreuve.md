---
description: Éprouve les règles métier d'un périmètre sur des milliers de cas générés (textes, fichiers ou gestes), livre les tests manquants
argument-hint: "{perimetre} [--sans-attendre] | {perimetre} --suite"
---

# /epreuve — Règles métier éprouvées sur des milliers de cas

Usage (poste, hors chaîne autonome, lancé par l'humain) :
- `/epreuve rattachement-patient` : prépare la copie et la carte, propose 3 à 7 règles, puis **s'arrête** pour que
  l'humain les valide.
- `/epreuve {perimetre} --suite` : règles validées → générateur, tirs, sabotages, tri, rapport. Finit toujours par les tests
  verts et rouges, les mutants triés, et une task « tests verts » qui attend l'accord de l'humain dans `tasks/onhold/`.
- `--sans-attendre` : enchaîne sans validation. Un écart sur une règle non validée est alors une **question**, jamais un défaut.

Read `agents/epreuve.md` and execute the full playbook.

Outil : `Tools/epreuve/epreuve.py` (`prepare`, `carte`, `run`, `mutation`, `filet`, `check`, `clean`, `rejouer`).
Tests : `python -m unittest Tools/epreuve/test_epreuve.py`.

## ⏱️ Instrumentation (obligatoire)

```bash
Tools/timing/step.sh start --task epreuve-{AAAA-MM-JJ}-{perimetre} --step epreuve
Tools/timing/step.sh end --task epreuve-{AAAA-MM-JJ}-{perimetre} --step epreuve --status ok --note "{n} défauts, {q} questions, {r} règles tenues"
```

## Rules

- Lecture seule sur api-mail : tout se passe dans la copie jetable. Aucun correctif, **aucune task pour un constat** :
  l'humain choisit, puis `/po`. Seule exception, la task « tests verts », écrite dans `tasks/onhold/` : elle n'en sort qu'à
  l'accord de l'humain.
- Données de test fictives. Aucune donnée de santé ni adresse MSSanté dans les règles ou le rapport.
- Ne jamais dire « règle tenue » sans son nombre de vérifications et son sabotage vu.
