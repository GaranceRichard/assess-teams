# MEP-031 — Cahier de recette technique MESS

Le préparatoire du 2026-11-12 a été rédigé depuis `origin/main` au SHA suivant :
`ec4c3a535065c54e3c25abea8f52b722f5bef5be`. Ce SHA est la base de rédaction, pas un candidat MESS.
[Exigence FEAT-065 / MEP-031](../backlog/source/mess/f17.md),
[registre canonique](../backlog/tracking/mess-e04.md),
[fiche de qualification](../backlog/planning/audit-20261027/fiches/MEP-031.md).

**Tous les verdicts TEC restent `Non exécuté`.**
Le cahier intègre le [contrat MEP-022](../operations/operations.md) et la [référence MEP-039](../operations/sqlite/README.md).
P0 impose de vérifier le candidat, les outils et les accès propres à chaque variante avant exécution.
D01–D09 sont des axes de contrôle, sans approbations externes obligatoires ; la clôture de MEP-031
reste à proposer distinctement au responsable produit. Les commandes futures sont finalisées avant
leur exécution par leur consommateur, sans dépendance du cahier à tous les outils.
Ni test local, ni CI verte, ni clôture ultérieure du cahier ne constitue une recette MESS ou ne la déclenche.

## Préparer et utiliser le cahier

1. Lire le [protocole commun et les jeux](technical-acceptance-protocol.md), puis la
   [matrice des capacités et décisions](technical-acceptance-dependencies.md).
2. Remplir le dossier P0 pour le candidat réel, réserver un clone par lot mutable et vérifier les
   prérequis du consommateur. Un paramètre manquant ou une commande future empêche l'exécution concernée.
3. Finaliser les procédures conditionnelles depuis les livraisons réelles, sans improviser une installation,
   un outil d'injection, une politique de purge ou un script de restauration pendant la recette.
4. Exécuter nominal et chaque refus séparément ; relever attendu/observé et absence d'effet interdit.
   Une erreur serveur inattendue est un échec, jamais un refus conforme.
5. Produire un PV distinct par variante, avec les preuves protégées et la remise en état vérifiée.
   Les champs du [modèle de PV](technical-acceptance-protocol.md#preuve-et-verdict) restent vierges ici.

## Index et couverture des risques

La nomenclature TEC n'existait pas à la base inspectée ; FON et UX sont conservés.
Les préconditions P0 et la remise en état R0 font partie de chaque fiche, même lorsqu'elles sont référencées.
Chaque fiche contient objectif, contrat, risque, procédure, injection, attente, seuil, refus et preuves.

| Identifiant | Objectif / risque à qualifier | Consommateur du PV |
| --- | --- | --- |
| [TEC-01](technical-acceptance-installation.md#tec-01) | Installation vierge, package et préflight | MEP-032 |
| [TEC-02](technical-acceptance-installation.md#tec-02) | Autonomie runtime, assets et dépendances réseau | MEP-068 |
| [TEC-03](technical-acceptance-security.md#tec-03) | TLS, certificats, flux et proxy de confiance | MEP-034 |
| [TEC-04](technical-acceptance-security.md#tec-04) | Session, cookies, origine et CSRF | MEP-034 |
| [TEC-05](technical-acceptance-security.md#tec-05) | Secrets, ACL et démarrage sûr | MEP-034 |
| [TEC-06](technical-acceptance-access.md#tec-06) | Authentification, privilèges et rôles | MEP-034 |
| [TEC-07](technical-acceptance-access.md#tec-07) | Isolation organisationnelle et références forgées | MEP-034 |
| [TEC-08](technical-acceptance-sqlite.md#tec-08) | Paramètres SQLite, verrous et rollback | MEP-071 |
| [TEC-09](technical-acceptance-sqlite.md#tec-09) | Invariants et provenance sous concurrence | MEP-071 |
| [TEC-10](technical-acceptance-sqlite.md#tec-10) | Charge, stabilité, disponibilité et limites | MEP-071 |
| [TEC-11](technical-acceptance-operations.md#tec-11) | Panne SMTP, reprise et remise incertaine | MEP-034 ; réutilisation MEP-068 |
| [TEC-12](technical-acceptance-operations.md#tec-12) | Services, ordonnanceur, démarrage et arrêt | MEP-068 ; arrêt/restart MEP-071 |
| [TEC-13](technical-acceptance-operations.md#tec-13) | Journaux, conservation, purge et reprise | MEP-034 |
| [TEC-14](technical-acceptance-recovery.md#tec-14) | Sauvegarde cohérente et protection des copies | MEP-072 |
| [TEC-15](technical-acceptance-recovery.md#tec-15) | Restauration, intégrité et perte admissible | MEP-072 |
| [TEC-16](technical-acceptance-recovery.md#tec-16) | Upgrade et retour du couple version/schéma/données | MEP-072 |
| [TEC-17](technical-acceptance-installation.md#tec-17) | Refus de promotion si gate ou preuve invalide | MEP-032 ; contrôle documentaire avant MEP-035 |

## Traçabilité et preuves

La chaîne `Exigence → Contrat → Risque → Scénario → Refus → Preuve attendue → PBI consommateur`
est matérialisée par l'index, les champs des fiches et la
[matrice de traçabilité](technical-acceptance-dependencies.md#traçabilité-et-dépendances-par-scénario).
L'[inventaire de qualification](technical-acceptance-review.md) distingue capacités couvertes en développement,
couvertures partielles et capacités absentes ; aucune de ces preuves n'est un PV cible.
Les [commandes vérifiées](technical-acceptance-protocol.md#commandes-présentes) sont séparées des opérations futures.

À la rédaction du préparatoire, l'investigation CI du **11 novembre 2026** était autonome : origine non conclue, aucun test déclaré flaky,
aucun critère SQLite modifié. Le [rapport publié](ci-incident-20261111/sqlite.md) documente séparément l'incident.
Les contrats MEP-010/039/040 restent les références pour les verdicts SQLite.
Aucune intervention dans son worktree, dans TEAM-003, ni dans les workflows de publication.

## Couverture des critères MEP-031

| Critère | Vérification documentaire et preuve attendue |
| --- | --- |
| CA01 | Index TEC-01–17 : hors ligne 01–02, TLS/CSRF 03–04, secrets 05, droits/cloisonnement 06–07, SQLite/concurrence/charge 08–10, SMTP/services/purge 11–13, sauvegarde/reprise 14–16 ; gate de promotion 17. |
| CA02 | P0, jeux G, R0 et rubriques de chaque fiche ; commandes, étapes, mesures et pièces d'un PV par variante. |
| CA03 | Seuils des fiches ; invariants vérifiés avant/après ; paliers et mesures CHG-REF-01, bornes REP-REF-01. |
| CA04 | Matrice par TEC dans les dépendances et correspondance O01–O08 ci-dessous ; les reprises d'un contrôle renvoient à son scénario de référence. |
| CA05 | 17 verdicts Non exécuté ; préconditions absentes à consigner Bloqué dans le PV de la variante. |
| CR01 | Revue du scénario refusée si attendu, méthode ou pièce ne permet pas de trancher ; règle de verdict du protocole commun. |
| CR02 | TEC-08/09/10 et 14/15/16 : contrôles SQLite, métier, Journal et files ; absence ou incohérence non autorisée = Échoué. |
| CR03 | P0 et PV identifient le banc ; TEC-17 contrôle le candidat exact. Un PV de référence ne qualifie pas le site MESS. |
| CR04 | TEC-03–07 : refus observé sans accès, mutation ou divulgation ; TEC-11/13/14 : preuves expurgées et artefacts protégés. Tout accès indu ou secret exposé = Échoué. |

## Correspondance avec les opérations MEP-022

| Opération canonique | Scénario de référence et réutilisation |
| --- | --- |
| [O01 / O02 / O03](../operations/operations-lifecycle.md) — démarrage, arrêt, supervision | TEC-12 ; TEC-10 réutilise les contrôles et mesures sous charge, TEC-15 au retour de service. |
| [O04](../operations/operations-lifecycle.md#o04--smtp-et-échéances) — SMTP et échéances | TEC-11 ; TEC-12 vérifie l'ordonnancement ; TEC-14–16 reprennent les règles de remise des files. |
| [O05](../operations/operations-lifecycle.md#o05--purge-technique) — purge | TEC-13 ; renvoi à TEC-14/15 pour l'aptitude à restaurer avant destruction. |
| [O06](../operations/operations-lifecycle.md#o06--maintenance) — maintenance | TEC-16 pour l'upgrade et son retour ; TEC-12 pour le cycle hors upgrade, TEC-03/05 pour TLS et secrets. |
| [O07 / O08](../operations/operations-continuity.md) — sauvegarde et reprise | TEC-14 vérifie le lot et TEC-15 exerce sa restauration ; TEC-16 réutilise O08 avec le couple pré-upgrade. |
| [CHG-REF-01](../operations/operations-load-protocol.md) — charge | TEC-10 pour les paliers ; TEC-08 pour les verrous, TEC-09 pour les conflits métier, TEC-14 pour la sauvegarde en écriture. |

## Revue de consolidation et décision

Les dépendances canoniques restent MEP-022 et MEP-039. Les outils propres aux variantes sont des
préconditions d'exécution des scénarios consommateurs.

La revue a repris les 17 fiches, les opérations O01–O08 et les acquis SQLite. La [revue historique](technical-acceptance-review.md)
conserve les preuves du préparatoire. Les écarts corrigés portent sur les paramètres de référence, les frontières
de verdict, les gestes O01–O08 et l'état des outils effectivement documentés. Les fiches TEC-04/07/17
conservent leurs critères existants. Le périmètre de prose laisse les contrats applicatifs, le README public
et le suivi canonique inchangés. Les contrôles de livraison couvrent les règles du dépôt, les liens, les champs obligatoires et les verdicts des 17 fiches.
Les tests applicatifs, les migrations, OpenAPI, les mesures de charge et les exercices de reprise sont hors de
ce contrôle documentaire : le lot ne modifie aucun composant ni parcours exécutable.

### Clôture fonctionnelle approuvée le 2026-11-30

CA01–CA05 et CR01–CR04 sont couverts par le [cahier consolidé](https://github.com/GaranceRichard/assess-teams/commit/b7d08314870d3d090e8aa35820adb2eddc462582) et les [correctifs de revue](https://github.com/GaranceRichard/assess-teams/commit/d9a1993fd8b6100fff7ea5c0c8092ba1e80ee54e). La [CI du SHA final](https://github.com/GaranceRichard/assess-teams/actions/runs/46336740917) est réussie.
Le 30 novembre 2026, le responsable produit d’Assess Teams a confirmé explicitement dans l’échange
sur le mandat que les critères d’acceptation et les cas de refus sont satisfaits. Il a autorisé le
passage de MEP-031 à `Réalisé` avec la date du `2026-11-30`.
La clôture couvre la définition de TEC-01 à TEC-17, tous `Non exécuté`. Les scénarios consommateurs portent le choix du candidat, les outils et habilitations requis ainsi que les PV du site. La recette MESS reste à exécuter.
