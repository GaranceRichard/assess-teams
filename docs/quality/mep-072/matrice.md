# MEP-072 — Matrice des variantes et des preuves

[Protocole et commandes](protocole.md) · [PV vierge](pv.md) ·
[MEP-031, TEC-14 à TEC-16](../technical-acceptance-recovery.md) ·
[P0, G-R et R0](../technical-acceptance-protocol.md).

Sur site, créer un PV par ligne applicable et par répétition. Les variantes de refus sont indépendantes. Figer la
commande exacte, les valeurs, le code, le témoin, le point d’injection et sa limite avant action.
Les diagnostics supposent que les entrées franchissent les contrôles qui précèdent la frontière visée.

## Nominaux

| ID / répétitions | Actions | Attendu et pièces |
| --- | --- | --- |
| TEC-14 N / R1, R2, R3 | O07 create pendant CHG-REF-01 à deux clients, verify avant et après transfert du lot fermé. | Codes 0, UUID inédit, SHA exact, inventaire complet, ACL, octets identiques sur stockage distinct. Source cohérente, traces des appels et effets observables et temps séparés. Relier au TEC-15 N du même index. |
| TEC-15 N / R1, R2, R3 | Incident simulé, point autorisé, O08 sur clone neuf, services seuls. | Codes 0, JSON `restored`, SQLite intègre, FK sans violation. A présent et B absent. Cohérence transactionnelle des effets observables, provenance et incertitudes documentées. HTTPS, données, fichiers, trois tâches suspendues, mesures et rapprochement SMTP. |
| TEC-16 N / R1, R2, R3 | O06 de la précédente au candidat, sur trois autres sources. B/U distincts après le lot pré-upgrade. MEP-065 sur trois clones différents. | Codes 0, trace complète liée au lot, états de version/schéma/configuration/données attendus. A présent, B/U absents du clone et conservés sur source arrêtée. Reçu de la précédente, fichiers, sondes, files et mesures. |

## Refus et points d’arrêt

| ID | Entrée et action | Diagnostic attendu et preuve |
| --- | --- | --- |
| TEC-14 F1 | Sous le compte O07, lancer create vers un répertoire privé réservé à l’essai dont l’ACL refuse la création. | Code 1, `INVALID_OR_UNREADABLE_INPUT` à la création refusée par l’OS. ACL et identité constatées. Aucun lot terminé. |
| TEC-14 F2 | Lancer create avec volume/quota dédié dont l’espace libre est inférieur ou égal à deux fois la taille SQLite plus l’inventaire. | Code 1, `INSUFFICIENT_SPACE` au précontrôle. Consigner calcul et capacité. Libérer la contrainte dédiée, puis revérifier l’espace. |
| TEC-14 F3 | `create --progress`, Ctrl+C dans la console dédiée pendant la capture constatée et avant fermeture. `verify` sur l’incomplet s’il existe. | Code 130 `INTERRUPTED`, code 1 au contrôle de l’incomplet. Signal, phase et absence de reçu. Une capture déjà achevée ne valide pas cette variante. |
| TEC-15 F1 | Modifier le manifeste d’une copie jetable sans modifier l’ancre d’origine. Présenter la copie à O08. | Code 1, `MANIFEST_ALTERED`. Comparer les empreintes et vérifier que la destination est intacte. |
| TEC-15 F2 | Retirer sur une copie jetable un fichier requis référencé, puis lancer O08. | Code 1, `MISSING_FILE`. Prouver le manque, le manifeste inchangé et l’absence de copie installée. |
| TEC-15 F3 | Présenter à O08 le lot d’épreuve du montage ci-dessous, accepté par O07. Garder l’application, le runtime et toutes les entrées compatibles avec le lot. | Code 1, `RELEASE_SCHEMA_MISMATCH`. Vérifier lot et destination avant/après, et relever l’unique écart de schéma. |
| TEC-15 F4 | Point sans décision valide : arrêt opératoire. Cas technique séparé : présenter un UUID valide différent du nom du lot autorisé à O08. | Pour l’arrêt, trace de la décision manquante et preuve d’absence d’appel. Pour le mauvais point, code 1 `RESTORE_POINT_MISMATCH`. |
| TEC-15 F5 | Destination distincte avec création SQLite refusée par l’ACL effective, autres contrôles satisfaits. | Code 1, `INVALID_OR_UNREADABLE_INPUT` à l’ouverture exclusive ou `DESTINATION_INSTALL_REFUSED` si seul le lien final est refusé. ACL et frontière constatées, destination intacte. |
| TEC-15 F6 | Utiliser une destination témoin occupée, une fois avec une base, une fois avec un auxiliaire. | Code 1 `DESTINATION_EXISTS`. Empreinte à froid et état du témoin préservés. |
| TEC-16 F1 | Altérer un fichier géré d’une copie jetable du package d’arrivée et appeler son vérificateur indépendant. Variante séparée : présenter une release précédente divergente à MEP-065. | Code 1 de l’entrée d’intégrité ou du rollback. Refus avant exécution du package non authentifié ou avant drainage/installation du clone, état SQLite préservé. |
| TEC-16 F2 | Garder trace achevée et ancres, déplacer le lot attendu de la racine d’une source jetable vers la quarantaine privée. Lancer MEP-065. | Code 1, refus à la récupération du snapshot. Aucun drainage source ni copie installée, même si le contrôle du clone a une trace partielle. |
| TEC-16 F3 | Reporté en 1.0 sans écart réel, non exécuté. Appliquer la contre-épreuve code/schéma ci-dessous. Comparer le diagnostic de la version précédente sur son schéma puis sur celui du candidat. | Code 21 MEP-025 sur le témoin incompatible, vérifications de configuration, d’admission et de pose passées. Garder distincte la preuve du retour MEP-065 sur son lot lié à O06. |
| TEC-16 F4 | Variante O06 : incompatibilité de migrations, échec transactionnel ou de service pendant O06 avec injection approuvée. | Code 1 sur refus contrôlé, phase et état effectif. Sur interruption externe, relever le mode d’arrêt et la dernière phase. Maintenir les barrières et appliquer O06. MEP-065 exige une trace achevée. |
| TEC-16 F5 | Sur deux essais, fournir une empreinte attendue de trace erronée ou présenter un autre point valide à MEP-065. | Code 1, `upgrade-trace-anchor` ou `upgrade-point-mismatch`. Refus avant drainage ou installation SQLite, lots et témoins préservés. |

Chaque refus exige le diagnostic prévu et l’absence d’effet interdit. Comparer source, lots valides,
destination et témoins avant/après. Arrêter sur fuite, corruption, écart métier, injection incontrôlée
ou réserve insuffisante. Isoler les incomplets. Les injections, leurs bornes et le montage de schéma
requièrent une entrée approuvée. L’incompatibilité de package seule laisse le cas de schéma ouvert.

## Montage minimal de contre-épreuve avant remise

**TEC-15 F3, contrôle de schéma O08.** Le projet prépare deux clones fictifs neufs de la même
remise authentifiée. Poser le même runtime, les mêmes ressources et des bases initialisées avec les
mêmes migrations. Le premier est le témoin compatible. Dans la constitution du second, une fois
O02 vérifié et avant toute capture, faire créer dans la seule base jetable une table indépendante
vide avec `CREATE TABLE mep072_temoin (id INTEGER PRIMARY KEY)`, sans lien, vue ni déclencheur. Cet objet de fixture
est extérieur au schéma géré. Le projet fixe et documente le chemin et le geste de préparation,
puis compare les objets, les migrations et les témoins G-R. Un écart supplémentaire invalide le montage.

1. Capturer chaque source par O07 avec la bonne release. Vérifier chaque lot avec l’ancre générée
   par sa capture, code 0. Conserver les deux UUID et manifestes. O07 admet cette table
   indépendante. Les packages, migrations du produit, lots fermés et ancres restent intacts.
2. Sur deux destinations neuves distinctes, poser la même release, restituer les mêmes catégories
   de fichiers et appliquer la commande O08 du protocole. Le témoin doit donner `restored`, code 0.
   Pour le lot d’épreuve, exiger code 1 et `RELEASE_SCHEMA_MISMATCH`. Ce contrôle compare les
   tables/vues de la copie vérifiée à la référence de la release, avant son installation.
3. Joindre le différentiel exact de schéma, les preuves O07 et O08 et l’absence du SQLite de
   destination et de ses auxiliaires après refus. Conserver les sources et lots de fixture pour
   vérification. Un échec antérieur impose de corriger la préparation. [Périmètre schéma O08](../../operations/sqlite-restore.md) ·
   [contrôle livré](../../../backend/tools/sqlite_restore.py).

**TEC-16 F3, ancienne release et schéma du candidat.** Lorsque deux packages authentifiés
présentent un écart réel (migration ajoutée et appliquée par exemple), préparer avec O07/O08
deux bases de diagnostic fermées, chacune produite et restaurée par sa release. Poser les
composants de la précédente avec son reçu original, puis préparer deux configurations de lecture
pour MEP-025. Garder les réglages et chemins d’assets équivalents. Seul le chemin SQLite
diffère. Utiliser les bases de diagnostic, réservées à ce contrôle. Lancer le bloc `diagnose`
ci-dessous avec le lanceur et les ancres **de la précédente**. Aucun cycle de l’ancienne version
n’est démarré sur la nouvelle base.

- Contrôle : sur le schéma précédent, les sondes SQL, compte et workers doivent passer.
  Avec les services arrêtés, un éventuel code 30 intervient après ces sondes.
- Contre-épreuve : sur le nouveau schéma, exiger code 21 après les contrôles 10, 11, 12
  et 20 réussis, et avant HTTPS. Relever le delta de migrations, les rapports et les empreintes
  à froid inchangées avant/après. Ce diagnostic utilise le même contrôle de migrations que
  MEP-065. [Contrôle MEP-025](../../../scripts/distribution/diagnostic_runtime.py) ·
  [appel par MEP-065](../../../scripts/distribution/rollback_operation.py).
- Limite de chemin : MEP-065 choisit la release précédente et le lot pré-upgrade ancrés
  dans la trace O06 achevée. Présenter le lot post-upgrade au rollback est un refus de point,
  couvert par F5. Le lot à table indépendante est rejeté au plan O06 avant une trace achevée.
  Aucun de ces deux gestes ne démontre un refus de schéma par la commande rollback.
  Le diagnostic prouve le garde de schéma et le nominal MEP-065 prouve le chemin de retour.
  [R10](../autonomie-mess/arbitrages.md) impose un résultat concluant avant de livrer
  la première évolution réelle du schéma. Un graphe identique ne prouve aucun refus.

## Diagnostic et comparaison

- L’exploitant contrôle la source par `Invoke-AssessCycle status --ca-file $ca` et le clone repris par
  `Invoke-AssessCycle status --services-only --ca-file $ca`. Exiger 0 et état attendu. Joindre le JSON,
  l’état des processus/ports et les codes de tâches. Pour un diagnostic dédié, utiliser le lanceur,
  les ancres et la configuration de l’instance visée.

```powershell
Invoke-AssessTool diagnose @('--configuration', $configuration, '--source', $source,
  '--manifest-sha256', $manifestSha256, '--runtime-admission', $admission,
  '--runtime-admission-sha256', $admissionSha256, '--ca-file', $ca)
```

- Exiger code 0 et sondes réussies. Sur code non nul, relever étape et diagnostic, garder le clone
  isolé et suivre [la table MEP-025](../../operations/installation-diagnostic.md#exécution).
  Sous identité autorisée en lecture, renseigner `$db` avec le chemin absolu du SQLite d’un lot
  fermé vérifié ou du clone isolé, rapproché de l’UUID ou de `sqlite.file`. Renseigner `$python` avec
  l’exécutable admis. Éviter toute concurrence avec la fenêtre de capture.

```powershell
$inspect = @'
import sqlite3, sys
from contextlib import closing
from pathlib import Path
database = Path(sys.argv[1]).resolve(strict=True)
with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
    db.execute("PRAGMA query_only=ON")
    quick = db.execute("PRAGMA quick_check(1)").fetchall()
    fk = db.execute("PRAGMA foreign_key_check").fetchall()
    print("quick_check", quick, "foreign_key_violations", len(fk))
    for row in db.execute("SELECT app, name FROM django_migrations ORDER BY app, name"):
        print(*row)
if quick != [("ok",)] or fk:
    raise SystemExit(1)
'@
& $python -I -S -B -c $inspect $db
```

- Exiger code 0, `quick_check [('ok',)]`, zéro violation FK et migrations conformes. Conserver le
  relevé, les empreintes de schéma et de migrations O07/O08 et les ancres de package. Sur erreur ou
  écart, arrêter la conclusion et isoler. Utiliser les empreintes SQLite avant démarrage ou à froid.
  Sur source active, comparer les témoins métier en tenant compte des écritures prévues et tracées.
- Après verify, l’exploitant associe chaque entrée externe `kind=required` à son fichier
  `files/NNNNN` dans le lot et à un chemin neuf du clone. Pour MEP-065, passer uniquement les
  externes déclarés lors d’O06. Release, reçu, plan et Caddy suivent le guide MEP-065.
  `$fichierLot`, `$fichierClone` et `$shaFichier` proviennent du relevé privé vérifié.
  Exiger des chemins absolus sans jonctions et des ACL restrictives.

```powershell
if (Test-Path -LiteralPath $fichierClone) { throw 'Destination externe occupee' }
Copy-Item -LiteralPath $fichierLot -Destination $fichierClone -ErrorAction Stop
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $fichierClone -ErrorAction Stop).Hash -ne $shaFichier) {
    throw 'Fichier externe divergent'
}
```

- Exiger exécution PowerShell sans erreur et empreinte identique. En cas d’échec, isoler le
  fichier du clone et suspendre la reprise. Conserver les références et pièces privées.
- Relire connexion et résultats avec les rôles autorisés, puis notes, snapshots/lignées, auteurs,
  Journal, fichiers et files avec les lectures approuvées à P0. Rapprocher chaque mutation observable
  de son activité et de son intention applicables. Vérifier les états Beta. Documenter
  les absences autorisées et les écritures indécidables selon [R3](../autonomie-mess/arbitrages.md).
  Un ordre inconnu seul ne bloque pas. Un invariant invérifiable bloque, un effet partiel échoue.
- Rapprocher les intentions, états récupérés, identifiants de messages et acceptations du relais
  fictif. Une remise absente de la base reprise peut avoir été acceptée par le relais.
  Conserver le rapprochement et chaque incertitude selon [O04](../../operations/operations-lifecycle.md#o04--smtp-et-échéances).

## R0 — Arrêter, préserver, isoler

1. Arrêter la charge et l’injection, lever la contrainte OS dédiée, vérifier le drainage et garder le filtrage.
   Pour chaque instance à arrêter, utiliser le contrôle et le lanceur authentifié correspondants.

```powershell
Invoke-AssessCycle stop
if ($LASTEXITCODE -ne 0) { throw 'Arret incomplet, garder le filtrage' }
Invoke-AssessCycle status --ca-file $ca
```

2. Exiger code 0, `stopped`, zéro instance active, ports libres et tâches contrôlées. Sur échec,
   garder traces et filtrage, identifier le propriétaire du port et examiner le Planificateur avant de
   reprendre O02. Préserver source, lots, preuves et marqueurs. Garder les auxiliaires SQLite.
3. Vérifier source et témoins, isoler clones ou artefacts invalides, retirer seulement les contraintes
   d’essai levables et faire attester l’état sûr. Maintenir les workers suspendus après reprise.
   Toute remise ultérieure exige le rapprochement SMTP et une autorisation explicite.
   L’exercice ne procède à aucune bascule.
