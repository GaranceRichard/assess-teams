# MEP-029 — Reprendre les sources et reconstruire le package applicatif

[Critères et refus F16](../../backlog/source/mess/f16.md#mep-029--documenter-le-transfert-le-fork-et-la-licence-apache-20)
· [Règles de fork et de redistribution MEP-006](../../legal/redistribution.md)
· [Protocole d’assemblage MEP-024](../autonomous-package/protocol.md).

Le repreneur part d’un SHA Git complet et retrouve la version produit, les verrous,
les scripts et les notices dans le même arbre. Le poste de préparation construit
le frontend normal et assemble le package applicatif. L’installation MESS relève
du précontrôle MEP-024 et du dossier d’admission du runtime externe.

## Préparation et vérification

Le guide couvre la copie des sources, le build normal, l’assemblage et la remise
des attestations au repreneur. Le risque principal est d’assembler des composants
de provenance différente, d’omettre des notices ou de recopier des éléments privés.
La vérification part d’un clone neuf, compare les entrées et les inventaires des
artefacts disponibles, puis exerce la vérification du package et les refus pertinents.
Le plan de livraison documentaire couvre les statiques et la CI indépendante.
La reconstruction exige une intégration avec les générateurs et vérificateurs
existants. Les campagnes backend, frontend et navigateur ne sont pas nécessaires
pour ce diff documentaire, sans modification d’un comportement utilisateur.

## Reprendre une version dans un fork

Sur le poste Windows de préparation, utiliser Git, Node, npm et le Python
de préparation. L’exemple utilise Node 24.20.0, npm 11.19.0 et Python 3.12.10.
Les wheels livrés viennent de MEP-059, avec leurs propres versions et empreintes.

```powershell
$source = 'e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f'
git clone --no-local --no-checkout https://github.com/GaranceRichard/assess-teams.git assess-teams-reprise
Set-Location assess-teams-reprise
git switch -c fork/reprise $source
git status --porcelain
git rev-parse HEAD
(Get-Content package.json -Raw | ConvertFrom-Json).version
node scripts/run-powershell.mjs scripts/bootstrap/frontend.ps1
node scripts/run-powershell.mjs scripts/bootstrap/backend.ps1
```

Vérifier que le statut est vide, le SHA exact et la version affichée `0.0.0`.
Le même parcours s’applique depuis un miroir de confiance ou un dépôt local.
Pour faire évoluer le fork, commiter les modifications et conserver les mentions
applicables selon [les règles MEP-006](../../legal/redistribution.md#créer-un-fork-notamment-au-mess).
Réexaminer les droits et les notices des ressources ou dépendances modifiées,
puis reconstruire au SHA du fork. Le manifeste rattache les sources, les migrations
et les commandes de gestion livrées à ce SHA. Garder la configuration d’installation,
les données et les secrets hors du dépôt, du staging et de l’archive.

## Reconstruire avec les entrées disponibles

Récupérer l’arbre MEP-024 avec son reçu externe. Comparer le SHA-256 du manifeste
à celui transmis par un canal de confiance et vérifier le SHA-256 du ZIP avant
extraction. Les empreintes de `web/manifest.json` et `hosting/caddy/manifest.json`
doivent correspondre à `inputs.frontendManifestSha256` et
`inputs.caddyManifestSha256` dans le manifeste MEP-024.

```powershell
$reference = 'C:\preuves\mep-024\assess-teams-application'
node scripts/distribution/verify.mjs "$reference/web"
if ($LASTEXITCODE) { throw 'Artefact frontend refuse' }
$web = Get-Content "$reference/web/manifest.json" -Raw | ConvertFrom-Json
foreach ($item in ($web.sourceInputs + $web.preparationInputs)) {
    if ((Get-FileHash -LiteralPath $item.path -Algorithm SHA256).Hash -ne $item.sha256) {
        throw "Entree differente : $($item.path)"
    }
}
```

Avec les mêmes entrées, reprendre les statiques Swagger et leurs diagnostics de
construction. En cas d’écart, revoir les entrées modifiées et appliquer le
[protocole MEP-058](../frontend-distribution/README.md) avant réutilisation.
Utiliser un staging et des sorties absents. Le générateur relance le build normal. L’assembleur vérifie les wheels verrouillés et
Caddy. Si Caddy manque, le [protocole MEP-024](protocol.md#préparer-caddy) décrit
sa préparation depuis le cache ou la collecte sur le poste de préparation.

```powershell
New-Item -ItemType Directory build/mep-029/swagger-input
Copy-Item "$reference/web/static/swagger-ui/*" build/mep-029/swagger-input -Recurse
Copy-Item "$reference/web/provenance/*-stats.json" build/mep-029/swagger-input
node scripts/distribution/frontend-artifact.mjs build/mep-029/swagger-input build/mep-029/frontend
if ($LASTEXITCODE) { throw 'Build normal refuse' }
backend/.venv/Scripts/python.exe scripts/distribution/package_assemble.py `
  --source $source --frontend build/mep-029/frontend `
  --caddy "$reference/hosting/caddy" --output build/mep-029/assess-teams-application
if ($LASTEXITCODE) { throw 'Assemblage refuse' }
$receipt = Get-Content build/mep-029/assess-teams-application.receipt.json -Raw | ConvertFrom-Json
node scripts/run-powershell.mjs scripts/distribution/verify-package.ps1 `
  -Package build/mep-029/assess-teams-application -ManifestSha256 $receipt.manifestSha256 `
  -Source $source -IntegrityOnly
if ($LASTEXITCODE) { throw 'Controle integrite refuse' }
```

Remettre le SHA source, la version, les empreintes du reçu et l’archive vérifiée.
Le destinataire contrôle la copie selon le [protocole MEP-024](protocol.md#vérifier-après-copie-sans-nodenpm)
et consulte les textes hors ligne. Un échec de build, une provenance ou des droits
non établis, ou une notice manquante empêchent la remise. Le précontrôle de pose
exige le dossier d’admission I01 séparé.

## Résultat de la reconstruction au SHA de référence

Le clone neuf a été créé depuis le dépôt Git local, sur une branche de reprise
isolée. Les 499 entrées source et les huit scripts de préparation ont été
rapprochés du manifeste frontend MEP-024. Le build normal a reproduit les
198 fichiers frontend et Swagger, avec le même inventaire et le même SHA-256
de payload. Swagger et Caddy ont été repris des artefacts contrôlés. Les wheels
originaux proviennent du checkout. L’assemblage et le vérificateur PowerShell
ont contrôlé les 648 fichiers du package format 2.

| Sortie | Valeur retrouvée dans la référence et dans la reconstruction |
| --- | --- |
| Payload frontend | `c993dc34a57b612eec8d7ef5d0b1f770aef5c00f76ba771a6af8185e6067477c` |
| Manifeste applicatif | `59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170` |
| ZIP applicatif (48 200 236 octets) | `98c30162ed36df96cca4c1d9875a815c73634c3ae77b5b44d26525bcb65f51b9` |

L’égalité du ZIP et du reçu a été observée à entrées et outils identiques.
Une nouvelle version du fork est rattachée à son propre SHA et à ses propres empreintes.

| Critère F16 | Preuve réutilisée et contrôle |
| --- | --- |
| Sources, versions, construction et extension | Reprise du SHA publié et de la version 0.0.0, reconstruction du frontend normal et du package. Réutilisation du [contrat et du reçu MEP-024](qualification.md), de la [provenance des statiques MEP-058](../frontend-distribution/qualification.md) et du [verrouillage des wheels MEP-059](../python-wheelhouse/qualification.md). |
| Apache 2.0 et notices tierces | [MEP-006](../../legal/redistribution.md), commit `ae99798`. Empreintes identiques entre les sources, la racine de l’archive et les copies lisibles dans le frontend. Les vérificateurs couvrent les attributions npm, Swagger UI 5.35.0 et ses textes originaux, 15 wheels et 26 notices, Caddy 2.11.9, Go 1.27.3 et les notices originales de ses 148 modules. [Inventaire des tiers](../../legal/third-party.md). |
| Secrets exclus et refus | La construction choisit les sources applicatives depuis Git, avec contrôles de provenance et de contenu. Le guide exclut les configurations privées et décrit les motifs de refus F16. |

Les six tests des notices npm et les quatre tests de l’inventaire Python ont réussi.
Cinq tests sur des copies du package reconstruit ont également réussi. Ils couvrent
l’intégrité et le refus de pose sans runtime, les retraits de la licence originale
Waitress, d’une notice Caddy et de `NOTICE`, ainsi que le refus d’un fichier privé
ou d’un secret fictif. Les suites applicatives et navigateur n’ont pas été
relancées pour ce lot documentaire.

## Revue documentaire

Les règles des agents, la charte, la DoD, la stratégie de tests, les fondamentaux,
le contrat API et le README produit ont été examinés. Le guide relève de la reprise
et de la distribution. F16 donne accès à cette preuve sans changer ses critères ni
le registre. Le lot n’introduit aucune capacité publique, configuration ou API.
La préparation du guide précède les validations et s’appuie sur les scripts existants.

## Soumission à clôture fonctionnelle

La dépendance F16 consomme la capacité publiée de reconstruction applicative de
MEP-024. Elle est satisfaite par le build et l’assemblage au SHA de référence.
MEP-006 fournit la licence et les notices. Le statut de MEP-024 ainsi que
l’admission du runtime (I01) et la qualification cible (I03) restent suivis dans
[le périmètre d’installation](../../backlog/tracking/mess-e03.md).

| Point de contrôle | Conclusion sur les preuves existantes |
| --- | --- |
| Sources, versions, build et exemple de fork | Conforme. Un clone neuf reprend le SHA `e24cf9d` et la version 0.0.0. Le build normal et l’assemblage reproduisent le manifeste, le reçu et le ZIP de référence. |
| Extension et règles existantes | Conforme. Le guide indique comment attribuer et commiter les modifications, revoir les droits et notices, puis reconstruire et rattacher le résultat au SHA du fork. |
| Licences, notices et secrets | Conforme. Apache 2.0, attributions et textes tiers contrôlés avec le contenu de l’archive. Les contrôles refusent les fichiers privés et les secrets fictifs. |
| Vrais refus F16 | Conformes. Les tests de notices refusent une licence absente, inconnue ou non examinée. Les tests d’intégration refusent la suppression de notices dans des copies. Le premier build du clone, avant l’amorçage frontend, s’est arrêté sur l’absence de `tsc` avant l’assemblage. Le parcours documenté initialise le frontend puis arrête la reprise si le build échoue. |
| [DoD applicable](../../quality/definition-of-done.md) | Conforme. Revue de contenu, tests ciblés et intégration attestés ci-dessus. Le pré-push documentaire a contrôlé la longueur, les secrets et la cohérence du dépôt. Publication directe de `c27459f`, synchronisation locale et [CI verte du SHA exact](https://github.com/GaranceRichard/assess-teams/actions/runs/47253021453). |
| Applicabilité des suites de la DoD | Les contrats API, migrations, parcours E2E et couvertures applicatives relèvent des changements d’application. Ce dossier documentaire s’appuie sur les preuves d’intégration du package et la CI documentaire. |

La conformité des critères F16 de MEP-029 et de sa DoD applicable a motivé
la soumission publiée dans `85ad609`. [CI du dossier de soumission](https://github.com/GaranceRichard/assess-teams/actions/runs/47333199308).

## Clôture fonctionnelle approuvée le 2026-12-04

Le responsable produit approuve explicitement la clôture fonctionnelle de
MEP-029 le 2026-12-04, sans dérogation, sur les preuves ci-dessus.
Le [registre E04](../../backlog/tracking/mess-e04.md) porte le statut **Réalisé**
et la date **2026-12-04**. La décision couvre la reprise du fork et la
reconstruction vérifiable du package applicatif. MEP-024 demeure Ouvert ;
I01 et I03 restent ouvertes dans le périmètre d’installation.
Aucune qualification acquise n’a été relancée.
