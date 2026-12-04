# PASS-003 — Protection des notes à l’archivage

Retour au [contrat de passation](evaluation-taking.md).

## Préparation du changement — PASS-003

- Périmètre : mutations des passations et contrat de lecture de la version exacte, avec actions React et qualification du parcours.
- Objectif : protéger les notes historiques dès que la version utilisée par une passation est archivée.
- Effets attendus : lecture seule pour un modèle archivé, refus explicite des écritures tardives et révision habituelle pour les versions admissibles.
- Risques : un onglet ouvert ou une transaction concurrente peut disposer d’un état périmé ; vérifier aussi les refus par rôle, le snapshot, les résultats et la provenance.
- Vérification : tester d’abord la sauvegarde et la révision API, puis les transactions SQLite, la lecture Results/Dashboard et le contrat OpenAPI, enfin les parcours navigateur d’archivage et de versionnement.
- Fichier : `backend/assessments/application/taking.py`
- Fichier : `backend/assessments/adapters/api/taking_serializers.py`
- Fichier : `backend/assessments/adapters/api/taking_views.py`
- Fichier : `backend/tests/test_evaluation_taking_lifecycle.py`
- Fichier : `backend/tests/test_evaluation_taking_openapi.py`
- Fichier : `backend/tests/test_sqlite_critical_conflicts.py`
- Fichier : `backend/tests/sqlite_critical_cases.py`
- Fichier : `backend/tests/sqlite_critical_process.py`
- Fichier : `frontend/src/evaluationRuns.ts`
- Fichier : `frontend/src/evaluationRunErrors.ts`
- Fichier : `frontend/src/useEvaluationTaking.ts`
- Fichier : `frontend/src/EvaluationTakingDialog.tsx`
- Fichier : `frontend/src/EvaluationTakingPage.tsx`
- Fichier : `frontend/src/EvaluationRunsTable.tsx`
- Fichier : `frontend/src/demo/fixtures.ts`
- Fichier : `frontend/src/test/evaluationRunFixture.ts`
- Fichier : `frontend/e2e/evaluation-taking-archive.spec.ts`
- Fichier : `frontend/e2e/evaluation-versions.spec.ts`
- Fichier : `backend/assessments/application/dashboard.py`
- Fichier : `backend/tests/test_dashboard.py`
- Fichier : `frontend/src/EvaluationTakingArchive.test.tsx`

- Fichier : `backend/tests/test_appreciation_marker_history.py`
- Fichier : `backend/tests/test_evaluation_version_history.py`

La suite complète a révélé que les tests historiques attendaient encore des écritures sur v1
après validation de v2. Leur mise à jour vérifie le refus et le snapshot, et maintient la preuve
de révision avec les repères figés tant que la version du run est admissible.

## Contrat à l’archivage

Le service vérifie le statut de la version référencée dans la transaction de mutation. Toute nouvelle
notation, révision ou première finalisation sur archive est refusée avec HTTP 400 et les champs
`code: evaluation_archived` et `detail`. Un nouveau démarrage est aussi refusé ; une reprise idempotente
d’un run déjà commencé retourne ses données, de même qu’une répétition de sa finalisation déjà acquise.
Sous SQLite, une écriture concurrente devenue impossible annule la transaction via le traitement
existant de la contention. Une nouvelle requête après l’archivage reçoit le refus métier explicite.

Lorsqu’une sauvegarde ou une validation depuis une modale ouverte rencontre un modèle archivé,
la modale affiche le motif du refus, restaure les notes enregistrées et passe en consultation.
Le tableau retire les actions de saisie et de révision après lecture du nouvel état.

## Qualification locale

| Critère | Preuve |
| --- | --- |
| CA01 | L’API conserve scores, réponses absentes, snapshot, provenance de complétion et dernière révision après archivage explicite. |
| CA02 | Le détail et la liste renvoient l’état archivé. Playwright vérifie les actions retirées et le curseur en lecture seule, en saisie comme en révision. |
| CA03 | L’API refuse l’écriture de note pour Coach, Admin et Superadmin, la révision pour Admin et Superadmin, et maintient le refus d’accès Viewer. Le Journal et les notes enregistrées sont préservés. |
| CA04 | Deux onglets Playwright vérifient le refus explicite et le rétablissement de la note confirmée. React couvre le repli si le rechargement échoue. Quatre scénarios SQLite multiprocessus couvrent les deux ordres d’écriture en développement et production. |
| CA05 | Les résultats radar et longitudinaux sur une version archivée et l’activité historique du Dashboard restent accessibles dans leur périmètre. Le compteur des passations réalisables exclut désormais les brouillons archivés. |
| CA06 | Le parcours PASS-001 conserve saisie, complétion et révision. Après archivage automatique de v1, la saisie et la révision de v2 restent possibles et la note de v1 reste intacte. |

Les validations ciblées ont donné 67 tests API et d’intégration, quatre scénarios SQLite,
32 tests React et 12 parcours navigateur réussis, dont le parcours de versionnement revérifié
avec une révision sur v2. Les 13 tests des snapshots historiques, des refus et de la
connexion SQLite ont été revérifiés après resynchronisation. Le plan obligatoire s’étend aux gates dépôt, backend, frontend et E2E
en raison des transactions SQLite, du contrat et de leurs consommateurs. Le changement ne touche
aucun modèle Django et ne nécessite aucune migration.

La préparation a été inscrite avant modification des fichiers techniques. La revue a couvert le
README, les règles des agents, la charte, la DoD et la stratégie de tests, puis les contrats de
passation, de cycle de vie, de versionnement et du Dashboard. Le README reflète la consultation
des notes archivées. Les critères de versionnement de la recette reflètent le nouvel usage ; ses
verdicts MESS historiques restent associés à leurs preuves d’origine.

## Proposition de clôture fonctionnelle

Soumettre les six critères au responsable produit après confirmation du pré-push et de la CI
indépendante du SHA publié. La clôture fonctionnelle et la date de réalisation attendent sa décision.
