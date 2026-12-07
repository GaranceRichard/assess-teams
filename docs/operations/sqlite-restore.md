# MEP-027 — Restauration isolée de SQLite

[Contrat F15](../backlog/source/mess/f15.md#mep-027--restaurer-les-données-sqlite) ·
[Protocole O08 et REP-REF-01](operations-continuity.md#o08--restauration-et-retour-au-service).

## Préparation du changement — MEP-027

- Périmètre : restaurer un point MEP-064 dans une base SQLite neuve sur un clone distinct de MEP-026, puis vérifier le service par MEP-063 et MEP-025.
- Objectif : préserver les données existantes et rendre mesurables le point récupéré et le retour du service sur le clone.
- Effets attendus : point explicitement sélectionné et lié à une empreinte de confiance, vérification du lot et du couple application/schéma, création exclusive d'une copie contrôlée et démarrage diagnostiqué avec les tâches suspendues.
- Risques : lot altéré, substitution de point ou de version, alias de destination, écrasement concurrent, démarrage sur copie incomplète et réémission SMTP.
- Vérification : contrôler les vrais refus sans écriture sur la source ni sur le témoin ; exercer le point A et l'absence de B sur trois clones, mesurer selon MEP-022 et contrôler l'API et le frontal avec les tâches désactivées.
- Fichier : `backend/tools/sqlite_restore.py`
- Fichier : `backend/tools/sqlite_restore_destination.py`
- Fichier : `backend/tools/sqlite_backup_schema.py`
- Fichier : `scripts/distribution/installation_cycle.py`
- Fichier : `scripts/distribution/cycle_controller.py`
- Fichier : `backend/tests/test_sqlite_restore.py`
- Fichier : `backend/tests/test_distribution_cycle.py`

Le plan de retour local couvre d'abord la commande et les refus SQLite, puis l'intégration réelle
avec un lot MEP-064, l'inventaire des données, les migrations, les transitions MEP-063 et les
sondes MEP-025. Le banc Windows est le parcours système concerné. Les tests navigateur de
développement ne pilotent ni la restauration ni le Planificateur. Les gates de livraison
recalculent leur plan depuis le diff, avec la sélection transverse applicable aux scripts
de distribution. La qualification MESS exhaustive reste liée à son candidat exact.

La procédure utilise les fichiers déjà posés sur le clone, le runtime natif et une destination
locale protégée. Les preuves indépendantes doivent préciser les réserves I01/I03. Les décisions
de bascule, de reprise SMTP et les objectifs C11 relèvent des autorités du protocole MEP-022.

Le vérificateur de schéma MEP-064 doit exécuter son processus de référence aussi avec le
CPython embarqué. Rendre explicites les chemins du code de confiance et des wheels posées
dans ce processus, puis vérifier le même résultat avec le Python de développement et le
runtime embarqué. Le format, la capture et les critères du lot MEP-064 restent ceux d'O07.

Le diagnostic MEP-025 exige le jeu exact de tables applicatives et refuse les vues
ou déclencheurs supplémentaires. O08 applique ce contrôle avant installation de la copie.
Le test injecte une table indépendante dans un lot O07 dont les contrôles réussissent et
vérifie que la restauration refuse le schéma incompatible avec le démarrage.

## Préparer la reprise O08

Sur un hôte isolé, l'autorité désigne le clone, l'UUID du lot et son SHA-256 de manifeste
conservé séparément à la capture. Elle approuve la liste des commits et des effets externes
postérieurs qui manqueront sur le clone. L'exploitant contrôle les ACL du lot, de son parent,
de la destination et des journaux de preuve. Garder l'accès au frontal limité aux vérificateurs
et suspendre les producteurs et sorties SMTP. Préserver l'état antérieur par O02, puis
choisir un chemin SQLite neuf dans une racine de données propre au clone.

Poser la même version et les mêmes ressources que celles de l'inventaire MEP-064, avec
le runtime et les wheels déjà disponibles. Préparer les statiques, le TLS et une configuration
MEP-021 réservée au clone, avec ses chemins, ses ports, ses accès privés et ses secrets valides.
Les chemins configurés du clone sont distincts de ceux de la source. Les fichiers persistants
supplémentaires du lot sont restitués et contrôlés séparément. Fournir leurs chemins sur le clone
par `--required-file` dans l'ordre de l'inventaire privé. Le vérificateur lit les fichiers du lot
comme des données.

## Restaurer la base

Lancer le Python privé avec les wheels posées. `$toolsBackend` désigne la racine backend
du code de confiance fournissant MEP-027 et les entrées de schéma compatibles avec le lot.
`$installedBackend` désigne le backend de la version posée sur le clone. Ils peuvent
coïncider pour un lot produit avec la version qui livre MEP-027.

```powershell
$entry = "import runpy,sys; sys.path[:0]=sys.argv[1:3]; del sys.argv[1:3]; runpy.run_module('tools.sqlite_restore',run_name='__main__')"
$selection = @('--bundle', $bundle, '--point', $point, '--expected-manifest-sha256', $selectedManifestSha256)
& $python -I -S -B -c $entry $toolsBackend $wheels @selection --configuration $cloneConfig --application $installedBackend --isolated-private-destination-confirmed
if ($LASTEXITCODE -ne 0) { throw "Restauration refusee ($LASTEXITCODE)" }
```

L'outil vérifie l'empreinte et l'UUID choisis, puis réutilise MEP-064 pour la provenance,
l'inventaire, l'intégrité, les invariants et le schéma de référence. Il compare les octets
de l'application, du frontal, des statiques et du runtime posés ainsi que les versions
Python, Django et SQLite. MEP-063/025 contrôlent le reçu MEP-061, les dépendances et le
démarrage applicatif.

L'outil refuse toute base ou auxiliaire SQLite déjà présent à la destination. Il contrôle
la copie et l'installe en une opération exclusive sur un volume local avec liens
physiques, NTFS sur le profil Windows. Les ACL de la copie proviennent du répertoire
de données préparé. L'empreinte de la base installée avant démarrage identifie les
octets récupérés. Le JSON expurgé contient l'UUID, les empreintes publiques, la
fenêtre de capture et les durées monotones de la restauration. Le code 1 désigne un
refus, le code 2 une saisie invalide et le code 130 une interruption. Les causes fixes
incluent `RESTORE_POINT_MISMATCH`, `MANIFEST_ALTERED`, `DATABASE_ALTERED`,
`APPLICATION_VERSION_MISMATCH`, `DESTINATION_NOT_ISOLATED` et `DESTINATION_EXISTS`.
Garder le clone isolé après un échec ou une interruption. Vérifier l'état de sa
destination avant toute nouvelle tentative et utiliser un nouveau chemin si elle existe.

## Redémarrer et mesurer

Après la copie, préparer et enregistrer le cycle [MEP-063](installation-cycle.md#préparer-une-instance)
sur le clone. Pour cette base, le cycle MEP-063/025 lit le schéma et le compte
initial déjà restaurés. La copie est démarrée avec ce schéma et ce compte.
Dans le même environnement PowerShell que le cycle :

```powershell
Invoke-AssessCycle start --services-only --runtime-admission $admission --ca-file $ca
Invoke-AssessCycle status --services-only --ca-file $ca
# Répétition sur le clone après un premier démarrage réussi.
Invoke-AssessCycle restart --services-only --runtime-admission $admission --ca-file $ca
```

Exiger `running-with-workers-suspended`, le succès des sondes MEP-025 et les trois
tâches inactives et désactivées. Relire la base en lecture seule. Rapprocher le jalon A,
l'absence de B et l'inventaire des commits concurrents avec les journaux, les lignées,
les passations, les résultats, les files et les fichiers requis. Pour chaque commit,
vérifier que ses écritures, son activité et son intention sont présentes ensemble
ou absentes ensemble. Consigner les écarts et leurs effets externes dans la preuve privée.

Selon [MEP-022](operations-continuity.md#mesures-et-bornes), démarrer un
`[Diagnostics.Stopwatch]` au déclenchement UTC de l'incident, avant la décision.
Relever les temps cumulés de décision, arrêt, vérification/copie, démarrage, sondes
et contrôle final des données. Arrêter le chronomètre au dernier contrôle réussi.
Sur un essai interrompu, relever la durée écoulée et la phase en cause.
Identifier le dernier commit retrouvé par son UTC observée et calculer l'écart
avec l'UTC de l'incident. Joindre la précision retenue, la fenêtre de capture,
les observations d'interruption de service et les effets des commits absents.
Ces mesures décrivent les essais. Les objectifs RPO/RTO MESS relèvent de C11.

Arrêter la destination avec MEP-063 après les contrôles. Avant toute reprise des
tâches, rapprocher les acceptations du relais avec les intentions de remise récupérées
et traiter les situations incertaines sous autorisation explicite.
