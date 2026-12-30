# MEP-071 — Guide de la remise hors ligne

La remise accompagne le candidat identifié dans P0. Elle s’exécute sur le même
hôte que la base locale de l’essai, depuis un répertoire d’outillage distinct de
ceux du produit et du clone. L’exploitation vérifie I01, I03, les droits
d’accès, l’isolement réseau, les témoins fictifs et le cycle MEP-063 avant les
scénarios. Pour une inspection sur copies fermées, le lecteur a uniquement
besoin du droit de lecture du fichier et d’écriture dans le répertoire de preuve.

## Vérifier et ouvrir

Pour les deux compléments TEC-09, utiliser la [remise v1.1.0](validation-banc.md#remise-définitive-v110).
Pour les témoins TEC-08, utiliser la [v1.0.2 historique](validation-banc.md#autorisation-et-remise-v102)
avec ses guides. Recevoir séparément, par un canal de confiance, version, SHA Git complet,
SHA-256 du ZIP, du manifeste et de chaque permis. Utiliser les runtimes vérifiés par MEP-025.

```powershell
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $archiveSha) {
  throw 'Empreinte archive MEP-071 incorrecte'
}
Expand-Archive -LiteralPath $archive -DestinationPath $kit
$manifest = Join-Path $kit 'manifest.json'
if ((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash.ToLowerInvariant() -ne $manifestSha) {
  throw 'Empreinte manifeste MEP-071 incorrecte'
}
$identity = Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json
if ($identity.version -cne '1.1.0' -or $identity.source_sha -cne $sourceSha) {
  throw 'Version ou SHA source MEP-071 incorrect'
}
function Invoke-Recette071 {
  & $python -I -S -B (Join-Path $kit 'run.py') --manifest-sha256 $manifestSha @args
  if ($LASTEXITCODE -ne 0) { throw "MEP-071 a termine avec le code $LASTEXITCODE" }
}
Invoke-Recette071 verify
Invoke-Recette071 cases
```

Utiliser un répertoire d’extraction neuf, sous ACL. Garder le lot immuable. Créer
les preuves sous le répertoire autorisé du clone. Codes de sortie : 0 réussite,
1 refus ou contrôle non conforme, 130 arrêt clavier. Le responsable de recette
établit le verdict TEC à partir des pièces et du PV cible.

## Identité du clone et entrée privée

Placer le fichier d’autorisation dans la racine physique du clone local, avec un
chemin absolu. L’exemple ci-dessous montre les champs à renseigner pour une campagne.
`candidate` est le SHA Git complet du candidat, vérifié dans son manifeste.
`minimum_free_bytes` provient du budget de sécurité arrêté en P0.

```json
{
  "version": 1,
  "purpose": "fictional-clone",
  "isolated": true,
  "fictional": true,
  "campaign": "r1-p1",
  "authorization": "REFERENCE-P0",
  "candidate": "0000000000000000000000000000000000000000",
  "database": "data/assess.sqlite3",
  "configuration": "config/instance.json",
  "origin": "https://assess-teams.test:8443",
  "address": "127.0.0.1",
  "organizations": [1, 2],
  "minimum_free_bytes": 1073741824
}
```

L’exemple de réserve illustre le format du champ. Le dossier P0 fixe sa valeur
effective. Le fichier de configuration doit désigner le fichier SQLite absolu
correspondant et l’origine du clone. Le client ne résout pas le nom sur Internet
et emploie l’adresse privée approuvée avec contrôle TLS du nom d’origine. Le
fichier JSON d’un compte a uniquement les champs `username` et `password`.
Le remettre séparément sous ACL sans empreinte de secret dans les preuves.

Pour l’inspection d’une copie fermée MEP-033, MEP-069 ou MEP-072, employer
`"purpose": "closed-copy"` et conserver `version`, `campaign`, `authorization`,
`candidate`, `database` et `organizations`. La provenance et la cohérence de
la copie relèvent d’O07 et du dossier consommateur. L’outil refuse l’injection
et les écritures de charge avec cette autorisation.

```powershell
$permitArgs = @('--permit', $permit, '--permit-sha256', $permitSha)
$runtimeArgs = @('--backend', $backend, '--dependencies', $dependencies)
Invoke-Recette071 inspect @permitArgs --backend $backend --full --evidence avant
Invoke-Recette071 settings @permitArgs @runtimeArgs --evidence config
```

`inspect` livre les contrôles SQLite, FK, invariants de MEP-064, empreintes de
libellés/snapshots et projections métier/Journal/files. Comparer par ID et statut
d’une capture cohérente à l’autre. Les libellés sont comparables par empreinte au
sein de ces jeux fictifs. Les queues globales ne contiennent que les compteurs
et dates. Les évidences nominatives restent protégées. `settings` relève les
réglages et deux connexions Django en lecture seule au fichier existant.

## Charge et usage MEP-072

Construire le plan dans le clone et l’identifier par son empreinte dans P0.
Noms de tâches et PID proviennent du cycle MEP-063 et du Planificateur.

```json
{
  "ca": "trust/recette-ca.pem",
  "pids": [101, 102],
  "tasks": ["api", "frontend", "notifications", "passwords", "due"],
  "clients": [
    {"alias":"c1","actor":10,"run":11,"question":12,"family":13,"results_version":14,"credentials":"private/c1.json"},
    {"alias":"c2","actor":20,"run":21,"question":22,"family":13,"results_version":14,"credentials":"private/c2.json"},
    {"alias":"c3","actor":30,"run":31,"question":32,"family":13,"results_version":14,"credentials":"private/c3.json"},
    {"alias":"c4","actor":40,"run":41,"question":42,"family":13,"results_version":14,"credentials":"private/c4.json"}
  ]
}
```

Laisser les tâches du profil approuvé exécuter leurs passes. Placer l’échéance
au début de la fenêtre mesurée au créneau de référence. Après démarrage et
diagnostic, sélectionner un clone par palier dans l’ordre 1/2/4, sur chacune
des trois séries. Changer l’identité, le plan et les arguments pour chaque clone.

```powershell
Invoke-Recette071 load @permitArgs @runtimeArgs --plan charge.json --series 1 --level 1 --evidence charge
Invoke-Recette071 load @permitArgs @runtimeArgs --plan charge.json --series 1 --level 2 --rep-ref --evidence rep-ref
```

La seconde ligne est l’exercice distinct REP-REF-01 de MEP-072. Elle déclenche
O07 sur la configuration approuvée du clone, à +60 s. Les visas inventaire/
stockage privé requis par O07 doivent être consignés avant lancement et le plan
REP-REF-01 doit contenir `"o07_confirmed": true`. Utiliser
la sortie O07 et son lot avec les commandes officielles de vérification et de
restauration. La sauvegarde en cours en fin de mesure est signalée dans les preuves.
Consulter `window.json`, `events.jsonl`, `calls.json` et `summary.json`.
Le registre `calls.json` contient une issue par départ. À l’arrêt, le signal
partagé coupe les admissions et la collecte continue jusqu’aux réponses ou à
l’expiration des 60 s. Une réponse tardive collectée garde son résultat et son
écart au délai de 30 s. En l’absence de réponse fiable, l’issue est
`undetermined`. Aucun appel n’est rejoué. Une campagne interrompue ne publie
pas de débit exploitable.

Pour REP-REF-01, `o07-copy.jsonl` borne la copie. `o07-reconciliation.json`
rapproche les écritures, les logs HTTP corrélés persistés et les notes lues
avant, dans le lot authentifié et après. Le statut HTTP et la valeur d’une
note réécrite ne datent pas un commit. Reporter les cas `undetermined`
dans le PV, avec la référence au manifeste du lot fermé.

## Variantes de concurrence et arrêt

Préparer un clone isolé par variante. Suspendre les workers de l’ordonnanceur,
tout autre écrivain et les accès utilisateurs. Exécuter le mode `inject` comme
l’identité habilitée avec les vraies données fictives du scénario. Aucune
extension n’est posée dans le service. Les variantes injectées emploient les
vues Django et leurs sessions vérifiées dans les processus possédés par l’outil.
La charge nominale traverse le frontal HTTPS. Utiliser les traces SMTP du relais
autorisé pour interpréter une acceptation.

```json
{
  "workers_suspended": true,
  "background_writers_suspended": true,
  "actors": [
    {"id": 5, "credentials": "private/acteur1.json"},
    {"id": 6, "credentials": "private/acteur2.json"}
  ],
  "first": {"organization": 1, "run": 3, "question": 9, "family": 4, "evaluation": 8},
  "second": {}
}
```

La version approuvée 1.1.0 couvre les deux compléments de banc décrits dans le
[mode opératoire](mode-operatoire.md#compléments-tec-09-sur-banc). Garder `second` vide.
Pour `double_finalize`, deux acteurs et le même `run` complet en cours.
Pour `commit_rollback`, un acteur, `evaluation` et son `run` en cours déjà noté en partie.

Le tableau indique les champs conditionnels à renseigner, avec les IDs de la
matrice. Les clés de `second` remplacent les mêmes clés de `first` pour l’acteur 2.

| Famille | Champs et résultats |
| --- | --- |
| Équipe, contention et perte de processus | `organization`, `team` selon action, `operation` facultative pour l’écrivain (création d’équipe, archivage ou copie). `write_short` → succès unique. `write_busy` → 500 BUSY. `stop_transaction` → processus possédé arrêté à la barrière, aucun effet durable. |
| Passation et versions | `run`, `question`, `evaluation`, `original` pour copie historique. Attendus nommés dans la matrice. `commit_rollback` utilise la copie pour prouver le rollback du compteur et du Journal. |
| Admins | `target`, `identifier`, `email` fictif, `members` pour le retrait. Les cas sur deux Admins laissent un seul succès. Trois Admins permettent deux désactivations. |
| Récupération ou échéance | `password_job` ou `schedule`, `target` ou `team` pour la précondition modifiée. Cas par combinaison `password_reader_release`, `due_writer_exhaust`, etc. Résolution, épuisement et relire l’éligibilité ont leurs traces propres. |
| SMTP | `email_job` (UUID), une intention réellement éligible vers le seul relais fictif. `smtp_busy` ou `stop_smtp` préserve le claim après acceptation. Suivre O04 pour toute issue incertaine. |

```powershell
Invoke-Recette071 inject @permitArgs @runtimeArgs --plan variante.json --case double_copy --evidence variante
Invoke-Recette071 observe @permitArgs --plan charge.json --minutes 10 --evidence reprise
Invoke-Recette071 stop @permitArgs
```

L’observation de reprise s’exécute dans un second terminal autour de
`Invoke-AssessCycle stop`, `start` et `restart` selon MEP-063, y compris les
sondes avant et après redémarrage. Les barrages d’arrêt ciblent des processus
d’essai détenus par l’outil. Les gestes d’arrêt hôte et d’ordonnancement suivent
le mode opératoire MEP-063. Rapprocher `before.json` et `after.json`, les PID,
les ordres, les refus, les états protégés et les preuves SMTP avant le verdict.

Pour arrêter, poser le signal `STOP-MEP071` avec la dernière commande ou
utiliser Ctrl+C sur l’instrument. Vérifier les sorties et les preuves de fermeture.
Isoler toute base suspecte et appliquer R0. Un timeout client laisse l’effet
indécidable jusqu’à relecture. Garder les preuves et le signal pour ce clone.
Une nouvelle tentative part d’un clone initial autorisé.
