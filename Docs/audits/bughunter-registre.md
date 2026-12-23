# Registre BugHunter — défauts réels, non prioritaires

> Tenu par `/contre-analyse` (`agents/contre-analyse.md`), depuis le 2026-12-23. Un défaut entre ici quand la
> contre-analyse le classe « registre » par la matrice gravité × fréquence (mineur rare ou théorique, majeur
> théorique, cosmétique non courant) **et** que l'humain le confirme. Il reste connu et visible, sans cycle de forge.
> Une task qui touche le même code peut le corriger au passage, en le citant. Une graine réelle (recette, production,
> nuit e2e) qui montre le défaut plus fréquent qu'estimé le fait sortir du registre : `/po` rédige alors la task.

| Anomalie | Ancienne task | Défaut | Gravité | Fréquence | Raison | Décision |
|---|---|---|---|---|---|---|
| BH-ea027025ba20c248 | task-599 | Un message attribué manque dans « Pour moi » et « À traiter » quand son Message-ID, sans chevrons, est entouré de blancs (`MailAssignmentRepository.Anchored`, `MailHandlingQueries.HasAnchorIn` ne retirent que les chevrons ; MailKit garde les blancs d'un Message-ID sans chevrons). | mineur | rare | En-tête hors norme (RFC 5322 impose les chevrons) ; 0 cas sur 11 421 messages de la base locale. Correctif conseillé s'il est repris : `Trim()` dans `MapDtoToMail`, jamais en élargissant les expressions SQL d'ancrage (semi-jointure de task-499). | humaine, 2026-12-23 |
