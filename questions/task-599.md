# task-599 — contre-analyse : registre recommandé

**Étape** : /contre-analyse (2026-12-23)

**Verdict** : registre — mineur, fréquence rare.

Le défaut est réel : un Message-ID sans chevrons entouré de blancs fait manquer le message dans « Pour moi » et
« À traiter ». Mais seul un en-tête hors norme le déclenche (RFC 5322 impose les chevrons), et aucun des 11 421
messages de la base locale ne l'a. La preuve fournie est fragile (réflexion sur un champ privé, base de test et non
PostgreSQL).

**Décision attendue** : ajouter au champ `**Contre-analyse**:` de la task l'une de ces mentions :

- `; décision humaine du AAAA-MM-JJ : développer` → la task part en cycle ;
- `; décision humaine du AAAA-MM-JJ : registre` → ligne au registre `Docs/audits/bughunter-registre.md`, task retirée ;
- `; décision humaine du AAAA-MM-JJ : écarter` → task retirée.
