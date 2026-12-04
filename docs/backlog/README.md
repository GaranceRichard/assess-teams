# Backlog produit

> **Suivi courant :** consulter la [synthèse du backlog](synthese.md), vue humaine complète de l’avancement.
> **Plan courant :** consulter les [capacités publiées, décisions et prérequis restants](planning/pre-mep.md). La décision GO/NO-GO MESS reste à rendre.
> **Préparation MESS :** [Epic → Feature → PBI](source/07-pre-mep.md), [livraison progressive](planning/pre-mep.md), [suivi des capacités](tracking/pre-mep-view.md) et [GO/NO-GO](tracking/mess-jalon.md).

## Direction et sources de référence

- La [Vision produit](../product/vision.md) donne la direction et les principes d’arbitrage.
- Les [sources fonctionnelles](#source-fonctionnelle-détaillée), concepts et arbitrages définissent le périmètre et les règles détaillées.
- Le [registre PBI](tracking/pbis.md) porte le suivi d’exécution : statuts et dates de réalisation.
- La [synthèse](synthese.md) est une vue dérivée de ces sources, sans autorité propre.

La vision ne porte ni statuts ni spécifications détaillées ; elle ne remplace aucune source définie par la [gouvernance](governance.md) et ne tranche pas les arbitrages ouverts.

## Finalité et principes

Ce backlog décrit les premières capacités métier d’**Assess teams**. Il est ordonné par valeur utilisateur et par parcours, non par couches techniques. Les identifiants sont stables : un élément retiré n’est pas renuméroté. La [gouvernance du backlog](governance.md) définit les sources faisant autorité, les métadonnées, les états et les calculs.

Chaque future implémentation reste soumise à la [charte qualité](../quality/quality-charter.md), à la [Definition of Done](../quality/definition-of-done.md) et à la [stratégie de tests](../quality/test-strategy.md). En particulier, chaque comportement fonctionnel devra avoir un cas passant et un vrai cas de refus, et les parcours critiques devront être couverts de bout en bout. Ces exigences sont des critères de livraison, pas des fonctionnalités produit.

Priorités :

- **P0** : nécessaire au premier parcours fonctionnel complet ;
- **P1** : important après le premier parcours ;
- **P2** : capacité secondaire ou amélioration.

## Socle organisationnel

Le système est multi-organisation. Les définitions canoniques d’**Organisation**, du `Superadmin` technique, des rôles authentifiés `Admin`, `Coach`, `Viewer`, de la matrice CRUD des Organisations et Équipes, de leur périmètre et des règles de cloisonnement se trouvent dans les [concepts métier transverses](source/00-concepts-transverses.md). L’[Epic de gestion des organisations](source/05-organisations.md) porte leur cycle de vie et le rattachement des acteurs.

Le [registre des arbitrages Organisation](source/00-arbitrages-organisations.md) distingue les décisions prises, les décisions `À arbitrer — bloquant` et le backlog bloqué. Aucune future implémentation ne devra transformer ces inconnues en règles implicites. Toute lecture de donnée métier exige une identité authentifiée.

## Premier parcours vertical — PV-001

**Objectif :** prouver la valeur et la cohérence du produit sur une chaîne complète : **Organisation → Admin → Coach → Équipe → Affectation du Coach → Modèle d’évaluation → Affectation du modèle → Passation → Finalisation → Historique**. Au 2026-10-06, le produit livre aussi le cycle brouillon/validation/archivage des modèles locaux ; `PASS-001` ajoute la passation persistante, la finalisation et la révision Admin. `EVAL-003` ajoute familles et versions immuables avec références historiques exactes. RESULT-001 ajoute le radar interéquipes ; RESULT-002 ajoute les observations historiques d’un critère avec continuité inter-version par lignée explicite.

`TEAM-001` reste indépendant de l’implémentation technique de l’authentification et des permissions. Il ne peut toutefois être ordonnancé qu’après `ORG-001` et la résolution des rattachements du socle Organisation dont dépend son organisation obligatoire.

**Scénario nominal :**

1. Une organisation a été créée par `ORG-001` et son premier rattachement `Admin` a été établi selon le mécanisme d’initialisation restant à arbitrer (`FEAT-037`).
2. Cet `Admin` authentifié invite le `Coach`, automatiquement rattaché à la même organisation (`FEAT-001` à `FEAT-004`, `FEAT-038`).
3. Il crée dans cette organisation une équipe, puis lui affecte ce `Coach` de la même organisation ; l’affectation est historisée (`TEAM-001`, `TEAM-003`, `FEAT-008`, `FEAT-009`).
4. Il compose, paramètre, publie et versionne un modèle d’évaluation dans un périmètre organisationnel explicite (`FEAT-011` à `FEAT-014`).
5. Il associe ce modèle à l’équipe et fixe la première échéance ainsi que la fréquence (`FEAT-015` à `FEAT-018`).
6. Le `Coach` affecté démarre l’évaluation attendue, renseigne les critères et conserve au besoin un brouillon (`FEAT-020`, `FEAT-021`).
7. Le produit refuse une finalisation incomplète ; une passation valide peut être finalisée et devient traçable (`FEAT-022`, `FEAT-023`).
8. Le `Coach` retrouve l’évaluation finalisée dans l’historique de l’équipe avec la version exacte du modèle utilisée (`FEAT-024`).

**Refus essentiels à démontrer :** un rôle non autorisé ne peut ni affecter un `Coach` ni finaliser l’évaluation ; aucun acteur ne peut consulter ou manipuler implicitement les données d’une autre organisation ; une équipe inactive, un rattachement organisationnel incohérent ou un modèle non publié ne permet pas de démarrer une passation ; une passation incomplète ou une note hors modalités est refusée ; une évaluation finalisée n’est pas modifiable silencieusement.

**Résultat attendu :** une évaluation finalisée, rattachée sans ambiguïté à la bonne organisation, à la bonne équipe, au `Coach` responsable, à son échéance et à une version immuable du modèle, est consultable dans l’historique. Ce parcours constitue le premier scénario E2E critique.

## Source fonctionnelle détaillée

- [Repères d’appréciation — EVAL-004](source/03c-appreciation-markers.md)
- [Versionnement local des modèles](source/03b-evaluation-versions.md)
- [Concepts métier transverses : Organisation, rôles et rattachements](source/00-concepts-transverses.md)
- [Décisions et arbitrages bloquants du socle Organisation](source/00-arbitrages-organisations.md)
- [Identités, coachs et habilitations](source/01-identites.md)
- [Gestion du mot de passe — AUTH-002/003](source/01b-passwords.md)
- [Accueil personnel — DASH-001](source/01a-dashboard.md)
- [Gestion des équipes](source/02-equipes.md)
- [C05 — Réactivation des équipes](source/00-arbitrage-c05-reactivation-equipes.md)
- [Accompagnement des équipes](source/02a-accompagnement-equipes.md)
- [Modèles, planification et passation des évaluations](source/03-evaluations.md)
- [Planification simultanée de plusieurs équipes — PLAN-005](source/03e-planification-multiple.md)
- [Planification et échéances sous C05](source/03d-planification-c05.md)
- [Cycle de vie des modèles locaux — EVAL-002](source/03a-evaluation-lifecycle.md)
- [Passation et preuve d’évaluation — PASS-001 à PASS-003](source/03a-passations.md)
- [Suivi, notifications et pilotage](source/04-suivi-et-pilotage.md)
- [Notifications sous C05](source/04c-notifications-c05.md)
- [Résultats radar et longitudinal — RESULT-001/002](source/04a-results.md)
- [Pilotage P0 — STEER-001](source/04b-steering.md)
- [Gestion des organisations](source/05-organisations.md)
- [Journaux opérationnels](source/06-journaux.md)
- [Préparation MESS — E01 à E04, F01 à F20 et PBI atomiques](source/07-pre-mep.md)
- [Acquis, écarts, qualifications et décisions ouvertes après consolidation](source/08-ecarts-et-qualifications.md)

Ces documents détaillés constituent la source de vérité fonctionnelle des Epics, Features et PBIs.

## Planification

- [Ordonnancement, domaines et garde-fous](planning/ordonnancement.md)
- [Livraison MESS par PBI et Feature : dépendances et prérequis](planning/pre-mep.md)
- [Correspondance historique MEP et acquis livrés](planning/pre-mep-rapprochements.md)

## Suivi

- [Synthèse du backlog et suivi d’avancement](synthese.md)
- [Registre canonique des métadonnées PBI](tracking/pbis.md)

- [Sections canoniques MESS, accessibles depuis le registre](tracking/pbis.md#préparation-mess--registre-courant)
- [Archives des Jobs et réalisations historiques](tracking/mess-historique.md)
- [Jalon décisionnel MEP-035 — GO/NO-GO](tracking/mess-jalon.md)

- [Audit contradictoire : 61 annoncés, 63 points couverts, 62 PBI actifs](planning/mess-audit.md).

[Réconciliation globale du 19 novembre : 96 PBI, écarts et décisions](planning/reconciliation-20261119/README.md).
