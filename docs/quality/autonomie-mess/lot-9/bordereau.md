# Bordereau P0 · MESS 1.0

[Accueil](README.md) · [Visa terminal](visa-9d.md) · [Contrôles](controle.md) · [Passage autonome](passage.md)

## Origine des octets

Le support est un répertoire auxiliaire aux ZIP. La version produit ne change pas
la version interne 0.0.0 des packages REF-WIN-01 format 2. Conserver `installable: false`.
La [paire du lot 3](../lot-3/tec-16.md) fournit les deux arbres Git et les ancres historiques.
Elle maintient les entrées de la chaîne 065. L’outil R1 livré à part permet le partage
en lecture seule, sans remplacer les octets de la release capturée. Le SHA du gel identifie la documentation
dans le bordereau externe et la qualification 9d sous `attestations`. Il ne désigne aucun des trois packages.

| ZIP, fonction et source Git | Octets | SHA-256 archive | SHA-256 manifeste |
| --- | ---: | --- | --- |
| précédente, `precedente.zip` · `1cd9e46763bef70448e03968fe3c1600b889f846` | 50 201 503 | `1cfaf1bac505682b6d71c71ae4d634743fab460f9dd8790bbafc1382a8bcc6ce` | `dcde62e6698f9a2348fb27d8a6309e8f89bd31a462e4b7dc5d7f2a6c1f634471` |
| arrivée, `candidat.zip` · `a18a011ea5e3a68544e2f950ec882d57c1e337e8` | 50 201 806 | `4f2a13772c326524b1c4cd12a253266677732e1dbcc2c985864d19e045af3f1a` | `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4` |
| outil seul, `outillage-r1.zip` · `e8cd7e81f84effac76b25641cb515e7d68c760cf` | 50 211 942 | `071c7617b2277721983f2017d72b1be76b808f1aaca947fd73c8e6913b947a28` | `76f16b686399cfb07b30c7ef90e835c2ad5a1b236f1676e14d86923f59019e49` |
| TEC-08, 071 v1.0.2 · `69903b934c0c8af1bc1f4cee7600a6763f336831` | 80 906 | `5bb9e60f734e5d7ec4390958cc4e9785082b62cb46128fecd4df30c81cd02021` | `35e6a423e14ada9f31dc46bfb348bdb7607ae228db9ba6b7a4fe5478f1d7ae3d` |
| TEC-09, 071 v1.1.0 · `7e20361f3984d33f3311948ccfba44c5461cac8c` | 89 359 | `13e059b622c68e47830a7eff3918ac689a1defcbb62964a81bb60aae75d2b3d2` | `5fbeb8c9f602490bdde21389b5cd98688d3bca92ef0afa03a028279ad7a30647` |

Les trois reçus externes `*.receipt.json` sont reconstitués selon le format 024 à partir
des archives contrôlées et des ancres publiées. Les reçus originaux de fabrication n’ont pas
été retrouvés. Rapprocher source, nombre, taille et deux empreintes. Aucun reçu de pose
n’est fourni à l’avance. Sous `attestations`, 48680909530 et 49038783161 correspondent
respectivement à la précédente et à l’arrivée, avec les empreintes du lot 3. Ces deux
qualifications antérieures ne décident ni du gel ni de la promotion en 9d.

## Contrôle d’arrivée avant ouverture

Distribution remet le ZIP du support seul sur le support ordinaire et réserve
`confiance` à un canal indépendant authentifié. Ne jamais transmettre le dossier parent.
Obtenir par ce canal le SHA-256 de `bordereau.json`, le vérificateur indépendant et son
ancre, les deux bordereaux 071, la décision et les identifiants attendus. Comparer
l’identité des pièces à la présente sélection. Ne jamais déduire une ancre de la copie reçue.
Sur un volume local sans redirection ni lien, geler les écritures pendant le contrôle.
Dans Windows PowerShell, renseigner `$support`, `$confiance` (racines absolues sans
séparateur final), `$ancre` et `$revisionDocs` reçus indépendamment.

```powershell
$ErrorActionPreference = 'Stop'
$bord = Join-Path $confiance 'bordereau.json'
$verifier = Join-Path $confiance 'verify-package.ps1'
if ((Get-FileHash -LiteralPath $bord -Algorithm SHA256).Hash -ne $ancre) { throw 'Bordereau refuse' }
if ((Get-FileHash -LiteralPath $verifier -Algorithm SHA256).Hash -ne
    'c48f017117280a1902091e7fd86b9502247724e10a853bb19cd4c9ad12c569d6') { throw 'Verificateur refuse' }
$liste = Get-Content -LiteralPath $bord -Encoding UTF8 -Raw | ConvertFrom-Json
if ($liste.documentation -cne $revisionDocs) { throw 'Revision refusee' }
$attendu = @{}
foreach ($ligne in $liste.files) {
    if ($attendu.ContainsKey($ligne.path)) { throw 'Doublon' }
    $attendu.Add($ligne.path, $ligne)
}
foreach ($piece in Get-ChildItem -LiteralPath $support -Recurse -Force) {
    if ($piece.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Lien refuse' }
    if ($piece.PSIsContainer) { continue }
    $nom = $piece.FullName.Substring($support.Length + 1).Replace('\','/')
    $ligne = $attendu[$nom]
    if (!$ligne -or $nom -cne $ligne.path -or $piece.Length -ne $ligne.bytes -or
        (Get-FileHash -LiteralPath $piece.FullName -Algorithm SHA256).Hash -ne $ligne.sha256) {
        throw "Piece refusee $nom"
    }
    $attendu.Remove($nom)
}
if ($attendu.Count -ne 0) { throw 'Support incomplet' }
```

Ensuite seulement, extraire chaque archive dans son propre dossier neuf. Pour chaque 024,
appliquer la [commande indépendante](../lot-3/procedures.md) avec le bon couple SHA/ancre.
Attendre 698, 698 et 703 fichiers. Pour 071 utiliser le guide livré **dans le répertoire
de la version concernée**, son manifeste et sa propre ancre. Les exemples d’injection
ne modifient pas les [cinq ordres retenus](../arbitrages.md). Après admission seulement,
vérifier les deux catalogues de 41 cas. Pour M1–3/L1–3 utiliser les cinq fichiers du
[lot 7](../lot-7/README.md) sans générateur de négatifs. Ne rien ajouter aux ZIP.

## Chaîne privée et limites de transfert

| Détenteur | Pièces séparées et décision |
| --- | --- |
| Distribution | SHA de fabrication et pièces publiques approuvées, canal de confiance, vérificateur. Le répertoire de préparation, caches et copies altérées ne circulent pas. |
| Exploitation et données du projet | [39 points](../lot-4/bordereau.md), [21 dérivés](../lot-4/restaurations.md), reçus, témoins en quarantaine et traces des lots [6](../lot-6/banc.md), [7](../lot-7/banc.md) et [8](../lot-8/README.md). Les points historiques incorporent le runtime refusé. Interdire leur transfert au MESS, y compris via une archive de preuves. Ne jamais les élaguer ou les réancrer. |
| Recette | Pour une reprise sur banc autorisé, choisir le point sous ACL par UUID et ancre. Pour le site préparer hors cible les [témoins historiques](../lot-4/historique.md) sur environnement admis, faire viser les nouveaux points, droits et dictionnaires. Garder les références négatives séparées. Aucun geste de qualification sur base réelle. |
| Autorité de l’environnement | Fournir admission et inventaire du seul Python privé cp313 GIL AMD64, certificats et chaîne, secrets/rotation, comptes et habilitations, politiques de rétention et d’accès, relais, filtrage, espace, UTC et fenêtres. Déposer à part les configurations et permis spécifiques, dont décision R1. |

Limiter la lecture aux titulaires habilités. Fixer conservation, révocation, destruction et
détenteur en P0. Garder les journaux expurgés hors des lots fermés. Tout nouveau package,
runtime, outillage ou profil impose un nouveau rapprochement avant emploi.
