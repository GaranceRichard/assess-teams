# Synthèse du backlog

Cette page est la vue dérivée du suivi courant. Les [sources fonctionnelles](README.md#source-fonctionnelle-détaillée)
font autorité pour le périmètre ; le [registre canonique](tracking/pbis.md) fait autorité pour les statuts et dates.
Les PBIs signalés comme régularisations décrivent des comportements déjà livrés sans prétendre qu’ils avaient été
planifiés avant leur implémentation. L’avancement mesure les PBIs raffinés, pas la complétude du produit entier.

## Produit réellement disponible — revue du 2026-11-19

- session par login/logout, reprise de session, invitations et choix du mot de passe ;
- récupération publique et modification personnelle depuis Mon profil, avec politique des sessions et remise différée ;
- liste et administration hiérarchique des comptes, avec désactivation/réactivation et écarts restant dans `USER-002/003` ;
- organisations : création, liste/détail Admin-Superadmin, renommage, membres et suppression Superadmin protégée ;
- équipes : liste active Admin-Superadmin, lectures Coach affecté selon C04, création, renommage, archivage et liste dédiée des archives selon les droits courants ;
- modèles locaux : brouillon modifiable, validation immuable, archive, versions et repères facultatifs par question/score ;
- planification locale pour une ou plusieurs équipes avec modèle, cadence et échéance communs et affectations individuelles ;
- [courriels fiables — MEP-004](../architecture/email-notifications.md) : file locale durable, reprises SMTP bornées, suivi et distinction du succès métier ;
- passation locale persistante avec notation explicite, tableau et révision Admin avec provenance conservée et notes des versions archivées en lecture seule ;
- Journal d’activité et Logs distincts, filtrables, paginés et en lecture seule ;
- health check, réglages development/production, [HTTPS et proxy de confiance](../architecture/http-security.md), OpenAPI et quality gates.

Le radar `/results` compare les dernières positions sur une version exacte sélectionnable, archives comprises (dernière avec résultats par défaut)
par famille/organisation ; le longitudinal restitue les observations d’un critère par lignée explicite.
Le [Pilotage P0](source/04b-steering.md) `/steering` restitue couverture, complétions et retards
des équipes actives pour Admin/Superadmin, avec drill-down Results et sans score.
Le [dashboard personnel](source/01a-dashboard.md) livre profil, palettes, activité prouvée et raccourcis.
Les Features larges de pilotage restent incomplètes.

## Vue d’ensemble

| Epic | Features | PBI | Réalisés | Avancement |
| --- | ---: | ---: | ---: | ---: |
| EPIC-001 — Identités, coachs et habilitations | 4 | 8 | 6 | 75 % |
| EPIC-002 — Gestion des équipes | 4 | 7 | 6 | 86 % |
| EPIC-002A — Accompagnement des équipes | 2 | 1 | 1 | 100 % |
| EPIC-003 — Référentiel des modèles d’évaluation | 4 | 4 | 4 | 100 % |
| EPIC-004 — Affectations et planification des évaluations | 5 | 5 | 3 | 60 % |
| EPIC-005 — Passation et preuve d’évaluation | 4 | 3 | 2 | 67 % |
| EPIC-006 — Suivi longitudinal | 5 | 2 | 2 | 100 % |
| EPIC-007 — Notifications du dispositif | 3 | 3 | 2 | 67 % |
| EPIC-008 — Pilotage du dispositif | 5 | 1 | 1 | 100 % |
| EPIC-009 — Gestion des organisations | 3 | 6 | 5 | 83 % |
| EPIC-010 — Traçabilité opérationnelle | 2 | 2 | 2 | 100 % |
| EPIC-011 — Sécurité et robustesse MESS | 4 | 12 | 12 | 100 % |
| EPIC-012 — Expérience utilisateur MESS | 5 | 17 | 17 | 100 % |
| EPIC-013 — Installation et exploitation MESS | 6 | 19 | 11 | 58 % |
| EPIC-014 — Documentation, transfert et recette MESS | 5 | 14 | 6 | 43 % |

Un Epic à 100 % signifie seulement que tous ses PBIs actuellement raffinés sont réalisés ; les Features non
raffinées et les limites explicites des PBIs restent hors du dénominateur.

## État de raffinement des Features

| Epic | Features raffinées | Features non raffinées |
| --- | --- | --- |
| EPIC-001 | `FEAT-001`, `FEAT-002` | `FEAT-003`, `FEAT-004` |
| EPIC-002 | `FEAT-005`, `FEAT-006`, `FEAT-007`, `FEAT-010` | aucune |
| EPIC-002A | `FEAT-008` | `FEAT-009` |
| EPIC-003 | `FEAT-011` à `FEAT-014` (partielles) | aucune |
| EPIC-004 | `FEAT-017`, `FEAT-018` (partielle) | `FEAT-015`, `FEAT-016`, `FEAT-019` |
| EPIC-005 | `FEAT-023` | `FEAT-020` à `FEAT-022` |
| EPIC-006 | `FEAT-041`, `FEAT-025` (partielle) | `FEAT-024`, `FEAT-026`, `FEAT-027` |
| EPIC-007 | `FEAT-030` | `FEAT-028`, `FEAT-029` |
| EPIC-008 | `FEAT-035` (partielle) | `FEAT-031` à `FEAT-034` |
| EPIC-009 | `FEAT-036`, `FEAT-037`, `FEAT-038` | aucune |
| EPIC-010 | `FEAT-039`, `FEAT-040` | aucune |
| EPIC-011 — Sécurité et robustesse MESS | `FEAT-049` à `FEAT-052` | aucune |
| EPIC-012 — Expérience utilisateur MESS | `FEAT-053` à `FEAT-057` | aucune |
| EPIC-013 — Installation et exploitation MESS | `FEAT-058` à `FEAT-063` | aucune |
| EPIC-014 — Documentation, transfert et recette MESS | `FEAT-064` à `FEAT-068` | aucune |

## Suivi des PBIs raffinés

| PBI | Statut | Date de réalisation | Écart ou preuve principale |
| --- | --- | --- | --- |
| AUTH-001 — Ouvrir et fermer une session produit | Réalisé | 2026-09-22 | API, UI et E2E d’authentification ; 2026-09-22 |
| AUTH-002 — Récupérer son accès après oubli du mot de passe | Réalisé | 2026-10-08 | API/ORM/OpenAPI, non-énumération, tokens, worker et parcours E2E ; 2026-10-08 |
| AUTH-003 — Modifier son mot de passe depuis Mon profil | Réalisé | 2026-10-08 | session personnelle, refus, conservation/invalidation des sessions et E2E ; 2026-10-08 |
| DASH-001 — Accueillir l’utilisateur sur son tableau de bord personnel | Réalisé | 2026-10-06 | provenance EvaluationRun, scopes Results, API/UI/E2E et palettes ; 2026-10-06 |
| USER-001 — Créer un utilisateur | Réalisé | 2026-09-21 | contrat historique ; 2026-09-21 |
| USER-002 — Consulter les utilisateurs | Ouvert | N/A | liste livrée ; détail/identité manquants après décisions C01/C02 |
| USER-003 — Modifier un utilisateur | Ouvert | N/A | édition présente ; C02 champs/cibles/droits à réconcilier avant correction |
| USER-004 — Désactiver et réactiver un utilisateur | Réalisé | 2026-10-06 | lifecycle préservant historique ; dernier Admin actif protégé ; 2026-10-06 |
| ORG-001 — Créer une organisation | Réalisé | 2026-09-24 | création et rattachements atomiques ; 2026-09-24 |
| ORG-002 — Consulter les organisations | Ouvert | N/A | Superadmin/Admin livrés ; projection Coach C03 à décider ; Viewer selon concepts |
| ORG-003 — Modifier une organisation | Réalisé | 2026-09-24 | renommage cloisonné ; 2026-09-24 |
| ORG-004 — Supprimer une organisation | Réalisé | 2026-12-01 | [Clôture fonctionnelle approuvée](planning/realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01) ; verdict A |
| ORG-005 — Gérer le rattachement courant des Admins | Réalisé | 2026-09-28 | scope et protection des pairs ; 2026-09-28 |
| ORG-006 — Gérer le rattachement courant d’un Coach | Réalisé | 2026-09-28 | cardinalité et scope ; 2026-09-28 |
| TEAM-001 — Créer une équipe | Réalisé | 2026-09-27 | API/UI/tests et unicité organisationnelle ; 2026-09-27 |
| TEAM-002 — Lister les équipes | Réalisé | 2026-11-13 | [Clôture distincte approuvée](../quality/c04/cloture-team-002.md), critères/refus/DoD et deux CI conformes ; 2026-11-13 |
| TEAM-003 — Consulter une équipe | Réalisé | 2026-11-13 | [Clôture distincte approuvée](../quality/c04/cloture-team-003.md), critères/refus/DoD et deux CI conformes ; 2026-11-13 |
| TEAM-004 — Modifier une équipe | Réalisé | 2026-09-27 | renommage cloisonné ; 2026-09-27 |
| TEAM-005 — Archiver une équipe | Réalisé | 2026-11-13 | [Clôture approuvée](planning/qualification-team-005/cloture.md), critères/DoD et deux CI conformes ; 2026-11-13 |
| TEAM-006 — Consulter les équipes archivées | Réalisé | 2026-11-30 | [Clôture approuvée](../architecture/teams-api.md#clôture-fonctionnelle-team-006), archives dédiées qualifiées selon C04 et filtre Logs conservé |
| TEAM-007 — Réactiver une équipe | Ouvert | N/A | [C05 approuvé](source/00-arbitrage-c05-reactivation-equipes.md). [Prérequis I1 levé](planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). Réalisation sur mandat distinct. PLAN-003 requis à la mise à disposition |
| COACH-001 — Affecter les Coachs courants d’une équipe | Réalisé | 2026-09-27 | affectation locale multi-Coachs ; 2026-09-27 |
| EVAL-001 — Administrer un modèle local et ses questions ordonnées | Réalisé | 2026-09-28 | CRUD local sans publication/version ; 2026-09-28 |
| PLAN-001 — Planifier un modèle local pour une équipe | Réalisé | 2026-09-29 | quatre modes, responsable et CRUD ; 2026-09-29 |
| PLAN-002 — Protéger les échéances des équipes archivées | Réalisé | 2026-12-02 | [Clôture fonctionnelle approuvée](planning/arbitrage-c05/qualification-plan-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02), verdict A |
| PLAN-003 — Ouvrir un nouveau plan du même modèle | Ouvert | N/A | Non prêt avant TEAM-007. Requis à la mise à disposition de la capacité complète |
| PLAN-004 — Reprendre une planification protégée | Ouvert | N/A | Non prêt avant TEAM-007. Modalités de reprise réservées |
| PLAN-005 — Planifier simultanément les évaluations de plusieurs équipes | Réalisé | 2026-12-04 | [Clôture approuvée sans dérogation](../architecture/planning-multiple.md#clôture-fonctionnelle-approuvée-le-2026-12-05) |
| EVAL-002 — Sécuriser le cycle de vie des modèles locaux | Réalisé | 2026-10-05 | validation/archivage audités, immutabilité et planification validée ; 2026-10-05 |
| EVAL-003 — Versionner les modèles d’évaluation | Réalisé | 2026-10-05 | familles, versions immuables, historique conservé, concurrence et E2E ; 2026-10-05 |
| EVAL-004 — Configurer les repères d’appréciation par question | Réalisé | 2026-10-08 | repères facultatifs 0–10, versions/snapshots, API/UI/mobile/démo ; 2026-10-08 |
| PASS-001 — Passer et réviser les évaluations planifiées | Réalisé | 2026-10-05 | reprise, finalisation, provenance, révision Admin et tableau ; scope revérifié à la mutation, sauvegarde avant navigation ; 2026-10-05 |
| PASS-002 — Autoriser une ancienne passation à démarrer | Ouvert | N/A | Non prêt avant TEAM-007. Modalités de reprise réservées |
| PASS-003 — Protéger les notes des évaluations archivées | Réalisé | 2026-12-04 | [Clôture fonctionnelle approuvée](../architecture/evaluation-taking-archive.md#clôture-fonctionnelle-approuvée) sans dérogation |
| RESULT-001 — Comparer les dernières passations des équipes sur un radar | Réalisé | 2026-10-05 | snapshots, récence métier, scope, sélection React et E2E ; 2026-10-05 |
| RESULT-002 — Suivre les observations historiques d’un critère | Réalisé | 2026-10-06 | lignée explicite, migration conservatrice, observations snapshotées, API/UI/E2E ; 2026-10-06 |
| STEER-001 — Piloter la couverture et les échéances des équipes actives | Réalisé | 2026-10-06 | API/UI cloisonnées, attentes en retard, snapshots, drill-down Results et E2E ; 2026-10-06 |
| NOTIF-001 — Remettre les notifications de planification par courriel | Réalisé | 2026-09-28 | confirmation, échéance et récurrence ; 2026-09-28 |
| NOTIF-002 — Protéger la remise liée aux équipes archivées | Réalisé | 2026-12-02 | [Clôture fonctionnelle approuvée](planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02), verdict A |
| NOTIF-003 — Notifier une reprise explicitement confirmée | Ouvert | N/A | Non prêt avant PLAN-004. NOTIF-002 acquis. Événement et destinataire à valider |
| JOURNAL-001 — Consulter les activités métier réussies | Réalisé | 2026-09-28 | journal cloisonné et testé ; 2026-09-28 |
| JOURNAL-002 — Consulter les logs applicatifs | Réalisé | 2026-09-29 | capture HTTP exhaustive, contexte sûr, dix filtres et cloisonnement ; extension 2026-10-05 |


## Préparation MESS — suivi au 2026-12-18

[Travaux résiduels MESS 1.0 et estimations](planning/mess-10-residuel.md) · [Décisions R3, F3 et concurrence](../quality/autonomie-mess/arbitrages.md)

La [référence opérationnelle](source/07-pre-mep.md) porte quatre Epics, vingt Features raffinées et
62 PBI actifs après audit du 2026-10-14 ; les 63 points initiaux restent couverts, dont 03.01 acquis. Les Epics/Features fonctionnels généraux restent conservés.
Le [suivi des vingt capacités et de leurs PBI](tracking/pre-mep-view.md) est dérivé des sections canoniques.
**MEP-067 réalisé : [cahier UX](../quality/ux-acceptance.md)**. [MEP-019 (contrastes clairs)](../quality/light-theme.md), MEP-052 et MEP-053 réalisés : F09 complète.
MEP-014 réalisé le 2026-10-23 : [contexte et provenance des Résultats, preuves avant/après](../quality/results-hierarchy.md) ; vingt apparences, formats UX, pre-push et CI complète du SHA publié verts ; [MEP-046 — scores et limites explicités](../quality/mep-046/README.md) est réalisé le 2026-10-26 ; F06 atteint 4 PBI sur 4 avec MEP-015 et MEP-047.
MEP-013 réalisé le 2026-10-26 : [sélection explicite, onze valeurs et preuves UX-07/08](../quality/mep-013/README.md) ; pre-push et CI du SHA `ee50313` verts.
MEP-045 réalisé le 2026-10-31 : [huit critères conformes et clôture](planning/qualification-mep-045/cloture.md), correctif `08d0263` et CI verte ; F05 atteint 3/3. [MEP-047 réalisé le 2026-11-01](../quality/mep-047/README.md) : sept verdicts Passé, clôture sans code approuvée. MEP-015 réalisé le 2026-11-02 : [qualification radar](../quality/mep-015/README.md) ; [MEP-016 réalisé le 2026-11-02](../quality/mep-016/README.md) : clôture lexicale approuvée sans développement ; F07 atteint 2/2 avec [MEP-048 réalisé le 2026-11-03](planning/qualification-mep-048/cloture.md), clôture approuvée sur le rapport consolidé et le correctif `79efb0d` avec CI verte.
[MEP-049 réalisé le 2026-11-03](../quality/mep-049/cloture.md) et [MEP-050 réalisé le 2026-11-05](../quality/mep-050/cloture.md) conservent leurs preuves et dates. [MEP-018 réalisé le 2026-11-09](../quality/mep-018/cloture.md) : décision de gouvernance, dérogation exceptionnelle D01 limitée à la chronologie préalable du README ; non-conformité historique conservée, critères démontrés sur `8609c85`, CI tentative 2 verte et preuve ultérieure `54afdde`. F08 atteint 5/5 avec [MEP-017 clôturé séparément le 2026-11-09](../quality/mep-017/cloture.md) et [MEP-051 clôturé sur approbation le même jour](../quality/mep-051/cloture.md), sans dérogation ; EPIC-012 atteint 17/17 PBI raffinés réalisés. Aucun PV MESS ni téléphone physique complémentaire acquis par cette clôture. MEP-054, MEP-057 et MEP-022 clôturés sur décision explicite du 2026-11-16 : [preuves E03](tracking/mess-e03.md), I01–I03 conservées. [MEP-059 clôturé le 2026-11-17](../operations/python-wheelhouse/qualification.md#clôture-fonctionnelle-approuvée--2026-11-17) sur `695f2be` et sa CI verte, I01 et I03 conservées. [MEP-021 clôturé sur approbation le 2026-11-19](../operations/configuration/unique-closure.md) ; FEAT-058 atteint 2/2. MEP-058 a sa propre décision publiée dans `f9cf91f`.
Le [plan pilotable jusqu’à MEP-035](planning/pre-mep.md) donne ordre, parallèles et critères de passage.
[Suivi F04, dépendances et MEP-043 livré](planning/mess-dependances.md) : pas de nouveau chantier Git/CI,
GO non autorisé si conformité nécessaire non démontrée. MEP-030 définit le [cahier fonctionnel FON-01 à FON-18](../quality/functional-acceptance.md) le 2026-10-22 ; seul ce PBI documentaire est clôturé par cette livraison, aucun PV cible anticipé.
MEP-036 — [Inventaire des paramètres](../operations/configuration/README.md) est réalisé le 2026-10-14 ; MEP-009 — [Secrets et démarrage](../operations/configuration/startup-validation.md) le 2026-10-15 : configuration dangereuse refusée, diagnostics confidentiels et rotation documentée.
MEP-039 — [Paramètres de concurrence SQLite](../operations/sqlite/README.md) est réalisé le 2026-10-15 : référence DELETE/FULL, timeout 5 s, connexions et limites mesurées. MEP-010 — [Verrous et transactions concurrentes](../operations/sqlite/contention-validation.md) est réalisé le 2026-10-16 : 22 cas multiprocessus, reprises bornées, refus sûrs et CI verte.
MEP-011 — [Isolation organisationnelle](../architecture/organization-isolation-validation.md) est réalisé le 2026-10-17 : matrice et 39 cas API réels, refus sans effet, historique conservé, exceptions Superadmin bornées, pré-push et CI exhaustive du SHA intégré verts.
MEP-037 — [Permissions par rôle](../architecture/role-permissions-validation.md) est réalisé le 2026-10-18 : matrice API/navigation, refus sans effet, champs forgés et route Équipes corrigés ; pré-push et CI du SHA intégré verts.
MEP-040 — [Conflits des opérations critiques](../operations/sqlite/critical-conflicts-validation.md) est réalisé le 2026-10-18 : finalisation, versions et dernier Admin qualifiés par 42 cas multiprocessus sur fichier, provenance et Journal cohérents, 1 300 tests backend et CI verte ; FEAT-050 atteint 3 PBI réalisés sur 3.
MEP-038 — [Accès indirects et exports](../architecture/indirect-access-validation.md) est réalisé le 2026-10-18 : filtres, liens profonds, relations imbriquées et historique qualifiés ; aucun défaut démontré ni export métier existant ; pré-push et CI du SHA intégré verts. FEAT-049 atteint 5 PBI réalisés sur 5.
MEP-042 — [Conservation des journaux](../operations/configuration/journal-retention-validation.md) est réalisé le 2026-10-19 : configuration par type validée au démarrage, refus des durées invalides et des échéances métier non autorisées, périmètres et arbitrages explicites ; pré-push et CI verte du SHA `72477e4`.
MEP-020 — [Purge des journaux](../operations/journal-purge-validation.md) est réalisé le 2026-10-19 : simulation, purge technique planifiable et bornée, intégrité, reçus et reprise transactionnelle ; preuves métier protégées ; pré-push exhaustif et CI verte du SHA `28a78ac`. FEAT-051 atteint 2 PBI réalisés sur 2.

| Périmètre | PBI | Réalisés | Ouverts | En cours | Bloqués | Avancement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| MESS actif — E01 à E04 | 62 | 46 | 16 | 0 | 0 | 74 % |
| Historique Job 1 — MEP-001 à MEP-008 | 8 | 8 | 0 | 0 | 0 | 100 % historique |

03.01 référence les acquis JOURNAL-001/002, sans PBI supplémentaire ; MEP-041 reste archivé avec sa date du 2026-10-05.
Les [huit réalisations historiques](tracking/mess-historique.md) restent prouvées et ne sont pas relancées.
Les [correspondances MEP et acquis CI](planning/pre-mep-rapprochements.md) conservent décisions et limites.
[MEP-035 — Décision GO/NO-GO](tracking/mess-jalon.md) : Ouvert, N/A, décision non rendue ; jalon hors PBI.
GO dépend des preuves du candidat livré, des gates et des arbitrages pertinents ; aucun GO déduit du scoring.
Les rapports d’audit externes ne sont pas disponibles localement ; aucun défaut n’est présumé par leur intitulé.

[MEP-055](../operations/installation-prerequisites-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) et [MEP-031](../quality/technical-acceptance.md#clôture-fonctionnelle-approuvée-le-2026-11-30) : clôtures documentaires approuvées le 2026-11-30. Le profil garde I01/I03 ouvertes et les 17 verdicts TEC restent `Non exécuté`.

MEP-012 — [clôture approuvée le 2026-11-30](../quality/mep-012/cloture.md) : C06 résolu, critères révisés appliqués, G05 non vérifié et accepté comme non bloquant. Le [verdict historique du 20 octobre](../quality/mep-012/README.md) est conservé. FEAT-052 atteint 2/2 et EPIC-011 atteint 12/12 des PBI raffinés. F04 reste exigée au GO.

## Écarts et décisions encore ouverts

- `ARB-ORG-005` est résolu par le responsable produit le 2026-11-14 : A/R01–R09 sous rétentions existantes ; ORG-004 clôturé le 2026-12-01 après qualification du correctif CA09.
- `ARB-ORG-008` est résolu : dernier Admin actif protégé, transitions explicites et aucune suppression physique métier.
- `ARB-ORG-010` reste ouvert pour un éventuel partage de modèles ; le code ne livre qu’un périmètre strictement local.
- `ARB-ORG-006`, `ARB-ORG-007` et `ARB-ORG-013` restent ouverts pour historique des rattachements, transfert d’équipe et partage/agrégation.
- partage, historique général, calculs d’évolution/tendance, alertes et pilotage élargi restent non réalisés.
- les préférences de canal et les nouveaux types de notifications restent hors du périmètre livré.
- [Consolidation : acquis, écarts et décisions attribuables](source/08-ecarts-et-qualifications.md) : C01/C02, C03 et C21 restent ouverts. C05 et ses six fiches sont approuvés. PLAN-003 figure sur le chemin critique. L’annulation automatique des intentions et les modalités de reprise restent réservées ; C11 sépare mesures du projet et engagements éventuels du site réel, C12 reste facultatif ; C04 est décidé et TEAM-002/003 clôturés séparément ; correctif transitions publié `eede631`, acceptation visuelle utilisateur non acquise, sans nouveau PBI ni verdict esthétique déduit de CI.

## Matrices CRUD réellement protégées par le backend

Les rôles et périmètres du produit livré sont détaillés dans les [matrices CRUD](synthese-acces.md).

[Rattrapage du 2026-11-09](planning/reconciliation-mep-20261109.md) : MEP-017 clôturé à la date de formalisation confirmée ; [MEP-018 clôturé ensuite avec dérogation D01](../quality/mep-018/cloture.md). [MEP-051 clôturé ensuite sans dérogation](../quality/mep-051/cloture.md) sur décision explicite du 2026-11-09 ; MEP-012 alors Bloqué (C06 résolu le 2026-11-30) ; MEP-055 requalifié Ouvert le 2026-11-14, sans clôture. FEAT-056 : 5/5 et EPIC-012 : 17/17 (100 % des PBI raffinés) ; aucun GO MESS déduit.

## Scoring global

| Indicateur | Valeur |
| --- | ---: |
| Nombre d’Epics | 15 |
| Nombre de Features | 61 |
| Features raffinées | 43 |
| Features non raffinées | 18 |
| Nombre total de PBIs | 104 |
| PBIs ouverts | 24 |
| PBIs en cours | 0 |
| PBIs bloqués | 0 |
| PBIs non réalisés | 24 |
| PBIs réalisés | 80 |
| Avancement global | 77 % |

Scoring recalculé depuis le registre : 42 PBI fonctionnels + 62 PBI MESS ; 80 réalisés (34 fonctionnels, dont PASS-003, PLAN-002, PLAN-005, NOTIF-002, ORG-004, [TEAM-006 clôturé le 2026-11-30](../architecture/teams-api.md#clôture-fonctionnelle-team-006), TEAM-002 et TEAM-003 clôturés séparément le 2026-11-13 et [TEAM-005 clôturé le 2026-11-13](planning/qualification-team-005/cloture.md), et 46 MESS, dont [MEP-066 réalisé le 2026-12-11](../operations/operations-guide.md#clôture-fonctionnelle-approuvée-le-2026-12-11), [MEP-065 réalisé le 2026-12-10](../operations/installation-rollback.md#clôture-fonctionnelle-approuvée-le-2026-12-11), [MEP-028 clôturé le 2026-12-05](../operations/installation-guide-validation.md#clôture-fonctionnelle-approuvée-le-2026-12-05), [MEP-029 clôturé le 2026-12-04](../operations/autonomous-package/fork-reconstruction.md#clôture-fonctionnelle-approuvée-le-2026-12-04), MEP-012, MEP-023, MEP-031, MEP-055, MEP-056 et MEP-064 clôturés le 2026-11-30, puis MEP-058 clôturé le 2026-11-19, puis MEP-021 clôturé le 2026-11-19 et MEP-059 clôturé le 2026-11-17, puis MEP-054, MEP-057 et MEP-022 clôturés le 2026-11-16, puis MEP-051, MEP-018, MEP-017, MEP-050, MEP-049, MEP-048, MEP-016, MEP-015, MEP-047, MEP-045, MEP-013, MEP-046, MEP-014, MEP-044, MEP-019, MEP-030, MEP-067, MEP-052 et MEP-053). Les anciens totaux globaux omettaient quatre réalisations fonctionnelles déjà canoniques ; MEP-043 est Réalisé selon les [critères explicitement révisés le 2026-10-21](../quality/mep-043/closure.md) : protections compatibles et push direct validés, limite CI après intégration acceptée, réserve G05 non vérifiée (403) non bloquante ; la publication du backlog est libérée. MEP-041 est un alias archivé non compté. Les huit PBI historiques du Job 1,
FEAT-042 à FEAT-048 archivées et le jalon MEP-035 sont exclus des indicateurs actifs selon la gouvernance.
Diagnostic historique du 2026-10-27, sans valeur de blocage actuel : **47 déjà couverts, 20 partiels, 22 non couverts, 2 insuffisamment définis, 5 bloqués** ; aucun doublon actif intégral démontré. Ces catégories datées ne remplacent pas les statuts ; les 18 Features sans PBI restent non raffinées.

[Plan et aptitudes courantes](planning/pre-mep.md) : La [clôture NOTIF-002 et la qualification conjointe I1](planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02) ont porté le périmètre fonctionnel à 32/40 (80 %) avant l’inscription de PLAN-005. Les clôtures de PLAN-005 et de PASS-003 portent le périmètre courant à 34/42 (81 %). La [clôture MEP-064](../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) porte FEAT-063 à 1/3. Les [clôtures approuvées de MEP-023 et MEP-056](planning/pre-mep.md#clôtures-fonctionnelles-approuvées-le-2026-11-30) portent FEAT-059 à 4/4. Le package MEP-024 reste partiel avec I01. [Historique des 63 points](planning/mess-audit.md).

[Réconciliation globale : 96 PBI confrontés aux critères, code, tests et preuves](planning/reconciliation-20261119/README.md).
