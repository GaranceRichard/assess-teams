# MEP-026 — Mise à jour de l’application REF-WIN-01

[Critères F14](../backlog/source/mess/f14.md#mep-026--automatiser-la-mise-à-jour-de-lapplication) ·
[Maintenance O06](operations-lifecycle.md#o06--maintenance) ·
[Cycle MEP-063](installation-cycle.md) · [Sauvegarde MEP-064](sqlite-backup.md).

## Préparation du changement — MEP-026

- Périmètre : orchestrer l’avance d’un couple de versions autorisé sur une instance Windows REF-WIN-01, avec le runtime privé déjà admis par MEP-024.
- Objectif : réduire les opérations manuelles et garantir une sauvegarde vérifiée ainsi qu’une reprise diagnostiquée après migration.
- Effets attendus : préparer une release par empreinte, drainer les tâches, sauvegarder le couple précédent, vérifier la compatibilité SQLite, migrer et redémarrer la nouvelle version.
- Risques : exécuter un package altéré, accepter un historique incompatible, exposer les secrets, reprendre avec le mauvais couple ou laisser une mise à jour incomplète redémarrer.
- Vérification : exercer les refus de package, de sauvegarde et de migration, contrôler les données et le diagnostic sur un clone propre à MEP-026 et mesurer les limites de qualification.
- Fichier : `scripts/distribution/installation_upgrade.py`
- Fichier : `scripts/distribution/upgrade_release.py`
- Fichier : `scripts/distribution/upgrade_assets.py`
- Fichier : `scripts/distribution/upgrade_backup.py`
- Fichier : `scripts/distribution/upgrade_scheduler.ps1`
- Fichier : `scripts/distribution/cycle_scheduler.ps1`
- Fichier : `scripts/distribution/cycle_windows.py`
- Fichier : `scripts/distribution/installation_cycle.py`
- Fichier : `scripts/distribution/installation_release.py`
- Fichier : `scripts/distribution/python_wheelhouse.py`
- Fichier : `scripts/distribution/package_assemble.py`
- Fichier : `scripts/distribution/initialize_sqlite.py`
- Fichier : `scripts/distribution/installation_database.py`
- Fichier : `backend/tests/test_distribution_upgrade.py`
- Fichier : `backend/tests/test_distribution_upgrade_integrations.py`

## Plan de validation

Commencer par l’orchestration, le verrou, les versions, les transitions de maintenance et
les refus avant et après l’arrêt. Vérifier ensuite les intégrations directes MEP-024/061
(package, reçu, wheels, assets), MEP-063 (drainage et changement des actions du Planificateur),
MEP-064 (création et vérification indépendantes du lot), MEP-062 (configuration de production,
graphe Django et transaction SQLite réelle) et MEP-025 (diagnostic de la release redémarrée).
Les dépendances transitives démontrées sont le runtime CPython, le chargeur MEP-021, les fichiers
et ACL Windows, Caddy, Waitress, les statiques et les commandes de remise. Le banc traverse
le cycle d’exploitation, le service HTTPS et SQLite. Les parcours navigateur de développement
ne pilotent pas le Planificateur. Aucun contrat React/API ni modèle ne change.
Le pré-push et la CI appliquent les campagnes de leur matrice sur le diff réel.

## Préparer le changement autorisé

Identifier les SHA Git complets et les manifestes de départ et d’arrivée. Sur le poste de
préparation, confirmer la direction avec `git merge-base --is-ancestor $oldSource $newSource`
et approuver le couple exact selon O06. Conserver ses empreintes par le canal de confiance
MEP-024. La commande Windows compare l’empreinte de départ au plan installé et exige l’identité
distincte du package d’arrivée. Elle refuse une baisse du numéro de version. Pour les builds
qui partagent encore `0.0.0`, l’ordre du couple approuvé donne la direction. L’hôte hors ligne
n’a besoin ni du dépôt Git ni d’un service de versions.

Utiliser les outils de préparation fiables et le runtime privé du cycle. Vérifier les ACL de
la release et de la racine de sauvegarde, l’espace pour le package posé, le lot et sa vérification,
et la possibilité d’ouvrir les invites de credentials Windows des deux comptes en cours.
Fermer les accès utilisateurs pendant l’opération, immobiliser les producteurs hors Planificateur
dont la purge et inventorier les fichiers externes. Consigner l’autorisation, l’état initial et
le point de retour applicable selon O06. Les confirmations de la commande attestent ces gestes.
Les fichiers externes à conserver sont ajoutés par `--required-file` avec chemin absolu.

## Exécuter la mise à jour

Depuis une console d’exploitation, reprendre le [lanceur du guide](installation-guide.md).
Pointer `$package`, `$gate.Source` et `$gate.ManifestSha256` vers le candidat d’arrivée
préalablement vérifié. Reprendre l’admission du runtime de la version en service.

```powershell
Invoke-AssessTool upgrade @($package, '--state', $control,
  '--from-manifest-sha256', $oldManifestSha256, '--source', $newSource,
  '--manifest-sha256', $newManifestSha256, '--runtime-admission', $admission,
  '--maintenance-confirmed', '--private-storage-confirmed', '--ca-file', $ca)
```

L’admission et son empreinte restent celles de la release en service. L’intégrité, le format
REF-WIN-01, les wheels hors ligne, les fichiers historiques de migration et la capacité à préparer
les assets sont contrôlés avant l’arrêt. Le package et les wheels sont posés par empreinte dans
`paths.releases`. L’installateur garde la release de départ. La configuration, les chemins de
persistance et les identités Windows restent en place. Les fichiers frontend et statiques gérés
suivent la version, avec refus des fichiers divergents ou des collisions. Les statiques tiers
hors inventaire géré sont conservés.

La commande utilise le verrou du cycle et inscrit `upgrade.pending` dans le contrôle privé.
Elle draine Caddy, Waitress et les tâches, puis appelle O07 depuis le backend de départ. Le lot
inclut les fichiers de la release, ses dépendances, le plan, la configuration Caddy et les fichiers
externes déclarés. La vérification indépendante relit ce lot fermé avec l’ancre créée par la capture.
L’adaptateur O07 utilise les chemins d’import explicites du runtime privé pour le schéma de référence.
Le plan de migration est vérifié en lecture seule sur la copie. Seules les migrations Django
vers l’avant et atomiques sont admises. La commande vérifie de nouveau l’arrêt et l’identité du
fichier SQLite avant de migrer sur place, via MEP-062 sans bootstrap. Après activation des assets,
le Planificateur met à jour les actions avec les comptes, ACL et déclencheurs déjà enregistrés.
Les mots de passe sont saisis dans les invites Windows et le Planificateur les traite en mémoire.
Le démarrage attend MEP-025 puis une passe réussie de chaque worker de remise.

| Résultat | Geste d’exploitation |
| --- | --- |
| `updated`, code 0 | Conserver le rapport, l’ancre du lot et la trace `upgrade-*.jsonl`. Exécuter les observations O03 et les lectures/écritures fictives de recette avant de rouvrir l’accès. |
| `failed` avant arrêt | Contrôler le couple et ses ancres, le runtime, l’installation de départ, les assets et le périmètre. La release préparée peut rester sur disque. |
| Arrêt, lot ou plan de migration refusé | Garder l’instance en maintenance. Contrôler les processus résiduels, les rapports et le lot privé. Aucune migration de la base active ne démarre. |
| Migration, assets, Planificateur ou démarrage en échec | Garder l’accès filtré et conserver le marqueur, la trace et le lot. Vérifier l’état réel des tâches. Suivre O02/O06 et l’intervention autorisée pour le couple constaté. |

Pour un retour après mise à jour achevée, conserver aussi l'empreinte de la trace finale
et suivre le [parcours MEP-065](installation-rollback.md).

Le marqueur bloque un démarrage ordinaire et une nouvelle mise à jour. Un échec de diagnostic après
démarrage déclenche le drainage MEP-063. En cas d’interruption brutale ou de drainage incomplet,
contrôler l’état effectif et terminer l’arrêt selon O02. Si la trace s’arrête avant l’étape
`migration`, l’exploitant peut, sous O06, archiver le marqueur après avoir confirmé l’arrêt,
le plan d’origine et la compatibilité du couple de départ. À partir de l’étape `migration`,
déterminer le couple effectif et suivre la procédure d’intervention autorisée. Les lots et les
traces ne contiennent aucun mot de passe du Planificateur. Les lots de sauvegarde demeurent privés.

## Qualification indépendante

Les 52 tests ciblés Windows couvrent le cycle, les refus MEP-026, la migration SQLite réelle,
la sauvegarde de la version précédente, le schéma O07 et le diagnostic. Le test de migration
échouée écrit une ligne dans la transaction avant de lever une erreur et compare la base active
octet pour octet. Le test de lot altéré refuse une base sauvegardée remplacée après vérification.
Les tests utilisent des racines dédiées à MEP-026, avec données fictives. Après correction de
la collecte sous paramètres de production, les huit tests MEP-026 passent, ainsi que les
huit tests de pose et les vingt-trois tests de wheelhouse.

Le 7 décembre 2026, le banc Windows AMD64 10.0.26300 a utilisé CPython 3.13.17, Caddy 2.11.9
et Waitress 3.0.2 sur son instance jetable. Les archives MEP-024 ont été reconstruites et
vérifiées séparément.

| Lot de banc | SHA Git | SHA-256 du manifeste |
| --- | --- | --- |
| Départ | `d85d99ba46d0f52a50ed9ea4c1e1771770d4e373` | `6681820bdcd4c02584e81f07f66a0f1cfe5c0f539b8164e6a611666a209da3b7` |
| Arrivée | `409fddc9abe0c7f0e22ba5bb00070e815c1ff372` | `c9ec438cdd38603eae1c267bf4a3d6b88df1b74bc5fa1d721d1acb4ff0b934a4` |

Les deux poses annoncent `NETWORK_ATTEMPTS=0`. Le banc refuse une ancre externe erronée et
le préflight public refuse l’absence de décision I01. Les neuf sondes MEP-025 passent avant
et après la mise à jour. La trace mesure 129,9 s entre le début du drainage et la fin du
diagnostic. Le lot est vérifiable après redémarrage. L’organisation fictive, la configuration
originale et le fichier persistant sont relus. Le couple de packages partage le même graphe
de migrations produit. Les tests SQLite exercent une migration supplémentaire et son échec.

Le banc a piloté de vrais processus avec un adaptateur de tâches isolé. La réinscription
des actions COM sous les deux comptes de service, leurs ACL, la recette du couple exact
et le filtrage sur la cible restent à exercer sous I01/I03.

## Revue documentaire et DoD

La préparation a précédé les travaux. Le contrat O06, le cycle, la continuité, les index
et les consommateurs MEP-065/066 renvoient à la procédure. Le README expose le nouveau
point d’entrée d’exploitation. Revue des règles agents, charte, DoD, tests, fondamentaux
et OpenAPI. Le contrat HTTP, les modèles et les migrations produit n’évoluent pas.
L’assemblage MEP-024 inclut la procédure dans la documentation du lot hors ligne.
Le pré-push et la CI indépendante appliquent le plan du diff réel. I01 et I03 gardent
leurs preuves et décisions propres. Le registre conserve le statut Ouvert.
