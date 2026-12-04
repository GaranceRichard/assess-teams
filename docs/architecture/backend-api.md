# API backend et OpenAPI

## Frontière HTTP

Django REST Framework est l'adapter HTTP de référence du backend. Il traduit les requêtes et réponses sans porter de logique métier significative. Le domaine et l'application restent indépendants de HTTP, des serializers et de la génération documentaire.

Les [permissions API restrictives](api-permissions.md) imposent l'authentification par défaut, recensent les exceptions publiques explicites et conservent les permissions métier. La [politique HTTP de production](http-security.md) décrit HTTPS, proxys, cookies, CSRF, cache et refus transversaux avant les vues.

## Contrat permanent

`drf-spectacular` produit le contrat OpenAPI de référence de l'API :

- schéma OpenAPI : `/api/schema/` ;
- Swagger UI : `/api/docs/`.

En production, Swagger charge ses fichiers depuis `/static/swagger-ui/` et utilise le schéma local,
avec le validateur distant désactivé. Les [ressources MEP-058](../operations/frontend-distribution/README.md)
doivent être exposées par le serveur cible ; aucun CDN n'est nécessaire. Le développement conserve son réglage existant.

Tout endpoint backend nouveau ou modifié documente, selon ce qui s'applique :

- la méthode HTTP et le chemin ;
- les paramètres de chemin, de requête et d'en-tête ;
- le corps de requête ;
- le schéma de chaque réponse ;
- les codes HTTP ;
- les erreurs de validation et refus métier ;
- l'authentification et les permissions ;
- des exemples utiles lorsque le contrat le justifie.

Le contrat est versionné avec l'implémentation. Le schéma complet doit rester générable, syntaxiquement valide et cohérent avec le comportement exposé. Une évolution d'API est inachevée si son contrat est absent, invalide ou incohérent.

## Création d'utilisateur — USER-001

`POST /api/users/` accepte un objet JSON contenant exactement `username`, `password` et `role`. `role` vaut
`Admin`, `Coach` ou `Viewer`. Une création réussie retourne `201` avec l'identifiant stable, le nom
d'utilisateur, la fonction unique et l'état actif ; le mot de passe n'est jamais retourné.

L'endpoint accepte l'authentification HTTP Basic et la session Django. Il retourne `401` si l'appelant est
anonyme, mal authentifié ou inactif, `403` si sa fonction ou la fonction demandée est interdite, et `400` si
les données sont invalides ou l'identité existe déjà. Seul un Superadmin Django peut utiliser cet endpoint
pour créer les trois fonctions. L'Admin utilise l'invitation organisationnelle des Coachs et Viewers.

Le Superadmin reste créé par `manage.py createsuperuser`, sans fonction métier. Cet endpoint initial ne crée
ni superuser, ni rattachement organisationnel et n'expose aucune opération de lecture, modification ou
suppression.

Les [transactions métier SQLite](sqlite-transactions.md) protègent les écritures dépendantes et le Journal. Les erreurs internes retournent un JSON `detail` générique en HTTP 500, décrit dans OpenAPI, avec `X-Correlation-ID` ; un BUSY natif utilise « La base est occupée. Veuillez réessayer dans quelques instants. », sans détail technique ni reprise automatique ([MEP-010](../operations/sqlite/contention.md)). Les [notifications fiables — MEP-004](email-notifications.md) sont persistées avec le métier, puis remises après commit : 201/200 confirment le succès métier, indépendamment du statut SMTP suivi par les workers et le Superadmin.

## Session produit et navigation autorisée

`POST /api/session/login/` accepte exactement un `username` et un `password` avec le jeton CSRF initialisé par
`GET /api/session/`. Une identité active et valide
reçoit une session Django et sa représentation produit (`id`, `username`, rôle effectif, indicateur technique
de Superadmin). Un refus retourne `401` sans indiquer lequel des deux identifiants est incorrect. Un
Superadmin est représenté avec le rôle effectif `Admin` sans modifier son identité ni définir un quatrième rôle.
Un jeton CSRF absent ou invalide est refusé avec `403`.

Job 1.1 ajoute les [limites persistées de connexion](login-security.md) partagées avec Basic et Django admin :
5 échecs par identifiant et 30 par origine sur 15 minutes par défaut. Le seuil atteint retourne `429`
avec `detail` générique et `Retry-After` ; l'expiration restaure l'accès. Les rôles et sessions sont conservés.

Les réponses de session contiennent aussi `organization_name` : le nom de l’unique organisation du Coach ou
Viewer ou Admin rattaché, et `null` pour un utilisateur sans rattachement ou un Superadmin. `team_names`
contient, pour un Coach, les noms triés de ses équipes actives dans son organisation actuelle et vaut `[]` pour les autres cas. Le tableau de
bord affiche le contexte de tous les rôles métier et, uniquement pour le Coach, ses équipes affectées.

`GET /api/session/` restitue cette représentation pour une session active et dépose le cookie CSRF nécessaire
aux écritures authentifiées. Une requête anonyme est refusée avec `403`. `POST /api/session/logout/` exige la
session et son jeton CSRF, invalide la session puis retourne `204`; une session ou un jeton absent est refusé
avec `403`.

Menus et accès directs suivent la [matrice MEP-037](role-permissions.md). Équipes reste réservé à l’administration. Le Coach accède aux archives depuis son tableau de bord.
Viewer accède au [dashboard personnel](dashboard-api.md) et aux Résultats.

Le [contrat Results](results-api.md) expose les versions avec complétions et les dernières passations
complétées par équipe, sur une version exacte sélectionnable par famille/organisation (dernière avec résultats par défaut, archives incluses), puis les observations longitudinales d’un critère
par lignée explicite, dans le scope des passations pour Superadmin/Admin/Coach et des COMPLETED
de son organisation pour Viewer, sans agrégation ni droit d’écriture.

Les réponses de session et de connexion exposent aussi `interface_palette`, parmi `green`, `blue`, `pink`,
`red`, `indigo`, `violet`, `orange`, `amber`, `emerald`, `turquoise`, avec défaut `green`. `PATCH /api/session/` accepte uniquement ce champ obligatoire et modifie
l’utilisateur authentifié : `200` avec profil actualisé, `400` pour une valeur ou des champs invalides,
`403` sans session ou CSRF. Le [contrat des palettes personnelles](interface-palettes.md) décrit stockage,
restauration et isolation. Aucun identifiant cible, rôle, organisation ou CSS libre n’est accepté.

## Gestion du mot de passe

Le [contrat de récupération et modification](password-management.md) décrit les POST publics
`/api/password/recovery/` et `/api/password/reset/`, et `/api/session/password/` pour son propre compte.
Les trois exigent CSRF, validateurs Django et limites persistées ; récupération sans énumération,
remise différée, changement conservant la seule session courante et réinitialisation les invalidant toutes.

## Gestion hiérarchique des identités

`GET /api/admin/users/` exige une session active. Le Superadmin consulte la liste complète ; un Admin ou Coach
consulte uniquement les membres de son organisation et reçoit une liste vide sans rattachement. Viewer reçoit `403`.
Chaque résultat expose `organizations`, les rattachements du compte et toujours `[]` pour un Superadmin. Le menu Utilisateurs affiche cette liste à ses visiteurs Admin et Superadmin.
Viewer n’a aucun accès à l’écran Utilisateurs. `POST` sur la collection, puis `PUT` et `DELETE` sur
`/api/admin/users/{user_id}/`, exigent le jeton CSRF et restent interdits au Viewer. Masquer un bouton ne
constitue jamais le contrôle d'accès : [matrice MEP-037](role-permissions.md). POST/PUT refusent les champs
non contractuels (400), sans mutation ni notification. « Identifiant » reste username, distinct du mail.

Le Superadmin invite des Admins, Coachs ou Viewers et administre tous les comptes sauf le sien. L'Admin invite
des Coachs ou Viewers automatiquement rattachés à son organisation, puis modifie, désactive ou réactive
uniquement ces deux fonctions. Le Coach ne crée aucun compte et peut uniquement modifier, désactiver ou réactiver un Viewer de sa propre
organisation, sans changer sa fonction. Une cible hors organisation retourne `404` sans révéler son existence ;
toute autre tentative hors de cette hiérarchie retourne `403`.

Une invitation crée un compte actif portant exactement le rôle Admin, Coach ou Viewer, mais doté d'un mot de
passe inutilisable. Le champ `pending` reste vrai jusqu'à la définition du mot de passe. Le lien signé envoyé
par e-mail appelle `POST /api/invitations/{uid}/{token}/`; un lien invalide, expiré ou déjà consommé retourne
`400`. En cas de changement d'adresse, l'ancienne adresse reçoit une information sans lien et la nouvelle
reçoit un message distinct. La modification et la suppression du compte connecté du Superadmin sont refusées
avec `403`.

Les actions explicites `POST /api/admin/users/{user_id}/deactivate/` et `reactivate/` exigent
session/CSRF, sans corps : 200 identité conservée ; 400 invariant ; 403 droit ; 404 cible/scopes.
DELETE est un alias déprécié de désactivation (204), jamais une suppression physique ; PUT applique
les mêmes invariants. Le [lifecycle et son audit](user-lifecycle.md) précise transactions, dernier Admin
actif, historique, invitations, comptes inactifs administrables et planifications à réaffecter.

## Création, consultation, renommage, suppression et membres des organisations

`GET /api/admin/organizations/` liste les organisations et leurs utilisateurs affectés. `POST` sur la même
collection accepte exactement `name` et `user_ids`. Le nom est obligatoire et la liste contient au moins un
identifiant utilisateur actif existant, dont au moins un Admin métier actif. La création de l’organisation et de tous ses rattachements est atomique.

La lecture exige une session active de Superadmin ou d’Admin ; l'Admin ne reçoit que son organisation. La
création est réservée au Superadmin et retourne `201`. Un Admin, Coach ou Viewer appartient au plus à une
organisation ; une création qui enfreint cette cardinalité retourne `400` sans persistance partielle.
Le Superadmin est global et ne peut jamais être membre : création et remplacement de membres refusent
son identifiant avec `400` et une erreur `user_ids`, sans écriture partielle. Les réponses de membres
excluent les Superadmins ; renommer une organisation ne crée aucun rattachement.

`GET /api/admin/organizations/{organization_id}/` applique le même scope que la collection. `PUT` accepte
exactement `name` et renomme l’organisation sans
modifier son identifiant ni ses membres. Le nom est nettoyé de ses espaces périphériques et reste obligatoire.
Le Superadmin agit sur toute organisation ; un Admin agit uniquement sur une organisation dont il est membre.
Une cible hors périmètre retourne `404`, tandis qu’un rôle non autorisé reçoit `403`.

`DELETE /api/admin/organizations/{organization_id}/` effectue une suppression physique réservée au
Superadmin et retourne `204` après commit. Membres seuls admissibles : les rattachements courants de la
cible disparaissent, les identités et leurs autres liens restent intacts. Admin/Coach/Viewer, anonyme ou
CSRF invalide : `403` ; cible inexistante : `404`. Selon ARB-ORG-005 option A/R01–R09 décidée le 2026-11-14,
toute équipe active/archivée, famille/version/question/repère, planification, run/snapshot ou notification
liée bloque quel que soit son état. Le contrôle couvre aussi les liens indirects ; aucun NOT_STARTED
n’est supprimé automatiquement. Refus `400` avec `{detail: "Suppression refusée : …"}` et catégories,
sans mutation métier ni activité de succès. Un Log technique de refus reste permis. Verrou d’écriture
SQLite avant lecture des invariants et suppression dans la même transaction ; contention selon le
contrat d’erreur existant, jamais faux succès. Les traces seules sont admises si leur origine stable
est garantie ; elles restent consultables par le seul Superadmin après disparition du périmètre,
sous les rétentions existantes. Voir [provenance Journal/Logs](journals-api.md#provenance-organisationnelle--org-004)
et [réalisation/preuves](../backlog/planning/realisation-org-004/README.md).

`PUT /api/admin/organizations/{organization_id}/members/` remplace atomiquement la liste courante des membres.
Le Superadmin peut agir sur toute organisation ; un Admin agit uniquement sur son organisation. La liste doit
contenir au moins une identité et refuse tout membre déjà rattaché ailleurs. Pour un Admin, l'ensemble des Admin
de l'organisation est immuable : tout ajout ou retrait est refusé. Un refus, un utilisateur inconnu ou une organisation
hors périmètre ne modifie aucun rattachement. Un Admin actif doit rester ; les membres inactifs existants
peuvent être conservés mais ne peuvent être nouvellement affectés.

La migration d'invariant s'interrompt en listant les Admins historiquement rattachés à plusieurs organisations.
Elle ne choisit ni ne supprime aucun rattachement. Ces conflits doivent être résolus explicitement avant reprise.

## Gestion des équipes d’une organisation

Le [contrat Équipes](teams-api.md) décrit la liste active, les archives séparées, le détail minimal actif ou archivé et les mutations.
Le Coach actif lit seulement ses affectations courantes dans son organisation selon C04. PUT et DELETE restent réservés à l’administration. Un second DELETE sur une archive accessible renvoie 400.

## Modèles, questions et planification

Le [contrat des évaluations et planifications](evaluations-api.md) décrit les brouillons, la validation,
l’immutabilité, l’archivage logique et les planifications réservées aux versions validées.
Le [contrat de versionnement](evaluation-versioning.md) précise familles, création de versions et migration.

## Passation des évaluations planifiées

Le [contrat de passation](evaluation-taking.md) décrit `/api/evaluations/`, la reprise, les notes, la finalisation, la révision Admin et la mise en lecture seule à l’archivage, avec provenance durable et scopes backend.

## Dashboard personnel

Le [contrat Dashboard](dashboard-api.md) décrit `GET /api/dashboard/` : accueil read-only pour toutes
les sessions actives, provenance EvaluationRun et scopes Results sans données administratives au Viewer.

## Pilotage P0

Le [contrat Steering](steering-api.md) décrit `GET /api/steering/` et sa liste d’organisations dédiée :
Admin/Superadmin uniquement, projection cohérente des actifs, complétions et attentes en retard, sans score.

## Journal d’activité et Logs

Le [contrat des journaux](journals-api.md) décrit les deux collections administratives, leurs filtres distincts, la capture HTTP exhaustive et le contexte sûr des Logs.

Les [collections produit](product-layout.md#collections-et-contrats) acceptent une pagination serveur optionnelle ; OpenAPI décrit page, filtres et variantes de réponse. L’[audit MEP-038](indirect-access.md) vérifie aussi les accès indirects et historiques selon MEP-011/037, sans changement du contrat ni export métier existant.

Les [repères d’appréciation](appreciation-markers.md) complètent les serializers des questions et
les snapshots de passation : liste facultative en écriture, niveaux entiers uniques 0–10, texte non vide,
lecture seule sur les runs. OpenAPI et ses tests couvrent ce contrat et les refus existants.
