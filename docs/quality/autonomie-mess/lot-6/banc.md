# Banc Windows du 18 décembre 2026 — pièces pour le visa

[Dossier de décision](README.md) · [Bordereau des points](../lot-4/bordereau.md) ·
[Frontières](deux-pairs.md) · [Simulation](simulation.md)

## Entrées et portée

Base documentaire `7756be5`. Le banc utilise la remise du lot 4
`a18a011ea5e3a68544e2f950ec882d57c1e337e8`, manifeste
`223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`,
698 fichiers vérifiés, CPython privé 3.13.17, dépendances du lot 4, Waitress et Caddy de la remise.
SHA-256 du frontal `2622e239c79df700b0eb92cbd950d1edee365e155a7859f358f0e55f002df591`.
Django en configuration production, seuls pairs sur la boucle locale. Aucune modification de
l’application, des packages, des lots d’origine, du magasin de confiance ou des droits du site.

| Pose | G3 commencé, UUID O07 | SHA-256 du manifeste |
| --- | --- | --- |
| C | 6befb489-d87c-4ec4-b134-72a93e982814 | e45d49d2a706df00973b6de0c1962e9af58fed18d05b610257bfc40d0cecaed7 |
| D | 1469a419-f695-4d0c-8130-e1075d5b11a5 | 8fd25b2a4902df30a0c8802dd27f14e7446f38c865d5c62ea06cbd596983ddf0 |

Chaque série part d’une copie privée distincte par pose. Comparaison des empreintes source
et copie, intégrité SQLite et FK, vérification du chemin de base puis secrets temporaires
propres au clone pour les quatre comptes fictifs. Relecture de la source inchangée.
Ces copies de travail servent à la démonstration projet. En recette reprendre les restaurations
et habilitations du lot 4. Aucun changement direct de secret ou de base demandé au MESS.

## 6a et 6c · Relevés HTTP

Deux exécutions équivalentes, C `c-f50e58` et D `d-158fb9`. 59 entrées WSGI sur chacune.
Le client HTTPS du banc vérifie localhost avec le certificat de boucle locale propre au processus.
Le certificat de décembre ne constitue pas un prérequis réutilisable. Renouveler selon la PKI
du banc avant nouvelle série. Un GET santé avec protocole client http a donné 200 via le frontal.

| Opération et jeu | C | D | Contrôle indépendant |
| --- | --- | --- | --- |
| Admin A, Coach A, Viewer A, Admin B, chacun dans sa session | 403 → 200 | 403 → 200 | Renouvellement CSRF au login, Secure, SameSite Lax, chemin racine, aucun domaine partagé, HttpOnly pour session seulement |
| T3, PATCH avec jeton valide, restauration | 200/200 | 200/200 | Relecture de la préférence alternative puis retour à Vert |
| Absent, malformé, origine étrangère, Referer local puis étranger | 403/403/403/200/403 | 403/403/403/200/403 | Session 200 et couleur initiale après chaque refus, restauration après le 200 |
| H1, palette invalide, note 11 et finalisation incomplète | 400/400/400 | 400/400/400 | Hors simulation, G3 [5,null] et Vert avant interception |
| Viewer A, Utilisateurs puis finalisation avec CSRF | 403/403 | 403/403 | Comparer aux contrôles Admin et Coach autorisés |
| Équipes, A sous A, B sous B, B sous A, absent sous A | 200/200/404/404 | 200/200/404/404 | Même route, une seule variation de parent pour l’Admin A |
| Sortie de chacun des quatre profils puis lecture | 204/403 | 204/403 | Fin des sessions du client de banc, aucune réutilisation entre rôles |

Contrôle distinct du client Windows PowerShell 034. Fonction reprise sur collecteur éphémère
HTTP local sans identification, jar vide et valeurs factices. Cinq PATCH reçus. Origin local
sans jeton, local avec valeur malformée, étranger avec marque, puis deux Referer sans Origin,
local et étranger avec marque. Aucun filtrage constaté sur ce trajet. Cette observation porte
sur l’émission. Le parcours HTTPS complet avec ce client et la confiance du site reste à faire.

## T2 · Localiser le premier refus

C `c-a9c74b` et D `d-85b092`. Refaire [les sondes](deux-pairs.md) dans l’ordre du bloc,
sans frontal pendant les sondes directes. Deux modes × deux pairs × huit appels par pose.
Les vecteurs ci-dessous concordent sur C et D. Les 301 ont conservé origine, chemin et query.
Aucun Set-Cookie. Les trois rejets avant WSGI expliquent les 13 entrées en pose contre 16 en cycle.

| Mode et pair | Codes dans l’ordre des sondes | Observation WSGI |
| --- | --- | --- |
| Pose .1 | 200 400 301 400 400 400 400 400 | 5 entrées. Indicateur unique reconnu, trois valeurs invalides ou multiples arrêtées par Waitress. |
| Pose .2 | 301 301 301 400 301 301 301 400 | 8 entrées, indicateur absent même quand émis. Ne pas valider un refus Django sur cette seule trace. |
| Cycle .1 | 200 400 301 400 400 400 400 400 | 8 entrées, schéma WSGI http, valeurs conservées, refus applicatifs. |
| Cycle .2 | 400 301 400 400 400 400 400 400 | 8 entrées, un seul GET sans indicateur redirigé. Refus Django des indicateurs du pair non approuvé. |

## 6a et 6b · Simulation, retrait et UX

Sur C puis D, validation Caddy et démarrage séparé pour chaque profil, témoins GET session
200 encadrants. Nombre d’entrées WSGI inchangé pendant l’appel marqué, augmenté de un au
témoin suivant. Sur les deux copies, relecture SQLite avant et après chaque interception
de la palette et des scores du run 1, mêmes valeurs et aucun défaut FK. Après retrait, réponse
sans marque, Vert restauré en fin de série HTTP et scores [5,0]. Aucune passe SMTP.

| Profil | Réponse C et D | Après retrait C et D | Observation Chromium sur deux autres copies |
| --- | --- | --- | --- |
| PATCH session | 500 | 200 | Choix immédiat, alerte, retour à la palette enregistrée puis succès |
| PUT réponse 2 du run 1 | 400 | 204 | Fermeture désactivée pendant l’envoi, Échap sans perte de 0 après erreur, réessai réussi |
| GET familles Alpha | 500 | 200 | Chargement visible, alerte puis rechargement sans alerte |
| GET Utilisateurs page 1 | 500 | 200 | Cadre occupé, alerte puis rechargement sans alerte |

Chromium 153.0.8010.12, C `c-1f9dcc` et D `d-2f23ca`, 23 entrées WSGI par pose.
Le pilote Playwright de préparation a relayé les réponses du frontal HTTPS à origine unique,
sans suivre les redirections. Il a retenu la réponse marquée au moins 1 500 ms pour observer
l’attente, sans fabriquer le code HTTP. Le client de site doit refaire la mesure avec son profil
de latence. À 1280×720, largeur du document et largeur disponible 1280/1280 pour les huit
états d’erreur. Sur D, taille/interligne/graisse des alertes, palette 12,8 px/19,2 px/400,
autres 16 px/24 px/400. Ce relevé ne juge pas l’ensemble des combinaisons U1.

Contrôle de fin, arrêt des processus de banc et absence d’écoute sur 19446, 19447 et 19448.
Aucun service Windows ni tâche enregistré. Les essais ont regroupé des appels sur copies
jetables par série avec contrôles intermédiaires. La recette du site sépare les copies par
variante selon les cahiers. Aucun résultat du banc ne remplit un PV cible.

## Vérification des pièces du 19 décembre

L’espace privé projet `autonomie-mess-lot-6-20261219/banc-projet` conserve les pilotes de
préparation et huit projections `<pose>-<mode>.txt`. Les deux blocs Python de la fiche T2
concordent avec les sources exécutées. Chaque projection contient les quatre champs de
l’observateur, dans l’ordre, lignes jointes par le caractère vertical `|`, UTF-8 sans BOM
ni retour final. Contrôler avec `Get-FileHash -Algorithm SHA256 -LiteralPath $projection`.
Les deux poses donnent les mêmes empreintes pour chaque série. Ces témoins portent sur
l’ordre et le nombre des entrées. Ils ne prouvent seuls ni contenu, ni commit, ni verdict.

| Série | Entrées par pose | SHA-256 commun à C et D |
| --- | --- | --- |
| HTTP, cycle | 59 | `48052acc817b640ad82da3dfc7b85739ce16091c9845e88b2e7a85c8a7299812` |
| T2, pose | 13 | `1259a9f0a20f74bb9572338368b0edd312fc38590a6ef839581f91dd76f7acc0` |
| T2, cycle | 16 | `054b26b26a8e37a121d0fa8e6ab0863dab5f6441bca757b89bf5f756e7358288` |
| Navigateur, cycle | 23 | `7f2599fa452e854819debd4773fc1aa173982f3813285de123d3aa26a38a3153` |

Contrôle hors réseau des exemples PowerShell H1 avec réponses fictives. Lecture, PUT de 0 et
11, POST de finalisation et PATCH invalide produisent les routes et corps attendus.
Les deux cartes de révision forment [5,9,8] et [1,10,7]. Un ID de question divergent arrête
la carte avant le PUT. Les résultats métier 15c restent ceux du lot 4.
