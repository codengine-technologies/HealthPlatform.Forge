> **Résolu le 2026-12-27** : l'humain a demandé de forcer le merge malgré la nuit rouge. task-621 est mergée et archivée.
> Reste ouvert : api-mail #456, puis une nuit complète verte.

# merge task-621 — refusé : la nuit e2e du 2026-12-27 est rouge

**Étape** : /merge, garde 2 ter (`nightly.py merge-check`, code 1). Aucune PR mergée, aucune branche supprimée.
**PR** : api-mail #455, ouverte. Tous les autres contrôles passent (CI verte, à jour avec `develop`, label `awaiting-human-merge`).

**Task-621 n'est pas en cause** : la nuit a joué `develop` d'api-mail à `5251ebb8`, sans elle.

**Ce que la nuit a vu** (rapport Playwright de forge-6, `~/e2e-nuit/out/2026-12-27/mobile-report.json`) :
- 12 scénarios rouges, voie mobile seulement. La voie Angular est verte.
- Tous échouent pendant la **préparation** du test, entre 01:05:39 et 01:10:02 UTC : 10 sur `ImapProtocolException: The IMAP server has
  unexpectedly disconnected` pendant l'authentification, 2 sur un rattachement par délégation refusé (HTTP 400).
- Après 01:10:05, la suite repasse au vert. Aucune déconnexion de ce type du 21 au 26 décembre.

**Cause probable, non prouvée** : le plafond de 30 connexions IMAP par utilisateur du banc (`dovecot.conf`, `mail_max_userip_connections`),
piège `plafond-userip-du-banc` de `conventions/e2e.md`. La coupure à l'authentification et le retour après environ 5 min (délai d'inactivité
des sessions IMAP) y correspondent. Le journal de Dovecot n'est pas conservé par la nuit : impossible de trancher entre un banc trop juste et
une fuite de connexions. Trois tests ont été ajoutés depuis la nuit verte ; la densité de tests avant l'échec est la même (20 en 5 min).

**Mise à jour du 2026-12-27, 13 h 20** : décision humaine, plafond relevé à 50 (api-mail #456). Essai complet sur cette branche : **vert**
(`metrics/e2e-nuit/essai/2026-12-27-forge-6.md`). **Cause prouvée** : pic mesuré à 31 connexions, retour à 15, donc pas de fuite. Un essai ne lève
pas le blocage. Reste à faire : merger #456 à la main, obtenir une nuit complète verte sur `develop`, relancer `/merge 621 --i-tested`.

**Décision demandée au départ** :
1. Rejouer la nuit complète sur forge-6 (`nightly.py run --date 2026-12-27`, ≈ 1 h 35). Verte, elle lève le blocage.
2. Attendre la nuit du 2026-12-28.
3. `/po` : une task qui corrige la nuit (`**Corrige la nuit**: 2026-12-27`), avec le journal Dovecot conservé pour prouver la cause.

Puis relancer `/merge 621 --i-tested`.
