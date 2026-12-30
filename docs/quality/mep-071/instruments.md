# MEP-071 — Inventaire des instruments et décision produit

[Protocole](protocole.md) · [Matrice](matrice.md) · [Mode opératoire](mode-operatoire.md) ·
[Trame de PV](pv.md). Inventaire audité dans les sources du SHA indiqué au protocole.
La présence d’un fichier dans le dépôt ne démontre ni sa livraison dans le candidat,
ni son aptitude à l’exécuter sur la cible.

## Inventaire de départ et écarts initiaux

| Besoin | Capacités et provenance | Écart bloquant à la remise |
| --- | --- | --- |
| Charge | [MEP-039](../../operations/sqlite/measurements.md) et [outil synthétique](../../../backend/tools/sqlite_concurrency.py), 126 observations sur fichiers jetables, comparaison incluant WAL expérimental, sous Windows 11/Python 3.12.10/SQLite 3.49.1. | Générateur HTTPS CHG-REF-01 manquant. L’outil synthétique n’exerce ni le mix d’API ni le calendrier des workers sur le candidat. |
| Clients authentifiés | [Session Django et CSRF](../../architecture/http-security.md), scénarios Django multiprocessus avec acteurs distincts [MEP-040](../../operations/sqlite/critical-conflicts-validation.md), jeux G-A/G-S/G-N. | Clients autonomes via frontal HTTPS, un magasin de cookies/CSRF par Coach et jeux/IDs figés. Les clients Django de développement remplacent le transport externe et nécessitent leurs fixtures. |
| Barrières | [Pairs MEP-010](../../../backend/tests/sqlite_contention_process.py) et [pairs MEP-040](../../../backend/tests/sqlite_critical_process.py) avec `spawn`, Pipes et marqueurs au SQL, au Journal, à la lecture HTTP et à SMTP. | Instrument de recette pour ordre de lecture, préparation, écriture, commit/rollback et libération. Des départs HTTP simultanés ou des temporisations seules ne prouvent pas l’ordre interne. |
| Injecteurs de verrous et SMTP | [Sonde MEP-039](../../../backend/tools/sqlite_probe.py) et [scénarios API et workers MEP-010](../../operations/sqlite/contention.md#qualification-reproductible). Les cas de développement peuvent employer `busy_timeout=100` ms et un transport SMTP local substitué. | Injecteurs lecteur/écrivain avec barrières et garde-fous sur clone, timeout candidat de 5 000 ms intact. Relais de recette ou dispositif approuvé pour suspendre à l’acceptation et distinguer avant/après SMTP. |
| Paramètres et intégrité | [Diagnostic MEP-025](../../operations/installation-diagnostic.md#exécution), [contrôles de lot MEP-064](../../../backend/tools/sqlite_backup_checks.py), [configuration MEP-039](../../operations/sqlite/README.md#configuration-appliquée). | Commande d’inspection protégée pour lire les valeurs réelles sur deux ouvertures Django, attester le fichier et répéter les contrôles d’intégrité sur connexion neuve après fermeture. Le diagnostic de pose et le contrôle d’un lot stocké couvrent d’autres entrées. |
| État métier, provenance et files | Écrans/API autorisés, admin des files, [assertions MEP-040](../../../backend/tests/sqlite_critical_assertions.py) et [contrôles métier MEP-064](../../../backend/tools/sqlite_backup_business.py). | Relevé reproductible expurgé et comparaison avant/après par scénario, avec corrélations HTTP, entités, provenance, Journal et intentions SMTP. Le contrôle de provenance d’un lot de backup ne remplace pas la comparaison des effets des opérations du scénario. |
| Collecte système et API | [O03](../../operations/operations-lifecycle.md#o03--supervision), compteurs OS natifs, Health, `X-Correlation-ID`, logger `config.sqlite_contention`, [cycle MEP-063](../../operations/installation-cycle.md#exploiter-linstance) et traces du relais. | Capture locale horodatée brute par appel/type/issue et rapprochement avec CPU/mémoire/espace/tâches/files. Confirmer les métriques, la cadence, l’export et le traitement des trous de mesure sur banc. |
| Arrêt et fermeture | Gardes Pipe, arrêt/jonction des processus et connexions fermées dans [MEP-010](../../operations/sqlite/contention.md) et [MEP-040](../../operations/sqlite/critical-conflicts-validation.md). Cycle MEP-063 et [preuve de drainage](../../../backend/tests/test_distribution_cycle_drain.py). | Arrêt borné des pairs de recette, libération en échec, contrôle de l’arbre de processus, points vérifiables avant commit/pendant SMTP, arrêt brutal isolé et bornes d’observation de reprise. |

Les tests et fixtures de développement sont exclus des sources embarquées par
[l’assemblage MEP-024](../../../scripts/distribution/package_sources.py). Leur réemploi
porte sur les points de synchronisation, les assertions et les garde-fous. L’identité
et la présence des lanceurs d’exploitation se vérifient dans le manifeste du candidat.
Les commandes de [cycle](../../operations/installation-cycle.md#exploiter-linstance),
de [diagnostic](../../operations/installation-diagnostic.md#exécution) et les
[commandes Django publiées](../technical-acceptance-protocol.md#commandes-présentes)
sont listées dans le [mode opératoire](mode-operatoire.md).

## Décision produit du 12 décembre 2026

**Périmètre autorisé pour MEP-071.** Un lot de recette séparé, corrélé au
candidat exact, préparé et remis par le projet. La bibliothèque standard du
CPython privé admis, Django et les composants du candidat déjà autorisés, le
Planificateur et les capacités natives de Windows couvrent le périmètre proposé.

| Écart à résoudre | Périmètre minimal soumis | Condition de remise |
| --- | --- | --- |
| Charge, mesures et sessions | Piloter CHG-REF-01 à travers Caddy, avec TLS/CSRF, rôles distincts, cadence et collecte par appel, fenêtre commune et drainage. Réutiliser les commandes de remise, le diagnostic et les signaux O03. | Fiche figée et lancement documenté. Traces brutes et agrégats reproductibles. Vérifier qu’un succès est rapprochable de son effet et que les effets indécidables sont signalés. |
| Verrous et conflits | Réutiliser `spawn`, les barrières et les assertions pour mettre en ordre des pairs indépendants et réutiliser les vrais services applicatifs du candidat. Pour les seuls points internes inobservables, soumettre un point d’observation/barrière temporaire, versionné et réservé aux variantes injectées. | Points verrous, lecture HTTP, commit/rollback et SMTP démontrés sans modification durable du produit, des réglages SQLite ou des permissions. Toute influence du montage sur le chemin éprouvé est déclarée dans la variante. |
| Relais et arrêt ciblé | Privilégier un relais de recette existant avec observation/suspension prouvée. Autoriser un complément local seulement si cette capacité manque. Réutiliser MEP-063 pour l’arrêt ordonné et fournir les gestes bornés pour l’arrêt brutal sur clone. | Point d’acceptation, identité du processus visé, commandes et codes, confirmation de fermeture et procédure O04 pour l’incertain. |
| Inspection et preuves | Donner des commandes de lecture protégées, inspirées des contrôles MEP-039/064 et assertions MEP-010/040, pour deux connexions Django et les comparaisons métier/Journal/files/invariants. | Refus du chemin absent, étranger ou ambigu, et de toute configuration non conforme. Sorties expurgées, contrôles SQLite après fermeture et comparaisons traçables. |

Les décisions contractuelles C11 restent ouvertes. L’absence de moyen
approuvé pour une barrière, une observation de commit ou une mesure indispensable
bloque la variante concernée. Si des écritures successives écrasent la même note,
leur état final ne suffit pas à prouver chaque commit intermédiaire. Lier les
réponses et traces transactionnelles vérifiées disponibles à chaque appel.
Pour O07, conserver les incertitudes selon [R3](../autonomie-mess/arbitrages.md).
L’ordre exhaustif des commits ne conditionne pas la reprise. Aucun ajout pour les seize
compléments TEC-09 exclus de MESS 1.0.

Le responsable produit a autorisé ce périmètre et la publication des cinq documents
après resynchronisation et contrôle documentaire. La décision exige un inspecteur en
lecture seule commun à MEP-033 et MEP-069 et la coordination des interfaces avec MEP-072
pour la sauvegarde sous charge et l’intégrité. Les injecteurs sont réservés aux clones
fictifs isolés autorisés. Aucun point d’injection permanent ni route de test. La remise,
ses commandes et ses preuves de banc ont été soumises à validation produit
avant publication du code et clôture de la préparation.

## Remise hors ligne à produire

La [revue de la v1.0.0](revue-v1.0.0.md) rapproche la remise locale de ces
exigences. Les [interfaces communes](interfaces-mess.md) précisent les usages
et le report des besoins résiduels. Le responsable produit a approuvé la
v1.0.1 pour publication. [Conditions de clôture de la préparation](validation-banc.md#autorisation-et-remise-v101).

- Livrer une archive dédiée avec version, SHA source complet, compatibilité
  avec le manifeste du candidat et le runtime admis, provenance/licences,
  inventaire exhaustif (chemin, taille, SHA-256), empreinte externe de l’archive
  et du manifeste remises par le canal approuvé. Vérifier avant extraction et
  démarrage, suivant le mécanisme de confiance retenu. L’exploitation reçoit des
  commandes et sorties attendues vérifiables, avec de vrais cas de refus.
- Inclure le guide de démarrage, d’arrêt d’urgence et R0, les commandes exactes
  avec paramètres, droits, codes, formats et exemples fictifs, la fiche de jeux,
  le format de traces, la procédure de vérification d’empreintes et les limites
  du banc. Fournir les requêtes et sorties attendues pour le candidat, puis
  renseigner les seules valeurs propres à la campagne par P0.
- Exécuter avec le seul CPython privé admis, composants existants autorisés et
  outillage natif, hors Internet. Le lot est préparé en amont. Son exécution
  ne dépend ni de Codex, Git, Node/npm, Docker, d’un second Python, ni de
  pytest ou d’une installation de dépendances sur cible. L’exploitant applique
  les commandes livrées sans écrire ou adapter un instrument.
- Protéger les fichiers de campagne par ACL, conserver des preuves expurgées
  et exclure des archives publiques cookies, tokens, secrets, leurs empreintes
  et corps privés. Le candidat et son inventaire restent identifiables
  indépendamment de la remise de recette.

## Validation proportionnée du futur lot

Rédiger le préalable documentaire rattaché aux fichiers avant développement. Vérifier sur banc isolé les composants modifiés et leurs intégrations
réelles sur clone. Couvrir requêtes et sessions distinctes, preuve des ordres,
erreurs et reprises, percentiles, fenêtres et drainage. Exercer un témoin de
succès et des refus réels (lot altéré, TLS invalide, base non autorisée, verrou
ou enfant bloqué, timeout à effet incertain, arrêt en cours d’opération), puis
prouver la libération, l’absence de rejeu et l’export expurgé. Vérifier un
parcours autonome bout en bout sur le banc hors ligne avec les entrées remises.
Le plan de livraison sera calculé selon le diff réel. Ce banc valide
l’instrumentation et sa remise, tandis que la qualification du candidat exige
les PV cible.
