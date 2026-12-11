# Documentation

Ce dossier regroupe toute la documentation du dépôt par responsabilité. Le [README racine](../README.md) reste le point d’entrée du projet.

## Produit

- [Vision produit](product/vision.md) : finalité, publics, valeur, principes d’arbitrage et non-objectifs.

## Licence et distribution

- [Apache License 2.0](../LICENSE) et [NOTICE](../NOTICE).
- [Fork et redistribution](legal/redistribution.md) ; [inventaire tiers](legal/third-party.md).

## Architecture

- [Permissions par rôle](architecture/role-permissions.md), [équipes](architecture/teams-api.md) et [passation](architecture/evaluation-taking.md) : contrats effectivement livrés.
- [Démo publique interactive](architecture/public-demo.md) : composants réutilisés, fixtures, limites et GitHub Pages.
- [Fondamentaux architecturaux](architecture/fundamentals.md) : composants, flux et frontière d’hébergement.
- [Architecture hexagonale](architecture/hexagonal-architecture.md) et [Clean Code](architecture/clean-code.md).
- [Repères d’appréciation](architecture/appreciation-markers.md) : configuration, snapshots et accès au clavier/mobile.
- [Versionnement des modèles](architecture/evaluation-versioning.md) : données, lifecycle actif, migration et historique.
- [Résultats interéquipes](architecture/results-api.md) : familles, versions exactes dont archives (dernière avec résultats par défaut), radar et observations historiques par lignée.
- [Gestion du mot de passe](architecture/password-management.md) : parcours, API, sécurité, sessions et emails.
- [Dashboard personnel](architecture/dashboard-api.md) : profil, apparence, activité prouvée et raccourcis par rôle.
- [Pilotage P0](architecture/steering-api.md) : couverture et échéances des actifs, API read-only et drill-down Results.
- [API backend et OpenAPI](architecture/backend-api.md) : contrat DRF, schéma et Swagger UI.
- [Isolation organisationnelle MEP-011](architecture/organization-isolation.md) : matrice, endpoints, règles et preuves API sur deux organisations.
- [Accès indirects et exports MEP-038](architecture/indirect-access.md) : inventaire, filtres, liens profonds, historique et preuves de refus.

## Qualité

- [Préparation et revue documentaires](quality/documentation-policy.md) : document propriétaire, impact README et limites du gate.
- [Validation selon l’impact et commandes](quality/validation-costs.md) ; [commandes de tests](quality/test-commands.md).
- [Audit de l’accueil et matrice de conservation](quality/documentation-welcome.md).
- [Incident CI du 11 novembre et correction du test SQLite](quality/ci-incident-20261111/README.md) : synchronisation observée, preuves et qualification conservées.
- [Cahier de recette UX MEP-067](quality/ux-acceptance.md) : scénarios, mesures, refus et preuves pour les correctifs esthétiques.
- [Règle permanente d'entrée des agents](../AGENTS.md) et [règles détaillées](quality/agent-rules.md)
- [Charte qualité](quality/quality-charter.md)
- [Definition of Done](quality/definition-of-done.md)
- [Stratégie de tests](quality/test-strategy.md)
- [Référence de concurrence SQLite MEP-039 et mesures](operations/sqlite/README.md)
- [CI parallèle, audit et required checks](quality/ci.md)

## Développement

- [Environnements et identités locales](development-environments.md) : sélection development/production,
  credentials fictifs et bootstrap reproductible.

## Backlog

- [Synthèse du backlog et suivi d’avancement](backlog/synthese.md)
- [Point d’entrée du backlog](backlog/README.md)
- [Gouvernance du backlog](backlog/governance.md)
- [Source fonctionnelle détaillée](backlog/README.md#source-fonctionnelle-détaillée)
- [Planification](backlog/README.md#planification)
- [Registre canonique du suivi](backlog/tracking/pbis.md)

- [Notifications fiables — MEP-004](architecture/email-notifications.md) : file, reprises et exploitation SMTP interne.

## Préparation MESS

- [MEP-028 — Guide d’installation hors ligne REF-WIN-01](operations/installation-guide.md).
- [MEP-066 — Guide d’exploitation REF-WIN-01](operations/operations-guide.md).
- [MEP-055 — Prérequis du profil REF-WIN-01](operations/installation-prerequisites.md).
- [MEP-061 — Pose locale du package et des wheels](operations/installation-components.md).
- [MEP-062 — Initialisation SQLite et bootstrap Superadmin](operations/installation-database.md).
- [MEP-025 — Diagnostic de l’installation](operations/installation-diagnostic.md).
- [MEP-063 — Cycle d’exploitation REF-WIN-01](operations/installation-cycle.md).
- [MEP-026 — Mise à jour et sauvegarde préalable](operations/installation-upgrade.md).
- [MEP-065 — Retour au couple précédent après mise à jour](operations/installation-rollback.md).
- [MEP-021 — Chargement de la configuration de production](operations/configuration/unique-loading.md#utilisation-et-frontière-de-responsabilité).
- [MEP-022 — Contrat d’exploitation et protocoles de charge et de reprise](operations/operations.md).

- [MEP-036 — Inventaire des paramètres, défauts, risques et preuves](operations/configuration/README.md).
- [MEP-009 — Configuration sûre, protection des secrets, rotation et preuves](operations/configuration/startup-security.md).
- [MEP-064 — Sauvegarde cohérente SQLite](operations/sqlite-backup.md), qualifiée sur banc de référence.
  [État de la sauvegarde, de la restauration et du rollback](architecture/fundamentals.md#état-de-la-sauvegarde-et-de-la-reprise).
- [MEP-020 — Purge technique : simulation, planification, intégrité et reprise](operations/journal-purge.md).
- [MEP-057 — Inventaire fermé de distribution REF-WIN-01, empreintes, droits et incompatibilités](operations/distribution-inventory/README.md).
- [MEP-058 — Frontend compilé et Swagger local traçable](operations/frontend-distribution/README.md).
- [MEP-059 — Wheelhouse Python hors ligne, protocole et réserve runtime I01](operations/python-wheelhouse/README.md).

- [Référence opérationnelle : quatre Epics et vingt Features](backlog/source/07-pre-mep.md).
- [Livraison progressive et prérequis](backlog/planning/pre-mep.md).
- [Registre canonique et sections MESS](backlog/tracking/pbis.md).
- [Correspondance des anciens travaux et acquis](backlog/planning/pre-mep-rapprochements.md).
- [Jalon décisionnel GO/NO-GO](backlog/tracking/mess-jalon.md).

- [Audit contradictoire : 61 annoncés, 63 points couverts, 62 PBI actifs](backlog/planning/mess-audit.md).

- [MEP-024 — Assemblage vérifiable du candidat autonome, refus I01 explicite](operations/autonomous-package/README.md).
