# Résolu — option A retenue par l'humain le 2026-12-22

YamlDotNet monté en 18.1.2 sur la branche de la PR #430 (b52cba2b) : version centrale, référence directe dans l'AppHost, lock files régénérés. Build et suite complète verts sur le poste, CI de la PR verte (run 51040879753). Reste à rejouer /merge task-586 --i-tested.

# task-586 — CI rouge sur la PR api-mail #430 (avis de sécurité YamlDotNet)

Attestation --i-tested reçue. Nuit e2e du 2026-12-22 verte. PR #430 ouverte, label awaiting-human-merge, fusionnable.

Blocage (garde 4, CI rouge) : le job build du run 51029386520 échoue à la restauration, sans lien avec le code de la task.
NU1903 en erreur : YamlDotNet 18.1.0 (Directory.Packages.props:46) est visé par l'avis GHSA-r5w3-c3gf-w53h, corrigé en 18.1.2.
Projets refusés : mss.mail.api.tests, mss.mail.integration.tests, mss.mail.e2e, mss.mail.AppHost.
Le dernier vert de develop (a6e3e82c, 2026-12-21 15:07) date d'avant la prise en compte de l'avis : develop sera rouge au prochain run.

Rien n'a été mergé ni supprimé. La task reste en done.

Décision attendue :
- A. Monter YamlDotNet en 18.1.2 sur la branche de la PR #430 (comme task-506 pour NU1903), relancer la CI, puis rejouer /merge task-586 --i-tested.
- B. Faire la montée par une task dédiée sur develop, puis synchroniser la PR #430 et rejouer /merge.
