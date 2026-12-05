# Registre canonique des métadonnées PBI

Ce registre est la source canonique de suivi définie par la [gouvernance](../governance.md). Les détails fonctionnels, les libellés et les rattachements restent dans les [sources du backlog](../README.md#source-fonctionnelle-détaillée) et sont reproduits ici sans reformulation.

Les valeurs sont explicites : aucune ne doit être complétée depuis le code ou une synthèse. Une date `N/A` signifie que le PBI n’est pas réalisé. Les colonnes `Taille` et `Modèle Codex` contiennent uniquement des **recommandations de préparation**, pas des estimations décidées ni des affectations de modèle. Leur présence dans ce registre n’en fait pas des décisions implicites. Les blocages renvoient au [registre des arbitrages Organisation](../source/00-arbitrages-organisations.md), à une Feature prérequise ou à un PBI déjà bloqué.

| PBI | Feature parente | Taille recommandée | Modèle Codex recommandé | Statut | Blocage | Date de réalisation |
| --- | --- | --- | --- | --- | --- | --- |
| AUTH-001 — Ouvrir et fermer une session produit | FEAT-001 — Accéder de manière authentifiée au produit | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-22 |
| AUTH-002 — Récupérer son accès après oubli du mot de passe | FEAT-001 — Accéder de manière authentifiée au produit | À définir | À définir | Réalisé | aucun dans le périmètre demandé | 2026-10-08 |
| AUTH-003 — Modifier son mot de passe depuis Mon profil | FEAT-001 — Accéder de manière authentifiée au produit | À définir | À définir | Réalisé | aucun dans le périmètre demandé | 2026-10-08 |
| DASH-001 — Accueillir l’utilisateur sur son tableau de bord personnel | FEAT-001 — Accéder de manière authentifiée au produit | À définir | À définir | Réalisé | aucun dans le périmètre demandé | 2026-10-06 |
| USER-001 — Créer un utilisateur | FEAT-002 — Administrer le cycle de vie d’une identité | M | Sol — puissance élevée | Réalisé | aucun ; dépend de `FEAT-001` et de la matrice de `FEAT-004` | 2026-09-21 |
| USER-002 — Consulter les utilisateurs | FEAT-002 — Administrer le cycle de vie d’une identité | M | Sol — puissance élevée | Ouvert | liste livrée ; détail et `nom`/`prénom` absents ; contrats C01/C02 à décider | N/A |
| USER-003 — Modifier un utilisateur | FEAT-002 — Administrer le cycle de vie d’une identité | M | Sol — puissance élevée | Ouvert | édition livrée ; C02 doit réconcilier champs/cibles/droits avant correction | N/A |
| USER-004 — Désactiver et réactiver un utilisateur | FEAT-002 — Administrer le cycle de vie d’une identité | M | Sol — puissance élevée | Réalisé | aucun ; ARB-ORG-008 résolu, historique et concurrence couverts | 2026-10-06 |
| ORG-001 — Créer une organisation | FEAT-036 — Gérer le cycle de vie d’une organisation | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-24 |
| ORG-002 — Consulter les organisations | FEAT-036 — Gérer le cycle de vie d’une organisation | M | Sol — puissance élevée | Ouvert | lecture Superadmin/Admin livrée ; projection Coach C03 à décider ; Viewer limité aux résultats selon concepts | N/A |
| ORG-003 — Modifier une organisation | FEAT-036 — Gérer le cycle de vie d’une organisation | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-24 |
| ORG-004 — Supprimer une organisation | FEAT-036 — Gérer le cycle de vie d’une organisation | M | Sol — puissance élevée | Réalisé | [Clôture fonctionnelle approuvée](../planning/realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01) ; verdict A | 2026-12-01 |
| ORG-005 — Gérer le rattachement courant des Admins | FEAT-037 — Rattacher un Admin à une organisation | M | Sol — puissance élevée | Réalisé | aucun dans le périmètre courant | 2026-09-28 |
| ORG-006 — Gérer le rattachement courant d’un Coach | FEAT-038 — Rattacher un Coach à une organisation | M | Sol — puissance élevée | Réalisé | aucun dans le périmètre courant | 2026-09-28 |
| TEAM-001 — Créer une équipe | FEAT-005 — Constituer une équipe | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-27 |
| TEAM-002 — Lister les équipes | FEAT-007 — Consulter les équipes | S | Sol — puissance moyenne | Réalisé | aucun | 2026-11-13 |
| TEAM-003 — Consulter une équipe | FEAT-007 — Consulter les équipes | S | Sol — puissance moyenne | Réalisé | aucun | 2026-11-13 |
| TEAM-004 — Modifier une équipe | FEAT-006 — Faire évoluer les informations d’une équipe | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-27 |
| TEAM-005 — Archiver une équipe | FEAT-010 — Gérer la sortie et la reprise du suivi actif | M | Sol — puissance élevée | Réalisé | aucun | 2026-11-13 |
| TEAM-006 — Consulter les équipes archivées | FEAT-010 — Gérer la sortie et la reprise du suivi actif | S | Sol — puissance moyenne | Réalisé | [Clôture approuvée et preuves](../../architecture/teams-api.md#clôture-fonctionnelle-team-006) | 2026-11-30 |
| TEAM-007 — Réactiver une équipe | FEAT-010 — Gérer la sortie et la reprise du suivi actif | M | Sol — puissance élevée | Ouvert | [C05 approuvé](../source/00-arbitrage-c05-reactivation-equipes.md). [Prérequis I1 levé](../planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). Réalisation sur mandat distinct. PLAN-003 requis pour la mise à disposition complète | N/A |
| COACH-001 — Affecter les Coachs courants d’une équipe | FEAT-008 — Affecter un coach à une équipe | M | Sol — puissance élevée | Réalisé | aucun dans le périmètre courant | 2026-09-27 |
| EVAL-001 — Administrer un modèle local et ses questions ordonnées | FEAT-011 — Composer un modèle d’évaluation ordonné | M | Sol — puissance élevée | Réalisé | aucun dans le périmètre local | 2026-09-28 |
| PLAN-001 — Planifier un modèle local pour une équipe | FEAT-017 — Configurer la fréquence et la première échéance | L | Sol — puissance élevée | Réalisé | aucun dans le périmètre courant | 2026-09-29 |
| PLAN-002 — Protéger les échéances des équipes archivées | FEAT-018 — Calculer la prochaine échéance | S | À définir | Réalisé | [Clôture fonctionnelle approuvée](../planning/arbitrage-c05/qualification-plan-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02), verdict A | 2026-12-02 |
| PLAN-003 — Ouvrir un nouveau plan du même modèle | FEAT-017 — Configurer la fréquence et la première échéance | S | À définir | Ouvert | Non prêt avant TEAM-007. Requis à la mise à disposition de la capacité complète | N/A |
| PLAN-004 — Reprendre une planification protégée | FEAT-017 — Configurer la fréquence et la première échéance | M | À définir | Ouvert | Non prêt avant TEAM-007. Modalités de reprise réservées | N/A |
| PLAN-005 — Planifier simultanément les évaluations de plusieurs équipes | FEAT-017 — Configurer la fréquence et la première échéance | M | GPT-6.2 — intensité élevée | Réalisé | [Clôture approuvée sans dérogation](../../architecture/planning-multiple.md#clôture-fonctionnelle-approuvée-le-2026-12-05) | 2026-12-04 |
| EVAL-002 — Sécuriser le cycle de vie des modèles locaux | FEAT-013 — Publier ou retirer un modèle | N/A | N/A | Réalisé | aucun dans le périmètre local demandé | 2026-10-05 |
| EVAL-003 — Versionner les modèles d’évaluation | FEAT-014 — Versionner un modèle sans réécrire le passé | N/A | N/A | Réalisé | aucun dans le périmètre local demandé | 2026-10-05 |
| EVAL-004 — Configurer les repères d’appréciation par question | FEAT-012 — Définir les modalités de notation | À définir | À définir | Réalisé | aucun dans le périmètre demandé | 2026-10-08 |
| PASS-001 — Passer et réviser les évaluations planifiées | FEAT-023 — Finaliser et tracer une évaluation | À définir | À définir | Réalisé | aucun ; dépend de `EVAL-002` ; versionnement hors PBI | 2026-10-05 |
| PASS-002 — Autoriser une ancienne passation à démarrer | FEAT-023 — Finaliser et tracer une évaluation | M | À définir | Ouvert | Non prêt avant TEAM-007. Modalités de reprise réservées | N/A |
| PASS-003 — Protéger les notes des évaluations archivées | FEAT-023 — Finaliser et tracer une évaluation | S | À définir | En cours | [PASS-003](../source/03a-passations.md#pass-003--protéger-les-notes-des-évaluations-archivées) ; [clôture fonctionnelle soumise](../../architecture/evaluation-taking-archive.md#proposition-de-clôture-fonctionnelle), décision produit attendue | N/A |
| RESULT-001 — Comparer les dernières passations des équipes sur un radar | FEAT-041 — Comparer les dernières passations de plusieurs équipes | À définir | À définir | Réalisé | aucun ; dépend de `EVAL-003` et `PASS-001` | 2026-10-05 |
| RESULT-002 — Suivre les observations historiques d’un critère | FEAT-025 — Comparer des évaluations compatibles | À définir | À définir | Réalisé | aucun dans le périmètre demandé ; dépend de `RESULT-001`, `EVAL-003`, `PASS-001` | 2026-10-06 |
| STEER-001 — Piloter la couverture et les échéances des équipes actives | FEAT-035 — Obtenir une vue globale du dispositif | À définir | À définir | Réalisé | aucun dans le périmètre P0 demandé | 2026-10-06 |
| NOTIF-001 — Remettre les notifications de planification par courriel | FEAT-030 — Remettre une notification sans coupler le métier au canal | M | Sol — puissance élevée | Réalisé | aucun dans le périmètre courriel | 2026-09-28 |
| NOTIF-002 — Protéger la remise liée aux équipes archivées | FEAT-030 — Remettre une notification sans coupler le métier au canal | M | À définir | Réalisé | [Clôture fonctionnelle approuvée](../planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02), verdict A | 2026-12-02 |
| NOTIF-003 — Notifier une reprise explicitement confirmée | FEAT-030 — Remettre une notification sans coupler le métier au canal | S | À définir | Ouvert | Non prêt avant PLAN-004. NOTIF-002 acquis. Événement et destinataire à valider | N/A |
| JOURNAL-001 — Consulter les activités métier réussies | FEAT-039 — Consulter le Journal d’activité | M | Sol — puissance moyenne | Réalisé | aucun | 2026-09-28 |
| JOURNAL-002 — Consulter les logs applicatifs | FEAT-040 — Consulter les Logs | M | Sol — puissance élevée | Réalisé | aucun | 2026-09-29 |

`USER-001` conserve son statut historique `Réalisé`. L’ajout canonique de `nom`, `prénom` et `mail` révèle un écart avec le contrat livré, consigné dans sa source détaillée et à traiter par une évolution distincte.

`AUTH-001`, `ORG-005`, `ORG-006`, `COACH-001`, `EVAL-001`, `PLAN-001`, `NOTIF-001`,
`JOURNAL-001` et `JOURNAL-002` sont des régularisations documentaires de comportements déjà livrés. Leurs
sources limitent explicitement leur portée ; elles ne déclarent pas réalisées les Features plus larges.

`JOURNAL-002` conserve sa date initiale ; son extension du 2026-10-05 ajoute la capture HTTP exhaustive,
les dix filtres structurés, le contexte Évaluation et les preuves de confidentialité et d’isolation.

## Préparation MESS — registre courant

**MEP-045 réalisé le 2026-10-31 : [preuves et clôture](../planning/qualification-mep-045/cloture.md).**
**MEP-047 réalisé le 2026-11-01 : [qualification et clôture approuvée](../../quality/mep-047/README.md), sans nouveau code.** MEP-015 réalisé le 2026-11-02 : labels corrigés et qualification radar complète. [MEP-016 réalisé le 2026-11-02](../../quality/mep-016/README.md) : clôture lexicale approuvée sans développement.
[MEP-048 réalisé le 2026-11-03](../planning/qualification-mep-048/cloture.md) : clôture approuvée sur le rapport consolidé et le correctif `79efb0d`, CI verte ; [acquis, deltas et décisions](../source/08-ecarts-et-qualifications.md).
[MEP-049 réalisé le 2026-11-03](../../quality/mep-049/cloture.md) : clôture fonctionnelle approuvée sur preuves acquises, sans nouveau développement. Le [registre E03](mess-e03.md) suit MEP-055 et les limites du profil, dont I01 et I03.
[MEP-050 réalisé le 2026-11-05](../../quality/mep-050/cloture.md) : clôture fonctionnelle approuvée sur le rapport, les preuves et le correctif `4793611`, sans nouveau développement.
[MEP-051 réalisé le 2026-11-09](../../quality/mep-051/cloture.md) : clôture approuvée sans dérogation sur `5c1faf1` ; FEAT-056 5/5 et EPIC-012 17/17 PBI raffinés, sans GO MESS.
[Ordre complet UX/installation, critères de passage et GO](../planning/pre-mep.md) ;
[dépendances et retour confirmé du circuit direct après MEP-043](../planning/mess-dependances.md).
Les aptitudes Prêt/Non prêt dans le plan ne sont pas de nouveaux statuts ; consulter les dépendances réelles de chaque source.

La [source MESS](../source/07-pre-mep.md) définit quatre Epics et vingt Features, séparées du backlog
fonctionnel général ci-dessus. Les sections liées ci-dessous font partie de ce même registre canonique :
aucune synthèse n’est une source de statut. Tailles XS/S recommandées, modèles Codex À définir.

- [EPIC-011 — Sécurité et robustesse](mess-e01.md).
- [EPIC-012 — Expérience utilisateur](mess-e02.md).
- [EPIC-013 — Installation et exploitation MESS](mess-e03.md).
- [EPIC-014 — Documentation, transfert et recette](mess-e04.md).

- [Réalisations historiques MEP-001 à MEP-008 et instantané des anciens rattachements](mess-historique.md).
- [MEP-035 — Décision GO/NO-GO : jalon canonique](mess-jalon.md), hors des PBI techniques.

Les Jobs et FEAT-042 à FEAT-048 ne sont plus des unités actives. Le suivi courant de MEP-009 à MEP-034
se trouve exclusivement dans les sections MESS ci-dessus ; leurs anciennes valeurs restent archivées.
03.01 référence JOURNAL-001/002 déjà réalisés ; aucun nouveau PBI de journalisation n’est créé.
[MEP-041 — ancien alias et métadonnées conservées](mess-doublons-historique.md) est hors du suivi actif.
Instantané historique du 2026-11-19 : 62 PBI MESS actifs, dont 36 Réalisés, 25 Ouverts, 1 Bloqué et 0 En cours. Consulter les [indicateurs courants](pre-mep-view.md). Les sections canoniques ci-dessus conservent les dates, preuves et blocages ; les 63 points initiaux restent couverts.
L’[audit](../planning/mess-audit.md) distingue comptage, validation du périmètre et consolidation.

MEP-054, MEP-057 et MEP-022 : clôtures fonctionnelles explicitement approuvées le 2026-11-16,
enregistrées avec preuves et dates dans le [registre E03](mess-e03.md). Aucun autre statut modifié.
