# MEP-071 — Trame de procès-verbal

**État de cette trame** Non exécuté. Aucun relevé issu d’une campagne cible.
**Registre** Ouvert, date N/A. I01 et I03 ouvertes.
[Protocole](protocole.md) · [Matrice](matrice.md) · [Mode opératoire](mode-operatoire.md) ·
[P0, G, R0 et format de preuve MEP-031](../technical-acceptance-protocol.md#preuve-et-verdict).

Pour TEC-09, identifier les cinq ordres requis et référencer les seize autres avec
la mention « complément exclu de 1.0, aucun verdict cible » et les preuves historiques.
Dupliquer la fiche pour chaque variante et ordre applicable de la matrice, et pour chacun
des neuf couples série/palier de TEC-10. Les champs vides sont des entrées
à renseigner lors de la recette. Les métadonnées proviennent des pièces
effectivement vérifiées.

## Identification et ouverture

| Champ | Relevé |
| --- | --- |
| PV, campagne, consommateur MEP-071, date UTC, TEC/variante, série et palier, clone et filiation | — |
| Exécutant habilité, responsable recette, observateur, relecteur, autorité d’incident | — |
| Candidat, SHA complet et preuve de qualification, schéma et migrations | — |
| Version de la remise, manifeste, empreintes SHA-256 du package, du runtime et des instruments, provenance | — |
| OS/build, CPU/RAM/disque et stockage local, Python/ABI/SQLite, WSGI/frontal et outil client | — |
| Référence de configuration expurgée, base commune API/workers, rôles OS, TLS et réseau approuvés, autorisations de clone/SMTP/arrêt | — |
| Dépendances et pièces I01/I03, visa P0, objectifs MESS applicables et référence de décision | — |
| Données G, identifiants fictifs protégés, rôles et état initial (objets, PID, tâches, ports, files, compteurs, espace et intégrité) | — |
| Profil de référence, écart de banc, requêtes et commandes exactes, versions des instruments, UTC/fuseau et écart d’horloge | — |
| Seuils exacts et conditions d’arrêt préétablies, budget disque et méthode de mesure | — |
| Entrée manquante, impact, propriétaire et référence de décision | — |

## Actions, ordres et effets

| Index | UTC et temps monotone local | Pseudonyme/PID | Action, point de barrière et ressource | Réponse/code et corrélation sûre | Effet observé et pièce |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — |

Renseigner début/fin des requêtes, verrou acquis/libéré, étapes de lecture,
écriture, commit ou rollback, temporisation, nombre de tentatives, pause réelle,
sortie des pairs et état de fermeture. Relier le diagnostic BUSY natif par
corrélation, le stdout/stderr expurgé des commandes et les événements SMTP
acceptés ou incertains. Indiquer pour chaque chevauchement si l’ordre a été
prouvé. Un timeout client donne lieu à une disposition explicite sur son effet
SQLite avant la reprise.

## Relevés de charge

| Fenêtre et cadence | Horodatage ou valeur mesurée |
| --- | --- |
| Début/fin échauffement, début/fin des 300 s mesurées, arrêt des départs, début/fin drainage | — |
| Paliers, cycles réellement commencés/terminés par client, écarts de cadence et d’ordre | — |
| Passes des workers par type, départs/fin/codes, non-chevauchement, échéance et décalage réel | — |
| Appels par type, débit d’appels, mutations validées, débit utile, refus métier, BUSY, erreurs inattendues | — |
| Appels chevauchant les bornes, terminés en drainage, timeouts et effets indécidables | — |

Conserver un relevé brut par appel. Associer campagne, phase, client pseudonymisé,
cycle, type d’appel, UTC départ/fin, durée monotone, statut HTTP/transport,
issue (succès, BUSY, refus métier, erreur inattendue ou timeout) et
`X-Correlation-ID` quand présent. Les preuves excluent les en-têtes privés et
les corps sensibles. Les traces d’instrument et de contrôle hors charge portent
leur propre phase.

La convention proposée pour fermer les comptes de CHG-REF-01 attribue chaque
appel à la fenêtre de son départ et signale les franchissements de borne.
Inclure l’issue vérifiée après drainage en l’identifiant. Comptabiliser à part
les appels commencés en échauffement et terminés pendant la mesure. Figer cette
convention avant le lancement et conserver les comptes de départs et de
terminaisons par fenêtre. Débit d’appels = départs mesurés / durée de fenêtre.
Débit utile = mutations de la fenêtre dont le succès est établi / secondes
mesurées. Relever à part tout effet durable découvert après timeout.
Consigner fenêtre réellement observée et cause d’interruption si incomplète.
Une fenêtre incomplète interdit le verdict nominal conforme.

| Type d’appel ou passe | Issue | Référence des latences brutes | n | P50 | P95 | Maximum |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| — | — | — | — | — | — | — |

Calculer chaque percentile sur les durées triées, au rang `ceil(p × n)`
en partant de 1, avec une unité indiquée. Si n=0, indiquer « non mesuré ».
Les latences incluent réseau et attente serveur. Publier par type et par issue
pour conserver le coût des refus visible indépendamment de celui des succès.

## Relevés de supervision et de reprise

| UTC/phase | Sonde HTTPS, Health et témoin métier | PID/tâches, codes et départs | CPU, mémoire, espace | Files et échéances | Pièce/écart |
| --- | --- | --- | --- | --- | --- |
| — | — | — | — | — | — |

Relever au début, chaque minute, en fin de fenêtre, après drainage et après
incident. Indiquer unités, sources et pas d’échantillonnage (CPU hôte et par PID,
mémoire et volume concerné). Relever le nombre et l’âge du plus ancien
`pending/retry`, les `failed/unknown` et `sending`, les sorties de worker et la
génération des échéances. Attacher les rapports du cycle et l’historique
des tâches. Les trous de collecte restent inconnus.

| Reprise | Relevé |
| --- | --- |
| Déclenchement selon barrière, arrêt d’admission, fin de drainage, derniers PID/ports, redémarrage demandé | — |
| Dernière sonde réussie avant échec et première sonde échouée | — |
| Dernière sonde échouée et première sonde réussie après redémarrage | — |
| Première lecture métier saine, écriture relue, intégrité/FK, files et état final | — |
| Durées observées de détection, arrêt, retour HTTPS et retour cohérent, incertitude et source d’horloge | — |

Borner le début d’une interruption entre la dernière réussite et le premier
échec, et sa fin entre le dernier échec et la première réussite. Quand les
sondes sont disponibles, durée minimale = dernier échec − premier échec,
durée maximale = première réussite après l’échec − dernière réussite avant
l’échec. Si une borne manque, indiquer l’intervalle ouvert ou inconnu. Mesurer
aussi le temps entre injection et vérifications service/données/files réussies
sur une même horloge monotone lorsque disponible. Identifier le pas de sonde,
les horloges et les pièces. Les objectifs contractuels applicables, s’ils ont
été décidés, sont cités avec leur méthode et leur fenêtre.

## Comparaison finale et verdict

| Invariant du scénario | État initial | Attendu | Observé après fermeture et relecture | Pièce et verdict |
| --- | --- | --- | --- | --- |
| Paramètres Django et PRAGMA à deux ouvertures, verrou et issues | — | — | — | — |
| `quick_check(1)` et `foreign_key_check`, résultat d’`integrity_check` selon variante | — | `ok` et aucune ligne FK | — | — |
| Équipes, notes et seconde note intacte, passations, Beta et effets durables | — | — | — | — |
| Versions, compteurs, relations et acteurs, auteur/date, questions/lignées, snapshots et provenance | — | — | — | — |
| Journal, Logs HTTP, intentions SMTP, statuts, tentatives, acceptation et absence de renvoi interdit | — | — | — | — |
| Unicité API/workers, fermeture des processus/connexions/ports, R0 et attestation | — | — | — | — |

| Verdict | Condition |
| --- | --- |
| Non exécuté | Trame ou essai à lancer. |
| Bloqué | Entrée requise absente, preuve indispensable non observable ou conditions de départ non réunies. |
| Échoué | Invariant violé, ordre ou effet interdit, refus inadéquat, erreur inattendue, seuil applicable dépassé ou essai interrompu sur un défaut observé. |
| Passé | Conditions réunies, déroulement prouvé, effets et refus conformes, résultats et R0 vérifiés. |

Consigner l’arrêt éventuel avec son motif, la dernière étape, les preuves
conservées et le sort du clone. Pour tout écart, indiquer le responsable, la
référence, la décision et la nouvelle preuve liée au retest. Annexer l’index des
pièces avec leurs empreintes non sensibles et leur localisation protégée. Comparer
séparément l’observé, les critères CHG-REF-01 et les éventuels objectifs du site.
Une qualification incomplète reste sans verdict conforme global. La conclusion
future porte le visa daté du responsable de recette et du relecteur.
