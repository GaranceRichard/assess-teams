# MEP-068 — Trame de PV horodaté

Dupliquer pour chaque scénario et variante A, I, R1 ou R2. [Protocole](protocole.md) ·
[Matrice](matrice.md) · [P0, G, R0 et verdicts](../technical-acceptance-protocol.md).

## Identification et ouverture

| Champ | À renseigner |
| --- | --- |
| PV, campagne, scénario | Identifiant, variante, critères A/I/R et TEC concernés, référence du protocole |
| Intervenants et fenêtre | Début/fin UTC, fuseau, exécutant, recette, réseau, messagerie, observateur, relecteur et autorité d’incident |
| Candidat et installation | Version, SHA complet, manifeste et SHA-256, ZIP/empreinte/taille si utilisé, trace TEC-17 et PV MEP-032, références du runtime I01 et de l’environnement I03 |
| Cible et client | Hôte/clone, filiation et état initial, versions/OS, client/navigateur/profil neuf, versions Caddy/Waitress, cycle MEP-063, configuration expurgée, identités et SQLite |
| Entrées et état initial | Jeux fictifs G-A/G-S/G-N, rôles, état données/files/tâches/PID/ports, références des prérequis P0, heures de passe attendues |
| Réseau et observation | Flux locaux et internes autorisés, règle de blocage, interfaces et chemins, sources/instruments et versions, plages UTC, réglages/filtres et limites, confirmation des moyens de mesure par l’exploitation |
| Témoins réseau | Pour chaque côté client et serveur et pour chacun des deux témoins, noter source/destination, UTC, attendu, observé, trace au point de mesure et visa de l’exploitation |
| Ouverture | Visa de l’exploitation sur les témoins et les moyens de mesure, visa recette et référence de la décision produit, date UTC, ouverture autorisée ou bloquée, pièce manquante et détenteur |

## Actions, mesures et preuves

| UTC | Critère | Action, paramètres et rôle | Attendu / seuil | Observé, code et mesure | Pièce |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

| Source, hôte et période UTC | Destination, protocole et port | Local / interne autorisé / Internet / à instruire | Admis ou bloqué, PID/initiatrice/identifiant de corrélation | Témoin ou action liée, référence |
| --- | --- | --- | --- | --- |
| | | | | |

| Synthèse de la fenêtre | Mesure, méthode de rapprochement et référence |
| --- | --- |
| Continuité client/serveur/résolution/filtrage, relais si utilisé ; écarts d’horloge et pertes | |
| Ressources externes nécessaires, tentatives Internet attribuées et événements inexpliqués | |
| DNS, HTTPS, SMTP et autres flux internes attendus, pièces de confirmation | |

| Comparaison | Avant | Après | Écart autorisé et preuve |
| --- | --- | --- | --- |
| Parcours, objets et lectures après redémarrage | | | |
| Processus, ports, tâches et codes des trois passes | | | |
| SQLite, échéance, files, relais et boîte de recette | | | |
| Package, configuration et périmètre réseau | | | |

## Refus, décision et remise en état

| Champ | À renseigner |
| --- | --- |
| Refus ou anomalie | Défaut réel, étape, portée, attendu/observé, code si applicable, pièce, effets interdits recherchés et résultat |
| Arbitrage | Impact, décision attendue, responsable, reprise éventuelle après décision |
| Inventaire des pièces | Références protégées, source, coréférence, horodatage et empreinte des artefacts non secrets si applicable |
| Remise en état R0 | Résultat, état sûr attesté ou isolement, vérification des tâches/files, conduite pour une remise SMTP incertaine, signataire et UTC |
| Verdict de la variante | Non exécuté / Bloqué / Passé / Échoué, justification, critères couverts, couverture des mesures et tentatives Internet imputables au candidat, même bloquées |
| Conclusion MEP-068 | Conformité à considérer après succès des deux nominaux, revue des refus, preuve complète et traitement des anomalies bloquantes |
| Visas | Exploitation, recette, relecture et référence de la décision produit, avec dates UTC |

Expurger des pièces partagées les cookies, en-têtes sensibles, secrets, adresses réelles et liens
de récupération. Conserver les traces brutes sensibles sous accès protégé hors du dépôt.
