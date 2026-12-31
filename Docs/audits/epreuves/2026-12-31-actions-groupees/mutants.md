# Mutants non tués — épreuve « actions groupées et actions de dossier »

Campagne du 2026-12-31, api-mail `e81b534d`. Relecture de la sortie Stryker (`mutation.json`), rien relancé : 171 mutants
non tués sur 391. Six sont tués par les tests joints (vu rouge), un septième l'est par une variante au même effet. Les
autres sont « non vérifié » sauf mention : ils n'ont été rejoués ni contre les tests joints, ni contre l'intégration.

Les « tests joints » sont `ActionsGroupeesTestsVerts.cs.txt` et `ActionsGroupeesUnitairesTestsVerts.cs.txt`. S1 à S10 et R1
renvoient à la section « Tests à ajouter » de `rapport.md`.

## 1. Score et cible

Stryker.NET 5.2.0, 1 350 s, tests unitaires de `mss.mail.application.tests` seuls (jamais l'intégration).

| Tués | Survivants | Sans couverture | Délai dépassé | Score |
|---|---|---|---|---|
| 220 | 104 | 67 | 0 | 56,3 % (220 sur 391) ; 67,9 % sur le seul code couvert |

Hors score : 85 mutants non compilables et 1 947 ignorés (hors cible, journalisation), presque tous hors des lignes visées.

Cible, dans `src/Application/Services/Implementation/` :

| Fichier (abrégé) | Lignes | Tués | Survivants | Sans couverture | Score |
|---|---|---|---|---|---|
| `EmailFlagService.cs` (EFS) | 280-371 | 29 | 1 | 0 | 96,7 % |
| `BulkMailActionService.cs` (BMA) | 48-225 | 36 | 3 | 0 | 92,3 % |
| `FolderActionPolicy.cs` (FAP) | tout | 28 | 2 | 1 | 90,3 % |
| `ImapService.cs` (IS), suppression groupée | 4214-4345 | 42 | 8 | 0 | 84,0 % |
| `MailHandlingService.cs` (MHS) | 131-300 | 31 | 4 | 9 | 70,5 % |
| `FolderActionService.cs` (FAS) | tout | 45 | 58 | 38 | 31,9 % |
| `ImapService.FolderActions.cs` (IFA) | tout | 9 | 28 | 19 | 16,1 % |

FAS et IFA sont surtout exercés par des tests d'intégration, que Stryker ne joue pas : un survivant n'y veut pas dire « gardé par rien ».

## 2. Les mutants, par méthode (S = survivant, N = sans couverture)

Sauf mention, « tué par un test joint » = **non vérifié** : seuls neuf défauts ont été rejoués.

- **BMA `ExecuteAsync`** (2 S) : 50 contrôle de demande nulle retiré ; 54 texte d'erreur vidé.
- **BMA `ChangeFlagsAsync`** (1 S) : 144 texte d'erreur vidé.
- **EFS `TraceBatch`** (1 S) : 358 la réponse tracée dit toujours « queued », même après un refus.
- **FAP `Requested`** (1 S) : 10 les messages écartés sont soustraits au lieu d'être ajoutés.
- **FAP `Check`** (1 S, 1 N) : 24 (N) une action inconnue devient permise ; 27 texte vidé.
- **FAS `Key`** (2 S, 1 N) : 36 identité remplacée par vide (S), par un texte (N) ; 37 clé vide, commune à tous.
- **FAS `SaveAsync`** (2 S, 1 N) : 42 durée toujours 1 min, ou toujours 2 min ; 46 (N) enregistrement Redis retiré.
- **FAS `LoadAsync`** (3 S, 4 N) : 53 « ou » devenu « et » (deux fois) ; 54 (N) refus hors ligne retiré, texte vidé ; 56 (N) refus d'un dossier vide retiré, texte vidé ; 58 contrôle du rôle retiré.
- **FAS `PendingAsync`** (2 N) : 64 demande vidée ; 66 ordre inversé.
- **FAS `FreshScopeAsync`** (14 S, 3 N) : 74 test d'étiquette inversé, filtre d'étiquette retiré ; 75 génération « ou », génération inversée ; 76 « et », action inversée ; 77 messages connus ajoutés aux manquants ; 79 (N) analyse des manquants retirée ; 80 trois variantes de « s'il en manque » ; 81 « ou » ; 83 « et », action inversée, « au moins un » devenu « tous » ; 84 (N) refus « synchronisation en cours » retiré, texte vidé.
- **FAS `PreviewAsync`** (3 S, 2 N) : 92 « et », action inversée, rôle inversé (N) ; 93 condition inversée ; 96 (N) nombre de personnes inversé.
- **FAS `ConsumeAsync`** (3 S, 5 N) : 110 (N) condition Redis inversée, refus retiré, texte vidé ; 113 « et » (deux fois) ; 114 (N) refus retiré, texte vidé ; 115 jeton non effacé du cache.
- **FAS `PlanAsync`** (2 S, 1 N) : 122 (N) prend les messages lus au lieu des non lus ; 126 « remis à traiter » inversé ; 129 « ou ».
- **FAS `OutsideAsync`** (3 N) : 139 trois inversions sur « copie hors du dossier ».
- **FAS `ApplyAsync`** (6 S, 4 N) : 147 (N) refus sans aperçu retiré, texte vidé ; 150 (N) refus « la sélection a changé » retiré, texte vidé ; 153 trois variantes du choix lu / autre action ; 158, 159, 160 additions du bilan devenues soustractions.
- **FAS `UndoAsync`** (4 N) : 167 mauvais jeton ; 170 action inversée ; 175 copies hors dossier inversées ; 176 contrôle de l'heure inversé.
- **FAS `ExecuteAsync`** (12 S) : 188 arrondi de l'heure ; 193 « ≥ 0 » ; 194 l'annulation perd son heure ; 196 sept variantes de « faut-il garder de quoi annuler » ; 197 rien n'est gardé pour annuler, ou sous la mauvaise clé.
- **FAS `MutateAsync`** (5 S, 6 N) : 212 (N) action inversée ; 214 (N) remise à traiter retirée ; 219 action inversée ; 223 état « traité » non écrit ; 230 (N) trois variantes ; 233 (N) erreur avalée ; 236 action inversée ; 240 miroir « lu » non écrit, ou inversé.
- **FAS `Trace`** (6 S, 2 N) : 255 effet « lu » ignoré ; 258 (N) type forcé, deux sens ; 259 annulation tracée « traité » ; 266 trois variantes du succès ; 269 échecs ajoutés aux ignorés.
- **IFA `ReadFolderFlagsAsync`** (15 N) : 18 libellé ; 20 connexion inversée, refus retiré, texte ; 22 texte ; 23 ouverture retirée ; 26 dossier vide inversé ; 27 et 28 lecture tronquée, drapeaux non demandés ; 29 « ou » ; 31 comparaison inversée ; 32 refus « le dossier a changé » retiré, texte ; 37 fermeture retirée, ou avec purge.
- **IFA `ApplyFolderFlagsAsync`** (24 S, 4 N) : 45 libellé ; 47 (N) refus retiré, texte ; 49 (N) texte ; 50 contrôle du rôle retiré ; 51 ouverture retirée ; 56 texte ; 59 action inversée ; 60 cherche toujours les lus, ou toujours les non lus ; 66 et 73 action inversée ; 70 trois variantes ; 71 « lu » non posé, ou non silencieux ; 75 marque de suppression non posée, ou non silencieuse ; 76 suppression retirée ; 78 sens inversé ; 79 « non lu » non posé, ou non silencieux ; 81 non silencieux ; 84 mise à jour locale retirée ; 92 fermeture retirée, ou avec purge ; 94 (N) erreurs de fermeture inversées.
- **IFA `ReconcileFolderAsync`** (4 S) : 110 liste en cache gardée ; 113 action inversée, purge locale retirée ; 114 cache des messages gardé.
- **IS `DeleteEmailsFromTrashAsync`** (3 S) : 4225 non silencieux ; 4235 vérification de diagnostic retirée ; 4239 liste en cache gardée.
- **IS `MoveEmailsToTrashAsync`** (4 S) : 4263 « ≥ 0 » ; 4284 vérification de diagnostic retirée ; 4288 et 4289 listes en cache gardées (source, Corbeille).
- **IS `TraceBulkDeleteAudits`** (1 S) : 4316 suppression tracée en échec.
- **MHS `MarkTagViewHandledAsync`** (2 S, 1 N) : 149 (N) étiquette inconnue non signalée ; 153 vue vide relue quand même ; 156 traite aussi l'échange.
- **MHS `RecordDocumentGestureAsync`** (2 S, 1 N) : 230 absence inversée, « ou » ; 235 (N) traitement retiré.
- **MHS `UndoHandledAsync`** (7 N) : 250 garde les messages sans identifiant ; 253 efface aussi les « remis à traiter » ; 255 état non effacé ; 256 « remis à traiter » non rendu ; 258 trace retirée, libellé vidé ; 259 évènement aux autres écrans retiré.

### Les vingt plus intéressants

| Site | Ce que le mutant change pour le médecin | Tué par un test joint ? |
|---|---|---|
| FAS:92 (« et ») | un titulaire seul sur sa boîte peut « Vider » ou tout traiter sans confirmation | non vérifié |
| FAS:150 | l'aperçu d'une action peut en confirmer une autre (« lu » devient « vider ») | non vérifié |
| FAS:266 (`failed != 0`) | une action complète est inscrite en erreur au journal | non vérifié ; à la lecture, non |
| FAS:84 | l'action part sur un dossier pas encore à jour | non vérifié |
| FAS:158 | bilan : résultats à acquitter sous-comptés | **oui** (S2) |
| FAS:129 | mes propres messages attribués ne sont pas traités | **oui** (S3) |
| FAS:96 | boîte partagée : tout passe en lu sans confirmation | **oui** (S4) |
| MHS:156 | la vue par étiquettes traite des messages non affichés | **oui** (S6) |
| IS:4316 | suppressions réussies inscrites en erreur | **oui** (S7) |
| FAS:259 | annulation inscrite « traité » | **oui** (S9), et par un test d'architecture existant |
| FAS:266 (« ou ») | action incomplète inscrite comme un succès | **oui**, par une variante au même effet (S10) |
| MHS:258 (trace) | annulation sans trace | **non** ; vu par ce même test d'architecture existant (S8) |
| FAS:176 | l'annulation vise les messages changés depuis, pas les siens | non vérifié ; seule une variante a été rejouée (S5) |
| FAS:159 | bilan : messages attribués à d'autres sous-comptés | non vérifié |
| FAS:160 | bilan : messages écartés mal comptés | non vérifié |
| FAS:58 | l'aperçu ne refuse plus un délégataire ; l'application, si (IFA:50) | non vérifié |
| IFA:50 | second contrôle du rôle perdu, juste avant de détruire | non vérifié |
| FAS:37 | un aperçu utilisable par une autre personne | non vérifié |
| IFA:32 | l'aperçu accepte un dossier qui vient de changer | non vérifié |
| MHS:253 | annuler efface aussi les « remis à traiter » avant de les réécrire | non vérifié |

## 3. Mon tri

**Méritent un test, non proposés dans le rapport** (aucun test existant repéré à la lecture, rien de rejoué) :
1. FAS:92 : confirmation demandée au titulaire **seul** pour « Vider » et « Tout marquer comme traité ». Le plus important.
2. FAS:150 : un aperçu ne confirme que son action et son dossier.
3. FAS:266 : une action complète est un succès au journal. Le test joint ne lit que le cas incomplet.
4. FAS:83-84 et IFA:31-32 : dossier pas à jour, refus et rien de changé.

**Méritent une assertion de plus, peu coûteuse** : FAS:159 et 160 (à côté du test S2) ; FAP:24 (action inconnue refusée) ; EFS:358 (réponse tracée après un refus) ; FAS:269 (compte des ignorés après un échec) ; FAS:58 (aperçu refusé au délégataire).

**Déjà couverts par les tests joints** : les sept « oui » du tableau. FAS:176 l'est sans doute aussi, à confirmer.

**Sans doute vus par l'intégration existante, à confirmer avant d'écrire un test** (le parcours normal casserait) : FAS 37, 74 à 81, 122, 126, 139, 153, 167 à 175, 194 à 197, 212 à 240, 255, 258 ; FAP:10 ; IFA 20 à 31, 51, 59 à 79 (hors « silencieux »), 84, 113 ; MHS 149, 230, 235, 250 à 256, 259.

**Équivalents ou sans intérêt** :
- textes et libellés vidés (BMA 54, 144 ; FAP 27 ; FAS 54, 56, 84, 110, 114, 147, 150 ; IFA 18, 20, 22, 32, 45, 47, 49, 56 ; MHS 258) : aucun comportement ne change ;
- « silencieux » (IFA 71, 75, 79, 81 ; IS 4225) : seule la réponse du serveur est plus bavarde ;
- vérifications de diagnostic (IS 4235, 4284) : elles n'écrivent que dans les logs ;
- « ≥ 0 » et relectures en trop (FAS 80 et IFA 70 pour la seule variante « ≥ 0 » ; IS 4263 ; MHS 153) : même résultat, un appel de plus ;
- FAS 36 : une identité vide est déjà refusée plus tôt ;
- FAS 115 et 113 : deux protections contre le double usage ; en retirer une ne se voit pas, sauf double clic simultané ;
- FAS 42 (durée d'un jeton), FAS 66 (ordre de la file), BMA 50 (demande nulle), IFA 37, 92, 94 (fermeture) : effet nul ou négligeable ;
- IFA 110, 114 et IS 4239, 4288, 4289 (caches) : pas équivalents, au pire une liste en retard ; faible priorité.
