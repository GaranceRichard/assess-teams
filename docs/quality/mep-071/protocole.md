# MEP-071 — Protocole de préparation de la recette

Préparation locale amorcée le 11 décembre 2026 depuis `d1b64d2fc6e05459f44ae04bba52c091710c9f1c`.
Branche resynchronisée le 12 décembre sur `a18a011ea5e3a68544e2f950ec882d57c1e337e8`.
Ces SHA retracent la préparation et ses sources. **Le produit a approuvé le correctif TEC-08
en v1.0.2 et les deux compléments TEC-09 sur banc en v1.1.0. La recette MESS reste à ouvrir.**
MEP-071 reste **Ouvert**,
date **N/A**. I01, I03 et les décisions contractuelles C11 restent ouvertes.

[F20](../../backlog/source/mess/f20.md#mep-071--vérifier-la-concurrence-et-la-stabilité-sqlite) ·
[Contrat commun MESS](../../backlog/source/07-pre-mep.md#contrat-commun-des-pbi) ·
[Registre](../../backlog/tracking/mess-e04.md) · [DoD](../definition-of-done.md) ·
[Matrice](matrice.md) · [Trame de PV](pv.md) · [Inventaire et décision](instruments.md) ·
[Mode opératoire](mode-operatoire.md) · [Remise TEC-09 v1.1.0](validation-banc.md#remise-définitive-v110).

## Périmètre et preuve attendue

Exercer TEC-08 (configuration, contention et rollback), TEC-09 (conflits et provenance, [cinq ordres sur site](matrice.md)),
TEC-10 (charge, stabilité et disponibilité) et le volet arrêt/redémarrage de TEC-12
sur le fichier SQLite local du candidat, partagé par l’API et ses workers. Les succès
autorisés persistent une fois avec leurs effets attendus. Toute corruption, perte,
fuite, double effet, incohérence, contention sans diagnostic ou dépassement d’un
seuil applicable bloque la conclusion.

Les [mesures MEP-039](../../operations/sqlite/measurements.md), les [preuves MEP-010](../../operations/sqlite/contention-validation.md)
et les [preuves MEP-040](../../operations/sqlite/critical-conflicts-validation.md)
fournissent des méthodes, des invariants et des points de synchronisation. Garder leur
provenance de développement. Les PV de sécurité et de reprise sur sauvegarde relèvent
respectivement de MEP-034 et MEP-072. Le rollback exercé ici est transactionnel.

## Conditions d’ouverture

| Condition | État à la préparation | Pièce à réunir |
| --- | --- | --- |
| MEP-068 | Ouvert, préparation publiée | PV conforme hors Internet sur l’installation qualifiée du candidat et preuves d’isolement applicables au clone de MEP-071. |
| MEP-031 | Réalisé, cahier consolidé | Reprendre [P0, G, R0 et PV](../technical-acceptance-protocol.md), [TEC-08/09/10](../technical-acceptance-sqlite.md) et [TEC-12](../technical-acceptance-operations.md#tec-12). |
| MEP-010 | Réalisé, contrat de contention publié | Figer la [configuration et les résultats attendus](../../operations/sqlite/contention.md) sur la version retenue. |
| MEP-040 | Réalisé, matrice et preuves publiées | Figer les [combinaisons et invariants](../../operations/sqlite/critical-conflicts-matrix.md) et leurs ordres effectifs. |
| MEP-063 | Ouvert, cycle et preuves de banc disponibles | Dépendance satisfaite, cycle livré pour le candidat exact, tâches, identités, droits, commandes et codes observables. [Registre](../../backlog/tracking/mess-e03.md). |
| Candidat, I01 et I03 | Candidat à désigner, réserves ouvertes | Version, SHA Git complet, qualification exacte, manifeste, empreintes, CPython privé admis, conformité de la pose et environnement attestés. [Réserves](../../operations/installation-prerequisites.md). |
| Instruments et paramètres | Remise autonome absente, décisions à rendre | Validation sur banc isolé, commandes finales et fiche P0 par variante. Paramètres CHG-REF-01 versionnés. Objectifs de site explicitement décidés s’ils sont requis. |

Le responsable de recette collecte les pièces et le visa d’exploitation. P0 identifie
l’exécutant habilité, l’observateur, le relecteur et l’autorité d’incident. Chaque clone
a un identifiant, une filiation, un répertoire local dédié, des tâches et ports propres,
une seule base existante et un état initial vérifié. Le dossier privé identifie les
comptes et les données fictives. Les injections exigent le périmètre et les droits
autorisés. Une entrée applicable absente rend la variante **Bloquée**.

## Paramètres de référence

Appliquer [CHG-REF-01](../../operations/operations-load-protocol.md) sans variation
implicite. REF-WIN-01 prévoit Windows Server 2022 x64, 2 vCPU, 4 Gio de RAM, disque
local 40 Gio, Python 3.13 x64 privé, Waitress et Caddy. Consigner les versions, le
stockage et l’espace libre effectifs. Toute différence forme une variante identifiée.

| Élément | Règle de référence |
| --- | --- |
| Répétitions | Trois séries indépendantes, chacune dans l’ordre 1, 2, 4 clients. Neuf clones initiaux distincts, un par couple série/palier. |
| Cycle | 4 lectures successives puis 1 écriture, un Coach/session/passation par client. Notes initiales [5, non noté], première note 0/5/10 en rotation, aucune finalisation dans la boucle. |
| Cadence | Maximum un cycle par seconde et par client. Si le cycle dure plus d’une seconde, repartir après sa fin, sans rattrapage. Connexion et CSRF hors mesure. |
| Fenêtres | Échauffement 60 s puis 300 s mesurées. Cesser la production puis drainer 60 s. Timeout instrumental 30 s par appel, sans rejeu automatique. |
| Workers | Une instance par worker. Remises générale et récupération, chacune une passe/minute sans chevauchement ni `--watch`. Une échéance due au début de la fenêtre, au départ quotidien prévu (02:00 America/Toronto sur le banc). |
| SQLite | Même fichier existant local API/workers, DELETE, FULL (`synchronous=2`), `busy_timeout=5000`, `foreign_keys=1`, `locking_mode=normal`, `read_uncommitted=0`. DEFERRED, autocommit=True, ATOMIC_REQUESTS=False, CONN_MAX_AGE=0 et CONN_HEALTH_CHECKS=False. |
| Injections | Hors nominal, barrières explicites. Verrou court libéré après 200 ms. Verrou prolongé tenu jusqu’au résultat, avec libération à 30 s et essai interrompu si résultat absent. |

Maintenir G-A/G-S/G-N, quatre Coachs Alpha avec équipes et runs indépendants, Beta
témoin, une invitation, une récupération et une échéance due. Préparer chaque
répétition pour son créneau réel sans changer l’horloge ni rafaler des passes manquées.
Inclure l’effet SQLite des Logs HTTP, des files et des échéances.

## Résultats et décisions de site

- **Conformité de référence.** Dans le nominal, zéro refus métier, erreur technique,
  perte, corruption ou double effet. Dans les variantes, appliquer les refus et
  invariants exacts de la [matrice](matrice.md) et vérifier R0.
- **Observations.** Mesurer activité réelle, latences, débit, ressources, files,
  indisponibilité et reprise dans les conditions décrites. Tracer les trous et écarts.
  Quatre clients et une fenêtre de 300 s bornent la portée des résultats.
- **Objectifs MESS.** Produit et exploitation décident, s’ils sont requis, des
  volumes, de la charge contractuelle, d’une durée de stabilité additionnelle, des
  budgets de latence/débit/erreur, de la disponibilité et de la durée de redémarrage.
  Figer la méthode, la fenêtre, l’objectif et son autorité avant la variante
  correspondante. Aucun seuil de site n’est renseigné. [C11](../../operations/installation-prerequisites.md#objectifs-dexploitation--c11).

Le 12 décembre 2026, le responsable produit a autorisé la publication des cinq
livrables et la réalisation du [lot minimal](instruments.md#décision-produit-du-12-décembre-2026).
Le 13 décembre 2026, le responsable produit a approuvé la v1.0.1 et autorisé
la publication. La préparation se clôt après CI du SHA publié et vérification
de la remise reconstruite à partir de ce SHA. Le PV de recette et la clôture
de MEP-071 restent conditionnés à l’exécution sur le candidat, à la résolution
des écarts et aux preuves de la DoD. [Banc et autorisation](validation-banc.md#autorisation-et-remise-v101).

## Plan et revue du préparatoire

Le diff prévu concerne cinq documents internes MEP-071. Ses dépendances directes
sont les contrats TEC, SQLite et cycle, et ses références transitives concernent
le runtime, l’API, les jeux FON et SMTP. Vérifier sur le diff réel le plan
documentaire, le rapprochement des scénarios et des liens, la limite de 200 lignes,
les secrets et l’intégrité du dépôt. Les tests de composant, d’intégration,
les parcours E2E, les couvertures et les migrations ne s’appliquent pas à ce diff de prose.
Le futur banc de l’instrumentation approuvée a ses propres validations.

La revue s’appuie sur le README, les règles agents, la charte, la DoD, la stratégie
de tests, les fondamentaux et le contrat API/OpenAPI. Le dossier documente une
recette interne. Les entrées publiques, contrats et statuts du registre sont conservés.
