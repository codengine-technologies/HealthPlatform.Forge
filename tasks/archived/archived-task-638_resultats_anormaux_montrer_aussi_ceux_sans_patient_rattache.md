# task-638 — [BUG] Un résultat critique sans patient rattaché n'apparaît pas dans « Résultats anormaux »

**Repos**: api-mail, dtos-mss, client-mobile, client-angular
**Reprises**: 2
**Synchronisations**: 1
**Couloir**: desktop-dev-x2c
**Dependencies**: aucune
**Type**: fix
**Catégorie**: BUGFIX
**Priorité**: haute (majeur, occasionnel)
**Epic**: E025
**Origine**: constat de l'humain sur sa boîte de test, mail 8701, le 2026-12-30

## 🩺 Explication métier — Point de vue du médecin

### Imaginez la situation

Le laboratoire vous envoie un INR à 1,0, signalé « critique bas ». L'identité du patient est incomplète dans le document :
l'application ne le rattache à aucun dossier, et c'est normal.

### Le problème

Le tableau de bord affiche « Aucun résultat anormal non lu ».

### Le risque pour vous

Vous croyez qu'il n'y a rien d'urgent. Le résultat le plus délicat, critique et sans patient sûr, est celui qu'on ne vous
montre pas.

### Le comportement attendu

Le résultat est dans « Résultats anormaux », avec la mention « Patient non rattaché » et le nom écrit sur le document. Vous
ouvrez le message depuis cette ligne, puis vous rattachez le document vous-même.

### Comment vérifier la correction

Voir « Manual Test Plan ».

## Objectif

Tout message non lu de la boîte de réception qui porte une valeur signalée par le laboratoire peut figurer dans « Résultats
anormaux », que son document soit rattaché à un patient ou non.

## Règles métier

- **R1** — Le bloc montre aussi les documents sans patient rattaché. Les autres conditions ne changent pas : message non lu,
  dans la boîte de réception, valeur signalée par le laboratoire, document actif (règle de task-467 et task-612).
- **R2** — Une telle entrée porte la mention « Patient non rattaché ». Le nom écrit sur le document est affiché, présenté comme
  lu sur le document et non vérifié. S'il est incomplet, on montre ce qui existe ; s'il est absent, « Nom absent du document ».
- **R3** — L'application ne rattache rien et ne propose aucun dossier : le contrôle d'identité de task-468 est inchangé.
- **R4** — Une entrée sans patient ne donne ni INS, ni téléphone, ni adresse de messagerie du patient : ces données ne sont pas
  vérifiées. Il n'y a donc ni « Appeler » ni « Email à ».
- **R5** — Dans un même message, deux documents sans patient ne sont réunis que si l'identité écrite est la même (nom, prénom,
  date de naissance, INS). Au moindre doute, deux entrées.
- **R6** — L'ordre ne change pas : les critiques d'abord, puis les plus récents, dix entrées au plus, avec ou sans patient.
- **R7** — L'entrée ouvre le message, sur le web comme sur le mobile. Sur le web, « Voir les détails » n'a aujourd'hui aucun
  effet : il ouvre désormais le message, pour toutes les entrées.
- **R8** — Une fois le document rattaché, et si le message est encore non lu, l'entrée devient une entrée ordinaire, sous le nom
  du dossier, sans la mention.
- **R9** — **Un doublon que le médecin n'a pas confirmé reste visible**, avec la mention « Doublon potentiel ». Le signalement est
  automatique et peut se tromper. Seul un doublon **confirmé par le médecin** quitte le bloc, et seulement s'il est dans le même
  dossier que l'original (borne de task-612). Un doublon rejeté reste visible, sans mention. Décision humaine du 2026-12-30.
- **R10** — R9 ne vaut que pour ce bloc : la fiche du patient et « Bio à acquitter » gardent leur règle.

## Ce qui est établi

Révisions : api-mail `2ab636e0`, dtos-mss `5d39b2a`, client-mobile `22d4ea8`, client-angular `e85da1dd`.

**Lu en base, boîte de test de l'humain** : la boîte de réception a cinq messages non lus avec une valeur signalée, tous
critiques, tous sans patient. Le bloc est donc vide.

| UID | Code | Identité écrite sur le document |
|---|---|---|
| 8701 | LL | nom, prénom, date de naissance, INS de 13 caractères (clé absente) |
| 7785, 7789, 7791, 7797 | AA | prénom et date de naissance ; ni nom, ni INS |

Le nom peut donc réellement manquer (R2). Le 8701 est en plus un doublon confirmé d'un document rattaché (mail 8422) : la règle
de task-612 ne le masquait pas tant qu'il était sans patient. Rattaché à la main le 2026-12-30 au dossier du 8422, il est masqué
comme copie : il ne peut plus servir à vérifier « Patient non rattaché » sans être détaché.

**Lu dans le code** :
- `BiologyRepository.cs`, `UnreadInboxDocumentsOfAPatient` : `Where(d => d.PatientId != null)`. Le même choix existait avant
  task-467, sans justification trouvée dans sa fiche.
- Le regroupement se fait par (message, patient), puis une entrée dont le patient est introuvable est ignorée.
- `ActiveMedicalDocuments.NotHiddenInItsRecord` cache une copie du même dossier dès le signalement : il ne lit que
  `DuplicateRejected`, jamais `DuplicateConfirmed`. Cette requête est partagée avec la fiche du patient et « Bio à acquitter ».
- **Un test affirme le comportement actuel** : `LaboratoryFlagsEndToEndTests`,
  `TheOutOfScaleReport_UnderAProductionNirInsWithAWrongKey_WaitsToBeIntegrated_AndIsNotInTheAbnormalUnread`. Il est à inverser
  sur ce seul point. Ses autres assertions (document à intégrer, aucune fiche créée) restent.
- `PatientAbnormalBiologyDto.PatientId` est obligatoire dans le contrat.
- Web : dans `abnormal-biology-widget.component.html`, « Voir les détails » et « Email à » n'ont pas de gestionnaire de clic.
- Les deux écrans suivent chaque ligne par message et patient : sans patient, deux entrées d'un même message auraient la même clé.

## Périmètre

Le bloc « Résultats anormaux » du tableau de bord, sur le web et le mobile, et sa route `GET /api/v1/biology/abnormal-unread`.

**Hors de la task** :
- « Patients avec mails non lus », qui liste des patients ;
- le masquage des doublons ailleurs que dans ce bloc (fiche du patient, « Bio à acquitter ») ;
- confirmer ou rejeter un doublon depuis le tableau de bord ou le mobile, et revenir sur un doublon confirmé ;
- « Bio à acquitter » et la remise à traiter d'un compte rendu marqué « résolu » ;
- les règles de rattachement et la file « à intégrer » ;
- le bouton « Email à » du web ;
- `client-blazor` : il lit aussi ce contrat. Il n'est pas adapté, mais il doit continuer à compiler.

## Pistes de correction

- **Ajouter** au contrat ce qui dit « non rattaché », sans changer le type de `PatientId` : les clients déjà installés et
  `client-blazor` ne cassent pas. Aucun client ne doit lire un identifiant vide comme un vrai patient.
- Le nom lu sur le document voyage dans un champ distinct, ou sous un indicateur sans ambiguïté.
- **Piège** : ne pas changer la requête partagée pour R9, sinon les doublons reviennent dans la fiche du patient (R10).
- Web : `patient-widget.component.ts`, `viewEmail`, ouvre déjà un message depuis le tableau de bord.
- **Piège** : ouvrir le message le marque lu, donc le retire du bloc. C'est le comportement actuel ; il ne change pas.

## Definition of Done

- [x] Build et suite complète verts sur api-mail, client-mobile et client-angular ; build de dtos-mss vert, paquet publié.
- [x] Test d'intégration de bout en bout pour `GET /api/v1/biology/abnormal-unread` : un compte rendu dont l'INS a une clé
      fausse est rendu, marqué non rattaché, avec le nom du document et sa valeur signalée, lus dans la réponse réelle. Vu
      rouge (règle 1b). Le test existant cité plus haut est inversé, et non supprimé.
- [x] Même test pour R4 : ni INS, ni téléphone, ni adresse dans une entrée non rattachée, alors que le document les porte.
- [x] Même test pour R2 : document sans nom de famille, puis sans aucun nom.
- [x] Même test pour R5 : un message à deux identités donne deux entrées ; deux documents de même identité en donnent une.
- [x] Même test pour R6 : un critique sans patient passe avant un non critique rattaché, et dix entrées au plus sont rendues.
- [x] Même test pour R8 : après rattachement, une seule entrée pour ce document, sous le nom du dossier.
- [x] Même test pour R9 : la copie non lue d'un document du même dossier, original lu, est rendue et marquée doublon potentiel
      (vu rouge) ; confirmée, elle n'est plus rendue ; rejetée, elle est rendue sans la marque.
- [x] R10 : cette même copie non confirmée reste absente de la biologie de la fiche du patient et de « Bio à acquitter ».
- [x] Cas d'échec : message lu, message hors de la boîte de réception, document retiré ou valeur non signalée, sans patient →
      aucune entrée. Preuve par mutation si déjà verts.
- [x] Boîte partagée : un délégataire voit les mêmes entrées que le titulaire ; sans verdict de l'opérateur, il ne voit rien
      (règle 14).
- [x] Mobile et web, tests unitaires vus rouges : mention « Patient non rattaché », nom présent, incomplet et absent, aucun
      bouton d'appel ni d'email, ouverture du message, deux entrées sans patient d'un même message toutes deux affichées.
- [x] Mobile et web, tests unitaires vus rouges : mention « Doublon potentiel », seule et avec « Patient non rattaché ».
- [x] Web : « Voir les détails » ouvre le message, pour une entrée rattachée et non rattachée.
- [x] Les mentions se lisent sans la couleur, au clavier et au lecteur d'écran.
- [x] Aucune donnée de santé ni nom de patient dans les journaux techniques ou dans l'adresse de la page.
- [x] Scénario E2E-BIO-012 ajouté dans `Api/Mail/e2e/scenarios.yml`, `mobile: requis`, `angular: requis`, et implémenté dans les
      deux clients : un compte rendu critique à l'identité non sûre figure dans « Résultats anormaux », avec « Patient non
      rattaché », et la ligne ouvre son message. Le parcours remet lui-même le message non lu (leçon de E2E-BIO-008).
- [x] Fiche d'aide `Api/Mail/docs/aide/documents-doublons-et-versions.md` mise à jour : un doublon signalé reste dans « Résultats
      anormaux » tant qu'il n'est pas confirmé, et la mention existe aussi sur le mobile.
- [x] Trou du filet : ce scénario prouvé rouge sur le bug non corrigé, ligne ajoutée dans `conventions/e2e.md`.
- [x] Fiche d'aide `Api/Mail/docs/aide/tableau-de-bord.md` mise à jour (« et un patient connu », « un document qui n'est rattaché
      à aucun patient n'y est pas » et « “Voir les détails” n'a pas d'effet » ne sont plus vrais),
      `python Tools/aide/aide.py check --task task-638` vert.
- [x] Prévention : consigne ajoutée dans `conventions/csharp.md` : une liste qui alerte sur un résultat ne l'écarte pas parce que
      son patient est inconnu ; elle le montre et le dit.
- [ ] `python Tools/contracts/contract_impact.py check` joué (fait, aucun impact) ; `client-blazor` compile avec le nouveau paquet (non : échec
      antérieur à la task, arbitrage A2).

## Manual Test Plan

Monter la task sur le poste : `/recette task-638`, boîte de test de l'humain. Le mail 8701 doit être **non lu**, et son
document **détaché** de son patient (il a été rattaché le 2026-12-30).

1. Dans weda2, ouvrir **Tableau de bord**, bloc « Résultats anormaux ». **Attendu** : le mail 8701 y est, « Patient non
   rattaché », avec le nom du document et l'INR à 1,0 en critique. Les mails 7785, 7789, 7791 et 7797 y sont aussi, avec un nom
   incomplet.
2. Vérifier ces entrées. **Attendu** : ni « Appeler », ni « Email à », ni INS.
3. Sur mobile, ouvrir **Accueil**. **Attendu** : les mêmes entrées, dans le même ordre.
4. Toucher la ligne du 8701. **Attendu** : le message s'ouvre. Le remettre non lu, puis revenir à l'accueil : il est de nouveau
   dans le bloc.
5. Dans weda2, choisir « Voir les détails » sur le 7797. **Attendu** : le message s'ouvre.
6. Rattacher à la main le document du 7797 à un dossier de test, remettre le message non lu, recharger. **Attendu** : une seule
   entrée, sous le nom du dossier, sans la mention.
7. Rattacher le document du 8701 au dossier du mail 8422, remettre le message non lu. **Attendu** : il quitte le bloc, comme
   doublon déjà confirmé du même dossier.
8. S'envoyer deux fois le même compte rendu de test critique, à l'INS valide. Lire le premier, laisser le second non lu, sans
   répondre à « Doublon potentiel ». **Attendu** : le second est dans le bloc, « Doublon potentiel », sur le web et le mobile.
9. L'ouvrir dans weda2, choisir « Confirmer », le remettre non lu. **Attendu** : il a quitté le bloc.

## Conformité santé / Ségur / ANS

- **Couloir Ségur** : médecine de ville (messagerie MSSanté du praticien)
- **Vague Ségur** : hors Ségur — correction d'un affichage existant
- **Exigences DSR honorées** : non applicable — aucune exigence visée
- **INS** : non vérifiée par définition pour ces documents ; elle n'est ni affichée ni rendue (R4). Aucun rattachement
  automatique, aucune fiche créée (R3)
- **Authentification PS** : inchangée — PSC (e-CPS), niveau eIDAS substantiel
- **Habilitations** : inchangées — verdict de l'opérateur MSSanté (règle 14), même réponse pour titulaire, délégataire et
  membre ; les documents appartiennent à la boîte
- **Interop CI-SIS** : inchangée — CDA et HPRIM déjà reçus et lus ; aucun échange modifié
- **Tracé PGSSI-S** : inchangé — la lecture du tableau de bord est exemptée de trace (`TraceExempt`) ; l'ouverture du message et
  le rattachement restent tracés au nom de la personne réelle, 3 653 jours
- **Consentement patient** : non applicable — aucune donnée nouvelle collectée ni partagée
- **Référentiels métier** : code d'interprétation du laboratoire (table HL7 0078), jamais déduit des bornes
- **Hébergement HDS** : oui — données lues dans la base de la boîte, inchangée
- **AIPD / impact RGPD** : inchangé — mêmes données, mêmes personnes

## Branches
- `api-mail` (pushed) : fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux — https://github.com/codengine-technologies/HealthPlatform.Api.Mail/tree/fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux
- `client-mobile` (pushed) : fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux — https://github.com/codengine-technologies/HealthPlatform.Mobile/tree/fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux
- `client-angular` (pushed, TFS) : fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux — depuis feature/nova-mss-weda-integration
- `dtos-mss` (paresseuse) : fix/hpf-task-638-resultats-anormaux-montrer-aussi-ceux — créée par /develop depuis origin/develop au moment de toucher le contrat

## Stitch design log

- Projet `client-mobile` lu : aucune maquette ne porte le nom de l'accueil ni du bloc « Résultats anormaux ». Aucune génération :
  la retouche (deux mentions, un nom) reprend le thème et les classes du bloc existant.

## Develop log

- **Contrat** : dtos-mss 683.0.0 publié (`DocumentId`, `IsUnattached`, `DocumentPatientFirstName`, `DocumentPatientLastName`,
  `IsPotentialDuplicate` sur `PatientAbnormalBiologyDto`). Ajouts seulement. `contract_impact.py check` : 0 impact pour api-mcp,
  client-mobile et client-angular.
- **api-mail** : `ActiveMedicalDocuments.OfAlerts` (une copie ne sort que confirmée, dans la même fiche),
  `WithActiveDuplicateSignal` (règle du signal, jusque-là écrite dans deux dépôts), `BiologyRepository` (entrée par message puis
  par fiche ou par identité écrite, ordre total, coupe à 10 après le tri). `Of` n'a pas changé : fiche patient et « à acquitter »
  gardent leur règle (R10).
- **client-mobile, client-angular** : mentions « Patient non rattaché » et « Doublon potentiel », nom écrit dit non vérifié, clé
  d'entrée par document. Web : « Voir les détails » ouvre le message dans `mail-preview-modal`, fenêtre extraite de
  « Patients avec mails non lus », qui l'utilise aussi.
- Serena : non utilisé, recherches par git grep.
- frontend-design : appliqué (blocs « Résultats anormaux » web et mobile, fenêtre de message).
- Aide : fiche mise à jour (`tableau-de-bord.md`, `documents-doublons-et-versions.md`, 3 questions). `aide.py check` sans refus.
- **Conventions** : `csharp.md` (`liste-qui-alerte-montre-l-incertain`), `e2e.md` (« Trous du filet »).

### Choix faits

- Nom non vérifié rendu dans des champs à part : aucun client ne peut le prendre pour celui d'une fiche.
- Identité écrite incomplète (ni INS, ni nom + prénom + date de naissance) : une entrée par document.
- Une copie signalée a sa propre entrée, séparée des documents nouveaux du même message.
- Doublon confirmé entre deux documents sans patient : masqué. Mention absente quand l'original est à la corbeille, envoyé ou
  brouillon, comme dans le message ouvert. Ancienne version reçue après la nouvelle : visible, « Doublon potentiel ».
- La fenêtre s'intitule « Patient non rattaché », jamais du nom non vérifié.
- Seed e2e réutilisé (`cr-bio-critique-hors-bornes`) : aucune donnée nouvelle.

### Preuves rouges

- Intégration, par mutation puis restauration : `PatientId != null` remis et refus de l'opérateur ignoré → 14 rouges (dont le
  verrou 403 et la boîte partagée) ; INS rendue, identité toujours suffisante, `Of` = `OfAlerts` → 3 rouges ; mention jamais posée,
  filtre INBOX, tri critique et confirmation retirés → 7 rouges. Tests unitaires d'infrastructure : 18 rouges sur ces trois lots.
- Web : 8 specs rouges sur l'ancien code. Mobile : 5.
- **E2E-BIO-012** : vu rouge sur les deux clients avec le défaut remis, puis vert (détail au `## E2E log`).

### client-blazor

- Il reste au paquet 533.0.0 et n'est pas modifié. Compilé temporairement avec 683.0.0 : **il échoue**, avec les mêmes 8 erreurs
  qu'avec 675.0.0 (types de `ManagementDtos`, retirés par task-530). Ces types remis par un bouchon temporaire, il ne reste que
  des erreurs sur `UserSettingsDto.SenderIdentity`, elles aussi antérieures. Aucune erreur ne vient de `PatientAbnormalBiologyDto`.
  Le critère de la DoD n'est donc pas rempli à la lettre : l'écart existait avant la task. Audit NuGet coupé pour l'essai (NU1903 sur
  `Microsoft.Extensions.Validation` 10.0.3).
- Défaut antérieur noté : `@key="patient.EmailUid"` de son bloc peut se répéter pour deux entrées d'un même message.

### Passe qualité (/simplify)

- Appliqué : signal de doublon calculé seulement pour les candidats, identité écrite normalisée une seule fois, archive de test
  partagée (`Fixtures/OutOfScaleArchive.cs`), `documentPatientName` réutilisé dans les deux clients, lecture e2e mise en commun,
  `markRead` web remplacé par `setInboxStatus`, commentaire d'`ActiveMedicalDocuments` remis d'accord avec le code.
- Écarté : marquer lu dans la fenêtre elle-même (une fermeture rapide annulerait l'appel) ; lecture SQL en deux temps (à
  décider sur mesure) ; `ActorNames.Blank` (parle d'acteurs, pas de patients).

### Validation

- client-mobile : 2 652 tests verts, build et ESLint verts. client-angular : 3 089 tests verts, build et ESLint verts.
- Aide rejouée contre le vrai modèle : 203 contrôles passés sur 211 (96 %). Lus : les 8 échecs et les réponses tirées d'abord des deux
  fiches modifiées, pas les 211 réponses. Un échec venait de cette task (632-44, nettoyage des doublons décrit sur le mobile) : fiche
  corrigée, question juste 3 fois sur 3, consigne ajoutée à `conventions/aide.md`. Les 7 autres ne portent pas sur ces fiches.
- api-mail : suite complète verte en Release (432 + 790 + 5 267 + 1 600 + 1 906 d'intégration, 18 ignorés). Une fiche d'aide corrigée ensuite : solution recompilée, projets application et api rejoués, verts.

### Reprise 1 après /review

- **B1** : web, « Voir les détails » ouvre le vrai message (`/messagerie/mail?folder=INBOX&uid=…`), avec sa biologie, son rattachement
  et ses doublons. `mail-preview-modal` est retiré et « Patients avec mails non lus » rendu à l'identique. L'adresse n'avait
  jamais été suivie par un écran : le dossier par défaut s'ouvrait après le message et le refermait, et le message n'était pas marqué lu.
  `mss-mail.component` ouvre maintenant le dossier visé d'abord. **Vu rouge** : 5 specs sur le code d'avant.
- **S1** : E2E-BIO-012 web lit l'absence de lien d'appel, l'adresse, l'onglet Biologie avec l'INR signalé, puis la sortie de la liste côté
  serveur. Pas encore joué (ports tenus par le poste).
- **S2, preuves par mutation** (témoin sans mutation : 13 verts) : `!IsRead` retiré → 4 rouges ; `SuppressionAccepted` retiré → 1 rouge ;
  `IsFlagged` retiré → 1 rouge, chaque fois `AnUnattachedDocument_ReadMail_Withdrawn_OrWithoutAnyFlag_GivesNoEntry`. Sources restaurées, recompilées.
- **S4** : nom accessible propre à chaque entrée (« Voir les détails : NOM, patient non rattaché »), vu rouge.
- **A1, test seul** : `AnUnattachedCopy_CarriesBothMentions_AndLeavesOnceConfirmed`, choix actuel gardé et écrit dans la fiche. Vu rouge dans le
  premier lot (copie confirmée sans patient rendue), joué avec le retrait de `!IsRead`.
- **S3** : sans objet, la fenêtre n'existe plus. Les lignes ci-dessus qui parlent de `mail-preview-modal` ou de son titre sont caduques.
- Leçons : `conventions/angular.md` (`entree-par-l-adresse-jamais-jouee`, `alerte-qui-disparait-en-s-ouvrant`).
- Aide : fiches corrigées, `aide.py check` sans refus, 13 questions rejouées sur 13 (632-4x, 632-62, 638). La réponse à 632-62 ne dit pas que
  le message devient lu et quitte la liste, ce que la fiche écrit.
- Validation : client-angular 3 094 tests verts, build et ESLint verts (ee1ef76c). api-mail (e9c18840) : suite complète verte en Release (432 + 790 + 5 267 + 1 600 + 1 906 d'intégration, 18 ignorés).
- Serena : non utilisé dans la reprise, recherches par git grep.

### Reprise 2 après /review

- **B2** : l'adresse perd `folder` et `uid` dès que la demande est prise (`replaceUrl`). Un écran recréé par un changement de boîte,
  un rechargement ou « Précédent » n'ouvre et ne marque plus rien. La demande vit dans l'écran, donc disparaît avec lui, même si les dossiers
  ne sont pas encore arrivés. L'oublier quand l'adresse n'a plus d'`uid`, comme le proposait la revue, l'aurait annulée au nettoyage :
  non fait. **Vu rouge** : 3 specs avec le vrai routeur. L'écran y est recréé en quittant puis en revenant, pas par le sélecteur de boîte.
- **S5** : relire les dossiers après un échec ouvre le dossier du message affiché et le garde ouvert. **Vu rouge** : 1 spec.
- **Preuve A1** : `AnUnattachedCopy_CarriesBothMentions_AndLeavesOnceConfirmed` rougit par la mutation d'`ActiveMedicalDocuments` qui rend
  une copie confirmée sans patient, pas par le retrait de `!IsRead` joué dans le même lot.
- E2E-BIO-012 web : l'adresse attendue après ouverture est `/messagerie/mail`, sans paramètre. Pas encore joué.
- Leçon : `conventions/angular.md`, `entree-par-l-adresse-jamais-jouee` complétée. Aide : sans objet, comportement décrit inchangé.
- Validation : client-angular 3 098 tests verts, build et ESLint verts (bad0855c). api-mail, client-mobile et dtos-mss inchangés.

### Synchronisation 1

- **dtos-mss** : déjà à jour, rien à fusionner. tête : `30b7b55f4b2dd972d7d34b14ad7af428fb6f0d43`.
- **api-mail** : tête avant fusion : `dcbe42e394d8bc2f93491ee8fdb43f930beb65cd` ; base avant fusion : `d0eeb907d452652e825723a0ca378f35bdb52cbc` ;
  fusion : `d4c3c910ca52266402cffa00268c01177bc5dfdc`. Conflit : `e2e/scenarios.yml`. E2E-BIO-012 et E2E-BIO-013 gardés entiers. Contrôle par
  lecture du catalogue : 161 scénarios, union exacte des deux côtés (160 et 160), aucune entrée modifiée.
- **client-mobile** : tête avant fusion : `f8017aa39c6d7322ab843f073f4814dc22222325` ; base avant fusion : `dd24232e86f587461659933cce5d7c9a551ca89d` ;
  fusion : `68c136f9a355bc361053ce9115ed3a058317e6b1`. Sans conflit.
- **client-angular** : tête avant fusion : `31567c2a21965e0e98b2a2bc9c78b17e9bc502b0` ; base avant fusion : `b330ba428bae4457f3579204d7940daac1171d6c` ;
  fusion : `fd5cad1794a6742a5b276f5ee60e5ca73eca3032`. Sans conflit.
- Aucune retouche de code hors résolution. Builds verts. Suites complètes : api-mail 8 098 unitaires et 1 955 d'intégration (18 ignorés connus), client-mobile 2 704, client-angular 3 144.
- Contrat : aucun impact pour les trois consommateurs. Aide : aucune fiche périmée.

## Code Review Summary

### Passage 1 (revue anticipée) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (7 recherches), complété par git grep. Code relu : api-mail 01ddc388, client-mobile 45bc9c55,
client-angular 064a60e1, dtos-mss 30b7b55f.

- Contrat : aucun impact pour api-mcp, client-mobile et client-angular.
- Aide : fiche mise à jour (`tableau-de-bord.md`, `documents-doublons-et-versions.md`), inexacte sur le web à cause de B1.
- Règle 1b : chaque comportement a son test d'intégration vu rouge, sauf S2 (preuve non consignée) et A1 (cas non testé).

#### À corriger par la reprise

- **B1 (bloquant)** — web, `abnormal-biology-widget.component.ts` `viewEmail` : la fenêtre en lecture seule ne montre ni la biologie,
  ni le patient, ni « Rattacher », ni « Confirmer / Rejeter », et marque le message lu, donc l'entrée disparaît. Le médecin ne peut
  pas faire ce que la task promet. Ouvrir le vrai message (`/messagerie/mail?folder=INBOX&uid=…`), retirer l'extraction de
  `mail-preview-modal`, corriger la fiche et la question 632-62.
- **S1** — E2E-BIO-012 web : lire l'onglet Biologie et la valeur dans le message ouvert, et l'absence de lien d'appel.
- **S2** — preuve par mutation à consigner pour message lu, document retiré et valeur non signalée.
- **S4** — boutons « Voir les détails » : même nom accessible pour toutes les entrées.
- **A1, test seul** — copie confirmée quand l'original et la copie sont sans patient : écrire le test du choix actuel et le dire dans la fiche.
- S3 (focus perdu à la fermeture) : sans objet si la fenêtre disparaît.

#### Arbitrage humain

- **A1** — R9 dit « dans le même dossier ». Original et copie sans patient n'ont pas de dossier. Recommandation : garder la copie
  confirmée masquée, puisque le médecin a dit que c'était le même document.
- **A2** — client-blazor : `@key="patient.EmailUid"` peut se répéter pour deux entrées d'un même message, et faire échouer le bloc. Le
  défaut est antérieur, la task le rend plus fréquent. Le dépôt ne compile plus avec les paquets récents depuis task-530.
  Recommandation : accepter l'écart ici, et décider du sort de client-blazor dans une task à part.

### Passage 2 (revue anticipée, après la reprise 1) — CHANGES REQUESTED

Relecteur : `reviewer`. Serena : utilisé (6 recherches), complété par git grep. Code relu : api-mail e9c18840, client-angular ee1ef76c ;
client-mobile 45bc9c55 et dtos-mss 30b7b55f inchangés.

- Contrat : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour, conforme au comportement.
- Passage 1 : B1, S1, S2, S4 et A1 (test) corrigés, S3 sans objet. Règle 1b : complète côté serveur ; E2E-BIO-012 reste à jouer.

#### À corriger par la reprise

- **B2 (bloquant, né de la reprise 1)** — web, `mss-mail.component.ts` (`listenToQueryParams`, `openLinkedMail`) : `folder` et `uid`
  restent dans l'adresse. Un changement de boîte recrée l'écran avec ces paramètres : le message de même numéro dans l'autre
  boîte s'ouvre et passe lu, et une alerte peut disparaître. Même cause après « remettre non lu » puis rechargement. La demande ne sert
  qu'une fois : la retirer de l'adresse dès qu'elle est prise, et l'oublier quand l'adresse n'a plus d'`uid`. Specs vues rouges, E2E-BIO-012
  adapté si besoin, consigne `entree-par-l-adresse-jamais-jouee` complétée.
- **S5** — « Réessayer » les dossiers ouvre le dossier par défaut et referme le message ouvert.
- **Preuve A1** : nommer la mutation qui fait rougir le test (copie confirmée sans patient rendue).

#### Arbitrage humain

- A1 et A2 : inchangés (passage 1).

### Passage 3 (revue anticipée, après la reprise 2) — APPROVED

Relecteur : `reviewer`. Serena : utilisé (4 recherches), complété par git grep.

- approved at : api-mail e9c18840, client-angular bad0855c, client-mobile 45bc9c55, dtos-mss 30b7b55f.
- B2, S5 et la preuve A1 corrigés, aucune récidive. Contrat : aucun impact pour api-mcp, client-mobile et client-angular.
- Aide : fiche mise à jour (`tableau-de-bord.md`, `documents-doublons-et-versions.md`).
- Suggestion non retenue (théorique) : dossiers très lents, puis vue d'un patient ouverte depuis la recherche avant leur arrivée ; le
  message demandé remplacerait cette vue.
- Reste à prouver avant la PR : E2E-BIO-012, rouge puis vert, sur les deux clients.

#### Arbitrage humain

- A1 et A2 : inchangés (passage 1).

### Passage 4 (validation finale) — APPROVED

- Aucun commit depuis l'approbation (passage 3), hors la fusion des branches d'intégration, qui apporte task-637 (approuvée dans son cycle).
  Fusion sans conflit sur api-mail, client-mobile et client-angular.
- Suites complètes rejouées sur le code fusionné : api-mail 8 098 unitaires et 1 951 d'intégration (18 ignorés connus), client-mobile 2 677,
  client-angular 3 113. Builds verts, dtos-mss compris.
- Au premier passage d'intégration, joué en quatre lots parallèles, `TheHprimText_IsServedWithoutItsTechnicalLines` a échoué : le client
  du test n'a pas pu se connecter au serveur de messagerie en conteneur (délai réseau, avant tout code de l'application). Vert seul, puis lot
  entier rejoué vert (677 tests). Effet de charge probable, non prouvé.
- Règle 1b : comportements, tests et preuves rouges au `## Develop log` ; E2E-BIO-012 rouge puis vert sur les deux clients.
- Contrat : aucun impact pour api-mcp, client-mobile et client-angular. Aide : fiche mise à jour (`tableau-de-bord.md`,
  `documents-doublons-et-versions.md`).
- DoD : remplie, sauf « `client-blazor` compile avec le nouveau paquet ». Écart antérieur à la task (A2).
- Au merge : task-639 ajoute un scénario au même endroit de `e2e/scenarios.yml`. La seconde des deux tasks mergée demandera une synchronisation.

#### Arbitrage humain

- A1 et A2 : inchangés (passage 1).

### Passage 5 (synchronisation, conflit constaté par /merge le 2026-12-31) — CHANGES REQUESTED

Accord de l'humain du 2026-12-31. api-mail en conflit avec `develop` sur `e2e/scenarios.yml` seul ; commits arrivés : `5569b90d`
(api-mail), `3ea7b5ed` (client-mobile), `225f9032` (client-angular), tous task-639.

#### À corriger par la reprise

- S1 — synchroniser les branches en gardant E2E-BIO-012 (task-638) et E2E-BIO-013 (task-639).

#### Arbitrage humain

- Aucun nouveau. A1 et A2 : inchangés.

### Passage 6 (revue de la synchronisation) — APPROVED

- Relecteur indépendant (`reviewer`) : aucun bloquant, aucune suggestion. S1 corrigé.
- `approved at` : api-mail `d4c3c910ca52266402cffa00268c01177bc5dfdc`, client-mobile `68c136f9a355bc361053ce9115ed3a058317e6b1`,
  client-angular `fd5cad1794a6742a5b276f5ee60e5ca73eca3032`, dtos-mss `30b7b55f4b2dd972d7d34b14ad7af428fb6f0d43` (sans fusion).
- `e2e/scenarios.yml` : E2E-BIO-012 et E2E-BIO-013 entiers. Clients : apport de chaque task identique à son diff d'origine.
- Données e2e des deux scénarios indépendantes. Règle de doublon de 638 et réouverture de 639 : aucun chemin commun qui se contredise.
- Contrat : api-mcp, client-mobile et client-angular sans impact. Aide : fiche mise à jour, inchangée par la fusion.
- Serena : utilisé (4 recherches).

#### Arbitrage humain

- A1 et A2 : inchangés (passage 1).

### Passage 7 (validation finale après la synchronisation) — APPROVED

- Aucun commit depuis l'approbation (passage 6). Vert de /develop réutilisé pour api-mail, client-mobile et client-angular ; dtos-mss compile.
- `/sonar`, `/mutation` et lint non rejoués : la fusion est le seul code nouveau.
- e2e vert sur le code fusionné. DoD inchangée (écart client-blazor : A2). Corps des PR mis à jour.

## Sonar log

- Phase 1 (code nouveau) : Quality Gate OK, new_coverage = 97,0 %. Aucune issue ne vient de cette task : les 25 ouvertes datent
  toutes d'analyses antérieures (du 2026-12-16 au 2026-12-29) et portent sur des lignes que la task n'a pas écrites.
- Le compteur « nouveau code » de SonarQube couvre toute la période depuis la version précédente, pas seulement cette task.
- Phase 2 (dette ancienne) : non jouée, 0 itération. Aucun code changé par cette étape.
- Suites avec couverture vertes : 432 + 5 267 + 790 + 1 600 + 1 906 d'intégration, 18 ignorés (e9c18840).

### KPIs qualité (baseline → final)

| Métrique | Baseline | Final | Δ |
|---|---|---|---|
| Quality Gate (new code) | OK | OK | → |
| New coverage | 96,9 % | 97,0 % | +0,1 pt |
| Bugs | 0 | 0 | 0 |
| Vulnerabilities | 0 | 0 | 0 |
| Security hotspots | 0 | 0 | 0 |
| Code smells | 25 | 25 | 0 |
| Coverage (projet) | 97,5 % | 97,5 % | 0 pt |
| Duplication | 0,3 % | 0,3 % | 0 pt |
| Reliability / Security / Maintainability | A/A/A | A/A/A | → |

## Mutation log

**Mutation : 60,0 %** — indicateur, non bloquant.

- Stryker.NET 5.2.0, runner `mtp`, SHA muté `e9c18840` (base `origin/develop`)
- Projets de tests : `mss.mail.infrastructure.tests` (entier). Tests d'intégration non joués
- Code muté : les méthodes que le correctif touche, pas le reste des fichiers
- Filtre du bruit : `Log*`, `BeginScope`
- Durée : 81 s

| Fichier | Tués | Survivants | Sans couverture | Score | Survivants sur lignes modifiées |
|---|---|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs` | 26 | 7 | 0 | 78,8 % | 5 |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs` | 72 | 47 | 3 | 59,0 % | 23 |
| `src/Infrastructure/Repositories/MailDb/MailRepository.cs` | 1 | 3 | 1 | 20,0 % | 0 |
| `src/Infrastructure/Repositories/MailDb/PatientRepository.cs` | 0 | 0 | 5 | 0,0 % | 0 |

### Survivants sur les lignes modifiées

Changements non vus par `mss.mail.infrastructure.tests`, chacun joué contre le seul projet de tests de sa couche. Un test d'intégration peut les voir : il n'est pas joué ici.

| Site | Statut | Mutateur | Avant → après |
|---|---|---|---|
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs:33` | Survived | Logical mutation | `…== null \|\| !md.DuplicateConfirmed` → `…== null && !md.DuplicateConfirmed` |
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs:74` | Survived | Logical mutation | `…!= null && d.DuplicateOf.Mail != null` → `…!= null \|\| d.DuplicateOf.Mail != null` |
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs:76` | Survived | Equality mutation | `d.DuplicateOf.Mail.FolderPath == null` → `d.DuplicateOf.Mail.FolderPath != null` |
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs:79` | Survived | Logical mutation | `…derPath && MailFolderNamingRule.SelfAc…` → `…derPath \|\| MailFolderNamingRule.Self…` |
| `src/Infrastructure/Repositories/MailDb/ActiveMedicalDocuments.cs:79` | Survived | Equality mutation | `f.Path == d.DuplicateOf.Mail.FolderPath` → `f.Path != d.DuplicateOf.Mail.FolderPath` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | Logical mutation | `…nfirmed && signalled.Any(s => s.Id == …` → `…nfirmed \|\| signalled.Any(s => s.Id =…` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | Logical mutation | `…!= null && !d.DuplicateConfirmed` → `…!= null \|\| !d.DuplicateConfirmed` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | Equality mutation | `d.DuplicateOfId != null` → `d.DuplicateOfId == null` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | LogicalNotExpression to un-LogicalNotExpression mutation | `!d.DuplicateConfirmed` → `d.DuplicateConfirmed` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | Linq method mutation (Any() to All()) | `signalled.Any` → `signalled.All` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:227` | Survived | Equality mutation | `s.Id == d.Id` → `s.Id != d.Id` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:230` | Survived | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:231` | Survived | Null coalescing mutation (remove left) | `b.Section ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:232` | Survived | Null coalescing mutation (remove left) | `b.PrimaryValue ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:232` | Survived | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:233` | Survived | Null coalescing mutation (remove left) | `b.PrimaryUnit ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:234` | Survived | Null coalescing mutation (remove left) | `b.PrimaryMinValue ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:235` | Survived | Null coalescing mutation (remove left) | `b.PrimaryMaxValue ?? string.Empty` → `string.Empty` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:236` | Survived | String mutation | `string.Empty` → `"Stryker was here!"` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:265` | NoCoverage | Statement mutation | `continue;` → `;` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:289` | Survived | Conditional (true) mutation | `first.PatientId is null ? first.Written…` → `(true?first.Written.LastName :null)` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:289` | Survived | Conditional (false) mutation | `first.PatientId is null ? first.Written…` → `(false?first.Written.LastName :null)` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:289` | Survived | Equality mutation | `first.PatientId is null` → `first.PatientId is not null` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:290` | Survived | Conditional (true) mutation | `first.PatientId is null ? first.Written…` → `(true?first.Written.FirstName :null)` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:290` | Survived | Conditional (false) mutation | `first.PatientId is null ? first.Written…` → `(false?first.Written.FirstName :null)` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:290` | Survived | Equality mutation | `first.PatientId is null` → `first.PatientId is not null` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:292` | Survived | Linq method mutation (Min() to Max()) | `entry.Min` → `entry.Max` |
| `src/Infrastructure/Repositories/MailDb/BiologyRepository.cs:319` | Survived | Block removal mutation | `{ return new EntryKey(row.MailId, row.P…` → `{}` |

Autres survivants (reste des méthodes touchées) : 38.

## Lint log

- `mss` et `mss-lib` : 0 erreur. Aucun avertissement sur une ligne écrite par la task (30 anciens dans les fichiers touchés).
- Aucune correction, aucun commit : le vert de `/develop` (bad0855c) reste valable.

## Lint mobile log

- `ng lint` : 0 erreur, 0 avertissement. Aucune correction, aucun commit : le vert de `/develop` (45bc9c55) reste valable.

## E2E log

Socle + 1 scénario créé + 1 apporté par la synchronisation — E2E-BIO-012, puis E2E-BIO-013 (task-639).

| Voie | Déclencheur | Résultat | Tests | Durée |
|---|---|---|---|---|
| mobile | api-mail, dtos-mss et client-mobile touchés | ✅ verte (jouée, avec angular) | 3 verts, 0 flaky, 0 rouge, 0 quarantaine | 1 min 40 s |
| angular | api-mail, dtos-mss et client-angular touchés | ✅ verte (jouée, avec mobile) | 4 verts, 0 flaky, 0 rouge, 0 quarantaine | 1 min 36 s |

- Code joué : api-mail d4c3c910, client-mobile 68c136f9, client-angular fd5cad17, soit le code des PR.
- **E2E-BIO-012 vu rouge** : `PatientId != null` remis dans `BiologyRepository.UnreadInboxDocuments`, mêmes voies rejouées. Il échoue sur
  les deux clients, aux deux essais, sur « le résultat critique sans patient est dans les résultats anormaux » (1 ligne attendue, 0
  reçue). Le socle reste vert. Source restaurée, arbre propre.
- Quarantaines : aucune. Divergences ouvertes : aucune (périmètre joué).
- Démontage : complet (ports libres, aucun conteneur e2e résiduel).

**E2E : vert** — aucun parcours rouge hors quarantaine, parité verte.

### Matrice de parité

| Scénario | v | Mode | Titre | angular | mobile |
|---|---|---|---|---|---|
| E2E-COMPOSE-001 | 1 | headless | Envoyer un message, le recevoir, le lire, le supprimer | ✅ | ✅ |
| E2E-BIO-012 | 1 | headless | Un résultat critique sans patient rattaché figure dans les résultats anormaux | ✅ | ✅ |
| E2E-BIO-013 | 1 | headless | Rouvrir un compte rendu marqué « résolu » par erreur | ✅ | ✅ |
| E2E-WEDA-001 | 2 | headless | Dans Weda, la messagerie s'ouvre sur la boîte que Weda désigne | ✅ | — |

**Parité : verte** — aucun écart entre le catalogue et les suites.

## PRs

- dtos-mss : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/pull/88 — `awaiting-human-merge`
- api-mail : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/pull/470 — `awaiting-human-merge`
- client-mobile : https://github.com/codengine-technologies/HealthPlatform.Mobile/pull/177 — `awaiting-human-merge`
- client-angular : https://dev.azure.com/wedafr/WD/_git/weda2-frontend/pullrequest/13155 — `awaiting-human-merge`

À merger ensemble, dtos-mss puis api-mail en premier.

## Timings

*(généré par `tools/timing/report.sh --task task-638 --sync` — ne pas éditer à la main)*

| Étape | Statut | Durée | Builds | Tests | Scans | Détail |
|---|---|---|---|---|---|---|
| /start | ok | 50 s | — | — | — | — |
| /develop | ok | 8 min 36 s | 23 (5 min 01 s) | 26 (1 h 00 min) | — | dtos-mss 1B/0T, api-mail 12B/18T, client-mobile 3B/3T, client-angular 5B/5T, client-blazor 2B/0T, synchronisation 1 |
| /review-code | ok | 1 min 50 s | — | — | — | — |
| /sonar | ok | 18 min 08 s | 1 (1 min 01 s) | 5 (16 min 26 s) | 3 (56 s) | 1 itération(s), api-mail 1B/5T |
| /mutation | ok | 1 min 31 s | — | — | — | mutation ×1 (1 min 21 s) |
| /lint-angular | ok | 29 s | — | — | — | — |
| /lint-mobile | ok | 17 s | — | — | — | — |
| /e2e | ok | 2 min 00 s | — | — | — | e2e ×7 (7 min 41 s) |
| /review | ok | 39 s | 4 (40 s) | 14 (32 min 37 s) | — | dtos-mss 1B/0T, api-mail 1B/12T, client-mobile 1B/1T, client-angular 1B/1T, après synchronisation 1 |
| /tech-writer | skipped | 0.9 s | — | — | — | documentation déjà à jour, synchronisation sans changement produit |
| /merge | ok | 4 min 59 s | — | — | — | — |
| **Total cycle** | | **39 min 25 s** | **28 (6 min 44 s)** | **45 (1 h 49 min)** | **3 (56 s)** | |

Autres commandes mesurées : lint ×4 (1 min 04 s), nuget-wait ×1 (26 s), restore ×2 (13 s)

## Merged

Mergée le 2026-12-31 par l'humain (`/merge task-638 --i-tested`). Nuit e2e du 2026-12-31 : verte.

- dtos-mss : `ec92661a4907d21e9f24ca3d9c73043ba55f9ef1` (PR #88) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Dtos.Mss/actions/runs/52951551047
- api-mail : `8b694d8c14ba8d09495442c6501c10703a1bfd77` (PR #470) — CI develop : https://github.com/codengine-technologies/HealthPlatform.Api.Mail/actions/runs/52951573279
- client-mobile : `3e83a07698b2807f7ba00dff07f0d183ea8edf09` (PR #177) — CI develop verte : https://github.com/codengine-technologies/HealthPlatform.Mobile/actions/runs/52951595086
- client-angular : `8691cb8e` (PR 13155, feature/nova-mss-weda-integration)
