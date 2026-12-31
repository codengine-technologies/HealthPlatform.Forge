# Mutants non tués — épreuve « pièces jointes et lecture MIME »

Campagne du 2026-12-31, api-mail `e81b534d`. Relecture de la sortie Stryker (`mutation.json`), rien relancé : 73 mutants non
tués sur 238. Huit ont été rejoués contre les tests existants, intégration comprise : six y sont vus. Les deux autres le sont
par les tests joints, `PiecesJointesTestsVerts.cs.txt`. Le reste est trié à la lecture du code, donc **non vérifié**.

S2 à S8 et S10 renvoient à la section « Tests à ajouter » de `rapport.md`.

## 1. Score et cible

Stryker.NET 5.2.0, 752 s, tests **unitaires** liés aux fichiers visés (58 classes d'`application`, 35 d'`api`). « Non tué » ne veut pas
dire que l'intégration ne le voit pas.

| Tués | Délai dépassé | Survivants | Sans couverture | Score |
|---|---|---|---|---|
| 159 | 6 | 61 | 12 | 69,3 % (165 sur 238) |

Hors score : 8 mutants statiques (`ServedAttachment.cs`), 155 non compilables, et les ignorés (hors des lignes visées, journalisation).

| Fichier (abrégé) | Lignes | Tués | Non tués | Score |
|---|---|---|---|---|
| `ServedAttachment.cs` | tout | 11 | 0 | 100 % |
| `AttachmentZipNameDisambiguator.cs` (ZIP) | tout | 17 | 2 | 89,5 % |
| `OutgoingMailService.cs` (OMS) | 155-240 | 34 | 7 | 82,9 % |
| `MailExportService.cs` (MES) | 120-130, 330-410 | 21 | 5 | 80,8 % |
| `EmailAddressHelper.cs` (EAH) | 100-147 | 16 | 8 | 66,7 % |
| `ServiceImplementation.cs` (SI) | 180-215 | 6 | 3 | 66,7 % |
| `MailController.cs` (MC) | 160-180, 821-1100 | 29 | 21 | 58,0 % |
| `MedicalSourceParts.cs` (MSP) | 135-155 | 4 | 3 | 57,1 % |
| `ImapService.cs` (IS) | 3670-3880 | 27 | 24 | 52,9 % |

## 2. Les 73 mutants, par méthode (N = sans couverture)

- **ZIP `Disambiguate`, `Sanitize`** (2) : 27 contrôle de null retiré ; 56 repli immédiat d'un nom vide retiré.
- **EAH, adresse de l'expéditeur** (3) : 101 trois variantes du contrôle d'une adresse incomplète.
- **EAH `ExtractAttachments`** (2) : 111 nom toujours vide (**S4**) ; 111 texte de repli d'un nom absent changé.
- **EAH `EstimateAttachmentSize`** (3) : 135 contrôle de null ; 138 `<=` devenu `<` ; 139 retour anticipé retiré.
- **MSP `VisibleAttachments`** (3) : 142 contrôle de null ; 144 repli sur une liste vide retiré ; 147 (N) retour anticipé retiré.
- **SI `GetAttachmentStreamAsync`** (3 N) : 190 toujours la première homonyme, toujours l'appel avec rang, condition inversée.
- **IS `GetAttachmentStreamAsync`** (14) : 3679, 3709, 3788 libellés vidés ; 3688, 3714, 3736, 3749, 3755 mesures de durée retirées ; 3690 contenu vide en base servi tel quel ; 3698 flux inscriptible ; 3729 « déjà ouvert » mal compté ; 3730 ouverture du dossier retirée ; 3762 nom demandé au lieu du nom de la partie ; 3766 limite de mise en base décalée d'un octet.
- **IS `FindAttachmentPartAsync`** (5) : 3802 aucun message demandé ; 3803 structure non demandée ; 3812 cherche d'abord dans tout le message ; 3812 ne cherche plus dans le corps (**S5**) ; 3813 (N) prend une partie d'un autre nom.
- **IS `ReadCachedAttachmentAsync`, `WriteCachedAttachmentAsync`** (2) : 3819 lit toujours la première homonyme (**S6**) ; 3824 écrit toujours sur la première (**S7**).
- **IS `BuildCachedAttachmentStreamAsync`, `DeleteEmailAsync`** (3) : 3856 met en base une pièce vide (**S8**) ; 3871 flux inscriptible ; 3880 libellé vidé.
- **MES `BuildEmlAsync`** (5) : 334, 338, 363, 397 textes vidés ; 342 échec de connexion ignoré.
- **OMS `ResolvePartsByReferenceAsync`** (7) : 163, 165 sortie anticipée sans pièce ; 173 (N) pièce déjà présente relue comme une référence (**S10**) ; 176 deux variantes du contrôle d'une référence incomplète ; 207 deux variantes du type de la pièce transférée.
- **MC `DownloadAttachment`** (13) : 830 rang 0 refusé ; 833, 836 textes ; 843, 889, 894, 895, 898, 900 (N), 901 (N), 915, 917 mesure de durée ; 864 rang demandé ignoré (**S2**).
- **MC `DownloadAttachmentByIdAsync`** (4 N) : 937, 945 textes ; 948 trace du téléchargement retirée (**S3**) ; 956 flux inscriptible.
- **MC `DownloadAttachmentsZip`** (4) : 986, 1013 textes ; 1042 nom de l'archive vide ; 1045 ZIP servi pour affichage au lieu d'enregistrement.

### Les vingt plus intéressants

| Site | Ce que le mutant change pour le médecin | Tué par un test joint ? |
|---|---|---|
| IS:3812 (repli retiré) | un résultat `.hpm` placé dans le corps est listé mais ne s'ouvre pas | **oui** (S5), par aucun test existant |
| IS:3824 | ouvrir la seconde homonyme abîme la première | **oui** (S7), par aucun test existant |
| MC:864 | la seconde pièce de même nom rend la première | non ; vu par un test existant (S2) |
| IS:3819 | même effet, au second téléchargement | non ; vu par un test existant (S6) |
| MC:948 | téléchargement du PDF d'un document sans trace | non ; vu par un test existant (S3) |
| EAH:111 (nom vidé) | toutes les pièces listées sans nom | non ; vu par un test existant (S4) |
| IS:3856 | contenu vide mis en base à la première ouverture | non ; vu par un test existant (S8) |
| OMS:173 | un fichier ajouté depuis le poste est refusé à l'envoi | non ; vu par un test existant (S10) |
| MC:830 | toute pièce demandée avec le rang 0 est refusée ; les clients comptent à partir de 0 | non vérifié |
| SI:190 (« toujours la première ») | la seconde homonyme rend la première | non vérifié ; même effet que S2 |
| SI:190 (inversé) | idem, et la première prend l'autre chemin | non vérifié |
| IS:3813 | un `.hpm` du corps rend une autre partie du message | non vérifié ; le test S5 devrait le voir |
| IS:3812 (ordre inversé) | une pièce du corps passe devant la pièce jointe de même nom | non vérifié |
| OMS:176 (« et ») | référence incomplète : erreur 500 au lieu d'un refus expliqué | non vérifié |
| OMS:176 (null) | même effet, autre champ manquant | non vérifié |
| OMS:207 | le confrère reçoit la pièce sous le type d'origine, pas celui demandé | non vérifié |
| MC:1045 | le ZIP s'ouvre dans la page au lieu de s'enregistrer | non vérifié |
| MC:1042 | archive téléchargée sans nom | non vérifié |
| EAH:111 (repli changé) | une pièce sans nom recevrait un texte quelconque | non vérifié ; lié au constat E4 |
| IS:3690 | une pièce vide en base est rendue vide au lieu d'être relue sur le serveur | non vérifié ; lié au constat E6 |

## 3. Mon tri

**Méritent un test, joints** : IS:3812 (S5) et IS:3824 (S7).

**Méritent une assertion de plus, peu coûteuse** :
1. OMS:176 : une référence sans dossier, ou sans numéro de message, est refusée avec un motif (400).
2. MC:1042 et 1045 : le ZIP sort en « pièce jointe », avec son nom.
3. IS:3812 (ordre inversé) : une pièce jointe et une partie du corps de même nom.
4. OMS:207 : type de la pièce transférée.

**Déjà vus par l'intégration existante** : S2, S3, S4, S6, S8, S10 (vérifié).

**Sans doute vus par l'intégration existante** (le parcours normal casserait, non vérifié) : MC:830 ; SI:190 (trois) ; IS:3730, 3802, 3803, 3813.

**À revoir avec les constats** : EAH:111 (repli) avec E4 ; IS:3690 avec E6.

**Équivalents ou sans intérêt** :
- libellés et textes vidés (IS 3679, 3709, 3788, 3880 ; MES 334, 338, 363, 397 ; MC 833, 836, 937, 945, 986, 1013) ;
- mesures de durée et compteurs (IS 3688, 3714, 3729, 3736, 3749, 3755 ; MC 843, 889, 894, 895, 898, 900, 901, 915, 917) ;
- contrôles de null (ZIP 27 ; EAH 135 ; MSP 142) ;
- sorties anticipées au même résultat (ZIP 56 ; EAH 138, 139 ; MSP 147 ; OMS 163, 165) ;
- flux inscriptible (IS 3698, 3871 ; MC 956) : personne n'y écrit ;
- IS 3762 (même nom des deux côtés), IS 3766 (un octet de décalage), MSP 144 (liste absente, jamais rendue par la bibliothèque) ;
- MES 342 : l'échec de connexion serait signalé un peu plus loin ;
- EAH 101 : adresse de l'expéditeur, hors du périmètre de l'épreuve.
