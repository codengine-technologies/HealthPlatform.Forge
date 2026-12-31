# Règles — pannes et coupures de la messagerie ou de la base pendant un geste

Campagne `2026-12-31-pannes-coupures`, api-mail `e81b534d075d25a7adf23b84285e27d676699497`. Statut : `écrite` (déjà
énoncée, source citée), `validée` (confirmée par l'humain), `proposée` (déduite par Claude). R1 à R7 validées
par l'humain le 2026-12-31.

| Règle | Énoncé | Source | Statut |
|---|---|---|---|
| R1 | Une action annoncée comme réussie a bien eu lieu sur le serveur de messagerie, ou reste en attente et y arrive au retour | demande de cette campagne ; task-621 pour la corbeille ; `PendingActionService` (task-330, task-473) : une action en attente n'est retirée qu'après un vrai succès | validée |
| R2 | Quand une coupure empêche un geste ou une lecture d'aboutir, le médecin lit une panne passagère qui nomme la bonne cause (messagerie ou base) et porte un code et une référence, jamais une erreur inattendue | task-420, task-421, task-423, task-425 ; règle 12 de `CLAUDE.md` | validée |
| R3 | Une coupure ne fait jamais dire qu'un message, un dossier ou une pièce jointe est introuvable, ni conseiller de le retirer | task-600, task-605, task-606, task-616 ; `conventions/csharp.md` (absence conclue seulement sur une lecture aboutie) | validée |
| R4 | Au retour, rien n'est perdu ni fait deux fois, que l'application rejoue le geste ou que le médecin le refasse ; seule exception, un envoi annoncé comme incertain | task-330 et task-473 pour les envois, AUD-47 pour la copie dans « Envoyés » ; étendue par Claude au déplacement, à la corbeille et au geste refait à la main | validée |
| R5 | Après le retour et la reprise des gestes en attente, l'application et le serveur disent la même chose (lu ou non lu, suivi, dossier, nouveaux messages), et le dernier geste du médecin gagne | task-584, task-589 | validée |
| R6 | Une liste de messages rendue incomplète par une coupure le dit, et les messages manquants reviennent à la lecture suivante | déduite de task-315 (« rien lu » n'est pas un succès) et task-589 ; le silence actuel est connu et laissé au registre (BH-8930b566e6730f5b, décision humaine du 2026-12-24) | validée |
| R7 | Un geste qui a eu lieu n'est jamais annoncé comme raté parce que la suite a coupé : il est dit réussi, ou incertain | task-473 pour les envois ; étendue par Claude au déplacement, à la corbeille et aux dossiers | validée |

## Générateur

**Gestes**, pour les sept règles : vraie API, vraie base PostgreSQL, Dovecot (lecture) et GreenMail (envoi). Chaque cas
tire une suite de gestes, une coupure (messagerie ou base), son moment (avant, pendant, réponse perdue, juste après), un
retour, puis parfois le même geste refait. On compare la réponse, la base et le serveur relu par un autre client.

Moyens de couper :

- **Déjà dans les tests** : `ScriptedImapClientWrapperFactory` (session coupée ou muette, lecture de corps coupée, réponse
  de changement d'état perdue, MOVE ou UIDPLUS retirés), `XOAuth2SmtpServer`, et pour la base un verrou suivi d'une
  annulation de requête, ou connexions interdites puis sessions fermées.
- **À ajouter dans la copie jetable seulement** : couper pendant MOVE, COPY, EXPUNGE, APPEND et les opérations de dossier.
- **Banc de charge** : Toxiproxy est devant IMAP et SMTP, pas devant PostgreSQL. Le trafic est chiffré : il coupe à un
  instant quelconque, pas sur une commande choisie. Son image n'est pas sur cette VM. Complément possible, pas le moyen principal.

## Carte des portes d'entrée

Carte faite par recherche de texte : `graphify` est absent de la VM, `epreuve.py carte` n'a pas été joué.

| Famille | Routes | Chemin dans le code |
|---|---|---|
| Lectures | `MailController` : dossiers, listes du jour, non lus, en-têtes, contenu, résumé, pièces jointes, enrichissement ; `MailExportController` : impression, PDF, EML | `ImapService`, `OnlineMailDataProvider`, `EmailSummaryService`, `MailExportService` ; garde `FolderPathGuard` ; quota `MailboxQuotaService` |
| Lu, non lu, suivi | PUT `status/read`, `unread`, `flagged`, `unflagged`, unitaires et groupés | `EmailFlagService` (base) → `FlagPropagationService` → file `PendingActions` → serveur |
| Reprise au retour | `ConnectionController` (à la main), `BackgroundSyncService` (début de synchronisation) | `PendingActionService.ProcessPendingActionsAsync` |
| Corbeille | DELETE `emails/{id}` et `emails/bulk`, action groupée, reprise | `ImapService.DeleteEmailAsync`, `DeleteEmailsAsync` |
| Déplacement | PUT `{id}/move`, `bulk/move`, action groupée | `ImapFolderService.MoveEmailAsync`, `BulkMoveEmailsAsync` → `ImapMoveHelper` |
| Dossiers | créer, renommer, supprimer ; `FolderActionsController` (tout un dossier, annuler) | `ImapFolderService`, `FolderActionService` |
| Envois | `sendmail`, `cancel-and-replace`, `pending-emails/{id}/send`, `drafts/{id}/send`, réponses de conversation, accusé de lecture | `OutgoingMailService` → `SmtpService`, puis `SentArchiveService` ; `MdnService` |
| Base seule | étiquettes, envois en attente, acquittements de biologie | dépôts PostgreSQL |

Écrans : weda2 et mobile choisissent leur texte d'après le code de l'erreur ; un code absent ou faux donne un message faux.

## Pistes vues à la lecture, à éprouver (non vérifiées)

1. Coupure pendant une mise à la corbeille, un déplacement ou une opération de dossier : réponse 500 au lieu d'une panne (R2).
2. Déplacement fait sur le serveur, puis base coupée ou réponse perdue : annoncé comme raté ; refait, il répond « introuvable » (R3, R7).
3. Serveur sans MOVE : coupure entre la copie et l'effacement, puis nouvel essai, donc deux exemplaires possibles (R4).
4. Panne de plus de 12 secondes environ après un envoi : la copie peut manquer pour toujours dans « Envoyés » ; réponse perdue
   au dépôt : copie en double possible (R1, R4).
5. Mise en file d'un « lu » qui échoue : réussite annoncée, changement jamais envoyé au serveur (R1, R5).
6. Base arrêtée ou connexion refusée : 500 probable, car seuls quelques codes PostgreSQL sont reconnus ; étiquettes : 500 (R2).
7. Actions sur tout un dossier et quota : panne dite sans le code de la messagerie (R2).
8. Accusé de lecture coupé pendant l'envoi : 500 sans « incertain », second accusé possible au nouvel essai (R2, R4).

## Formes jugées théoriques

- Coupure pendant l'écriture d'un brouillon sur le serveur : `AppendToDraftsAsync`, `ReplaceDraftAsync` et
  `DeleteDraftAsync` n'ont pas d'appelant trouvé dans `src` ; les brouillons vivent dans Redis.
- Changement d'état envoyé au serveur sans file d'attente : branchement de test ou dégradé seulement.
- Envoi rejoué tout seul au retour : exclu par conception (task-320).

La coupure entre copie et effacement (piste 3) est **rare**, pas théorique : elle demande un serveur qui refuse MOVE.

## Ce que ces règles ne couvrent pas

- Les pannes de Redis, du proxy PSC, de l'annuaire et de l'IA ; dans ce montage, Redis est en général un substitut.
- Les coupures entre le navigateur et api-mail, et l'affichage réel : on lit la réponse, pas l'écran.
- Le contenu des fils, la rédaction, les pièces jointes et le détail des actions groupées : autres épreuves en cours.
- Le journal des actes pendant une panne (BH-87d3d899f468b902, BH-317da16481dbc416, BH-7b20e70671ff2145).
- Déjà au registre, donc classés « déjà connu » : CODE-049, 050, 051, 052, 054, 055, 056, 064, BH-8930b566e6730f5b.

## Décisions de l'humain (2026-12-31)

1. R7 : « résultat incertain, vérifiez » convient pour un déplacement ou une suppression dont la réponse se perd.
2. R6 : gardée telle quelle ; une liste rendue incomplète le dit (liste partielle signalée).
3. Copie manquante dans « Envoyés » : pas tranché. Tirée sous R1 et R4 ; un écart sur ce seul point est une **question**.
4. R2 : un redémarrage de la base ou une connexion refusée compte comme « base coupée ».
5. L'action groupée pendant une panne est laissée à l'épreuve « actions groupées ».
6. Moyen de couper : le client IMAP piloté, étendu dans la copie jetable ; pas de Toxiproxy.
