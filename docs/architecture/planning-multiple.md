# PLAN-005 — Saisie multiple en planification

## Préparation du changement — PLAN-005

- Périmètre : formulaire de création Planning, lecture des propositions et orchestrations des créations de PLAN-001 depuis React.
- Objectif : partager les paramètres calendaires et le modèle pour plusieurs équipes tout en conservant la validation, les effets et la reprise par équipe.
- Effets attendus : l’Admin confirme les affectations en une fois, reçoit un résultat par équipe et peut reprendre les refus avec les paramètres déjà saisis.
- Risques : fuite inter-organisations à la lecture, confusion entre auteur et responsable prévu, suggestion devenue inadmissible, refus partiel masqué, rejeu d’un succès et saturation en écriture SQLite.
- Vérification : tests API/ORM et OpenAPI des propositions et des refus, React pour la sélection et la reprise, E2E Planning sur vingt équipes et sur une reprise, contrôle ergonomique des thèmes et tailles.
- Fichier : `backend/assessments/adapters/api/schedule_assignees.py`
- Fichier : `backend/assessments/adapters/api/schedule_suggestions.py`
- Fichier : `backend/assessments/adapters/api/schedule_serializers.py`
- Fichier : `backend/config/urls.py`
- Fichier : `backend/tests/test_planning_suggestions.py`
- Fichier : `backend/tests/role_matrix_helpers.py`
- Fichier : `frontend/src/PlanningPage.tsx`
- Fichier : `frontend/src/PlanningForm.tsx`
- Fichier : `frontend/src/PlanningParameters.tsx`
- Fichier : `frontend/src/scheduleParameters.ts`
- Fichier : `frontend/src/PlanningTeamSelection.tsx`
- Fichier : `frontend/src/PlanningAssignee.tsx`
- Fichier : `frontend/src/PlanningBatchDialog.tsx`
- Fichier : `frontend/src/PlanningBatchResults.tsx`
- Fichier : `frontend/src/planningBatch.ts`
- Fichier : `frontend/src/planning.ts`
- Fichier : `frontend/src/planning.css`
- Fichier : `frontend/src/PlanningBatch.test.tsx`
- Fichier : `frontend/src/planningBatch.test.ts`
- Fichier : `frontend/e2e/planning-multiple.spec.ts`
- Fichier : `frontend/e2e/planning-multiple-fixture.ts`

### Contrats et dépendances vérifiés avant réalisation

La lecture des propositions se limite à l’organisation administrable et aux équipes actives. La dernière passation complétée de l’équipe fournit son `EvaluationRun.assignee_id`, le responsable planifié conservé dans le snapshot. L’ordre suit la date de finalisation puis l’identifiant. Si ce responsable est absent ou inadmissible aujourd’hui, la proposition est vide, même si une passation plus ancienne avait un autre responsable. Le filtre commun exige un Admin ou Coach actif rattaché avec une adresse, ou le Superadmin acteur actif avec une adresse.

Le formulaire individuel conserve son envoi direct. La saisie multiple utilise la même organisation et le même modèle validé pour tous les POST unitaires. Les écritures sont séquentielles pour préserver les transactions SQLite et les effets existants. Les refus explicites sont proposés à la reprise, les succès restent acquis. Pour une réponse perdue ou indéterminée, le bilan demande une vérification dans le planning afin d’éviter une seconde création.

Le plan de développement couvre d’abord la lecture API/ORM, la validation PLAN-001 et les composants React. Les dépendances directes sont le périmètre Organisation, l’équipe active, le rôle et l’adresse du responsable, le modèle exact, le snapshot de passation et les notifications et journaux déclenchés par le POST existant. L’intégration vérifie les frontières d’accès, le contrat OpenAPI et les effets unitaires réutilisés. Playwright couvre le parcours individuel, la sélection de vingt équipes, les refus et la reprise dans le vrai planning. Les autres domaines fonctionnels ne sont pas des dépendances de ce changement. Les gates applicables restent déterminés par le diff réel.

## Qualification fonctionnelle locale

| Critère | Verdict | Preuve |
| --- | --- | --- |
| CA01 — Sélection | Conforme | Playwright sélectionne vingt équipes actives. Une équipe archivée présente dans le jeu ne figure pas dans la sélection. |
| CA02 — Paramètres communs | Conforme | Les POST Playwright partagent l’organisation, le modèle, la cadence mensuelle et la date. React vérifie leur conservation à la reprise. |
| CA03 — Responsable pressenti | Conforme | API et Playwright partent d’un modèle historique différent. L’Admin a complété la passation à la place du Coach prévu. Le snapshot du Coach fournit la proposition malgré une modification ultérieure de la planification. |
| CA04 — Affectation rapide | Conforme | Les équipes sans historique et les responsables inactifs, sans adresse, détachés, déclassés ou supprimés produisent une proposition vide. React et Playwright affectent une équipe sans quitter le dialogue. |
| CA05 — Modification | Conforme | Playwright remplace le Coach proposé par l’Admin avant l’envoi. React vérifie les identifiants soumis par équipe. |
| CA06 — Créations individuelles | Conforme | Playwright reçoit vingt réponses 201. L’intégration API/ORM vérifie les échéances, snapshots, intentions de notification et journaux individuels autour d’un vrai refus. |
| CA07 — Succès partiel | Conforme | Le doublon renvoie 400 et son motif est affiché. Les deux autres créations réussissent, dont celle soumise après le refus. |
| CA08 — Reprise sans doublon | Conforme | Après changement du modèle pour l’équipe refusée, la reprise effectue un unique POST supplémentaire et la lecture confirme trois créations distinctes. |
| CA09 — Protections | Conforme | L’API couvre anonymes, Coach, Viewer, isolation Admin, auto-affectation Superadmin, ressources inadmissibles et doublons. Les intégrations réutilisent la protection des archives. |
| CA10 — Parcours individuel | Conforme | Playwright crée, édite puis supprime une planification mensuelle et replanifie un ponctuel complété via le parcours individuel. |
| CA11 — Vingt équipes | Conforme | Un clic de confirmation soumet vingt équipes distinctes et le bilan indique vingt succès. |

Preuves versionnées dans [les tests API](../../backend/tests/test_planning_suggestions.py),
[les tests React](../../frontend/src/PlanningBatch.test.tsx),
[les tests de reprise](../../frontend/src/planningBatch.test.ts) et
[les scénarios Playwright](../../frontend/e2e/planning-multiple.spec.ts).
Exécutions locales du 2026-12-04 : 70 tests backend ciblés et 10 contrôles supplémentaires
d’inventaire, permissions et accès à Swagger, 24 tests React/TypeScript, deux E2E PLAN-005 et
deux E2E individuels. OpenAPI est généré et validé. Le dialogue est vérifié et capturé en jour/nuit
à 1920×1080, 1280×480, 390×844, 320×568 et 568×320, avec accès à l’action de confirmation
et sans débordement horizontal.

### Revue documentaire et livraison

La préparation ci-dessus a précédé la réalisation. Le registre, la synthèse et l’ordonnancement
reflètent le rattachement à FEAT-017. Le README présente le nouveau parcours. Le contrat
[planification et évaluations](evaluations-api.md) et l’[inventaire de couverture](../quality/functional-coverage.md)
référencent les preuves. La revue des règles des agents, de la charte, de la DoD, de la stratégie de
tests et des principes d’architecture confirme leur application. Le diff ne change aucun modèle Django.

Le plan de livraison demande le gate exhaustif en raison des contrats et de l’enregistrement Django de la nouvelle
route. Le [run en échec](https://github.com/GaranceRichard/assess-teams/actions/runs/47073602137)
avait relevé une contention SQLite dans le shard Playwright 5/5 sur `e24cf9d`. Le correctif `1843502`
est intégré à `main`. Avant publication de PLAN-005, la [qualification exhaustive de la base resynchronisée](https://github.com/GaranceRichard/assess-teams/actions/runs/47372006041)
était verte sur `47cdfcd`. La CI indépendante du SHA publié et l’approbation de la clôture fonctionnelle
restent des décisions et preuves distinctes.

## Publication et reprise de la qualification

Le pré-push exhaustif de `65f3725` a passé les contrôles dépôt, backend, frontend et navigateur.
Il a mesuré 97,32 % de couverture backend et exécuté 519 tests frontend, 159 E2E produit et 10 E2E démo.
Le push a intégré la fonctionnalité et le backlog. La [CI du SHA publié](https://github.com/GaranceRichard/assess-teams/actions/runs/47420744876)
a échoué dans le contrôle dépôt sur le test de préparation MEP-060 qui importait Django. Le
[run du commit parent](https://github.com/GaranceRichard/assess-teams/actions/runs/47409389456)
présentait le même échec. La qualification verte de `47cdfcd` était antérieure à cette dernière resynchronisation.

Le premier correctif MEP-060 (`bb864a7`) a rétabli le contrôle dépôt. Son [run](https://github.com/GaranceRichard/assess-teams/actions/runs/47431895666)
a échoué lors de la fusion de couverture backend sur le chemin relatif `installation_plan.py`.
Le diagnostic reproduit localement ces chemins introuvables. Le lancement de la découverte des tests
depuis `backend` a conservé les huit scénarios et la mesure des lignes de `config/installation.py`.
Tous les chemins du rapport ciblé se résolvent après la correction.

Le correctif est intégré dans `6b10399a0aaa86dfdd770dcbb2e2c5508d03547d`, descendant de `65f3725`.
Sa [CI de publication](https://github.com/GaranceRichard/assess-teams/actions/runs/47452372959) est verte.
La [qualification exhaustive du même SHA](https://github.com/GaranceRichard/assess-teams/actions/runs/47452964301)
a également réussi le 2026-12-04, avec la fusion globale des dix partitions backend et les parcours navigateur.
L’attestation GitHub Actions a été vérifiée pour le SHA exact, le run, la portée exhaustive et le succès.
Le verdict d’échec historique de `65f3725` reste attaché à son run.

## Soumission à clôture fonctionnelle

Le dossier sur les critères CA01 à CA11 a été soumis sur les preuves de qualification ci-dessus.
[CI de la soumission documentaire](https://github.com/GaranceRichard/assess-teams/actions/runs/47460929026).

## Clôture fonctionnelle approuvée le 2026-12-05

Le responsable produit approuve la clôture fonctionnelle de PLAN-005 le 2026-12-05,
**sans dérogation**, sur les preuves acquises pour les critères CA01 à CA11.
La date de réalisation retenue est le **2026-12-04**. Le
[registre canonique](../backlog/tracking/pbis.md) enregistre le statut **Réalisé**
et la [synthèse](../backlog/synthese.md) répercute la décision.
