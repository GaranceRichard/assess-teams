# Contrat API des équipes

Ces routes exigent une session active (`cookieAuth`). Le Superadmin Django agit dans toute
organisation et l’Admin uniquement dans son organisation. [C04 du 2026-11-12](../backlog/source/00-arbitrage-c04-equipes-coach.md)
autorise le Coach actif à lire uniquement ses équipes actuellement affectées dans son organisation
actuelle. Appartenance et affectation sont revérifiées à chaque requête. Un ancien lien, une ancienne
appartenance ou une assignation de passation ne donne aucun droit de lecture d’équipe.
Viewer reste refusé (403) ; ses consultations existantes dans Results sont conservées.

`CanReadTeams` s’applique aux lectures seulement, combinée avec la permission existante pour
les Admins. `CanManageOrganizations` reste inchangée : aucune mutation ni consultation
organisationnelle Coach supplémentaire. Les menus et écrans administratifs restent inchangés.

## Consultation minimale — TEAM-003

`GET /api/admin/teams/{team_id}/` consulte une seule équipe active ou archivée, sans body.
Le paramètre de chemin `team_id` est un entier obligatoire ; aucun filtre d’état n’est nécessaire.
La réponse `200` est exclusivement :

```json
{"id": 42, "name": "Alpha", "organization_id": 7, "is_active": true}
```

Les quatre champs sont obligatoires et en lecture seule : deux entiers, une chaîne, un booléen.
`is_active=false` distingue une archive ; le Coach y accède tant que son affectation courante
et son appartenance sont conservées. Aucun Coach, membre, historique, modèle ou contenu
d’organisation n’est exposé.

| Condition | Réponse |
| --- | --- |
| Superadmin/Admin autorisé ou Coach actif actuellement affecté et membre courant | 200 JSON minimal, actif ou archivé. |
| Équipe inexistante, étrangère ou non affectée au Coach | Même 404 JSON : `{"detail":"Équipe introuvable."}`. |
| Viewer, session absente ou compte inactif | 403 JSON avec `detail`, avant recherche d’équipe. |
| ID 0, inexistant ou entier hors plage de stockage | 404 JSON sans erreur serveur. |
| ID absent, texte, négatif ou décimal | 404 du routeur, éventuellement non JSON ; aucune donnée d’équipe. |
| Erreur interne | 500 sûr du gestionnaire partagé, sans traceback ni donnée métier. |

`readable_teams` filtre organisation et affectation avant recherche par identifiant dans `readable_team`.
La lecture ne sauvegarde aucune donnée métier et ne crée aucune `ActivityEntry`.
Le [middleware HTTP](journals-api.md) conserve un seul Log technique avec contexte autorisé.
Un refus ne charge aucun contexte de l’équipe inaccessible.

## Liste active — TEAM-002

`GET /api/admin/organizations/{organization_id}/teams/` liste les actifs accessibles une seule fois.
Coach : mêmes quatre champs minimaux, uniquement ses affectations courantes dans son organisation.
Superadmin/Admin : projection existante enrichie de `coaches`, membres courants de l’organisation.
Une collection hors organisation et une organisation inexistante donnent le même 404 sans divulgation.
Sans équipe accessible : `[]`, ou `count=0` et `results=[]` si `page=1` est demandé.
Le contexte Coach existant du Dashboard présente explicitement l’absence d’équipe active affectée.

`include_archived=true` conserve le filtre Admin/Superadmin des sélecteurs Logs. Pour le Coach,
la liste reste limitée aux **actifs**, même avec ce paramètre.
Valeur invalide : 400. La pagination optionnelle conserve le filtrage avant comptage et sélection.
OpenAPI décrit les deux projections et leurs variantes liste simple/enveloppe paginée.
Aucune nouvelle lecture d’organisation n’est ouverte : C03 reste distinct.

## Liste des archives — TEAM-006

`GET /api/admin/teams/archived/` retourne la projection TEAM-003 avec `is_active=false`.
L’autorisation et le filtre archive s’appliquent avant comptage et pagination.
Le Superadmin consulte toutes les organisations, l’Admin son organisation, le Coach ses affectations
courantes dans son organisation. Sans session active ou pour Viewer, la réponse est 403 avec `detail`.
Sans archive accessible, la réponse est `[]` ou une page 1 vide. `page` doit être un entier positif
(400 avec `page` en cas d’erreur) et une page inexistante renvoie 404 avec `detail`.

La page `/teams/archived` affiche les archives séparément, avec le numéro de l’équipe,
son nom, son état et le numéro de l’organisation. La sélection recharge le détail TEAM-003,
qui revérifie les droits courants. Équipes et le tableau de bord Coach donnent accès à cette page.

## Création, modification et archivage préservés

Ces écritures restent réservées aux Admins/Superadmins via `CanManageOrganizations`.
`POST` sur la collection accepte `name` et `coach_ids`, rattache l’équipe à cette organisation
et peut lui affecter plusieurs Coachs. Le nom nettoyé est obligatoire et unique sans tenir compte
de la casse dans l’organisation, archives comprises ; une autre organisation peut réutiliser ce nom.
Chaque Coach doit être membre courant ; seul un inactif local déjà affecté peut être conservé.

## Modification et archivage — TEAM-005

`PUT /api/admin/teams/{team_id}/` remplace nom et Coachs sans changer l'organisation.
Il conserve `manageable_team`, limité aux actifs : archive, absence et hors périmètre donnent `404`.
Un GET d'archive réussi n'autorise aucune mutation de cette archive.

`DELETE` archive une équipe active et retourne `204` sans corps ; elle disparaît de la liste active
sans suppression physique ni modification de son identité, ses liens et ses données historiques.
Une seule activité métier `team_archived` est créée avec la transition.
Le contrat TEAM-005 approuvé le 2026-11-12 refuse explicitement une archive accessible :

| Condition DELETE | Réponse | Effet et journalisation |
| --- | --- | --- |
| Équipe active accessible, Admin/Superadmin | 204 sans corps | is_active=false ; une activité d'archivage et un Log HTTP. |
| Équipe déjà archivée accessible, Admin/Superadmin | 400 : `["Équipe déjà archivée."]` | Aucune sauvegarde métier ni activité ; un Log HTTP 400 avec contexte autorisé. |
| Équipe inexistante ou hors organisation, active ou archivée | Même 404 : `{"detail":"No Team matches the given query."}` | Aucun effet métier ni contexte d'équipe étrangère. |
| Coach/Viewer, session absente/inactive ou CSRF invalide | 403 existant | Refus avant recherche, aucun effet métier. |

Le DELETE conserve d’abord `manageable_team` pour les actifs. Après son 404, le helper dédié
`archivable_team` filtre à nouveau l’organisation avant recherche par ID et avant contrôle d’état.
Il ne modifie ni `readable_team` ni `manageable_team` ; les erreurs DELETE 404 existantes sont conservées.
Le refus 400 utilise `ValidationError`, comme les autres invariants de lifecycle backend.
Aucun verrou ou mécanisme de concurrence nouveau, modèle, migration ou capacité annexe n'est introduit.
Le contrat de réactivation relève de TEAM-007.

## Validation

`test_team_detail`, `test_team_detail_integrity` et `test_team_detail_openapi` couvrent projection,
deux états, rôles, ID, isolation, session après retrait, données historiques et capture HTTP unique.
`test_teams`, `test_log_team_options`, `test_http_logs` et `test_openapi` protègent les acquis.
Le parcours Playwright `teams.spec.ts` relit l’équipe active puis archivée ; les lectures Coach suivent désormais C04.
Schéma strictement généré/validé, `/api/schema/` et `/api/docs/` restent contrôlés.
[Preuves et limites du découpage](../backlog/planning/qualification-team-003/preuves.md).

`test_team_archive` vérifie transition unique, snapshots ORM historiques, activité unique,
absence d'écriture métier au second DELETE, scopes, rôles, sessions, CSRF et ID absents/hors plage.
`test_team_archive_openapi` protège le 400 et son schéma liste de chaînes avec exemple exact.
Le parcours `teams.spec.ts` couvre archivage→relecture→second refus→relecture inchangée.
[Qualification et preuves TEAM-005](../backlog/planning/qualification-team-005/preuves.md).

`test_coach_team_reads` vérifie actifs/archives, projections, vrais refus, anciens liens,
assignations de passation, sessions après retrait/désactivation et mutations toujours interdites.
`test_team_detail_integrity` compare données métier et liens avant/après lecture, y compris Coach.
`test_team_detail_openapi` couvre détail et projections de collection. Les tests équipes, rôles,
isolation, Logs et Swagger protègent les acquis. `coach-team-reads.spec.ts` vérifie la session réelle,
les GET, les refus, les retraits courants et l’état vide ; la navigation Admin reste protégée.
[Qualification et soumissions séparées des clôtures](../quality/c04/README.md).

## Préparation du changement — application de C04 aux lectures

- Périmètre : limiter les lectures TEAM-002 et TEAM-003 aux affectations courantes du Coach actif dans son organisation, sans nouvelle mutation ni écran administratif.
- Objectif : appliquer la décision produit du 12 novembre après le GET Admin déjà livré, en supprimant le refus de rôle global pour ces seules lectures autorisées.
- Effets attendus : une liste active minimale, un détail actif ou archivé à quatre champs, un état vide explicite et des refus identiques sans divulgation hors périmètre.
- Risques : préserver les mutations Admin et Superadmin, les droits Viewer dans Results, le filtre Logs, les sessions après retrait et la séparation entre équipe et passation.
- Vérification : confronter API et base de données, contrats OpenAPI, vrais refus, absence de mutation métier, tests React et parcours navigateur puis gates complets et CI du SHA publié.
- Fichier : `backend/teams/adapters/api/permissions.py`
- Fichier : `backend/teams/adapters/api/schema.py`
- Fichier : `backend/teams/adapters/api/scope.py`
- Fichier : `backend/teams/adapters/api/views.py`
- Fichier : `backend/tests/role_matrix_helpers.py`
- Fichier : `backend/tests/test_coach_team_list.py`
- Fichier : `backend/tests/test_coach_team_reads.py`
- Fichier : `backend/tests/test_collection_pagination.py`
- Fichier : `backend/tests/test_isolation_reads.py`
- Fichier : `backend/tests/test_team_detail.py`
- Fichier : `backend/tests/test_team_detail_integrity.py`
- Fichier : `backend/tests/test_team_detail_openapi.py`
- Fichier : `backend/tests/test_teams.py`
- Fichier : `frontend/e2e/coach-team-reads.spec.ts`
- Fichier : `frontend/e2e/teams.spec.ts`
- Fichier : `frontend/src/DashboardPage.test.tsx`
- Fichier : `frontend/src/DashboardPage.tsx`

Cette section normalise le 2026-11-13 la préparation existante lors de l’adoption de la
nouvelle politique documentaire. La décision C04 et l’annonce README ont été rédigées
avant le développement selon la règle alors applicable ; les scénarios API ont ensuite
échoué avant adaptation. La forme actuelle du bloc et son inventaire explicite sont
postérieurs au développement : ils ne sont pas présentés comme une preuve d’antériorité
de ce format. La resynchronisation ne modifie aucun fichier applicatif C04.

La revue de contenu est consignée dans le [dossier de qualification](../quality/c04/README.md).

## Ajustement préparé après intégration TEAM-005

La resynchronisation avec le refus explicite d’archivage publié fait dépasser la limite
de 200 lignes au module des vues. Avant cet ajustement technique, le choix est de déplacer
uniquement l’annotation OpenAPI du GET détail vers `backend/teams/adapters/api/schema.py`,
déjà propriétaire de l’union de liste ; `backend/teams/adapters/api/views.py` garde le handler.
Aucun traitement d’archivage, scope de mutation, champ ou statut n’est modifié par ce déplacement.
Les contrats GET et DELETE, refus Coach, intégrité, schéma strict et parcours équipes seront
rejoués avant le pré-push applicable au candidat final. Cette préparation précède ce déplacement.

## Préparation du changement — TEAM-006

- Périmètre : ajouter une collection en lecture seule et une page dédiée aux archives, liées depuis Équipes pour l’administration et depuis le tableau de bord pour les Coachs.
- Objectif : retrouver les équipes sorties du suivi actif et ouvrir leur détail autorisé à partir d’une liste distincte.
- Effets attendus : retourner une projection minimale paginable des archives autorisées, avec un état vide explicite et une relecture du détail TEAM-003 à la sélection.
- Risques : préserver le scope courant de C04, le refus Viewer, les lectures Results, la liste active, le filtre Logs et les écritures TEAM-005.
- Vérification : contrôler la requête Django sur données réelles, les permissions et le schéma, puis tester le rendu React et le parcours authentifié archivage, liste et détail. Rejouer les parcours C04, Logs et Results concernés. Aucun modèle, transaction ou migration spécifique au lot.
- Fichier : `backend/config/urls.py`
- Fichier : `backend/teams/adapters/api/archive_list.py`
- Fichier : `backend/tests/test_team_archive_list.py`
- Fichier : `backend/tests/test_team_archive_list_openapi.py`
- Fichier : `backend/tests/role_matrix_helpers.py`
- Fichier : `frontend/src/DashboardPage.tsx`
- Fichier : `frontend/src/ProductShell.tsx`
- Fichier : `frontend/src/TeamPage.tsx`
- Fichier : `frontend/src/navigation.ts`
- Fichier : `frontend/src/teams.ts`
- Fichier : `frontend/src/TeamArchivesPage.tsx`
- Fichier : `frontend/src/TeamArchivesPage.test.tsx`
- Fichier : `frontend/src/ProductShellRolePermissions.test.tsx`
- Fichier : `frontend/e2e/teams.spec.ts`
- Fichier : `frontend/e2e/coach-team-reads.spec.ts`
- Fichier : `frontend/e2e/team-archives.spec.ts`

Revue avant publication. Préparation écrite avant le code, puis étendue aux matrices de tests de navigation et de permissions avant leur adaptation. Le README expose cette capacité et les contrats Équipes, API backend et permissions décrivent ses droits. Les règles agents, la charte, la DoD, la stratégie de tests et les fondamentaux ont été relus. C04 et les preuves historiques sont conservés. Les tests ciblés valident la projection, les refus, la transition TEAM-005, l’absence d’écriture métier en lecture, le filtre Logs et les parcours navigateur. Le plan de publication exige dépôt, backend, frontend et E2E. L’approbation fonctionnelle reste réservée au responsable produit.

## Clôture fonctionnelle TEAM-006

<a id="proposition-de-clôture-team-006"></a>Le [SHA publié `8520e98`](https://github.com/GaranceRichard/assess-teams/commit/8520e986c747ceb2d8db7b9b6b3f66a1602dfdf5) et sa [CI complète, impact gate compris](https://github.com/GaranceRichard/assess-teams/actions/runs/46343378830) qualifient la liste dédiée aux Superadmins, Admins et Coachs selon C04. `test_team_archive_list` vérifie le scope, l’exclusion des actifs et les refus Viewer, anonyme et hors périmètre. `test_team_archive_list_openapi` vérifie le contrat. `TeamArchivesPage.test.tsx` couvre le rendu et l’état vide. `team-archives.spec.ts`, `teams.spec.ts` et `coach-team-reads.spec.ts` couvrent les lectures autorisées et le parcours archivage → archives → détail.
Le responsable produit a approuvé la clôture le **2026-11-30**. L’audit sur [`507c7e0`](https://github.com/GaranceRichard/assess-teams/commit/507c7e0bcec95e260568bcd86cc237c8d6dd39b3) a confirmé CA01–CA09, le respect intégral de C04 et l’absence d’écart résiduel. La validité des acquis est confirmée sur [`68655302`](https://github.com/GaranceRichard/assess-teams/commit/68655302c2f2bf3bf2980fe31701a81ad7a03088). La clôture couvre la lecture dédiée et le maintien du filtre Logs. La réactivation relève de TEAM-007 et C05.
