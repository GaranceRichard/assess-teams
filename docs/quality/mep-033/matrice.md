# MEP-033 — Matrice de recette FON-01 à FON-07 et FON-17

[Protocole](protocole.md) · [PV](pv.md) · [Cahier détaillé MEP-030](../functional-acceptance-admin.md) ·
[Jeux G0 à G6](../functional-acceptance-data.md) · [Cahier UX MEP-067](../ux-acceptance.md).

Plan de sélection à reporter au PV. Chaque ligne avec plusieurs acteurs ou variantes se décline en
observations distinctes. Les jeux, réponses et preuves complètent les actions détaillées du cahier.
À la préparation, tous les cas sont **Non exécutés** et l’ouverture est **Bloquée**.

## Accès, identité et préférences

| Cas / acteurs / jeu | Actions et résultats attendus | Preuves et intégrité |
| --- | --- | --- |
| FON-01 nominal · quatre rôles · G0 actif | Ouvrir `/` sans session, puis connecter chaque rôle dans son contexte. Login 200, rôle et identité exacts, Dashboard et raccourcis selon le scope. Recharger et retrouver la session, puis déconnecter. `GET /api/session/` retourne 403 et le shell métier disparaît. | Menu, identité et contexte avant/après, réponse de session expurgée. Viewer limité à Dashboard/Résultats, Coach avec Utilisateurs et Évaluations et un accès aux archives depuis Dashboard, Admin local, Superadmin global sans organisation personnelle. |
| FON-01 refus · G0 et clone du seuil | Inconnu, inactif, en attente et mauvais mot de passe donnent le même 401 sans shell. Viewer accède directement à chaque route `/users`, `/teams`, `/planning`, `/evaluations`, `/steering` et à l’API correspondante. Route refusée et API 403 sans données. Sur clone, atteindre le seuil compte, 429 et `Retry-After` même avec le bon secret durant la restriction. Reconnexion après expiration réelle. | Captures des refus et réponses comparées. Valeurs configurées et chronologie UTC du premier échec, du seuil et de la reprise. Défaut de référence de 5 échecs dans 15 minutes pour le compte. |
| FON-02 nominal · Viewer deux sessions, puis changement personnel des quatre rôles · G0/mail | Demander le reset pour le Viewer actif, recevoir et consommer le lien, se connecter avec le nouveau secret. Demande 202 générique, lien retiré de l’URL visible, aucune connexion automatique, ancien secret inutilisable et sessions antérieures invalidées. Pour chaque rôle, changer le mot de passe via Mon profil. La session courante perdure et une autre session est refusée au prochain contrôle. | Accusés, remise datée, statuts de session et comparaison des ID, rôle, rattachement et résultats. Traces expurgées à la source. |
| FON-02 refus · G0/mail | Adresse absente, même 202 et aucun message correspondant. Réutilisation d’un lien consommé, puis variante de vraie expiration configurée, 400. Mauvais secret actuel, confirmation différente et nouveau secret trop court, 400 pour chaque. | État et accès inchangés à chaque refus. Absence de remise vérifiée dans la boîte et par l’exploitation. Variante d’expiration sans observation réelle consignée Non exécutée conformément au cahier. |
| FON-03 nominal · quatre rôles · G0/G3 | Dashboard avec complétion, dernière révision et attente assignée. Profil avec nom/prénom si disponibles, sinon identifiant. Contexte exact, maximum dix événements, dates et snapshots cohérents. Admin local, Coach sur assignations courantes, Viewer COMPLETED locales sans auteur, Superadmin global contextualisé. Compteur personnel Admin/Coach seulement, sans création d’attente à la lecture. Choisir Bleu, naviguer, recharger, reconnecter et basculer clair/sombre. | Tableau des événements et compteurs attendus/observés par rôle, captures de profil et de palette, préférence restaurée et indépendante du mode. Un autre compte conserve sa palette. |
| FON-03 refus · anonyme, Viewer et session active · G0/G3 | Dashboard anonyme 403. Paramètres étrangers sous Viewer sans données Beta ni auteur. `PATCH /api/session/` avec palette invalide 400, valeur précédente conservée, erreur accessible et aucune annonce de succès. | Corps expurgés et relecture session. Comparer les compteurs, événements et préférences avant/après. |
| FON-04 nominal · Superadmin, Admin et Coach Alpha · G0/G3 | Superadmin invite un Admin sans rattachement. Admin invite un Viewer Alpha et le Viewer active son lien. Compte En attente puis activé avec ID stable et sans session ouverte par l’invitation. Coach consulte et modifie le mail d’un Viewer local, rôle préservé. Admin désactive puis réactive le Coach connecté. Répéter chaque transition à état identique. | Captures et IDs de l’invitation, listes relues et session du Coach refusée 403 après désactivation, nouvelle connexion possible après réactivation. Liens, run complété, notes, auteur et date conservés. Planning ouvert à réaffecter explicitement. Une activité par transition effective. |
| FON-04 refus · Superadmin, Admin Alpha, Coach, Viewer · clone dernier Admin + G0/G3 | Dernier Admin actif désactivé par Superadmin 400. Admin invite un Admin ou modifie un pair 403. Coach invite 403, mutation d’une cible étrangère Beta 404. Viewer lit Utilisateurs 403. Lien d’invitation consommé 400. | Relire identité, rattachement, historique et planning via acteur autorisé. Aucune activité de succès ni intention de notification imputable à un refus. |

Contrats et acquis. [Permissions et navigation](../../architecture/role-permissions.md#correspondance-navigation-et-actions) ·
[Connexion](../../architecture/login-security.md) · [Mots de passe](../../architecture/password-management.md) ·
[Dashboard](../../architecture/dashboard-api.md) · [Lifecycle](../../architecture/user-lifecycle.md) ·
[Inventaire de couverture](../functional-coverage.md).

## Organisations, équipes et archives

| Cas / acteurs / jeu | Actions et résultats attendus | Preuves et intégrité |
| --- | --- | --- |
| FON-05 nominal · Superadmin puis Admin Gamma · G0/G1 | Superadmin crée Gamma (201) avec un Admin actif et un Coach non rattachés. Admin Gamma renomme Gamma, ajoute puis retire un Coach courant. Relire sous Admin et Superadmin. Le retrait révoque le scope au prochain appel de la session existante. | Inventaire des IDs, membres et historiques avant/après. Création et remplacement atomiques, renommage sans changement d’ID, Admins conservés par l’Admin, au moins un Admin actif, appartenance unique, snapshots intacts. |
| FON-05 refus · Superadmin, Admin, Coach, Viewer · G0/G1 | Création par Admin 403. Création sans Admin actif, avec membre déjà rattaché ou Superadmin comme membre 400 pour chaque. Retrait d’un pair Admin par Admin via `PUT .../members/` 400. Renommage de Beta par Admin Alpha 404. API Organisation inaccessible au Coach/Viewer, 403. | Relire organisation, membres, scopes des sessions et Journal. Aucune création ni modification partielle et aucune donnée étrangère révélée. |
| FON-05 suppression · Superadmin et rôles refusés · clones S01–S11 | Appliquer la matrice ORG-004 ci-dessous sur la route de suppression. Recueillir aussi les observations FON-07 de provenance et accès résiduels. | Chaque variante doit établir le résultat et l’état durable. La réponse HTTP seule est insuffisante. |
| FON-06 nominal · Admin Alpha et Superadmin Beta · G0/G1 et résultat de A | Créer Équipe Recette avec deux Coachs courants, renommer, retirer un Coach et relire. Refaire dans Beta, avec un nom autorisé identique à Alpha. Admin archive A (204) et relit l’archive et le résultat COMPLETED. | ID et organisation conservés, affectations exactes, A retirée du suivi actif et du Pilotage, résultat/notes/provenance conservés, une activité `team_archived`. Dashboard Coach limité à ses actifs et accès aux archives distinct. |
| FON-06 refus d’écriture · Admin, Coach, Viewer · G0/G1 | Doublon avec casse/espaces différents, même après archivage, 400. Coach Beta en création Alpha 400. Mutation d’une équipe Beta par Admin Alpha 404. Écriture Coach/Viewer 403. Second DELETE sur archive accessible 400 avec `["Équipe déjà archivée."]`. PUT sur archive 404. DELETE étranger/inexistant 404. | Équipe et affectations relues, pas de succès Journal ou nouveau changement d’état. Un Log HTTP 400 est possible lors de la seconde demande. |
| FON-06 lectures C04 et TEAM-006 · Admin, Superadmin, Coach, Viewer · G0/G1 + archives Alpha/Beta | Vérifier liste active et détail actif/archivé, puis liste `/teams/archived` et détail rechargé. Coach affecté, actif et membre courant obtient uniquement `id`, `name`, `organization_id`, `is_active`. Même liste active avec `include_archived=true`. Admin local et Superadmin global. Archives filtrées avant compte et pagination, état vide explicite, page invalide 400 et page inexistante 404. | Comparer projection, comptes, états, scope et UI. Accès Coach depuis Dashboard sans menu d’administration d’équipes. Contrôler retrait de l’affectation ou de l’appartenance dans une session existante. |
| FON-06 refus de lecture · Coach, Viewer, anonyme · G0/G1 | Coach sur équipe non affectée, étrangère ou absente, même 404, y compris si une passation lui a été assignée sans droit courant. Collection d’organisation étrangère ou inexistante, même 404. Viewer/anonyme 403. Aucune écriture exposée aux Coachs dans les archives. | Réponses et captures expurgées, relecture d’intégrité des objets et absence d’activité métier lors des lectures. |

Pour FON-06, vérifier la collection active `GET /api/admin/organizations/{organization_id}/teams/`,
le détail `GET /api/admin/teams/{team_id}/` et la collection `GET /api/admin/teams/archived/`.
L’écran `/teams/archived` charge de nouveau le détail à la sélection.

Interfaces et acquis. [API Organisation](../../architecture/backend-api.md#création-consultation-renommage-suppression-et-membres-des-organisations) ·
[Contrat Équipes](../../architecture/teams-api.md) · [C04](../../backlog/source/00-arbitrage-c04-equipes-coach.md) ·
[TEAM-005](../../backlog/planning/qualification-team-005/preuves.md) · [TEAM-006](../../architecture/teams-api.md#clôture-fonctionnelle-team-006) ·
[Parcours archives](../../../frontend/e2e/team-archives.spec.ts) · [Parcours Coach](../../../frontend/e2e/coach-team-reads.spec.ts).

## ORG-004 dans FON-05 et FON-07

Le Superadmin confirme le DELETE sur `/api/admin/organizations/{organization_id}/`.
Pour chaque refus métier, attendre HTTP 400 avec `detail` et motif par catégorie autorisée.
Comparer avant/après l’organisation, comptes, M2M membres/Coachs, référentiels, plannings, runs,
snapshots, résultats, notifications et Journal métier. Relever IDs, valeurs, états, dates, liaisons et
provenance. Un Log technique corrélé est compatible avec le refus. Une relecture autorisée et, selon
le graphe, une attestation en lecture seule de l’exploitation couvrent les données invisibles à l’UI.
Pour les écritures concurrentes ou les erreurs injectées, utiliser les preuves existantes et la
qualification correspondante, avec traçabilité au candidat. Aucun forçage d’erreur sur l’instance MESS.

| Cas / règle | Jeu et contrôle | Preuve à rattacher au PV |
| --- | --- | --- |
| S01 / R01, R07 | Organisation créée par le parcours normal avec membres et traces, sans patrimoine protégé. 204 après commit, disparition de la cible et de ses liens courants, identités/rôles et autres liens conservés. Une activité `ORGANIZATION_DELETED`. | Cible, IDs, comptes et rattachements après relecture, activité unique, provenance et état du témoin étranger. |
| S02 / R02 | Équipe active seule, sans évaluation, avec et sans Coachs selon jeu. Suppression refusée, équipe et affectations intactes. | Cible sur dépendance isolée et preuves policy des variantes. |
| S03 / R02 | Équipe archivée, archive seule puis avec COMPLETED. Refus, archive, Coachs et accès historique conservés. | Cible, état archivé et résultat relus. Le cas sans run évite de masquer la protection propre de l’archive. |
| S04 / R02 | Famille sans version, puis versions DRAFT, VALIDATED et ARCHIVED sans run protecteur, questions et repères. Refus et référentiel intact. | Cible sur le référentiel sans run, plus preuves policy par état et par type de dépendance. |
| S05 / R02, R05 | Plans immédiat, fixe, mensuel et trimestriel, avec/sans assigné, plan sans run, puis attente NOT_STARTED. Refus sans suppression, recalcul, annulation, réaffectation ni transition d’intention liée. | Cible sur plan seul et attente. Rattacher variantes policy, dates, états et liaisons, inventaire des intentions et constat SMTP expurgé. |
| S06 / R02 | IN_PROGRESS avec notes partielles, COMPLETED avec révision et snapshots. Refus pour chaque état, données lisibles selon les droits initiaux. | Cible, IDs, notes, sources, dates/auteurs initiaux et révisés, snapshots et résultat autorisé. |
| S07 / R03–R05 | Traces seules et homonyme, renommage avant DELETE. Origine stable et nom au moment du fait conservés malgré FK nulle. Filtre `organization_origin_id` sur les deux collections, seules les traces du bon ID sont restituées au Superadmin. Ancien Admin sans rattachement refusé, puis aucun accès à ces traces depuis une autre organisation. Idem pour autres rôles non habilités. Origine non garantie sur trace encore attachée interdit le DELETE. Notification liée directe ou indirecte bloque quel que soit son état. Une notification seulement personnelle au compte conservé ne bloque pas par elle-même. | Cible pour traces, droits résiduels et refus sur notification liée. Preuves provenance/migration/policy pour homonymes, historique détaché à origine inconnue, provenance invalide et sept états de notification. Rétentions existantes. |
| S08 / droits | Admin, Coach, Viewer et anonyme refusés 403 sur DELETE, sans inventaire. Superadmin et cible inexistante 404. | Cible pour refus métier par rôle et absence d’effet. Rattacher preuves contractuelles sur CSRF et variantes d’isolation détaillées, en interface MEP-034. |
| S09 / R06, R07 | Dépendance unique puis graphe mixte avec archives, versions, attente et run commencé/terminé, traces et intentions. Refus et état métier intégralement identique. | Cible pour motifs et comparaison du graphe. Rattacher preuve automatisée du rollback en cas d’erreur injectée et distinguer le Log HTTP du Journal métier. |
| S10 / R08 | Deux ordres sous concurrence. Dépendance validée puis DELETE refusé, ou DELETE validé puis écriture dépendante refusée. Aucun double succès, orphelin ou perte de dépendance validée. Conserver la provenance du Log chargé avant suppression. | Rattacher preuve transactionnelle SQLite/multiprocessus, création d’équipe/plan, début de passation, workers/traces dans la portée publiée. Référencer MEP-071 et MEP-034 pour leurs contrôles cible. Une contention technique ne vaut jamais succès. |
| S11 / R09 | Lire la confirmation, annuler sans DELETE, puis vérifier attente/double clic et succès seul capable de retirer la cible. Dépendance apparue après ouverture, refus backend compréhensible et organisation conservée. | Cible, dialogue, focus, annulation, réponse et relecture. Joindre compte de requêtes et preuve du texte CA09 sur provenance non garantie, comptes conservés, irréversibilité, dépendances et accès résiduel. |

Sources. [R01–R09](../../backlog/planning/arb-org-005/README.md#règles-exactes-soumises-à-approbation) ·
[Scénarios S01–S11](../../backlog/planning/arb-org-005/scenarios.md) ·
[Correspondance et preuves ORG-004](../../backlog/planning/realisation-org-004/preuves.md#critères-et-scénarios-couverts) ·
[Parcours suppression](../../../frontend/e2e/organization-deletion.spec.ts).

## Journal et Logs

| Cas / acteurs / jeu | Actions et résultats attendus | Preuves et intégrité |
| --- | --- | --- |
| FON-07 nominal · Admin, Superadmin · G6 et traces S01/S07/S09 | Journal d’activité, retrouver création/finalisation/révision par date, acteur et équipe. Logs, combiner organisation, acteur, équipe, évaluation, Du/Au, méthode, niveau, source et statut. Bornes inclusives et tri décroissant, paginer au-delà de 20. Changement d’organisation Superadmin réinitialise utilisateur, équipe et évaluation. Retrouver les événements globaux et les traces d’origine supprimée selon S07. | Captures et corps expurgés, statuts et corrélation pour succès/refus, filtres et pages. Admin limité à Alpha, aucun événement global. Lecture seule côté métier, détail sans corps, cookie, token, secret ni traceback. |
| FON-07 refus · Coach, Viewer, anonyme, Admin Alpha · G6 | Coach, Viewer et anonyme 403 sur chaque collection. Admin Alpha filtre Logs par Beta, 200 et `count=0`. `status_code=999` donne 400. Examiner le 400 du doublon d’équipe séparément du Journal de succès. | Comparer périmètres et intégrité. Aucun objet métier modifié ni faux succès. Log HTTP corrélé permis. |

Observer `GET /api/admin/activity-journal/` et `GET /api/admin/logs/` séparément.
[Contrat Journal/Logs](../../architecture/journals-api.md) ·
[Parcours Journal](../../../frontend/e2e/journals.spec.ts) · [Parcours Logs HTTP](../../../frontend/e2e/http-logs.spec.ts).

## FON-17 — Pilotage, échéances et accès à la source

MEP-033 porte le verdict. Utiliser G5 sur un clone réservé, avec l’organisation Alpha, une équipe Beta,
une équipe archivée avec résultat et la variante v1/v2 sur un autre état isolé.
Consigner D depuis `as_of_date` de la réponse du candidat. Caler les dates lors de la préparation du
clone et vérifier D avant la passe. Si D a changé, reconstituer ou recalculer explicitement l’oracle
à partir des dates et objets persistés avant tout verdict.

| Cas / acteurs | Action et attendu | Preuve et intégrité |
| --- | --- | --- |
| FON-17 nominal · Admin Alpha et Superadmin · G5 | Ouvrir Pilotage. Alpha affiche 3 actives, 2 avec résultat, 1 sans, 1 évaluation en retard. A en retard avec attente à D−1, B à jour, C jamais évaluée avec attente à D. Archive et Beta exclues. Superadmin bascule Alpha → Beta, lignes et compteurs du nouveau périmètre uniquement. | Corps de `GET /api/steering/` expurgé, captures, inventaire des ID, états, `due_date`, `completed_at` et D. Recalculer le minimum pertinent pour la prochaine échéance et la dernière complétion à partir de la date initiale. Les révisions, échéances à D/futures ou non matérialisées ne créent pas de retard. Aucun score individuel ou d’équipe. |
| FON-17 accès source · Admin Alpha et Superadmin · G5 | Suivre « Voir les résultats » pour A. Contrôler organisation/famille/A autorisées dans l’URL et la sélection, puis recharger et rouvrir depuis un autre contexte autorisé. Variante A uniquement v1 et B en v2 de la même famille, message d’absence d’A du radar courant. | URL expurgée, captures de navigation et relecture, IDs de famille/versions/runs. Aucune équipe substituée, version historique forcée ou synthèse de Pilotage recalculée dans Résultats. |
| FON-17 refus · Coach, Viewer, Admin et Superadmin · G5 | Route Pilotage refusée et API 403 au Coach/Viewer. Admin Alpha avec `organization_id` de Beta reçoit 404. Superadmin sans `organization_id` reçoit 400. | Codes et corps expurgés, absence de lignes étrangères. Relecture avant/après par l’exploitant des attentes et échéances persistées pour le nominal et les refus. Le GET ne crée pas d’attente, ne fait pas avancer de calendrier et ne produit aucun succès métier. |

[Cahier FON-17](../functional-acceptance-results.md#fon-17--couverture-échéances-et-drill-down-pilotage) ·
[Jeu et oracles G5](../functional-acceptance-data.md#oracles-de-résultats-et-de-pilotage) ·
[Contrat Pilotage P0](../../architecture/steering-api.md) · [Parcours Steering](../../../frontend/e2e/steering.spec.ts).

## Observations UX applicables

| Références MEP-067 | Application à MEP-033 et preuve |
| --- | --- |
| UX-01, UX-05 | Dashboard, Utilisateurs/dialogue, Organisation/confirmation, Équipes/archives et Journal/Logs. Comparer hiérarchie, styles calculés et densité. En Vert dans les deux thèmes, tailles pertinentes 1280×720, 1920×1080, 1280×480, 390×844, et zoom natif 100–200–100 selon le cahier. Mesurer l’overflow document, atteindre actions, scroll interne et pagination. |
| UX-02, UX-03, UX-04 | Dashboard et dialogue administratif représentatif. Rattacher preuves des dix palettes × deux thèmes et vérifier les observations applicables restantes. Consigner états et contrastes rendus avec seuils MEP-067. FON-03 vérifie la préférence personnelle et les annonces après réponse, y compris l’erreur et le retour à la couleur précédente. |
| UX-06 | Utilisateurs, Organisation/confirmation S11, Apparence et accès archives. Clavier et tactile selon MEP-067, focus initial, visible et contenu dans le dialogue, retour au repère, annulation et actions atteignables sans survol. Séquence courte, dimensions, thème, palette et état. |
| UX-09 | Utilisateurs en chargement, vide et erreur, enveloppe stable et messages explicites. Captures comparables et appui du scénario existant `shell-states`. En FON-17, joindre la preuve UX-09 du lien de Pilotage vers la source autorisée et de sa relecture. Les autres cellules Résultats relèvent de MEP-070. |
| UX-07, UX-08 | Passation et sauvegarde de notes dans MEP-069. Les notes utilisées ici servent aux relectures d’intégrité. |

## Écarts avec le cahier initial

| Point repéré | Décision validée et application |
| --- | --- |
| FON-06 historique refuse toute API Équipes au Coach et décrit TEAM-002/003/005/006 comme partiels ou absents. | Appliquer C04, la liste et le détail livrés, le second refus TEAM-005 et la liste dédiée TEAM-006. Conserver les refus d’écriture et hors scope. Oracle C04 validé le 11 décembre 2026. Le cahier historique est conservé. |
| La suite historique de MEP-030 indique encore ORG-004 Ouvert / N/A. Le détail FON-05, le registre et les preuves établissent sa clôture le 1er décembre avec CA09. | Appliquer l’option A et conserver S01–S11 selon l’arbitrage confirmé le 11 décembre 2026. Distinguer rapports historiques et observations exigées sur le candidat exact. Soumettre tout écart de package, d’interface ou de protection au produit avant le verdict. |
| Périmètres ouverts USER-002/003 et ORG-002, décisions C01/C02/C03. | Exercer la liste et l’édition d’identité livrées, la création/invitation historique et l’Organisation Admin/Superadmin. Le dossier conserve les demandes ouvertes de détail, nom/prénom et projection Organisation Coach pour leurs décisions existantes. |
| FON-17 figure dans le cahier Résultats/Pilotage, qui désigne MEP-033 comme consommateur. | MEP-033 porte son verdict. MEP-070 peut référencer les pièces de ce PV si le candidat, les conditions et les critères couverts concordent. |
| C05 et protections ultérieures PLAN-002/NOTIF-002/PASS-003. Le backlog inclut aussi PLAN-005 livré et TEAM-007/PLAN-003/PLAN-004/PASS-002/NOTIF-003 ouverts. | Pour les témoins d’intégrité, référencer les protections des échéances et remises liées aux équipes archivées (PLAN-002/NOTIF-002), et les protections des notes lorsque la version de référentiel est archivée (PASS-003). Les protections liées à une archive d’équipe et à une version archivée répondent à des contrats distincts. Conserver FON-06 sur l’administration et les relectures existantes. Réactivation, reprise et notification de reprise restent dans leurs contrats propres. Les suites de planification/passation restent aux lots consommateurs F19. |

[Registre fonctionnel](../../backlog/tracking/pbis.md) · [Écarts et décisions en vigueur](../../backlog/source/08-ecarts-et-qualifications.md) ·
[Arbitrage C05](../../backlog/source/00-arbitrage-c05-reactivation-equipes.md) ·
[PLAN-002](../../backlog/planning/arbitrage-c05/qualification-plan-002.md) ·
[NOTIF-002](../../backlog/planning/arbitrage-c05/qualification-notif-002.md) ·
[PASS-003](../../architecture/evaluation-taking-archive.md).
