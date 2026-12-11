> **Résolu** (2026-12-11) — décision humaine : task-516 annulée entièrement, archivée sans code.

# task-516 — archive_messages : api-mail ne rend aucun rôle `\Archive`

**Étape** : /develop, Step 0 (lecture du contrat, avant tout code)
**Décision attendue** : arbitrage humain (périmètre et contrat)

## Constat

La règle 2 demande de reconnaître le dossier d'archives **à son rôle** (`\Archive`), « quel que soit son nom ». La note
technique de la task prévoit ce cas : « Sans rôle rendu par api-mail, écrire `questions/task-516.md` ».

api-mail ne rend pas ce rôle :

- `Dtos/FolderDto.cs`, `enum FolderType` : `Inbox, Sent, Drafts, Trash, Junk, Important, All, Custom, Tag`. Il n'y a pas
  de valeur `Archive`.
- `Api/Mail/src/Application/Helpers/ImapHelper.cs` (l. 55-68) traduit les attributs IMAP `Inbox`, `Sent`, `Drafts`,
  `Trash`, `Junk`, `Important` et `All`, mais jamais `FolderAttributes.Archive`. Un dossier d'archives arrive donc dans
  api-mcp en `Custom`, comme n'importe quel dossier créé par le médecin.

api-mcp n'a aucun moyen de le reconnaître autrement que par son nom, ce que la règle 2 exclut.

## État des dépôts

- `api-mcp` : branche `feat/task-516-mcp-classer-deplacer-archiver-creer-un` créée et poussée, **aucun commit**.
- Aucun autre dépôt n'a été touché. La task reste en `wip-*`.

## Options

1. **Livrer `move_messages` et `create_folder` seuls ; `archive_messages` part dans une US à part** (recommandé).
   Cette US ajoute d'abord le rôle dans le contrat : `Archive` en fin de `FolderType`, ce qui garde le rang des autres
   valeurs, puis sa traduction dans `ImapHelper`. Ses Repos seraient `dtos-mss, api-mail, api-mcp`, avec la publication
   NuGet, le verrou porteur de contrat des couloirs et le `contract_impact` des clients mobile et Angular.
   Il faudrait aussi vérifier que l'IMAP de l'opérateur MSSanté publie bien `\Archive` (SPECIAL-USE, RFC 6154) : sinon,
   le rôle n'existe sur aucune boîte réelle.
2. **Étendre task-516 au contrat** : ajouter `dtos-mss` et `api-mail` à ses Repos et faire l'option 1 dans la même task.
   Elle sortirait de son périmètre propre (C7 : fichiers propres à api-mcp, vague 2), et dtos-mss est un porteur de
   contrat que d'autres couloirs ne pourraient plus réserver pendant ce temps.
3. **Reconnaître le dossier par son nom** (« Archives », « Archive »…). Cela contredit « quel que soit son nom » de la
   règle 2 et de la DOD : la forge ne le fera pas sans une décision écrite qui modifie la règle.

## Pour reprendre

Écrire la décision dans le task file (Règles métier et DOD si le périmètre change), puis relancer
`/develop task-516`.
