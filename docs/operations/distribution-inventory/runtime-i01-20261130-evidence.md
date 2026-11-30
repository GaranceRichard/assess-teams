# I01 — Preuves contrôlées le 30 novembre 2026

[Décision](runtime-i01-20261130.md) · [recette de reprise](runtime-i01-20261130-build.md) ·
[preuves historiques C3](runtime-i01-evidence.md).

## Delta des canaux officiels

Captures HTTPS du 30 novembre 2026, 12:25:33 à 12:25:37 UTC (07:25 à Toronto). Chaque capture
a renvoyé HTTP 200 et son SHA-256 a été recalculé sur le corps.

| Capture | Octets | SHA-256 | Constat |
| --- | ---: | --- | --- |
| [Releases](https://www.python.org/downloads/) | 223683 | f88034d7cc6fa4d701172dc335515dd690e7c6780928f3481f0907197f901b7d | Dernière 3.13 identifiée : 3.13.18 |
| [Windows](https://www.python.org/downloads/windows/) | 602137 | bbf47ead767615bc8056653cad8b062a2517a9a5b3aa4ec18b19a97585747458 | Dernière 3.13 Windows : 3.13.17 |
| [Release 3.13.18](https://www.python.org/downloads/release/python-31318/) | 38799 | 10a820a4849b1d815d0e2fcf4710486ad9368186d8ec6b659e809af5f65730c5 | Sources seules |
| [Répertoire 3.13.18](https://www.python.org/ftp/python/3.13.18/) | 1729 | 531eff6dd27bf115b8ff996e5a63a97983036f6bc3e8371fe460db3d3dfae1c9 | Deux sources, signatures, SBOM |
| [Gestionnaire](https://www.python.org/ftp/python/index-windows.json) | 286382 | da13c723601f95eeb8e96f5fbcf7814e800caa0510d5a7a71d088329faa607f9 | 348 entrées, maximum 3.13.17, suite recent |
| [Gestionnaire recent](https://www.python.org/ftp/python/index-windows-recent.json) | 490823 | c6020dba154463c1bf383629108aeff70cff18fdc29e5eb88881def54f1597dd | 606 entrées, maximum 3.13.12, suite legacy |
| [Gestionnaire legacy](https://www.python.org/ftp/python/index-windows-legacy.json) | 230409 | fec4854cad9258a24266381fa553478b71972c9f05a19378c78828c0e36c165d | 135 entrées, aucune 3.13, fin de chaîne |
| [NuGet python x64](https://api.nuget.org/v3-flatcontainer/python/index.json) | 4343 | aeec5cd78662154be2b351c419cb6b0a5e08a1e35d3ad20d41dac20088c39dfb | Maximum 3.13.17 |

Le tarball [PSF 3.13.18](https://www.python.org/ftp/python/3.13.18/Python-3.13.18.tar.xz)
a été récupéré (HTTP 200, 23 243 936 octets, SHA-256
`abb0102e6d4ae027509bcb82327d9dd85515b44a3ba8ad538cfc5e9847029f68`).
Il est identique à la source dont l’attestation Sigstore et l’identité du signataire ont été
[vérifiées dans C3](runtime-i01-sources.md#signatures-et-licences).

## Astral 20261124 — provenance et binaire Windows

| Pièce exacte | Octets | SHA-256 recalculé |
| --- | ---: | --- |
| [Install only](https://github.com/astral-sh/python-build-standalone/releases/download/20261124/cpython-3.13.18%2B20261124-x86_64-pc-windows-msvc-install_only.tar.gz) | 48600477 | 9c22438c8f107dc88505394a87a61aab3504d33d1ce4e22eb177381e5e9b244f |
| [PGO full](https://github.com/astral-sh/python-build-standalone/releases/download/20261124/cpython-3.13.18%2B20261124-x86_64-pc-windows-msvc-pgo-full.tar.zst) | 46174621 | 789e5b1b30aaacbf7a7116c95f4dbff11f08e916ba136cb3d34e4288e1cd46a6 |
| [Sources recette, commit attesté](https://codeload.github.com/astral-sh/python-build-standalone/tar.gz/48d61fcd7d85d7013b95576f62f779008c316a63) | 418075 | ca344c08ea7717d1b81fc915f4545098e0c60483137dbc47ce3c3588389e53dc |

`gh` 2.102.0 : `gh release verify-asset 20261124 <archive> --repo astral-sh/python-build-standalone`
code 0 sur les deux variantes et sur la seconde acquisition install only. Le tag correspond à
`48d61fcd7d85d7013b95576f62f779008c316a63`. `gh attestation verify <archive> --repo
astral-sh/python-build-standalone --format json` code 0 sur les deux variantes. Le workflow
attesté de publication est `.github/workflows/release.yml`. L’archive full atteste également
`.github/workflows/windows.yml`, avec issuer GitHub Actions et le même commit. L’essai
additionnel install only avec `--deny-self-hosted-runners` a renvoyé code 1. La vérification
standard ne constitue pas une preuve d’un runner GitHub hébergé.

`PYTHON.json` v8, extrait de full, déclare `x86_64-pc-windows-msvc`, `cp313`, `win-amd64`,
PGO et CRT 140. Les onze en-têtes PE sondés dans install only sont PE32+ AMD64 (`0x8664`).
`python.exe` importe `python313.dll` et le CRT. Authenticode `NotSigned` pour les deux PE
CPython testés. Le CRT 14.44.35211.0 embarqué a deux signatures Microsoft `Valid`.
Les signatures de Tcl, Tk et zlib1 sont PSF `Valid` (certificat
`36168EE17C1A240517388540C903BB6717DD2563`). La signature d’archive d’Astral et le statut
Authenticode des PE sont relevés séparément.

| Observation statique dans install only | Sécurité et interprétation |
| --- | --- |
| `_ssl.pyd` importe `libcrypto-3-x64.dll` et `libssl-3-x64.dll`. `_hashlib.pyd` importe Crypto. Les deux DLL annoncent 3.5.9 et sont `NotSigned`. | La [recette](https://github.com/astral-sh/python-build-standalone/blob/48d61fcd7d85d7013b95576f62f779008c316a63/pythonbuild/downloads.json) confirme le tarball 3.5.9. Les avis des 10, 17 et 24 novembre visent cette plage, avec correctifs en 3.5.10. Aucun rétroportage correspondant démontré. Plusieurs avis sont conditionnels à des API ou options distinctes. [Avis 3.5](https://www.openssl-library.org/news/vulnerabilities-3.5/). |
| `pyexpat.pyd` contient `expat_2.9.0` et n’importe aucune DLL Expat. La recette Windows ne raccorde pas l’entrée 2.11.0 du manifeste général au module vendored. | Les corrections 2.10.0 et 2.11.0 restent à établir pour le PE, notamment CVE-2026-115506 et CVE-2026-124317. [Expat Changes](https://github.com/libexpat/libexpat/blob/R_2_11_0/expat/Changes). |
| `python313.dll` contient l’identifiant 1.4, cohérent avec zlib 1.4 dans la recette. L’import `_tkinter.pyd → tcl86t.dll → zlib1.dll` atteint séparément la DLL signée 1.3.1. | La mise à jour de la zlib du cœur ne corrige pas la DLL livrée avec Tcl. Les avis zlib couvrent 1.3.1. L’usage des fonctions visées par Assess Teams n’a pas été établi. [Avis zlib](https://www.zlib.net/). |
| `_sqlite3.pyd` importe un `sqlite3.dll` version 3.54.1.0. `_ctypes.pyd` importe `libffi-8.dll`. `_lzma.pyd` ne porte pas d’import liblzma séparé et la recette sélectionne XZ 5.8.4. | Rapprochement partiel, aucune revue complète de ces composants ou de leur chargement dynamique. [SQLite](https://sqlite.org/changes.html) · [XZ](https://tukaani.org/xz/). |
| `PYTHON.json` liste encore `libcrypto-1_1-x64`/SSL 1.1 pour le lien Windows. | Les imports PE et fichiers mesurés désignent la paire 3.x. La nomenclature déclarative seule ne ferme pas la distribution. |

Empreintes des octets déterminants :

| Fichier | SHA-256 |
| --- | --- |
| `python.exe` | 7f940d6d8b8f8d1aa0476e5c46f16f42c99704a47eeb894700360a9b063d34c5 |
| `python313.dll` | f9256f71b341c0c956cb2ba90acf53721cb704d067a832dc6dcdb469ddcd6cc4 |
| `DLLs/pyexpat.pyd` | 1e3d779f45db8efc88a59e0385993dfd6054496d4b77f6145e277f7bd7a140b8 |
| `DLLs/libssl-3-x64.dll` | 828d2d3fdfeaeb57970d215e78d97de639a933f8f935e33b7a487a178219fdf0 |
| `DLLs/libcrypto-3-x64.dll` | bcd8d427f2fcdd4e986a3246c49107bbec7d8b7f06db9677e5233c11e4c67a7c |
| `DLLs/tcl86t.dll` | a308beae8555cff5ac2aff7eaf0aef40b5fe173f047e246dc49da9a4d3ef62f9 |
| `DLLs/zlib1.dll` | 1dd27f0411ebb31bd148a61589cee254410915f1e6c37aa3ffa52fac71a5426c |
| `LICENSE.txt` | 76900732e5f075b725f754000ad5cab1b2cf89e355c1570138476956b6413cd3 |

`LICENSE.txt` contient les textes Python historiques, la clause Microsoft et des notices natives.
L’archive full contient des notices additionnelles, dont Expat, XZ, OpenSSL, Tcl et zlib.
Ces pièces sont des entrées pour l’examen juridique et l’attribution fichier par fichier.
Les fichiers PE et la couverture des licences du lot refusé n’ont pas été certifiés pour remise.

## Conda-forge Windows et entrée OpenSSL de reconstruction

| Paquet conda-forge acquis, canal main win-64 | SHA-256 recalculé et concordant |
| --- | --- |
| `python-3.13.18-h749f706_101_cp313.conda` | 00eedbe88625925181052786c0af8237430436889b75bd0d3a696286c813b967 |
| `libpython-3.13.18-h33ed8cb_101_cp313.conda` | 76230b40050fdf1ae91f30d78ab40516a1de7a7a46c3bc12b0f127edbd37f75b |
| `openssl-3.5.9-hf411b9b_0.conda` | 827e55e37cc3208f285ae435b13bd1f389d35728d3aa6974ee447c7086232cc5 |
| `libzlib-1.3.2-hfd05255_3.conda` | 0629c2cc0404d3bb29d6baa7b4ba62da80797015e86de050db81ea5a07050527 |
| `liblzma-5.8.3-hfd05255_1.conda` | d36c4a1e1f80fd08e18a407e03622ff2f34dfdd022da6488ad19603dea19e6d5 |

Les cinq téléchargements ont répondu 200. Les `info/index.json` de Python et libpython
confirment win-64 et cp313. La recette Python désolidarise OpenSSL et d’autres bibliothèques
et attend notamment `openssl >=3.5.9,<4.0a0`, `libexpat >=2.11.0,<3.0a0`,
`libzlib >=1.3.2,<2.0a0` et `liblzma >=5.8.3,<6.0a0`. Les trois paquets natifs listés
sont les versions Windows examinées au sommet des séries compatibles. Leurs recettes
embarquent les sources par URL et SHA-256 et ne démontrent pas de rétroportages des
correctifs manquants. L’index fournit Expat 2.11.0 win-64. Les points de publication exacts
conda-forge 3.5.10, libzlib 1.4 et liblzma 5.8.4 ont répondu 404, recoupés avec les
inventaires HTTP 200. Ces vérifications établissent la limite des canaux interrogés.
Aucune fermeture complète résolue, attestation de build ni préparation exécutable n’a été
obtenue pour ce candidat. [Python](https://api.anaconda.org/release/conda-forge/python/3.13.18) ·
[OpenSSL](https://api.anaconda.org/package/conda-forge/openssl) ·
[libzlib](https://api.anaconda.org/package/conda-forge/libzlib) ·
[liblzma](https://api.anaconda.org/package/conda-forge/liblzma).

L’éditeur OpenSSL liste encore 3.5.9 à la date du relevé. L’API de release GitHub a renvoyé
404 pour le tag 3.5.10. L’API GitHub a renvoyé 200 pour les douze références de correctifs
3.5.10 liées aux avis des 10, 17 et 24 novembre. Pour chacune, la comparaison
`<correctif>...563be06b621a23409ec96a53c92ac3b65096817c` a renvoyé HTTP 200,
`status=ahead` et `behind_by=0`. Cet instantané officiel déclare `3.5.10-dev` et a été
téléchargé (53 519 301 octets, SHA-256
`8d8d4a5509a0b7eb1889cc429c8c18d2089b690026183d4305aaf9b9ad249cb5`).
La comparaison atteste l’ascendance des correctifs référencés. Elle ne vaut ni
signature de release OpenSSL ni validation d’un binaire issu de la source.
[Sources OpenSSL](https://www.openssl-library.org/source/) ·
[avis](https://www.openssl-library.org/news/vulnerabilities-3.5/) ·
[archive du commit](https://codeload.github.com/openssl/openssl/tar.gz/563be06b621a23409ec96a53c92ac3b65096817c).

## Comparaison 3.14.10

Le [ZIP PSF embarquable AMD64](https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip)
a été obtenu (HTTP 200, 12 619 664 octets, SHA-256
`90905e64a840557d8c1bc4f5b74db3d7ee85e3ffb217611cac1c7813acea4159`).
Authenticode est `Valid` pour `python.exe`, `libcrypto-3.dll`, `libssl-3.dll`
et `pyexpat.pyd`. La paire OpenSSL annonce 3.5.9 et le module Expat contient
`expat_2.9.0`. Cette inspection concerne le ZIP et borne l’option produit documentée.
Le binaire n’a pas été exécuté.

## Contrôles exécutés sur le poste de préparation

- Deux acquisitions Astral install only, puis deux extractions dans des répertoires neufs,
  donnent 3 427 chemins et octets identiques. SHA-256 du manifeste JSON trié (chemin relatif
  vers SHA-256) : `ef9dd63bebf72e3731f5d4aaf4b11e2e7ca9ec85a7fb0ed5b9220bd7c3601884`.
  Diagnostic du même poste, sans preuve inter-environnements ni build reproductible.
- Les contrôles `integrity` et `refusal` [C3](runtime-i01-checks.md) ont rejeté cinq
  mutations sur les vraies pièces Astral : archive altérée, DLL SSL retirée, notice retirée,
  exécutable altéré et composant non attribué ajouté. Les originaux concordent après
  l’exercice. Contrôle statique code 0, sans lancement du candidat ni du clone.
- `python_wheelhouse.py verify` code 0 (15 roues, transitives, 26 notices).
  `python -m unittest discover -s scripts/distribution -p test_python_wheelhouse.py` :
  20 tests, code 0, avec CPython 3.12.10 de préparation. Le vrai pip a refusé la roue
  PyYAML cp313 sous cp312 avec code 1, `NETWORK_ATTEMPTS=0` et sans destination créée.
  Ce compteur borne le processus Python de ce contrôle.
- Précontrôle PCbuild x64 depuis la source PSF : code 2 faute de MSBuild. Aucune compilation
  réussie et aucun test fonctionnel avec un nouveau runtime.
- Aucun runtime candidat passé en CA02. Les essais GIL/venv/DLL chargées, l’installation
  intégrale et les tests Django, SQLite, Waitress, TLS et workers du nouveau runtime, le test
  de non-dépendance Internet de l’instance entière et la préparation indépendante restent ouverts.
