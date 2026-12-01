# ORG-004 — Preuves de réalisation et proposition de clôture

[Préparation et décision](README.md) ; base de travail `c82f4e416a848020c2c6b3996e95772109083eaa`.
Tests sur données fictives et bases locales isolées, jamais sur les données du checkout principal.
La décision A/R01–R09 est rendue ; ce document ne sollicite aucun nouvel arbitrage.

## Critères et scénarios couverts

| Cas / règles | Comportement et assertions | Tests reproductibles versionnés |
| --- | --- | --- |
| S01 / R01 | Organisation admise, suppression physique, comptes/rôles et autres liens intacts ; création réelle avant suppression | [test_organization_delete](../../../../backend/tests/test_organization_delete.py), [provenance](../../../../backend/tests/test_organization_delete_provenance.py), [E2E](../../../../frontend/e2e/organization-deletion.spec.ts) |
| S02 / R02 | Équipe active sans aucune évaluation : 400, identité et M2M inchangés | [policy](../../../../backend/tests/test_organization_delete_policy.py), paramètre active=True |
| S03 / R02 | Archive seule également bloquante ; aucun effet de destruction, de réactivation ou de retrait de Coach | Même test active=False ; E2E archive après premier refus puis répète le refus |
| S04 / R02 | Famille seule et versions DRAFT/VALIDATED/ARCHIVED avec questions/repères préservées | policy : famille vide et chaque état ; snapshot DB complet |
| S05 / R02/R05 | Quatre modes de plans avec/sans assigné, sans run ; NOT_STARTED conservé ; sept états de notification bloquants et liens indirects | policy : modes/assignee/flags, états, organisation NULL avec lien équipe/modèle/plan |
| S06 / R02 | IN_PROGRESS avec notes, COMPLETED avec révision et snapshots ; historique/provenance inchangés, même graphe incohérent indirect | policy : tous états et graphes mixtes ; [isolation historique](../../../../backend/tests/test_isolation_history.py) et tests existants de résultats/archives en campagne complète |
| S07 / R03/R04/R05 | Origine durable entre homonymes, ancien nom non réécrit, Log HTTP après suppression, consultations Superadmin seules et filtres n’élargissant pas le scope | provenance ; [migration](../../../../backend/tests/test_journal_origin_migration.py), [React provenance](../../../../frontend/src/OrganizationTraceProvenance.test.tsx) ; notification personnelle seule admise |
| S08 / droits acquis | Admin/Coach/Viewer/anonyme/CSRF refusés sans effet et sans inventaire ; cible inconnue 404 | [contract](../../../../backend/tests/test_organization_delete_contract.py), test_organization_delete, matrices existantes de rôles et isolation |
| S09 / R06/R07 | Refus par catégorie avant effet ; graphe complet identique ; erreur injectée après DELETE physique annule organisation/M2M/activité | policy et provenance : comparaison métier excluant seulement les Logs techniques, puis inspection séparée du Log de refus |
| S10 / R08 | Deux ordres, vraies écritures concurrentes sur fichier SQLite ; pas de double succès ni d’orphelin ; Log chargé avant suppression garde son origine | [concurrency](../../../../backend/tests/test_organization_delete_concurrency.py), [orchestrateur](../../../../backend/tests/organization_delete_concurrency.py), [processus](../../../../backend/tests/organization_delete_process.py) |
| S11 / R09 | Information sur refus/rétention, annulation sans DELETE, attente/double clic, message backend conservé ; dépendance créée après ouverture | [React confirmation](../../../../frontend/src/OrganizationDelete.test.tsx), E2E réel à 1280×844 et 390×844 |

## Preuves ciblées initiales

- Avant correction : neuf tests rouges reproduisent 204 au lieu du refus pour équipe active/archivée et chacun des sept états de notification ; base inchangée `c82f4e4`.
- Après contrôle serveur : 41 tests ciblés verts (suppression, politique, Journal et Logs), dont les neuf cas précédents.
- Concurrence : 22 cas verts sur fichiers/processus indépendants, configurations development et production, sessions/CSRF réels et barrières autour des écritures SQL ; pas de synchronisation fondée sur un simple délai.
- Frontend ciblé : deux fichiers / sept tests React verts pour confirmation, refus, attente et provenance.
- E2E ciblé : quatre parcours verts avec backend réel, dont création de dépendance pendant confirmation, archivage puis nouveau refus ; relecture après rechargement.
- Migration : organisations homonymes distinctes, données historiques inchangées, lignes détachées à origine NULL ; schéma API/Swagger et rollback vérifiés dans les tests complémentaires.
- Revue visuelle agent des captures générées par l’E2E : textes et boutons lisibles/accessibles à 1280 et 390 px. Ce constat n’est pas une approbation esthétique humaine.

Les sorties temporaires des tests restent locales et ne sont pas publiées comme données produit.
Les tests et cette correspondance sont versionnés ; les résultats de campagne et CI complètent les preuves.

## Limites et conséquences de recette

L’origine des traces déjà détachées n’est pas retrouvée par leur nom : NULL reste une inconnue explicite,
conforme à la décision. Aucun changement de durée ni de mécanisme de rétention/purge.
La contention peut conserver le refus technique existant ; il ne vaut jamais succès. Les tests de
démarrage concurrent vérifient l’absence d’état partiel avant une nouvelle tentative explicite.
Le Log HTTP demeure post-transactionnel : l’activité de suppression atomique atteste le succès métier.
La conservation de l’origine ne donne aucun droit de consultation à l’ancien Admin, même rattaché ailleurs.

MEP-033 reprend les succès/refus et traces ; MEP-034 les droits/isolation et observations d’intégrité,
avec concurrence du candidat selon le périmètre existant MEP-071 ; MEP-035 conserve ses autres exigences.
Aucun PV cible MESS, GO ou clôture automatique d’ORG-004 n’est déduit des tests locaux.


## Non-régression de l’écriture des Logs

La première campagne générale a révélé six assertions TEAM d’intégrité incompatibles avec un UPDATE
organisationnel ajouté à l’écriture de Log. Correction : conserver le seul INSERT normal du Log,
vérifier la FK sous le verrou acquis par cet INSERT et, si le parent a disparu, annuler cette insertion
avant une unique insertion détachée préservant l’origine. Aucun test ni invariant TEAM n’a été assoupli.
Le test OpenAPI Journal a été aligné sur le nouveau filtre d’origine explicitement documenté.
Après correction : 55 tests ciblés verts, incluant les invariants TEAM, la provenance, le contrat Journal,
les erreurs de contrainte étrangères au contexte et les 22 cas concurrents dans les deux configurations.


## Resynchronisation documentaire

Le chantier est resynchronisé sur `264723b76566c478d9c19a31db517df4d24017de` avant sa campagne finale.
Les trois conflits de planification ont été résolus en conservant la refonte MESS de ce commit et
ses conventions, dépendances et autres PBI ; seules les lignes de décision/suivi ORG-004 sont actualisées.
Aucun fichier applicatif n’a changé dans cette intégration amont. Les sorties de couverture de la
campagne interrompue restent des artefacts locaux, retirés avant relance et absents de tout commit.


## Campagne générale finale et revue de livraison

Campagne exécutée le 2026-11-14 par `npm run quality:targeted`, plan exhaustif imposé par la migration
et le contrat API. Résultats contrôlés à la reprise du 2026-11-15 ; les preuves ne périment pas par
leur âge, et leur réutilisation exige toujours les entrées et sélections exactes du dépôt.

| Contrôle | Résultat observé |
| --- | --- |
| Dépôt et préparation | Gates structure, 200 lignes, secrets, préparation propriétaire et suites de l’outillage : zéro échec |
| Backend | 1 604 tests réussis ; couverture globale 97,53 % ; lint/formatage conformes, migrations cohérentes sans changement manquant |
| Frontend | 120 fichiers / 499 tests réussis ; lint, formatage, typage et build conformes |
| Couverture frontend | Instructions 94,97 % ; branches 93,55 % ; fonctions 96,47 % ; lignes 95,81 % ; quatre seuils >= 90 % |
| E2E applicatif | 155 parcours réussis avec backend réel, dont les quatre ORG-004 aux deux formats |
| Démo statique | Build et 10 parcours réussis sans backend |
| Revue documentaire | 319 liens locaux/ancres contrôlés après resynchronisation ; aucun chemin absent ni ancre invalide, fichiers maintenus <= 200 lignes |

Le premier build frontend avait détecté une fixture de test au niveau de Log trop largement typé ;
la fixture est désormais explicitement de type `LogEntry`, sans cast d’assouplissement. Le build et
la campagne frontend complète ci-dessus ont ensuite réussi. Une origine connue reste visible même
si le nom historique est vide ; aucune donnée historique n’est reconstruite pour cet affichage.
Les preuves locales backend/frontend/E2E sont distinctes et contrôlées par le pré-push ; la publication
reste conditionnée au gate bloquant et à la CI indépendante du SHA exact. Le SHA et le lien de CI
sont communiqués dans le rapport de livraison, sans prétendre qu’un rapport local vaut recette MESS.

## Proposition de clôture fonctionnelle — à approuver

Proposition au responsable produit : approuver la conformité d’ORG-004 aux règles R01–R09 et aux
scénarios S01–S11 sur la version livrée, sur la base des tests, des invariants et de la revue ci-dessus.
Aucun écart fonctionnel bloquant n’est identifié. Les origines anciennes déjà détachées restent
inconnues conformément à la décision, les rétentions existantes restent applicables et une contention
technique n’est jamais considérée comme un succès métier. Les recettes cible et le GO MESS restent distincts.

**ORG-004 demeure Ouvert / N/A jusqu’à l’approbation fonctionnelle explicite du responsable produit.**
Ce dossier et sa publication ne modifient pas automatiquement ce statut, sa date ou ceux des recettes.

## Correction résiduelle CA09 — candidat local

Le responsable produit a autorisé la correction de l’information préalable. L’audit initial portait
sur `68655302c2f2bf3bf2980fe31701a81ad7a03088`. Le chantier a démarré sur
`b099b181035c3957c32b01f4fc047ce8b44adc2e`, après la clôture documentaire TEAM-006,
puis a été resynchronisé sur `031a734fa271d2f782131b01b8ab953b01d1d8de`, après celle de MEP-012.
Le contrôle d’impact de `9e71d455937ceed4a540052acaa9cfbfd135d5a3` a réussi les contrôles
documentaires, lint, formatage et typage, 111 tests React, 57 parcours applicatifs et 10 parcours de démo.
[Préparation CA09](README.md#préparation-du-changement--information-préalable-ca09).

| Contrôle | Résultat |
| --- | --- |
| Contre-épreuve React | Avant correction, 1 échec sur la phrase manquante et 4 tests réussis. Après correction, 5 tests réussis, dont le texte visible et la description accessible avant annulation. |
| Restitution du refus | Chromium avec serveur réel reçoit un 400 pour une trace liée sans origine sur SQLite jetable. Le dialogue affiche le détail exact, l’organisation reste visible et les deux seules actions sont Annuler et Supprimer. |
| Lisibilité et interactions | Quatre parcours réussis. Les captures 1280 × 844 et 390 × 844 ont été relues en clair et sombre. Le texte et les actions sont entièrement visibles, avec un contraste du nouveau texte d’au moins 4,5:1. Échap rend le focus au bouton d’ouverture. Vitest couvre l’annulation et le blocage des soumissions multiples. |
| Non-régression | Les parcours rejouent le 204 admissible, la conservation du compte et des traces et le refus pour une équipe apparue pendant la confirmation, active puis archivée. |

### Matrice de l’audit initial

| Critère | Règles et scénarios | Conclusion sur le candidat |
| --- | --- | --- |
| CA01 | R01, R06, R07 · S01 | Conforme, 204 et disparition physique rejoués. Preuve d’activité de succès conservée. |
| CA02 | R06 · S08 | Conforme, preuves des refus de rôle, session et CSRF reconduites. |
| CA03 | R01 · S01, S07 | Conforme, compte conservé en E2E et preuves des autres rattachements reconduites. |
| CA04 | R02, R05, R06 · S02–S07, S09 | Conforme, refus pour équipe active et archivée rejoués. Autres catégories et états couverts par les preuves existantes. |
| CA05 | R03, R05, R07 · S01, S07 | Conforme, origine après suppression relue en E2E. Preuves historiques et de rétention reconduites. |
| CA06 | R04 · S07, S08 | Conforme, preuves des droits résiduels et du filtrage reconduites. |
| CA07 | R06, R07 · S08, S09 | Conforme, aucune activité de succès après refus dans le parcours rejoué. Preuves de rollback reconduites. |
| CA08 | R03, R07, R08 · S10 | Conforme, preuves de concurrence, de contention et de provenance tardive reconduites. |
| CA09 | R06, R09 · S11 | Conforme sur le candidat, condition de provenance annoncée avant envoi et refus réel correctement présenté. |
| CA10 | R03 · S07 | Conforme, preuves de la migration 0011, de l’intégrité et du rollback reconduites. |
| CA11 | R02, R05, R07, R08 · S02–S06, S09, S10 | Conforme pour le modèle actuel. L’exigence de protection des futurs modèles historiques demeure. |
| CA12 | R01–R09 · S01–S11 | Conforme sur le candidat, seul le complément CA09 a nécessité une nouvelle contre-épreuve. |

### Revue documentaire et décision attendue

La préparation dédiée a précédé les modifications des tests et du dialogue. Le dossier ORG-004
porte la preuve du changement, et les règles agents, la charte, la DoD et la stratégie de tests
restent applicables. Le README produit couvre déjà la suppression et ses limites. Les textes
canoniques et les contrats API et Journal continuent de décrire le comportement serveur audité.
Le diff applicatif se limite au dialogue React. Le plan d’impact sélectionne dépôt, statiques
frontend, intégrations React et parcours navigateur, avec backend réel sur base jetable.

Proposition au responsable produit. Valider fonctionnellement l’information et le refus sur le
candidat local. **ORG-004 demeure Ouvert / N/A.** La publication et la clôture attendent chacune
une autorisation explicite. Les qualifications et décisions MESS suivent leur circuit propre.

## Clôture fonctionnelle approuvée le 2026-12-01

Le responsable produit approuve la clôture définitive d’ORG-004 au 2026-12-01 avec le verdict A.
Le [registre canonique](../../tracking/pbis.md) porte le statut Réalisé à cette date. Les critères
CA01–CA12 de la matrice ci-dessus sont satisfaits, avec R01–R09 et S01–S11 inchangés.

- Réalisation initiale `757c1296510ab763e27b3cfce7d5e28bfc0d8db5` et correction/qualification
  `9d8cc6f45a709422a2206fd5322ff320c9a8dbd3`. [CI exhaustive initiale 43759205689](https://github.com/GaranceRichard/assess-teams/actions/runs/43759205689).
- L’audit initial a relevé l’absence d’annonce préalable du refus pour provenance non garantie.
  Le correctif `3b9e1eee2e9d027d6211bc9e01c750cd9366749d` a été approuvé, publié et qualifié.
  [CI 46540694840 du SHA publié](https://github.com/GaranceRichard/assess-teams/actions/runs/46540694840).

Les traces anciennes déjà détachées gardent une origine inconnue. Sous contention prolongée,
l’écriture du Log HTTP après transaction peut être empêchée par le verrou SQLite. Le diagnostic
opérationnel reste corrélé et le refus technique ne produit aucune activité de succès.
Tout futur modèle historique dépendant doit être protégé contre les cascades silencieuses.
Les rétentions existantes et l’arbitrage ARB-ORG-005 restent en vigueur. La qualification MESS
reste liée aux preuves du candidat de recette et à sa décision dédiée.
