# Reconstruction et vérification MEP-024

[Contrat et plan](README.md). Toutes les commandes partent du worktree propre du SHA complet
retenu, sur le poste de préparation. Les sorties doivent être absentes. Python de
préparation, pip, Node/npm et Git sont distincts du runtime d’exploitation.

## Entrées

- Sources commitées propres, version existante `package.json`, schéma MEP-021 et migrations.
- Sous-artefact MEP-058 qualifié : contrôler son SHA-256 externe puis `verify.mjs`.
- Quinze wheels originaux MEP-059 : `python_wheelhouse.py verify`.
- Caddy 2.11.9/Go 1.27.3 et notices MEP-057, préparés par la commande ci-dessous.

Le runtime est fourni séparément par le MESS. Son dossier d’admission est
une entrée du précontrôle d’installation. L’assemblage applicatif n’en dépend
pas. [Admission du runtime](../distribution-inventory/runtime-i01-protocol.md).

## Préparer Caddy

```powershell
backend/.venv/Scripts/python.exe scripts/distribution/package_caddy.py `
  --cache .cache/mep-024/caddy-cache --output build/mep-024/caddy --fetch
```

`--fetch` autorise uniquement la collecte sur le poste de préparation. Sans cette option,
la même commande exige un cache complet et ne contacte aucun serveur. Les URLs sont celles
des tables MEP-057 ; archives, h1 Go et textes originaux sont contrôlés avant inclusion.
La préparation conserve ZIP original, checksums, SBOM, binaire, licence Caddy, licence Go
et notices de chaque module. Les archives de sources Go restent au cache hors package.

## Frontend normal au même SHA

Utiliser le générateur MEP-058 existant, jamais le build Pages. Si les entrées Swagger
sont inchangées par rapport à une remise qualifiée, recopier ses sorties dans un staging
neuf : contenu de `static/swagger-ui/`, puis les trois `provenance/*-stats.json` à sa racine.
Comparer préalablement les empreintes des entrées originales à celles du checkout.
Puis exécuter :

```powershell
node scripts/distribution/frontend-artifact.mjs build/mep-024/swagger-input build/mep-024/frontend
node scripts/distribution/verify.mjs build/mep-024/frontend
```

Cette commande refait le build normal par le mécanisme propriétaire et enregistre le SHA
courant ; aucune recompilation Swagger n'est nécessaire aux entrées identiques.
Si une entrée Swagger, frontend ou configuration change, appliquer la requalification
MEP-058 correspondante ; le présent assemblage n'accorde aucune nouvelle qualification.

## Assembler le package applicatif

```powershell
$source = (git rev-parse HEAD).Trim()
backend/.venv/Scripts/python.exe scripts/distribution/package_assemble.py `
  --source $source --frontend build/mep-024/frontend `
  --caddy build/mep-024/caddy --output build/mep-024/assess-teams-application
```

Sorties : arbre, ZIP relu octet pour octet et reçu `.receipt.json` externe contenant
SHA source, SHA-256 du manifeste, SHA-256 et taille ZIP. Le manifeste couvre chaque fichier,
les sources Git, versions/provenances/destinations, notices, [outils et pip du lot cible](tooling.md),
prérequis runtime et état des preuves I01/I03. Les statiques Django/admin/DRF restent dans les wheels originaux ;
aucun collectstatic, création SQLite ou installation n'est réalisé.

Les dates ZIP sont fixées au 1980-01-01. Les composants exécutables sont reproductibles
aux mêmes entrées ; les diagnostics Webpack et la version de compression peuvent modifier
l'identité binaire globale. Aucune égalité entre archives à entrées différentes n'est promise.

## Vérifier après copie sans Node/npm

Transmettre le SHA source et le SHA-256 du manifeste par un canal de confiance distinct.
Utiliser une copie fiable de `verify-package.ps1`, depuis la source Git identifiée ou après
contrôle de son propre SHA-256 ; un vérificateur reçu avec une archive non authentifiée
ne s'authentifie pas lui-même.

```powershell
powershell -NoProfile -File scripts/distribution/verify-package.ps1 `
  -Package <arbre-copie> -ManifestSha256 <sha256-manifeste> -Source <sha-git> -IntegrityOnly
```

Avec `-IntegrityOnly`, le code 0 atteste l’intégrité du package. Les archives
historiques au format 1 restent à ce niveau. Le package format 2 vérifié
avant installation requiert `-Runtime` (répertoire local absolu),
`-RuntimeAdmission` (JSON séparé) et `-RuntimeAdmissionSha256` (empreinte
obtenue par un canal de confiance). L’autorité d’admission fournit le JSON
au format 1, avec `profile` égal à `REF-WIN-01`, `decision` à `admitted`,
`runtimeRoot` égal au chemin de déploiement privé, `version` exacte,
`authority`, `reference` et `provenance`. La référence identifie la décision
couvrant les correctifs, composants natifs et conditions d’usage. `files`
inventorie le répertoire intégral par `path` relatif, `size` en octets et
`sha256`. Le SHA indépendant lie la décision à ces fichiers. Les ACL du
site protègent ce répertoire contre les écritures entre contrôle et pose.

Le vérificateur refuse l’absence du runtime ou du dossier vérifiable,
les fichiers inattendus ou altérés, une architecture différente et un
interpréteur hors profil. Il lance le Python approuvé par chemin absolu
et vérifie sa version, son ABI, son GIL et ses chemins d’import privés.
Le [lanceur de la remise](tooling.md#utiliser-le-lot) applique ce contrôle avant d’utiliser le
même runtime pour les commandes de pose et d’exploitation. La qualification cible reste distincte.

Sur le poste de préparation, `package_verify.py` ajoute le contrôle des
fichiers Git et des sous-artefacts. `--runtime`, `--runtime-admission` et
`--runtime-admission-sha256` délèguent au même précontrôle PowerShell.

## Tests

```powershell
backend/.venv/Scripts/python.exe -m unittest discover -s scripts/distribution -p test_python_wheelhouse.py -v
npm run build:demo
$env:MEP024_CANDIDATE = '<arbre-reel-assemble>'
backend/.venv/Scripts/python.exe -m unittest discover -s scripts/distribution -p test_package_refusals.py -v
Remove-Item Env:MEP024_CANDIDATE
```

Les dix tests wheels existants et dix tests portables d'assemblage sont exécutés par le
gate repository existant, sans changement de sélection CI. Les contre-épreuves d'intégration
utilisent uniquement des copies temporaires du candidat réel désigné ; la référence reste
inchangée. La CI Linux ne dispose pas de cet artefact de préparation Windows externe et
ne prétend pas rejouer cette qualification locale. Le pré-push et sa CI indépendante restent
requis selon leur plan effectif. Aucun statut canonique n'est modifié.
