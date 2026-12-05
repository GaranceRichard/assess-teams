# MEP-028 — Installer Assess Teams hors ligne

[Critères F16](../backlog/source/mess/f16.md#mep-028--rédiger-le-guide-dinstallation) ·
[Preuves MEP-028](installation-guide-validation.md) · [Recette TEC-01](../quality/technical-acceptance-installation.md#tec-01).

## 1. Préparer et transférer le candidat

Sur le **poste de préparation Windows**, partir d’un [package MEP-024 vérifié](autonomous-package/protocol.md).
Si le package doit être reconstruit, y préparer le frontend, les wheels et Caddy à partir des entrées
qualifiées. Remettre l’arbre format 2 et une copie fiable du checkout contenant les outils de pose.
Préparer son Python isolé `backend/.venv/Scripts/python.exe` avec Django et pip selon le
[protocole de pose](installation-components.md#utilisation). Ce Python pilote les contrôles et
fournit le pip de pose. Les processus applicatifs utilisent le Python privé admis par le MESS.

Sur **l’hôte cible**, préprovisionner le checkout fiable et le Python d’outillage à leur emplacement
final avant les contrôles. Un environnement virtuel Windows dépend du chemin de son Python de base.
Aucun téléchargement, résolution réseau pip, build frontend, Node/npm, Docker ou Vite sur cible.
Prévoir un disque local pour les données, les identités et ACL du [profil REF-WIN-01](installation-prerequisites.md),
les flux internes autorisés, le DNS, l’heure et la PKI du site. Conserver séparément les fichiers
privés. Transmettre par un canal de confiance le SHA Git complet du package et les SHA-256 du
manifeste et de l’admission. Après copie, exécuter les commandes PowerShell depuis le checkout
fiable. Continuer après un code de sortie 0 à chaque étape.

## 2. Configurer et exécuter le préflight

Reprendre l’[exemple JSON v1 fictif](configuration/unique-examples.md) et le
[contrat MEP-021](configuration/unique-contract.md). Résoudre les références relatives depuis
le dossier du JSON. Utiliser une origine HTTPS exacte, l’API sur loopback, SQLite sur disque local
et des racines React et statiques distinctes de la version posée. Retirer les variables concurrentes
du [chargeur](configuration/unique-loading.md#utilisation-et-frontière-de-responsabilité).
Provisionner le secret Django et les références TLS/SMTP requises par la configuration hors checkout
et hors package. Le compte API doit pouvoir écrire dans le dossier SQLite et lire sa configuration
privée. Le frontal lit les assets, son certificat et sa clé, avec accès refusé à SQLite et au secret Django.

Dans les commandes, les chemins sont fictifs. `$source`, `$manifestSha256` et `$admissionSha256`
désignent les trois valeurs approuvées reçues séparément. Les conserver pour toute la séquence.

```powershell
$package = 'C:\AssessTeams\staging\application'
$configuration = 'C:\ProgramData\AssessTeams\config\instance.json'
$runtime = 'C:\AssessTeams\runtime'
$admission = 'C:\ProgramData\AssessTeams\config\runtime-admission.json'
$toolPython = (Resolve-Path 'backend/.venv/Scripts/python.exe').Path

powershell -NoProfile -ExecutionPolicy RemoteSigned -File scripts/distribution/verify-package.ps1 `
  -Package $package -Source $source -ManifestSha256 $manifestSha256 -IntegrityOnly

$identity = @('--configuration', $configuration, '--source', $source,
              '--manifest-sha256', $manifestSha256)
& $toolPython scripts/distribution/installation_plan.py $package @identity
& $toolPython scripts/distribution/installation_plan.py $package @identity --prepare
```

Le plan en lecture seule peut aussi être exécuté sur le poste de préparation. La présence des
destinations y reflète cet hôte. `--prepare` valide la configuration complète, sonde l’écriture
puis crée les destinations absentes sans créer SQLite ni le runtime. Corriger une empreinte,
une collision ou des droits insuffisants avant de relancer avec les mêmes entrées approuvées.
Vérifier aussi les ACL sous les identités effectives du site. [MEP-060](installation-prerequisites.md#préparation-du-changement--finalisation-indépendante-de-mep-060).

## 3. Admettre le runtime et poser localement

Le **MESS fournit CPython** 3.13 AMD64, ABI `cp313` avec GIL, dans le répertoire privé
`paths.runtime`, avec SQLite, TLS et les données de fuseau prévues par le profil. L’autorité I01
fournit une décision versionnée et authentifiée couvrant provenance, correctifs et composants
natifs. Le dossier JSON doit identifier REF-WIN-01, la décision `admitted`, le chemin privé, la
version exacte et l’inventaire complet des fichiers et empreintes. Protéger ce répertoire par ACL.
Si le dossier, son empreinte indépendante, les fichiers ou l’ABI échouent au contrôle, arrêter avant
la pose et faire corriger le lot par l’autorité d’admission. [Précontrôle MEP-024](autonomous-package/protocol.md#vérifier-après-copie-sans-nodenpm) ·
[Protocole I01](distribution-inventory/runtime-i01-protocol.md).

```powershell
powershell -NoProfile -ExecutionPolicy RemoteSigned -File scripts/distribution/verify-package.ps1 `
  -Package $package -Source $source -ManifestSha256 $manifestSha256 `
  -Runtime $runtime -RuntimeAdmission $admission -RuntimeAdmissionSha256 $admissionSha256

$runtimeArgs = @('--runtime-admission', $admission,
                 '--runtime-admission-sha256', $admissionSha256)
& $toolPython scripts/distribution/installation_components.py $package @identity @runtimeArgs
```

Attendre `status: installed` et l’événement `completed` du journal JSONL de la tentative.
Le reçu `installation.json` accompagne `package` et `site-packages` dans
`paths.releases/<empreinte-manifeste>`. React et Swagger sont copiés aux destinations déclarées.
Après interruption, lire la dernière étape du journal et relancer sur le même lot si les fichiers
sont conformes. En cas de divergence, préserver les preuves et reprendre avec des destinations de
version propres et autorisées après avoir corrigé l’origine de l’écart. [MEP-061](installation-components.md#utilisation).

## 4. Initialiser SQLite et le premier Superadmin

Créer un fichier JSON UTF-8 privé avec les champs `username`, `email` et `password`. Le compte est
nominatif et son mot de passe est fourni via le canal privé. Restreindre le fichier par ACL à l’identité
d’initialisation. Sur une base vierge, demander explicitement le bootstrap.

```powershell
$bootstrapFile = 'C:\ProgramData\AssessTeams\config\private\bootstrap.json'
& $toolPython scripts/distribution/installation_database.py @identity @runtimeArgs `
  --bootstrap-superadmin-file $bootstrapFile
```

Attendre `status: initialized` et retirer le fichier privé après succès. Transmettre les accès par
le canal prévu. En cas d’échec, corriger la cause indiquée avant relance. Les migrations et le
bootstrap sont transactionnels. Un fichier vide laissé par un premier échec est réutilisable.
Un compte valide est conservé à la relance. Un schéma divergent ou un Superadmin inutilisable
demande un diagnostic avant de reprendre. [MEP-062](installation-database.md#exécution).

## 5. Collecter les statiques et ouvrir HTTPS pour la vérification

Sous l’identité API, reprendre `$configuration`, `$runtime` et `$manifestSha256`. Les chemins
ci-dessous reprennent le JSON fictif. Lancer Waitress au premier plan après la collecte.

```powershell
$release = Join-Path 'C:\AssessTeams\releases' $manifestSha256
$backend = Join-Path $release 'package/backend'
$dependencies = Join-Path $release 'site-packages'
$runtimePython = Join-Path $runtime 'python.exe'
$env:ASSESS_CONFIG_FILE = $configuration
$env:DJANGO_SETTINGS_MODULE = 'config.settings_production'

& $runtimePython -I -S -B -c 'import sys; sys.path[:0] = sys.argv[1:3]; from django.core.management import execute_from_command_line; execute_from_command_line([sys.argv[0], *sys.argv[3:]])' $backend $dependencies collectstatic --noinput

& $runtimePython -I -S -B -c 'import sys; sys.path[:0] = sys.argv[1:3]; from config.wsgi import application; from waitress import serve; serve(application, host=sys.argv[3], port=int(sys.argv[4]), trusted_proxy=sys.argv[3], trusted_proxy_headers={sys.argv[5]})' $backend $dependencies 127.0.0.1 8000 x-forwarded-proto
```

Préparer le certificat et sa chaîne selon la PKI du site, avec le nom DNS de l’origine et une
clé locale protégée. Installer la confiance côté clients et côté diagnostic. Enregistrer le
Caddyfile local ci-dessous sous `C:\ProgramData\AssessTeams\config\Caddyfile`. Les deux racines,
les chemins TLS, le nom et les ports doivent correspondre à la configuration effective.

```caddyfile
{
    admin off
    auto_https off
    servers {
        protocols h1 h2
    }
}
https://assess-teams.test:8443 {
    tls "C:/ProgramData/AssessTeams/config/tls/reference.crt" "C:/ProgramData/AssessTeams/config/tls/reference.key"
    @backend path /api /api/* /admin /admin/*
    handle @backend {
        reverse_proxy 127.0.0.1:8000
    }
    handle_path /static/* {
        root * "C:/AssessTeams/releases/reference/static"
        file_server
    }
    handle /assets/* {
        root * "C:/AssessTeams/releases/reference/frontend"
        file_server
    }
    handle {
        root * "C:/AssessTeams/releases/reference/frontend"
        try_files {path} /index.html
        file_server
    }
}
```

Caddy conserve le Host public et transmet un seul `X-Forwarded-Proto`. Waitress accepte cet en-tête
du pair loopback uniquement. Django vérifie le pair configuré. Le certificat explicite et
`auto_https off` évitent les demandes ACME. Sous l’identité du frontal, reprendre `$release` dans
une deuxième console, valider la configuration puis démarrer le frontal au premier plan.

```powershell
$caddy = Join-Path $release 'package/hosting/caddy/caddy.exe'
$caddyfile = 'C:\ProgramData\AssessTeams\config\Caddyfile'
& $caddy validate --config $caddyfile --adapter caddyfile
& $caddy run --config $caddyfile --adapter caddyfile
```

## 6. Vérifier et diagnostiquer

Depuis la console de pose, exécuter le diagnostic. Si le Python de contrôle ne possède pas déjà
la confiance privée, ajouter `--ca-file` et le chemin du PEM de l’autorité approuvée.

```powershell
& $toolPython scripts/distribution/installation_diagnostic.py @identity @runtimeArgs
```

Le code 0 confirme les sondes Health, OpenAPI, React, Swagger, admin et statiques ainsi que l’état
du schéma, du Superadmin et le chargement des commandes Django. Conserver le rapport expurgé.
En cas d’échec, prendre le premier code et lire les sondes du rapport. Revenir au préflight pour
10–11, à la pose pour 12, au démarrage Django pour 20 et à SQLite/bootstrap pour 21–22.
Pour 23, contrôler les commandes de la version posée. Pour 30–33, rétablir la chaîne TLS/API
ou les fichiers servis indiqués puis relancer le diagnostic en lecture seule.
[Codes MEP-025](installation-diagnostic.md#exécution).

Arrêter les deux processus de vérification au premier plan avec Ctrl+C lorsque les observations
sont terminées. Le [banc et ses limites](installation-guide-validation.md) étayent la procédure.
I03 exige encore la recette du candidat exact sur le site MESS avec le runtime I01 admis.
