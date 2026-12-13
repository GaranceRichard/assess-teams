# MEP-034 — Transport, sessions et démarrage

[Protocole](protocole.md) · [Matrice 03–05](matrice.md#transport-session-et-démarrage) · [Contrat HTTP](../../architecture/http-security.md) · [Configuration unique](../../operations/configuration/unique-loading.md).

## TEC-03 — TLS, proxy et flux

1. Sur un poste client neuf de recette, vérifier sous l’identité utilisée pour le navigateur que le magasin déclaré contient l’autorité interne. Relever nom de l’origine, chaîne, SAN, validité UTC et certificat public depuis le navigateur, sans exception. Comparer avec la pièce PKI remise hors ligne et ses ancres. Inspecter HSTS et Cache-Control depuis une requête HTTPS réussie à `/api/health/` et `/api/session/` dans l’onglet Réseau. Relever `max-age=31536000` et `private, no-store`. Une lecture anonyme de la session renvoie 403. Vérifier les versions/protocoles de transport selon D03–D05.
2. Relever sur le serveur le processus qui écoute et les interfaces, puis depuis le client les seuls ports admissibles. Dans chaque commande remplacer les entrées par les valeurs de P0. Ne pas ouvrir d’ACL pour l’essai.

```powershell
$publicOrigin = [uri](Read-Host 'Origine HTTPS exacte du clone P0')
$wsgiPort = [int](Read-Host 'Port Waitress du plan du clone')
# Sur le serveur du clone, sous l’identité habilitée
Get-NetTCPConnection -State Listen -LocalPort $wsgiPort |
  Select-Object LocalAddress,LocalPort,OwningProcess
# Depuis le poste client de recette
Test-NetConnection -ComputerName $publicOrigin.DnsSafeHost -Port $publicOrigin.Port
Test-NetConnection -ComputerName $publicOrigin.DnsSafeHost -Port $wsgiPort
```

Pour un relevé reproductible sans cookies, confirmer d’abord la présence de `curl.exe` dans l’inventaire et utiliser sa vérification TLS native ou le navigateur de P0. L’appel GET ne suit pas les redirections. Le corps de santé reste hors des preuves.

```powershell
& curl.exe --silent --show-error --proto '=https' --output NUL --write-out 'HTTP=%{http_code}\n' "$($publicOrigin.GetLeftPart([UriPartial]::Authority))/api/health/"
$LASTEXITCODE
```

Rapprocher connexions et collecte D05 de [MEP-068](../mep-068/protocole.md#démonstration-réseau-à-préparer-avec-lexploitation-mess). Observer frontal joignable et Waitress limité au loopback. Si le frontal a le même port sur une autre interface, identifier chaque écoute par adresse et processus. Une sonde TCP ne démontre pas la validation TLS.

3. L’opérateur PKI charge un profil de certificat négatif à la fois selon sa procédure de clone, sous le même nom et la même route. Dans un profil client propre, constater le motif précis pour racine non reconnue, expiration et SAN différent. Garder les clés privées dans le stockage prévu. Revenir au certificat nominal et attester la confiance. Exercer le renouvellement puis la révocation via le dispositif interne D04. Mesurer l’intervalle entre arrêt et retour O01, et vérifier le sort de l’ancien certificat selon la politique approuvée. Un profil, un point de mesure ou une procédure de révocation absente bloque le sous-cas.
4. Le réseau exécute les cartes D03/D05 approuvées sur banc isolé. À partir d’une requête de santé sans credentials, comparer HTTP sûr et une écriture HTTP sans credentials sur le chemin de session. Relever le premier refus et l’URL exacte de redirection sans la suivre. Tester le Host non autorisé et les indicateurs de proxy par les deux pairs du banc, une variation à la fois. Le PV doit identifier le pair réellement vu par Django, la décision de Caddy et la valeur de protocole effectivement remise. La confiance de qualification s’appuie sur `REMOTE_ADDR`, et les en-têtes transmis par un client sont remplacés par le frontal. Un pair non fiable avec indication de protocole, un protocole invalide ou multiple, un Host non autorisé et un pair fiable HTTP sans protocole sont refusés à la frontière Django (400). Un pair fiable annonçant HTTP conduit à 301 en lecture sûre et 400 pour l’écriture. Le nominal HTTPS conserve l’origine publique configurée.
5. Les chemins de pose au premier plan et de cycle Windows peuvent traiter différemment les en-têtes avant Django. Le [plan MEP-063](../../../scripts/distribution/cycle_plan.py) lie Waitress au loopback et configure le frontal avec TLS et les redirections automatiques désactivées. Un TCP fermé ou un refus de frontal prouve cette frontière seulement. Pour les variantes qui doivent atteindre Django, exiger le banc de deux pairs avec cartes hors ligne, provenance et journaux de transmission approuvés, sans listener backend exposé au réseau client ni nouvelle route. À défaut, relever la frontière prouvée et bloquer les variantes non observables. Le besoin est soumis dans le [protocole](protocole.md#moyens-et-décision-produit).

Pour R0, retirer les profils, règles et certificats de test seulement, rétablir la chaîne nominale, relire santé/session et témoins réseau. Rapprocher un écart avec le point de terminaison, le certificat servi, la confiance client ou la frontière Waitress/Django documentée.

## TEC-04 — Client HTTPS natif et refus CSRF

Sur le clone strictement identifié par P0, employer Windows PowerShell et la confiance Windows déjà provisionnée. Utiliser une console dédiée sans transcript de corps ni traces réseau brutes. Le bloc fait un appel à la fois, sans redirection, et garde cookies et données en mémoire. `Content` sert à comparer des projections fictives. Écrire dans le PV seulement les champs nécessaires.

```powershell
$publicOrigin = [uri](Read-Host 'Origine HTTPS exacte du clone P0')
if ($publicOrigin.Scheme -ne 'https' -or $publicOrigin.PathAndQuery -ne '/' -or
    $publicOrigin.UserInfo -or $publicOrigin.Fragment) { throw 'Origine P0 invalide' }
$base = $publicOrigin.GetLeftPart([UriPartial]::Authority)
$jar = [System.Net.CookieContainer]::new()

function Invoke-RecetteHttp {
  param([string]$Route, [string]$Method = 'GET', [hashtable]$Body,
        [string]$Origin, [string]$Referer, [string]$Csrf, [pscredential]$Basic)
  if ($Route -notmatch '^/api/' -or $Route -match '[\\#]') { throw 'Route API attendue' }
  $request = [System.Net.HttpWebRequest]::Create([uri]($base + $Route))
  $request.Method = $Method
  $request.AllowAutoRedirect = $false
  $request.CookieContainer = $jar
  if ($Origin) { $request.Headers['Origin'] = $Origin }
  if ($Referer) { $request.Referer = $Referer }
  if ($Csrf) { $request.Headers['X-CSRFToken'] = $Csrf }
  if ($Basic) {
    $pair = '{0}:{1}' -f $Basic.UserName, $Basic.GetNetworkCredential().Password
    $request.Headers['Authorization'] = 'Basic ' +
      [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($pair))
  }
  if ($null -ne $Body) {
    $request.ContentType = 'application/json'
    $bytes = [Text.Encoding]::UTF8.GetBytes(($Body | ConvertTo-Json -Depth 8 -Compress))
    $request.ContentLength = $bytes.Length
    $stream = $request.GetRequestStream()
    try { $stream.Write($bytes, 0, $bytes.Length) } finally { $stream.Dispose() }
  }
  try { $response = $request.GetResponse() }
  catch [System.Net.WebException] {
    $response = $_.Exception.Response
    if ($null -eq $response) { throw 'Transport ou confiance TLS en échec' }
  }
  try {
    $reader = [IO.StreamReader]::new($response.GetResponseStream())
    try { $content = $reader.ReadToEnd() } finally { $reader.Dispose() }
    [pscustomobject]@{
      Status = [int]$response.StatusCode
      Correlation = $response.Headers['X-Correlation-ID']
      RetryAfter = $response.Headers['Retry-After']
      Content = $content
    }
  } finally { $response.Dispose() }
}
```

1. Dans le navigateur dédié à G-A, relever les attributs des cookies sur GET anonyme, login et logout. La session est `Secure; HttpOnly; SameSite=Lax`, chemin `/`, sans domaine partagé. Le CSRF est `Secure; SameSite=Lax`, sans HttpOnly, chemin `/`, sans domaine partagé. Au logout vérifier la suppression et ses attributs. Les valeurs restent privées.
2. Ouvrir séparément la session du client natif. Saisir les credentials fictifs via l’invite privée. Vérifier rotations par booléen, sans afficher les valeurs.

```powershell
$anon = Invoke-RecetteHttp '/api/session/'
if ($anon.Status -ne 403) { throw 'Témoin anonyme inattendu' }
$initialCsrf = $jar.GetCookies($publicOrigin)['csrftoken'].Value
$account = Get-Credential -Message 'Compte fictif du clone P0'
$login = Invoke-RecetteHttp '/api/session/login/' -Method POST -Origin $base -Csrf $initialCsrf -Body @{
  username = $account.UserName
  password = $account.GetNetworkCredential().Password
}
Remove-Variable account
if ($login.Status -ne 200) { throw 'Connexion témoin refusée' }
$csrf = $jar.GetCookies($publicOrigin)['csrftoken'].Value
[bool]($csrf -and $csrf -ne $initialCsrf)
Remove-Variable initialCsrf
$before = Invoke-RecetteHttp '/api/session/'
$initialPalette = ($before.Content | ConvertFrom-Json).interface_palette
$alternate = if ($initialPalette -eq 'blue') { 'green' } else { 'blue' }
$payload = @{ interface_palette = $alternate }
$nominal = Invoke-RecetteHttp '/api/session/' -Method PATCH -Origin $base -Csrf $csrf -Body $payload
$restore = Invoke-RecetteHttp '/api/session/' -Method PATCH -Origin $base -Csrf $csrf -Body @{
  interface_palette = $initialPalette
}
```

3. Vérifier `200` et la palette sur le nominal et le retour. Puis répéter la même opération avec un seul paramétrage par cas.

| Cas | Arguments de l’appel `Invoke-RecetteHttp '/api/session/' -Method PATCH -Body $payload` | Attendu |
| --- | --- | --- |
| Jeton absent | `-Origin $base` | 403 |
| Jeton malformé | `-Origin $base -Csrf 'jeton-invalide'` | 403 |
| Origine étrangère | `-Origin 'https://rec-origine.example.test' -Csrf $csrf` | 403 |
| Referer de la même origine, sans Origin | `-Referer "$base/" -Csrf $csrf` | 200 |
| Referer étranger, sans Origin | `-Referer 'https://rec-origine.example.test/' -Csrf $csrf` | 403 |

Après chaque appel, relire `GET /api/session/` avec le même `$jar` et comparer `interface_palette` et identité. Un 403 avec session invalide ou une variabilité du transport n’est pas une preuve CSRF. Les origines de test restent des valeurs d’en-têtes. Toutes les connexions HTTPS se font vers l’origine du clone P0. Réappliquer la palette initiale après le 200 de la variante Referer. Conclure avec `Invoke-RecetteHttp '/api/session/logout/' -Method POST -Origin $base -Csrf $csrf`, attendre 204 puis 403 sur GET session et fermer la console. Relever le code, le motif sûr, l’attribut et la corrélation.

## TEC-05 — ACL et démarrage des consommateurs

Après authentification du lot et admission I01, reprendre `$configuration`, `$runtime`, `$release`, `$backend`, `$dependencies` et `$runtimePython` du [guide de pose §5](../../operations/installation-guide.md#5-collecter-les-statiques-et-ouvrir-https-pour-la-vérification). Ouvrir sous l’identité API/workers, sur le clone P0. La configuration privée est sélectionnée indépendamment de l’emplacement de la console.

```powershell
$env:ASSESS_CONFIG_FILE = $configuration
$env:DJANGO_SETTINGS_MODULE = 'config.settings_production'
function Invoke-RecetteDjango {
  & $runtimePython -I -S -B -c 'import sys; sys.path[:0] = sys.argv[1:3]; from django.core.management import execute_from_command_line; execute_from_command_line([sys.argv[0], *sys.argv[3:]])' $backend $dependencies @args
}
Invoke-RecetteDjango check --deploy
$LASTEXITCODE
```

1. Avec `whoami.exe` et `icacls.exe CHEMIN_P0` (un chemin réel par invocation), attester identité et ACL. Couvrir ancêtres, répertoires runtime/releases, configuration et fichiers secrets, clé/certificat frontal, contrôle et socket Caddy, SQLite/auxiliaires, statiques, temporaires, logs et sauvegardes. Examiner les ACL effectives et les groupes hérités. Sur fichier fictif de test ou clone arrêté, ouvrir sous chaque identité visée en lecture/`FileMode.Open` sans afficher d’octet, fermer immédiatement et relever accès ou refus. Pour une preuve de droit d’écriture en répertoire, créer et retirer un témoin vide dans le seul répertoire d’essai approuvé. Confirmer que frontal, utilisateurs ordinaires et compte lecture n’obtiennent pas les droits de l’API sur SQLite et les secrets. Examiner package, assets et diagnostics pour la présence de valeurs sensibles sans en recopier ni en calculer l’empreinte.
2. Relever `check --deploy` nominal, code 0 et seules alertes W005/W021 admises. Vérifier les sondes du [diagnostic](../../operations/installation-diagnostic.md). Capturer références et états métier/files avant essai à partir d’acteurs autorisés.
3. Arrêter les consommateurs selon le [cycle](../../operations/installation-cycle.md#exploiter-linstance). Isoler le relais de recette. Dans une copie privée du JSON au même emplacement relatif, appliquer une modification à la fois. Retirer `secrets.django_key_file`, pointer vers un fichier inexistant, fournir une valeur faible privée exclusivement fictive, passer `http.origin` à HTTP, proposer un `/0` dans `http.proxies`, activer `smtp.starttls` et `smtp.ssl`, proposer une valeur finie pour `journals.activity`, puis fournir séparément une entrée historique concurrente (voir [exemples MEP-054](../../operations/configuration/unique-examples.md)). Employer le même sélecteur invalide pour chaque consommateur ciblé. Le lanceur approuvé ou les settings doivent refuser avant tout effet. Relever la première frontière avec code et diagnostic expurgé.
4. Avec la configuration invalide, appeler `check --deploy`, puis les trois commandes manuelles de la [fiche SMTP](smtp.md#passer-les-commandes-sur-le-package). Pour l’API, utiliser la commande Waitress au premier plan du guide §5 sous l’identité prévue avec le même sélecteur invalide, frontal et tâches arrêtés. Initialiser les chemins du guide puis vérifier que le sélecteur est encore celui de la variante avant lancement. Si le cycle authentifié refuse déjà l’admission, noter ce premier refus et distinguer les constats effectués via les entrées directes publiées. Aucun processus durable, port ouvert, appel SMTP, migration, objet métier ou notification nouvelle. Si un consommateur démarre, arrêter l’essai sur le clone isolé et consigner un échec. Rétablir la référence approuvée et la vérifier avant la variante suivante.
5. Pour la rotation, conserver en mémoire une session active et les références privées de liens d’invitation/récupération valides. Suivre [MEP-009](../../operations/configuration/startup-security.md#rotation-et-révocation) sous l’autorité sécurité. Après mise à jour coordonnée, vérifier l’invalidation, l’accès via nouvelle session, l’intégrité de l’historique et une remise contrôlée. Mesurer de l’arrêt à l’O01 réussi. R0 conserve la nouvelle clé et le nouveau credential approuvés en cas de rotation. Fermer les consoles et supprimer seulement les variantes privées de test selon la politique du site.
