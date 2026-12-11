# MEP-032 — Matrice des critères et des preuves

[Protocole et conditions d’ouverture](protocole.md) · [Trame de PV](pv.md) · [TEC-01 / TEC-17](../technical-acceptance-installation.md) · [F18](../../backlog/source/mess/f18.md).

## Nominal N — Installation sur cible vierge, hors Internet

Chaque preuve comporte l’identifiant de la variante, du candidat et de la cible, l’heure UTC, la source et le lien vers la pièce expurgée. Le verdict N exige le succès de toutes les lignes et la remise en état applicable.

| Repère / exigence | Contrôle du cahier | Preuves attendues |
| --- | --- | --- |
| N0 — Exactitude et profil | P0, TEC-17, C01. Rapprocher qualification exacte et remise, attester REF-WIN-01 et l’état vierge, contrôler la copie et le runtime I01 avec les ancres délivrées. | Références run/qualification, version et SHA complet, manifeste et ZIP si utilisé, reçus et SHA-256, vérificateur de confiance, admission et inventaire runtime, sorties d’intégrité et d’admission, inventaire avant pose. |
| N1 — Configuration et préflight | MEP-021/060, C04–C10. JSON de production cohérent, identité de pose et accès effectifs, ports, chemins/volumes/capacité, service/API/frontal et paramètres locaux. `plan`, puis `plan --prepare`. | JSON expurgé, références privées, sorties/codes et identité d’exécution de `plan --prepare`, espace requis/disponible, attestations séparées des ACL positives et négatives d’exploitation, confinement loopback, certificats de confiance et paramètres réseau du profil. |
| N2 — Pose locale | MEP-024/061, C02/C03. Exécuter `install`, contrôler le reçu et les fichiers livrés, pip et wheels du lot, imports natifs prévus, chemins React/Swagger et version posée. | Code 0, `installed`, reçu et journal JSONL `completed`, chemins/empreinte, quinze wheels verrouillées, `NETWORK_ATTEMPTS=0`, durée mesurée et relevé des exécutables utilisés. |
| N3 — SQLite et comptes | MEP-062, C06–C08. Initialisation et bootstrap explicites, migrations complètes, compte initial utilisable, données G-A par les écrans, absence de seed. Même SQLite locale pour API et workers. | Code 0 et `initialized`, sortie `showmigrations --plan`, état du schéma/intégrité et paramètres SQLite, état avant/après des comptes et données fictives, accès du Superadmin attesté sans identifiant sensible, retrait du bootstrap, comparaison après relance. |
| N4 — Statiques, HTTPS et diagnostic | MEP-028/025, C02–C05. Collecter, démarrer et sonder Health, OpenAPI, React/lien profond/assets, Swagger local, Django admin et DRF. Vérifier les commandes Django livrées. Relever l’état API, frontal et workers selon la voie approuvée pour TEC-01. | Sorties de collecte/démarrage, routage et confiance HTTPS, statut et résultats par sonde, code diagnostic 0, état et codes des tâches si cycle utilisé, cohérence des paramètres avec SQLite et la configuration posées. |
| N5 — Autonomie de pose | F18, C02/C05. Appliquer le guide en sortie Internet bloquée, relever les outils invoqués et leur provenance, le Python unique par chemin privé et les flux internes séparés. | Règle réseau active et plage UTC, contrôle de blocage et trace expurgée de la fenêtre, inventaire montrant l’absence sur la cible ou l’inutilisation de Git, Node/npm, Docker et second Python, aucun téléchargement requis ni geste ad hoc. |
| N6 — Relance, preuve et remise en état | TEC-01 et R0. Répéter selon l’idempotence MEP-061/062, vérifier les invariants et remettre en état l’environnement d’essai. | Comparaison pose/données/comptes/configuration, horodatage, durée, inventaire des processus et tâches après arrêt, pièces référencées, décision et relecture du PV. |

## Refus R — Prérequis absent ou non conforme

Pour chaque variante, utiliser un clone isolé dédié, une seule divergence et les entrées nominales pour le reste. Arrêter au premier contrôle qui refuse, y compris PowerShell avant le plan Python. Consigner la frontière effective, le code retour, le motif expurgé et les preuves de l’absence d’effet interdit. Si l’exécution atteint une phase ultérieure avec un effet interdit, la contre-épreuve est en échec. Un refus attendu et prouvé peut passer comme contre-épreuve tout en laissant la variante d’installation bloquée par l’anomalie injectée.

| Variante | Défaut réel et point de contrôle | Attendu et preuve spécifique |
| --- | --- | --- |
| R1 — Package altéré | Modifier un composant sur une copie, avec ancre de manifeste inchangée. Contrôle `verify-package.ps1 -IntegrityOnly` avant tout appel au lanceur. | Code 1, intégrité refusée, inventaire altéré identifié, aucune pose ni Python exécuté. |
| R2 — Admission obligatoire absente | Omettre le dossier d’admission authentifié sur le clone. Utiliser l’entrée publiée avec la référence du dossier manquant. | Vérificateur/lanceur : code 1, raison I01 et arrêt avant le plan Python ou la pose. Code 11 seulement si le diagnostic atteint sa propre garde. Aucun accès de substitution. |
| R3 — Runtime incompatible | Cas ABI/architecture déjà identifié et validé pour la variante par l’autorité I01. Utiliser un témoin de refus autorisé. | Code non nul et motif exact observé. Distinguer un rejet d’empreinte ou d’admission en amont d’un rejet PE/ABI. Une substitution d’octets n’est probante que pour la frontière effectivement atteinte. |
| R4 — Écriture SQLite impossible | Sur clone, absence de droit d’écriture sur le répertoire SQLite et ses auxiliaires. Contrôler sous l’identité réellement concernée. | Si l’identité qui exécute `plan --prepare` manque du droit sondé, attendre le code 1. Si le défaut touche une identité d’exploitation ou d’initialisation, consigner le blocage au contrôle ACL sous cette identité, même si la préparation a réussi. Comparer configuration, base/schéma et comptes avant/après. Relever toute destination vide créée et vérifier l’absence de pose ou d’écrasement. |
| R5 — État partiel après pose | Sur clones déjà posés pour la variante, observer séparément base non migrée, compte absent, service API arrêté ou statique admin absent. | Diagnostic MEP-025 le cas échéant : respectivement 21, 22, 30 ou 33 en l’absence d’un défaut précédent. Joindre le rapport et prouver l’absence de réparation ou de modification de la base par la sonde. |

## Refus A — Installation non autonome

| Variante | Déclencheur | Verdict et preuve attendue |
| --- | --- | --- |
| A1 — Téléchargement ou dépendance externe | Le guide ne peut aboutir hors Internet, une roue, une ressource CDN ou une récupération de composant est requise, ou un outil externe obligatoire manque. | Arrêter et consigner l’étape, l’erreur ou la dépendance et la trace de blocage. Ouverture d’une anomalie bloquante et aucun verdict conforme. |
| A2 — Intervention ad hoc | Réussite conditionnée à un checkout, second Python, Git, Node/npm, Docker, compilation cible, changement manuel du lot, dérogation TLS ou contournement I01. | Consigner l’écart constaté et l’étape. Aucune exécution du contournement. Aucun verdict conforme. |

## Preuves acquises réutilisées

| Capacité | Preuve disponible et limite |
| --- | --- |
| MEP-024 | [Consolidation à un Python](../../operations/autonomous-package/qualification.md#consolidation-à-un-seul-python) : intégrité, refus d’altération et d’admission, pose sans réseau avec pip du lot et chargeurs des outils sur le banc `8299bd5`. |
| MEP-060 / 061 | [Plan et préparation](../../operations/installation-prerequisites.md) et [pose/reprise](../../operations/installation-components.md#preuves-et-qualification-restante), incluant leurs refus et les limites des ACL de banc. |
| MEP-062 / 025 | [Initialisation et relance](../../operations/installation-database.md#preuves-sur-banc-et-qualification-cible) et [diagnostic/refus](../../operations/installation-diagnostic.md#preuves-sur-banc-et-qualification-cible), rattachés à leurs lots et conditions. |
| MEP-063 | [Cycle Windows](../../operations/installation-cycle.md), preuves du cycle REF-WIN-01 sur banc, avec les limites I01/I03. |
| MEP-028 / 031 | [Guide éprouvé et accepté](../../operations/installation-guide-validation.md) sur le lot de banc `e24cf9d`, [cahier accepté](../technical-acceptance.md) et [règles communes de preuve](../technical-acceptance-protocol.md). |

Les preuves acquises servent à sélectionner les contrôles et comprendre les refus. L’ouverture dépend des pièces listées dans le protocole. Le verdict MEP-032 dépend d’observations sur le candidat et la cible effectivement retenus.
