Résolu — A, point 5 inclus (décision humaine du 2026-12-16)

BIO-008 v2 remet lui-même son message non lu côté serveur avant de lire l'accueil, sur les deux clients ; preuve rouge :
BIO-008 joué après MAIL-002, rouge avant, vert après. INS juste de la fixture et test de garde gardés en prévention, le
test de garde couvre aussi `E2eTwoPatientsXdm` et `E2eWedaImportMessage`, dont les INS de test sont corrigées. Test
d'intégration sur un CDA du domaine NIR de production (cité s'il existe). Consigne `conventions/e2e.md` : un scénario qui
lit un état « non lu » le pose lui-même. BIO-002 weda2 comme prévu. La DoD s'adapte (note dans le task file).

---

# task-537 — BIO-008 n'est pas rouge à cause de l'INS de la fixture : la DoD demande une preuve impossible

**Étape** : `/develop`, Step 0 (lecture et vérification du plan), couloir forge-1, 2026-12-16. Aucun code écrit.

## Constat, mesuré sur forge-1

1. **La règle de task-468 ne s'applique pas à la fixture.** `MailRepository.ResolveMedicalDocumentPatient` ne contrôle
   la clé d'INS que si `PatientIdentityCheck.RequiresSafeIdentity(domaine)` est vrai, c'est-à-dire pour les domaines
   NIR et NIA **de production** (`1.2.250.1.213.1.4.8` / `.9`). La fixture `CrBioHorsEchelle` est dans le domaine de
   **test** `1.2.250.1.213.1.4.10` : sa clé fausse n'empêche pas le rattachement.
2. **Banc e2e monté sur `origin/develop` (6c69f5c6), juste après le seed** :
   - le compte rendu HORSECHELLE est **rattaché** à sa fiche (`PatientId` non nul) ;
   - `GET /api/v1/biology/abnormal-unread` rend **HORSECHELLE** avec sa valeur « > » ;
   - **E2E-BIO-008 joué seul sur le mobile : vert** (21 s), avec la fixture actuelle à clé fausse.
3. **La vraie cause du rouge de nuit est l'ordre de la suite complète.** Le widget ne garde que les documents **non
   lus**. La nuit, un test antérieur marque toute la réception lue :
   - mobile : E2E-MAIL-002 « actions groupées — tout sélectionner + marquer lu en masse » (8ᵉ test, BIO-008 est le 26ᵉ) ;
   - weda2 : « actions groupées — tout sélectionner et marquer lu » (30ᵉ test, BIO-008 est le 50ᵉ).

   Contrôle : après qu'un test a ouvert le message HORSECHELLE, `abnormal-unread` ne rend plus que PAT-TROIS.
   Le `/e2e` de task-467 ne jouait pas MAIL-002 avant BIO-008 : il était vert.
4. **BIO-002 sur weda2** : le diagnostic de la task tient (liste attendue écrite en dur sur deux seeds, alors que
   `cr-bio-hors-echelle` est aussi en attente). Ce point se corrige comme prévu.
5. **Hors du dossier `Fixtures`**, deux jeux e2e construits en C# portent aussi des INS de test à clé fausse
   (`E2eTwoPatientsXdm`, `E2eWedaImportMessage`). Ils sont dans le domaine de test, donc rattachés quand même.

## Ce qui ne peut pas être tenu tel quel

- DoD : « E2E-BIO-008 … **vu rouge sur la fixture d'avant**, vert sur la nouvelle, sur les deux clients » : faux, il est
  vert sur la fixture d'avant.
- Attendu 1 et le test d'intégration de la DoD (« le même CDA avec une clé d'INS fausse n'est pas rendu ») : vrai pour
  le domaine NIR de production, **faux pour le domaine de test** de la fixture. Le test d'intégration ne peut pas être
  écrit avec l'OID de test sans changer la règle de production.
- Corriger seulement l'INS de la fixture laisserait la nuit **rouge** sur BIO-008.

La forge ne réécrit ni la DoD ni le plan validé en session : décision humaine.

## Décision attendue

- **A (proposition de la forge).** Garder l'INS juste et le test de garde (prévention, sans effet sur le rouge), et
  corriger la vraie cause : BIO-008 v2 ne dépend plus de l'état « non lu » laissé par les tests précédents. Il remet
  lui-même son message non lu par le serveur avant de lire l'accueil (geste d'un « autre appareil », état relu du
  serveur), sur les deux clients. Preuve rouge : BIO-008 joué **après** MAIL-002 (`--grep "E2E-MAIL-002|E2E-BIO-008"`)
  rouge sur le code d'avant, vert après. Le test d'intégration de la DoD porte sur un CDA du domaine **NIR de
  production** (clé juste → rendu, clé fausse → file à intégrer), ou est cité s'il existe déjà. Une consigne
  `conventions/e2e.md` : un scénario qui lit un état « non lu » le pose lui-même.
- **B.** Variante de A, mais c'est MAIL-002 qui remet non lus les messages qu'il a marqués lus (il rend la boîte comme
  il l'a trouvée), et BIO-008 ne change que d'annotation.
- **C.** Faire porter à la fixture une INS du domaine NIR **de production** (fictive, clé juste) pour que le contrôle de
  task-468 s'applique vraiment. Ne règle pas le rouge seul : à combiner avec A ou B.
- **D.** Autre.

Pour B ou A, préciser si le point 5 (INS fausses hors de `Fixtures`) entre dans le test de garde de cette task.

## État des dépôts

- Branches `fix/hpf-task-537-nuit-e2e-du-16-ins-de-fixture-a-cle` créées et poussées sur api-mail, client-mobile et
  client-angular, **sans commit**. Arbres propres.
- Task en `wip-`, couloir forge-1. Banc e2e démonté.
