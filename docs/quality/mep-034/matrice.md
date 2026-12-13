# MEP-034 — Matrice de recette préparée

État initial de chaque ligne **Non exécuté**. Les réserves de moyens TLS/proxy, SMTP et purge figurent dans le [protocole](protocole.md#moyens-et-décision-produit). Ouvrir [P0](protocole.md) et renseigner une [fiche PV](pv.md) pour chaque cas séparé, y compris les listes de variantes au sein d’une ligne. Témoin nominal sur le même jeu et la même frontière avant le refus. Une preuve acquise peut couvrir les invariants validés sur dépôt. L’observation ciblée de la frontière sur le candidat reste requise.

## Transport, session et démarrage

[Fiche opératoire](transport.md) · [TEC-03/04/05](../technical-acceptance-security.md).

| Variante | Jeu et action | Attendu, preuve et refus |
| --- | --- | --- |
| 03.1 | G-A, navigateur neuf, HTTPS nominal hors ligne. Vérifier DNS, SAN, chaîne, dates, magasin, politique TLS, HSTS et cache API | Chaîne reconnue, HTTPS atteint la santé et la session. HSTS 31536000 s, API `private, no-store`. Certificat public, paramètres et trace de flux expurgée. |
| 03.2 | Trois profils avec racine non reconnue, chaîne expirée ou nom différent | Refus du client avant session, chacun à sa cause. Refaire le contrôle de chaîne après rétablissement. |
| 03.3 | GET HTTP sans credentials, puis POST HTTP sans credentials. Tester un Host invalide sur le banc | À la frontière HTTP applicative, GET 301 vers l’origine exacte, POST et Host invalide 400 et aucune mutation/session. Relever frontal et application séparément. |
| 03.4 | Exercer le pair non approuvé, le frontal normal avec en-têtes client et le pair approuvé avec les variantes de protocole décrites dans la fiche | Depuis le réseau client, backend inaccessible. Frontal écrase le protocole client. À la frontière applicative, pair non approuvé avec indicateur de protocole ou valeur non admissible donnent 400. Un pair approuvé sans protocole sur HTTP reçoit 400 pour protocole manquant, y compris en lecture. Avec le protocole HTTP valide, GET 301 et écriture 400 à la frontière Django. La disposition du frontal et de Waitress doit être prouvée. Un 500, une boucle ou une origine détournée fait échouer la variante. |
| 03.5 | Renouvellement et révocation PKI approuvés, exercice des flux D03–D05 | Mesurer arrêt/retour HTTPS et confiance après remplacement, validation selon la politique hors ligne et refus de l’ancien certificat révoqué si la politique l’impose. Variante bloquée si procédure ou preuve de révocation manque. |
| 04.1 | GET session, login, changement palette et logout, avec profil anonyme puis Admin G-A | GET anonyme 403 initialise CSRF, login 200 et jeton renouvelé, PATCH 200 et palette relue, logout 204 puis GET 403. Attributs conformes au contrat, cache API interdit. |
| 04.2 | PATCH de la même palette alternative sans jeton, jeton malformé, jeton valide et origine étrangère, sans Origin avec Referer sûr ou étranger | Referer HTTPS autorisé avec jeton valide accepté. Autres variantes 403 CSRF. Après chaque 403, session active et palette identique. |
| 05.1 | G-A, ACL sous identités effectives, remises et traces examinées, `check --deploy` et services nominaux | Références privées, accès autorisés seulement, implantation sans secrets. Seuls W005/W021 admissibles. |
| 05.2 | Une variante pour chaque cause, parmi référence privée absente, fichier absent ou faible, origine HTTP, proxy /0, TLS SMTP double, activité finie et source concurrente | Premier contrôle effectif explicite, non nul. Nom du paramètre et correction sans valeur. Vérifier API/les trois passes sur la même configuration, zéro nouveau port/processus actif ni effet base/SMTP. |
| 05.3 | Rotation coordonnée de la clé du clone | Anciennes sessions et liens invalides, nouvelle connexion valide et historique conservé, aucun fallback. Durée de l’intervention et retour O01 tracés. |

## Authentification et isolation

[Fiche opératoire](acces.md) · [TEC-06/07](../technical-acceptance-access.md).

| Variante | Jeu et action | Attendu, preuve et refus |
| --- | --- | --- |
| 06.1 | G-A, login produit (actif, invalide, inactif, invité, inconnu), connexion Django, création technique Basic | Contrats propres cumulés avec CSRF/session applicables. Vérifier la non-énumération du login, la distinction d’un invité en attente et l’accès aux seules surfaces permises. |
| 06.2 | Tester la restriction du compte et de l’origine aux réglages effectifs avec des identités distinctes. Comparer CSRF absent et bon mot de passe dans puis après la fenêtre | 401 générique puis 429 et `Retry-After` sans prolongation. CSRF absent 403 hors compteur. Mesurer expiration et récupération. |
| 06.3 | Contrôler menus, accès direct et API MEP-037 par rôle. Inviter et éditer avec un champ hors contrat par cas. Changer le rôle en gardant son ancienne session | 403 pour capacité interdite, 400 pour chaque champ interdit et atomicité. Droits API réévalués immédiatement. Aucun compte, privilège, activité de succès ou intention en plus. |
| 07.1 | Collections, recherche, pagination, lectures directes, mutations et références liées des familles MEP-011 avec G-A/G-S | Positif local, témoin Beta autorisé, puis Beta et inexistant avec le même acteur Alpha. 403/404/400/200 vide selon route. Comparer objets, M2M, versions, notes et intentions. |
| 07.2 | Liens Pilotage/Dashboard, version radar/famille/lignée/équipes, `next/previous`, journaux et filtres | IDs étrangers, inexistant et sélection mixte. Périmètre avant compte et pagination, aucun résultat partiel pour sélection mixte, même global. Les projections et champs masqués restent conformes. |
| 07.3 | Déplacer Coach puis Viewer Alpha → Beta sur deux copies et garder les sessions d’origine. Retirer une ancienne affectation explicitement et faire passer une échéance du Coach devenu étranger | Ancien accès refusé et nouveau permis selon rôle. Anciens liens/snapshots invariants, identité courante masquée. Aucune nouvelle passation/avance avec assigné inéligible, aucun nouveau snapshot étranger. |
| 07.4 | TEAM-006, PASS-003, PLAN-005 et ORG-004 selon la fiche | Archive filtrée avant pagination, mutations d’archive refusées et suggestions scopées. Origine des journaux conservée avec accès adéquat. |
| 07.5 | Examiner le JSON scopé, le schéma et Swagger, les notices accessibles, l’administration et les artefacts d’exploitation | Aucune sortie métier ajoutée. Les preuves de reçus, sauvegardes et remises sont sous droits OS dédiés. Le schéma et les notices sont dépourvus d’enregistrements métier. |

## SMTP et journaux

[Fiche SMTP](smtp.md) · [Fiche journaux](journaux.md) · [TEC-11/13](../technical-acceptance-operations.md).

| Variante | Jeu et action | Attendu, preuve et refus |
| --- | --- | --- |
| 11.1 | Exercer invitation, planning, échéance et récupération avec G-N et les trois passes. Réutiliser le nominal MEP-068 si ses preuves concordent | 200/201 métier selon route et 202 générique en récupération. Intention dès commit, passation et avance uniques, acceptation relais corrélée et états selon file. |
| 11.2 | Relais indisponible avant connexion, 4xx, 5xx, timeout pré-soumission et plafond. Après rétablissement, attendre l’éligibilité | Invariants métier maintenus. Retry temporaire borné et failed permanent/plafond. Mesurer durée de résorption et admettre sent seulement avec acceptation. |
| 11.3 | Coupure après début de soumission et arrêt après acceptation avant confirmation SQLite. Rapprocher les trois issues | `unknown`, y compris après abandon de `sending`. Une absence d’acceptation démontrée permet la reprise dédiée selon la fiche. Une acceptation confirmée clôture la remise sans renvoi. Une issue indécidable reste en suivi. |
| 11.4 | Inéligibilité, archive et deux passes concurrentes contrôlées sur une seule intention | Aucun réseau pour une intention inéligible selon sa file. Réservation unique, sans doublon métier ni SMTP. |
| 13.1 | G-J, succès/refus corrélés et lectures par acteur, filtres live/origine | Séparation activité/Log, scopes et confidentialité, origine et snapshots conformes. |
| 13.2 | Keep, activité, absence d’autorisation, changement de durée puis keep en reprise | Refus non nul et données protégées. Une autorisation réelle est vérifiée par l’exploitant avant exécution. |
| 13.3 | Durée approuvée, simulation puis reçu d’exécution borné. Vérifier les lignes antérieures, égales ou postérieures à la borne et l’ID nouveau | Simulation zéro suppression. Supprimer seulement les techniques antérieures dans la fenêtre. Preuve des égalités, nouveaux IDs, activités, snapshots, files et reçus conservés. Distinguer `window_exhausted` de `limit_reached`. |
| 13.4 | Arrêt contrôlé, budget épuisé, reprise, concurrence du même UUID, verrou et défaut d’intégrité | Refus/pauses attendus non nuls, pas de double compte. Dernier lot annulé si contrôle final invalide. L’état en base fait foi. Directives de R0 selon la fiche. |
