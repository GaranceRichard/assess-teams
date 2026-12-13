# MEP-034 — Authentification et isolation

[Protocole et jeux](protocole.md#constituer-les-jeux-fictifs) · [Matrice 06/07](matrice.md#authentification-et-isolation) · [Cahier MEP-031](../technical-acceptance-access.md).

Employer le [client HTTPS en mémoire](transport.md#tec-04--client-https-natif-et-refus-csrf) sur le clone P0. Une console et un `$jar` par acteur. Conserver la session du compte déplacé pour TEC-07. Pour chaque mutation de droit ou de scope utiliser `-Origin $base -Csrf $csrf` de l’acteur en cours. Les accolades des routes désignent les IDs fictifs de G-A/G-S. Pour les requêtes à corps, reprendre le JSON du témoin nominal validé par Swagger. Changer un seul élément par variante. Réserver une copie par scénario d’écriture. Les références Beta sont fournies par les témoins autorisés du clone.

## TEC-06 — Connexion et rôles

1. Vérifier la connexion produit, le formulaire Django `/admin/login/` et les refus sur une copie. Pour chaque variante produit, ouvrir une jar anonyme et obtenir le cookie initial par GET `/api/session/`. Reprendre `POST /api/session/login/` de TEC-04 avec `username` et `password`. Relever 200 pour le compte actif, 401 générique pour erreur, inconnu, inactif ou invité en attente, et 403 pour CSRF. Le formulaire Django exige aussi le statut staff. La restriction s’affiche dans le formulaire avec son statut propre.
2. Exercer l’exception technique `POST /api/users/` en HTTPS dans une console avec jar neuve. L’habilitation Basic et le mot de passe du nouveau compte fictif se saisissent via deux invites. Comparer 401 sans authentification, 403 avec un compte métier et 201 avec Superadmin. Relire l’identité créée et vérifier le rôle demandé, l’absence de rattachement et de privilège Django. Réserver un alias inédit par vrai succès.

```powershell
$actor = Get-Credential -Message 'Acteur Basic fictif du clone P0'
$created = Get-Credential -Message 'Nouvelle identité fictive non réutilisée'
$result = Invoke-RecetteHttp '/api/users/' -Method POST -Basic $actor -Body @{
  username = $created.UserName
  password = $created.GetNetworkCredential().Password
  role = 'Viewer'
}
Remove-Variable actor,created
$result | Select-Object Status,Correlation
```

3. Relever les réglages LOGIN effectifs et les origines vues selon D05. Sur copie dédiée, exercer la limite compte avec un identifiant réservé et la limite origine avec des alias distincts sur un client réservé. Noter le premier échec et le seuil effectif (défauts 5/30/900 s si retenus). Avec CSRF valide, attendre 401 puis 429 avec `Retry-After`. Le bon mot de passe reste refusé dans la fenêtre et la session déjà ouverte reste utilisable. Comparer les bornes d’expiration pour démontrer l’absence de prolongation, puis vérifier 200 après expiration naturelle. Pour CSRF, comparer avec une copie témoin sans cette requête. Le même nombre d’échecs authentifiés précède le seuil. Relever le partage de compteur avec formulaire Django et Basic selon [MEP-001](../../architecture/login-security.md).
4. Parcourir menus puis URL directes de [MEP-037](../../architecture/role-permissions.md#correspondance-navigation-et-actions) dans les quatre profils. Utiliser la matrice API MEP-037 et le tableau ci-dessous pour prouver une action autorisée puis le refus de la même route par le rôle exclu. Garder la note du Coach assigné, sa gestion d’un Viewer local, et Results/Dashboard du Viewer. Vérifier Admin pair et dernier Admin actif. Avec deux Admins, désactiver l’un par un geste autorisé puis tenter la désactivation du dernier via Superadmin. Sur la copie à trois conserver un Admin actif après deux gestes.
5. Reprendre le témoin `POST /api/admin/users/` avec `identifier`, `email`, `role`, et `PUT /api/admin/users/{id}/` avec `identifier`, `email` et, selon le geste, `role` ou `is_active`. Tester séparément les champs non admis MEP-031 (`is_superuser`, `is_staff`, `groups`, `user_permissions`, `role_id`, `organizations)) sur ces fixtures fictives. Vérifier 400, détail du champ et avant/après des champs valides, privilèges, activités et files. Sur copie distincte, changer le rôle d’un Coach fictif en Viewer via Superadmin. Avec son ancienne session, `/api/evaluations/` donne 403 tandis que ses Results autorisés restent accessibles. Recharger ensuite l’interface.

## TEC-07 — Requêtes et invariants de scope

Utiliser d’abord le client du propriétaire (Admin Beta pour établir que l’ID Beta existe), puis le même acteur Alpha pour l’ID local, Beta et absent. Pour la pagination, conserver seulement les liens de l’origine HTTPS P0. Donner à la fonction leur chemin et query sans changer d’acteur.

```powershell
$orgA = [int](Read-Host 'ID de Recette Alpha')
$orgB = [int](Read-Host 'ID de Recette Beta')
$nominal = Invoke-RecetteHttp "/api/admin/organizations/$orgA/teams/?page=1"
$refus = Invoke-RecetteHttp "/api/admin/organizations/$orgB/teams/?page=1"
$nominal,$refus | Select-Object Status,Correlation
```

| Famille | Témoins et paramètres du clone | Oracle |
| --- | --- | --- |
| Identités | `GET /api/admin/users/?search=rec-admin-b&page=1` et recherche locale. Exercer `PUT /api/admin/users/{id}/`, `POST .../{id}/deactivate/` et `reactivate/` | Recherche Beta vide pour Alpha. 404 cible étrangère/absente pour un rôle qui a la capacité et 403 si le rôle est interdit. Admin pair selon MEP-037, dont pair inactif masqué. |
| Organisations et membres | `GET /api/admin/organizations/`, `GET/PUT /api/admin/organizations/{id}/` (PUT avec `name`), `PUT /api/admin/organizations/{id}/members/` (liste complète `user_ids`) | Liste bornée, 404 pour cible étrangère et 400 pour double rattachement ou modification des Admins protégés par un Admin. |
| Équipes | `GET/POST /api/admin/organizations/{id}/teams/` (POST avec `name` et `coach_ids`), `GET/PUT/DELETE /api/admin/teams/{id}/`, collection avec `include_archived=true&page=1`, `GET /api/admin/teams/archived/?page=1` | 404 pour une équipe ou un parent hors scope. La référence Coach Beta en Alpha donne 400. C04 conserve un détail à quatre champs pour le Coach courant affecté, même archivé. TEAM-006 scope avant comptage, Viewer 403. Pour une archive accessible, édition 404 et second DELETE 400. |
| Modèles et questions | `GET /api/admin/evaluations/?organization_id={id}&page=1`, `PUT /api/admin/evaluations/{id}/`, `POST .../{id}/versions/`, `validate/` ou `archive/` selon l’état. Exercer `GET/POST .../{id}/questions/`, `PUT/DELETE /api/admin/questions/{id}/` | Parent et question étrangers 404 et filtre Beta vide si supporté. Comparer relations, versions et snapshots. |
| Planning | `GET /api/admin/planning/?organization_id={id}&page=1`, `POST /api/admin/planning/`, `PUT/DELETE /api/admin/planning/{id}/`. POST avec `organization_id`, `team_id`, `evaluation_id`, `assignee_id`, `mode`, `first_due_date` selon mode | 404 cible ou référence étrangère, une référence par cas. Même le rôle global refuse le couple incohérent. Superadmin peut s’assigner lui-même, un autre est refusé. Exercer `GET /api/admin/planning/suggestions/{id}/` (PLAN-005) avec Alpha/Beta et Coach/Viewer. Vérifier équipes actives et responsable admissible. L’écran multiéquipes utilise les POST unitaires publiés. |
| Passations | `GET /api/evaluations/`, `GET/POST /api/evaluations/{run}/`, `PUT .../responses/{question}/` avec `score`, `POST .../finalize/`, `PUT .../revision/` avec `answers[{question_id,score}]` | Coach non assigné et run Beta ou absent masqués. Le Viewer reçoit 403. Question incompatible 400 sur un run accessible. PASS-003 autorise la lecture après archivage et refuse l’écriture avec 400 `evaluation_archived` avec rôle autrement autorisé. |
| Results | Au préfixe `/api/results/`, GET `organizations/`, `versions/`, `versions/{version}/`, `families/?organization_id={id}`, `families/{famille}/?evaluation_id={version}`, `families/{famille}/criteria/{uuid}/?evaluation_id={version}&team_ids={équipe}` | COMPLETED accessibles. Essayer version, famille, lignée étrangère ou absente, puis répéter `team_ids` avec un mélange local/étranger. Attendre 404 intégral, même pour Superadmin. IDs valides répétés dédupliqués, mal formés 400. Vérifier archives et absence de version de substitution. |
| Pilotage, Dashboard | `GET /api/steering/organizations/`, `GET /api/steering/?organization_id={id}`, `GET /api/dashboard/` et suivre le lien Results/passation dans la même session | Pilotage renvoie 404 pour une sélection étrangère, 403 pour Coach/Viewer et 400 pour un paramètre invalide ou répété. Dashboard borne l’activité et masque ses auteurs au Viewer. Les liens et l’API de destination appliquent leurs droits. |
| Journaux | `GET /api/admin/activity-journal/?organization_id={id}&page=1`, `GET /api/admin/logs/?organization_id={id}&team={équipe}&evaluation={version}&actor={acteur}&page=1` | Un filtre Beta de l’Admin Alpha rend 200 vide. Global Superadmin seul, 403 Coach/Viewer. Contrôler `next/previous`, projections et `organization_origin_id` selon la [fiche journaux](journaux.md). |

### Session ancienne et accès indirects

1. Dans le profil du Coach assigné Alpha, noter détail d’équipe, passation, Results et leurs URL. Faire retirer le Coach d’Alpha puis l’affecter à Beta par le Superadmin via les listes de membres complètes. Garder la session. Relire anciennes URL/API et une passation Beta assignée sur le clone. Refaire sur copie avec Viewer et ses deux COMPLETED. Vérifier anciens accès 404 et nouveau périmètre. L’Admin Alpha relit les anciens objets et vérifie la conservation des IDs et des snapshots historiques ainsi que le masquage des noms et rôles courants étrangers. Un ancien lien d’équipe n’ouvre aucun accès. La référence étrangère du Coach dans un PUT d’équipe donne 400. Un retrait explicite autorisé produit une activité avec sa référence sûre et préserve la confidentialité du nom courant Beta.
2. Préparer un run vierge réassignable séparé pour confronter ancien et nouvel assigné sans reconnexion. Sur une autre copie, retirer seulement l’affectation d’équipe du Coach resté membre A et assigné au run, qui reste accessible. Pour le Coach déplacé, effectuer la [passe échéance](smtp.md#passer-les-commandes-sur-le-package) à date. Vérifier l’absence de nouveau run, d’avance de l’échéance inéligible et de nouveau snapshot Beta, ainsi que le diagnostic prévu. Relire les valeurs historiques.
3. Vérifier les [sorties livrées](../../architecture/indirect-access.md#inventaire-des-sorties-existantes). Vérifier le scope du JSON Results/Dashboard/Pilotage et l’absence de données métier dans le schéma, Swagger, les notices et la démo éventuelle. Les écrans d’administration n’exposent aucun export métier. Vérifier l’accès OS aux reçus de purge, sauvegardes et fichiers de distribution aux emplacements protégés.

Pour R0, restaurer rôles et rattachements par les voies autorisées ou recréer la copie de recette depuis son point. Fermer les sessions et attendre l’expiration naturelle des limites. Comparer objets, M2M, notes, versions, snapshots, Journal d’activité et files. Les Logs de refus et de relecture restent légitimes. Un 403 dû à CSRF ou un filtrage uniquement visuel ne démontrent pas le refus de scope.
