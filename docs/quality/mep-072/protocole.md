# MEP-072 — Protocole de recette de reprise

Préparation approuvée et publiable sur décision produit du 12 décembre 2026. **MEP-072 Ouvert, date N/A.** I01, I03 et C11 restent ouverts.
[Contrat F20](../../backlog/source/mess/f20.md#mep-072--exercer-la-sauvegarde-la-restauration-et-le-rollback) ·
[Cahier MEP-031](../technical-acceptance-recovery.md) · [REP-REF-01](../../operations/operations-continuity.md#protocole-de-référence-rep-ref-01) ·
[Guide MEP-066](../../operations/operations-guide.md) · [matrice](matrice.md) · [PV vierge](pv.md).

## Ouverture

Les répétitions ci-dessous appartiennent à la qualification MESS sur site.
Appliquer les [décisions R3 et R10](../autonomie-mess/arbitrages.md). La restauration effective
et la cohérence transactionnelle restent dues sans classement exhaustif des commits.
TEC-16 F3 est reporté et obligatoire avant livraison de la première évolution réelle du schéma.

- MEP-031, MEP-064 et MEP-065 sont acquis au registre. Établir le PV MEP-068 du candidat exact et l’aptitude MEP-027 sur cette remise. Vérifier les interfaces MEP-026 et MEP-063 consommées. [Registre recette](../../backlog/tracking/mess-e04.md) · [registre exploitation](../../backlog/tracking/mess-e03.md).
- Ouvrir chaque variante avec [P0](pv.md#dossier-douverture), rôles habilités, sources fictives et destinations distinctes sur NTFS local. Vérifier ACL effectives, place disponible, filtrage hors Internet, origines/ports propres, PKI et relais limité aux boîtes de recette.
- Préparer deux chaînes pour chacune des trois répétitions indépendantes R1/R2/R3 : **candidat → O07 en écriture → clone O08**, et **précédente → O06 vers candidat → clone MEP-065 sur précédente**. Retrouver l’état initial indépendant à chaque répétition. Réserver des copies et destinations jetables pour les refus. Les bases des autres recettes sont exclues.
- Remettre hors ligne les deux packages authentifiés, les fiches, leurs références et les instruments approuvés. Préparer chaque source à partir des procédures fournies, avec initialisation et jeu G-R. Sur une destination, poser les composants et collecter les statiques. Réserver une base absente, auxiliaires compris. L’initialisation et le bootstrap sont réservés aux sources. [Guide de pose](../../operations/installation-guide.md) · [cycle](../../operations/installation-cycle.md#préparer-une-instance).

## Sélection des deux packages sur le poste de préparation

1. À la constitution du candidat final, identifier son SHA complet et rechercher une précédente réellement
   livrable. Exiger des SHA et manifestes distincts, un numéro de version non décroissant à l’aller et une même admission
   privée pour O06/MEP-065. Vérifier `git merge-base --is-ancestor $oldSource $newSource` (code 0).
   Comparer les fichiers `backend/*/migrations/*.py` entre les deux SHA. Conserver inventaire, différences et
   empreintes. Les migrations historiques doivent rester identiques. Relever les nouvelles feuilles et les
   opérations attendues en avant, atomiques, avec leurs effets sur les données de G-R.
2. Retrouver ou assembler les deux remises format 2 par MEP-024 à partir des SHA exacts et de leurs
   composants vérifiés. Contrôler les deux archives (SHA-256 et taille), le reçu externe, SHA Git et
   manifeste, puis l’arbre extrait avec le vérificateur indépendant. Remettre ancres et vérificateur par le
   canal de confiance séparé. Confirmer les capacités O07/précédente et O06/O08/MEP-065/cycle sur les
   remises qui les exécutent. [Assemblage, reçu et vérification MEP-024](../../operations/autonomous-package/protocol.md).
3. Avant remise, vérifier sur banc isolé hors ligne la pose, les reçus, l’admission, le schéma effectivement
   appliqué et MEP-025 pour les deux versions. Confirmer le plan O06 sur copie vérifiée et la disponibilité
   des octets de départ pour O08/MEP-065. Rapprocher la qualification exacte du candidat et les preuves
   MEP-032/068 applicables. Consigner le résultat et le visa dans [P0](pv.md#dossier-douverture).
   Garder un couple non admissible ou une preuve incomplète à l’état Bloqué.

## Console PowerShell

Utiliser une console par instance. Renseigner les variables depuis [P0](pv.md#dossier-douverture).
Capturer code, UTC et sorties après chaque appel, dans le relevé protégé. Arrêter sur code ou état inattendu. L’exploitant
authentifie les deux packages avec le vérificateur indépendant et l’admission effective.

```powershell
$ErrorActionPreference = 'Stop'
$gate = @{ Verifier = $verifier; Source = $source; ManifestSha256 = $manifestSha256
           Runtime = $runtime; RuntimeAdmission = $admission
           RuntimeAdmissionSha256 = $admissionSha256 }
& $verifier -Package $package -Source $source -ManifestSha256 $manifestSha256 `
  -Runtime $runtime -RuntimeAdmission $admission -RuntimeAdmissionSha256 $admissionSha256
if ($LASTEXITCODE -ne 0) { throw 'Package ou runtime refuse' }
function Invoke-AssessTool {
    param([string]$Tool, [string[]]$Arguments)
    & (Join-Path $package 'scripts/distribution/invoke-package.ps1') @gate `
      -Tool $Tool -ToolArguments $Arguments
}
function Invoke-AssessCycle { Invoke-AssessTool cycle (@('--state', $control) + $args) }
$python = Join-Path $runtime 'python.exe'
$backend = Join-Path $release 'package/backend'
$wheels = Join-Path $release 'site-packages'
$backupEntry = "import runpy,sys; sys.path[:0]=sys.argv[1:3]; del sys.argv[1:3]; runpy.run_module('tools.sqlite_backup',run_name='__main__')"
$required = @()
foreach ($file in $requiredPaths) { $required += @('--required-file', $file) }
```

Attendre code 0 et conserver le résultat et les ancres reçues séparément. Recalculer les
paramètres lors d’un changement de package, de release ou d’instance. La liste `$requiredPaths`
est ordonnée et absolue, propre à chaque étape. Une liste vide exige un inventaire sans externe.

Sur destination, l’exploitant utilise le package de la version qui doit être installée, le JSON et
l’admission. Pour MEP-065, copier d’abord la release précédente conservée à son emplacement
par empreinte avec package, wheels posées et reçu originaux. Préparer les racines sur cette base.

```powershell
$identity = @('--configuration', $configuration, '--source', $source, '--manifest-sha256', $manifestSha256)
$runtimeArgs = @('--runtime-admission', $admission, '--runtime-admission-sha256', $admissionSha256)
Invoke-AssessTool plan (@($package) + $identity + @('--prepare'))
if ($LASTEXITCODE -ne 0) { throw 'Preflight refuse' }
Invoke-AssessTool install (@($package) + $identity + $runtimeArgs)
if ($LASTEXITCODE -ne 0) { throw 'Pose refusee' }
```

Exiger `installed` et un reçu conforme. Conserver la pose incomplète isolée en cas de refus.
Sous l’identité API du clone, utiliser son JSON et sa release posée pour collecter les statiques.
Vérifier les variables de configuration concurrentes selon [MEP-021](../../operations/configuration/unique-loading.md#utilisation-et-frontière-de-responsabilité).
Attendre code 0, conserver le relevé et arrêter sur écart. Reprendre la console exploitant.

```powershell
$env:ASSESS_CONFIG_FILE = $configuration
$env:DJANGO_SETTINGS_MODULE = 'config.settings_production'
$manage = 'import sys; sys.path[:0]=sys.argv[1:3]; from django.core.management import execute_from_command_line; execute_from_command_line([sys.argv[0], *sys.argv[3:]])'
& $python -I -S -B -c $manage $backend $wheels collectstatic --noinput
```

## TEC-14 — Capturer et vérifier O07

1. Sur chaque source candidate, créer et relire A. Appliquer le palier à **deux Coachs** [CHG-REF-01](../../operations/operations-load-protocol.md#charge-applicative-définie), sessions/passations distinctes. Quatre lectures puis une note (0/5/10 en rotation), cadence maximale un cycle/s/client. Connexion hors mesure, échauffement 60 s, mesure 300 s, déclenchement O07 à +60 s de la mesure, puis drainage. Utiliser la [remise MEP-071](../mep-071/instruments.md#remise-hors-ligne-à-produire) une fois vérifiée. Prévoir une instance de chaque worker avec une passe par minute sans chevauchement et une échéance due au début de la fenêtre. Relever appels, effets observables, passes, sondes O03 et décalage réel. Appliquer les bornes de CHG-REF-01.
2. Exploitant O07, Python et wheels de la source. Geler version, configuration, migrations et fichiers externes, avec écritures SQLite actives. `$configuration` désigne la source et son `paths.backups` privé, séparé et inscriptible.

```powershell
& $python -I -S -B -c $backupEntry $backend $wheels create --config $configuration `
  --private-storage-confirmed --inventory-confirmed --progress @required
```

3. Attendre code 0, `VERIFIED <UUID> manifest_sha256=<SHA> restore_qualified=false`. Ancrer UUID et SHA séparément. Vérifier le lot fermé par la commande suivante, avec son chemin `$bundle` et l’ancre `$pointSha`. Après code 0, transférer le **répertoire fermé complet** (nom UUID conservé) vers `$transferRoot`, distinct, protégé et inscriptible. Relancer la vérification avec la même ancre sur la copie.

```powershell
& $python -I -S -B -c $backupEntry $backend $wheels verify $bundle `
  --private-storage-confirmed --expected-manifest-sha256 $pointSha
if ($LASTEXITCODE -ne 0) { throw 'Lot refuse avant transfert' }
$transferred = Join-Path $transferRoot $point
if (Test-Path -LiteralPath $transferred) { throw 'Destination de transfert occupee' }
Copy-Item -LiteralPath $bundle -Destination $transferred -Recurse -ErrorAction Stop
$bundle = $transferred
& $python -I -S -B -c $backupEntry $backend $wheels verify $bundle `
  --private-storage-confirmed --expected-manifest-sha256 $pointSha
```

4. Exiger code 0 et identité identique aux deux vérifications. Créer et relire B sur la source. Joindre la fenêtre UTC, la durée SQLite et les durées séparées de contrôle/transfert. Code 1, 2 ou 130, ou erreur au transfert : conserver l’état, isoler la copie en cause, préserver les lots valides. La copie brute d’une SQLite ouverte est interdite. [MEP-064](../../operations/sqlite-backup.md#exécuter-o07).

## TEC-15 — O08 et démarrage suspendu

1. Déclencher l’incident pour chacun des lots TEC-14 vérifiés. Après lecture autorisée du lot fermé, faire viser point, destination et liste des absences/effets externes. Sans visa, arrêter avant l’appel. Préserver l’état antérieur, vérifier l’arrêt O02 des composants de la destination et limiter ses accès au contrôle. Poser les mêmes octets attendus, avec chemins propres, copie distincte du runtime et secrets valides. Rétablir les fichiers externes selon la matrice.
2. Exploitant O08, console du clone, backend de confiance compatible `$toolsBackend`, backend installé `$backend`. Renseigner `$bundle`, `$point`, `$pointSha` autorisés et le `$required` du clone dans l’ordre privé.

```powershell
$restoreEntry = "import runpy,sys; sys.path[:0]=sys.argv[1:3]; del sys.argv[1:3]; runpy.run_module('tools.sqlite_restore',run_name='__main__')"
& $python -I -S -B -c $restoreEntry $toolsBackend $wheels --bundle $bundle `
  --point $point --expected-manifest-sha256 $pointSha --configuration $configuration `
  --application $backend --isolated-private-destination-confirmed @required
```

3. Exiger code 0, `restored`, UUID et empreintes conformes. Sur 1, 2 ou 130, garder diagnostic/phase et vérifier les témoins avant d’isoler. Après copie, préparer le cycle avec ACL MEP-063, contrôle neuf et répertoire `frontend`. L’exploitant enregistre les deux comptes distincts via les invites Windows.

```powershell
Invoke-AssessCycle prepare --configuration $configuration --source $source `
  --manifest-sha256 $manifestSha256 --runtime-admission $admission `
  --runtime-admission-sha256 $admissionSha256 --frontend-account $frontendAccount
if ($LASTEXITCODE -ne 0) { throw 'Preparation du cycle refusee' }
$scheduler = Join-Path $package 'scripts/distribution/cycle_scheduler.ps1'
$planFile = Join-Path $control 'cycle.json'
& $scheduler -Action register -PlanFile $planFile
& $scheduler -Action snapshot -PlanFile $planFile
```

4. Exiger exécution PowerShell sans erreur et cinq tâches désactivées/inactives au snapshot. Sur écart, conserver le relevé, garder le filtrage et appliquer R0. Puis démarrer avec services seuls.

```powershell
Invoke-AssessCycle start --services-only --runtime-admission $admission --ca-file $ca
if ($LASTEXITCODE -ne 0) { throw 'Demarrage du clone refuse' }
Invoke-AssessCycle status --services-only --ca-file $ca
```

5. Exiger code 0, `running-with-workers-suspended`, sondes MEP-025 réussies et trois tâches métier désactivées/inactives. Appliquer les comparaisons G-R et SMTP, puis R0. Sur échec, garder le filtrage et relever l’état effectif. [MEP-027](../../operations/sqlite-restore.md#redémarrer-et-mesurer).

## TEC-16 — O06 puis MEP-065

1. Sur chaque source G-R à la version précédente, relever A, schéma, plan, reçu et fichiers. Autoriser le couple et le point de retour. Filtrer l’accès, cantonner SMTP au relais fictif, suspendre purge et producteurs externes. O06 draine la source et crée **son propre lot O07 pré-upgrade**.
2. Exploitant O06 : lanceur et `$gate` du **candidat d’arrivée**, `$control` de la source et `$required` de ses externes. Prendre le relevé des traces avant l’appel.

```powershell
$tracesBefore = @(Get-ChildItem -LiteralPath $control -Filter 'upgrade-*.jsonl' -File -Name)
Invoke-AssessTool upgrade (@($package, '--state', $control,
  '--from-manifest-sha256', $oldManifestSha256, '--source', $source,
  '--manifest-sha256', $manifestSha256, '--runtime-admission', $admission,
  '--maintenance-confirmed', '--private-storage-confirmed', '--ca-file', $ca) + $required)
if ($LASTEXITCODE -ne 0) { throw 'O06 refuse, appliquer le diagnostic de maintenance' }
$traces = @(Get-ChildItem -LiteralPath $control -Filter 'upgrade-*.jsonl' -File -Name |
  Where-Object { $_ -notin $tracesBefore })
if ($traces.Count -ne 1) { throw 'Trace O06 ambigue' }
$upgradeTraceName = $traces[0]
$trace = Join-Path $control $upgradeTraceName
$finalEvent = Get-Content -LiteralPath $trace -Encoding UTF8 -Tail 1 | ConvertFrom-Json
if ($finalEvent.stage -ne 'completed') { throw 'Trace O06 incomplete' }
$upgradeTraceSha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $trace).Hash.ToLowerInvariant()
```

3. Exiger `updated`, O03 conforme et dernier événement `completed`. Ancrer la trace. Prendre `$point` et `$pointSha` dans `backup.id` et `backup.manifestSha256`, recoupés avec la trace. Vérifier le lot via O07 avec backend et wheels de la précédente conservée. Créer et relire B après fermeture/vérification de ce lot, puis U après constat de l’upgrade achevé.
4. Un arrêt ou échec O06 laisse lot, trace, `upgrade.pending` et état des tâches à examiner. Avant `migration`, vérifier arrêt, plan et compatibilité de départ avant levée autorisée du marqueur. Dès `migration`, faire identifier le couple effectif et décider la suite. MEP-065 exige une transition achevée et ancrée. [Diagnostic O06](../../operations/installation-upgrade.md#exécuter-la-mise-à-jour).
5. Relever l’incident, faire autoriser destination, transition, point et absences B/U. Sur le clone, poser la release précédente **conservée par O06** et collecter les statiques selon les commandes ci-dessus. Employer le même CPython privé admis que la source en lecture seule. Adapter les chemins, l’origine et les ports, le TLS, le compte du clone et les références de secrets valides suivant MEP-065. Garder les autres réglages du point. Préserver la configuration source d’O06. Rétablir les fichiers externes du point. Préparer un contrôle neuf avec `frontend`. MEP-065 prépare et enregistre le cycle. [Préparation MEP-065](../../operations/installation-rollback.md#préparer-le-clone).
6. Exploitant MEP-065 : lanceur authentifié exposant rollback. `$sourceControl` de la source achevée. `$control`, `$configuration` et `$required` du clone. `$decisionReference` opaque, de 1 à 80 caractères ASCII alphanumériques, `_.-` admis après le premier.

```powershell
Invoke-AssessTool rollback (@('--state', $sourceControl, '--clone-state', $control,
  '--configuration', $configuration, '--upgrade-trace', $upgradeTraceName,
  '--upgrade-sha256', $upgradeTraceSha256, '--point', $point,
  '--backup-sha256', $pointSha, '--authorization', $decisionReference,
  '--runtime-admission', $admission, '--frontend-account', $frontendAccount, '--ca-file', $ca,
  '--maintenance-confirmed', '--private-storage-confirmed') + $required)
```

7. Exiger code 0, `recovered-services-only`, source arrêtée, trois tâches métier du clone suspendues, rapport JSON et `rollback-*.jsonl`. Garder les marqueurs. Code 1 : inspecter phase, nettoyage et les deux états. Un clone partiel peut subsister avant drainage. En cas d’échec de drainage ou de démarrage, garder filtrage et terminer l’arrêt selon O02. Comparer puis appliquer R0.

## Revue du préparatoire

Périmètre documentaire défini avant rédaction. Contrats, liens et interfaces relus sur les sources ci-dessus.
README, règles agents, charte, DoD, stratégie, architecture et API examinés pour l’impact.
Le dossier porte sur la recette interne. Contrôles locaux documentaires. Tests de composant,
d’intégration, d’API, de migration et E2E sans objet pour ce diff. Les exercices restent à exécuter sur le candidat.
