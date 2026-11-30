# I01 — Reprise de la construction Windows 3.13

[Décision](runtime-i01-20261130.md) · [preuves](runtime-i01-20261130-evidence.md) ·
[protocole d’admission et de qualification C3](runtime-i01-protocol.md).

## Entrées et adaptations à préparer

Base candidate : sources PSF 3.13.18 dont le SHA-256 correspond à l’archive vérifiée par Sigstore
dans C3. Utiliser la recette Windows d’Astral au commit attesté
`48d61fcd7d85d7013b95576f62f779008c316a63` pour son layout standard, ses étapes MSBuild,
ses correctifs liblzma 5.8, SQLite et OpenSSL et ses paramètres explicites. Attribuer la nouvelle
sortie à Assess Teams. [PCbuild de CPython](https://github.com/python/cpython/tree/v3.13.18/PCbuild) ·
[recette Windows Astral](https://github.com/astral-sh/python-build-standalone/blob/48d61fcd7d85d7013b95576f62f779008c316a63/cpython-windows/build.py).

| Entrée | Adaptation et preuve attendue |
| --- | --- |
| OpenSSL 3.5 LTS | Préférer la prochaine archive de sécurité signée qui couvre les avis. Si le délai impose une fabrication avant sa publication, partir du commit officiel `563be06b621a23409ec96a53c92ac3b65096817c` contrôlé, dont `VERSION.dat` indique 3.5.10-dev. Figer le hash, examiner la chaîne de provenance et les changements depuis le dernier tag signé, puis construire la paire SSL/Crypto AMD64 utilisée par CPython. Ne pas l’étiqueter comme une release OpenSSL 3.5.10. [Sources OpenSSL](https://www.openssl-library.org/source/) · [avis 3.5](https://www.openssl-library.org/news/vulnerabilities-3.5/). |
| Expat | Intégrer Expat 2.11.0 ou mieux au dossier vendored `Modules/expat`, conserver les adaptations CPython, et vérifier la version du nouveau `pyexpat.pyd` et chaque avis applicable, y compris la liste upstream des problèmes connus. [Changes 2.11.0](https://github.com/libexpat/libexpat/blob/R_2_11_0/expat/Changes). |
| zlib et Tcl/Tk | Conserver une zlib 1.4 ou ultérieure validée pour le module CPython. Reconstruire aussi le lot Tcl/Tk Windows avec une zlib corrigée et vérifier ses imports réels, notamment `tcl86t.dll → zlib1.dll`. Inventorier Tcl, Tk, Tix, leurs notices, scripts et dépendances. [Avis zlib](https://www.zlib.net/) · [sources Tcl/Tk de CPython](https://github.com/python/cpython-bin-deps). |
| liblzma et SQLite | Conserver liblzma 5.8.4 avec les adaptations Windows 5.8 de la recette. Prendre SQLite 3.54.1 comme référence attestée du candidat Astral, puis vérifier l’amalgame, les options, les avis et les contraintes SQLite de l’application. [XZ Utils](https://tukaani.org/xz/) · [SQLite](https://sqlite.org/changes.html). |
| Autres composants | Attribuer et contrôler libffi, bzip2, mpdecimal, HACL*, pip et ses dépendances vendored si distribué, Windows APIs/UCRT et VC Runtime. Les licences du kit de préparation ne s’étendent pas aux binaires. Les notices historiques de Python accompagnent les avis natifs et les modifications. [Licence Python](https://docs.python.org/3.13/license.html) · [REDIST Microsoft](https://learn.microsoft.com/en-us/visualstudio/releases/2022/redistribution). |

## Poste de fabrication

Préparer deux environnements Windows x64 jetables avec le même MSBuild/VS 2022, outils C++
v143 x64, SDK Windows et paquets redistribuables autorisés. La recette Astral utilise
`vcvarsall.bat`/VSWhere et a pour SDK par défaut `10.0.26100.0`. Confirmer le couple exact
compilateur/SDK et les droits d’utilisation et de redistribution avant de figer le manifeste.
MSVC, linker, SDK, CRT, Python de préparation, Perl, NASM, Jom et Git sont des entrées à identifier.
Le SDK et le compilateur restent sur la chaîne de préparation. Documenter la provenance des
fichiers app-local VC retenus ou un redistribuable Microsoft autorisé préparé hors ligne.
[Prérequis Visual Studio 2022](https://learn.microsoft.com/en-us/visualstudio/releases/2022/system-requirements) ·
[Redistribution C++](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files).

1. Depuis un poste connecté, fournir un cache fermé des archives sources, patches, métadonnées
   et outils, avec versions exactes, hachages et signataires. La recette PSF `get_externals.bat`
   peut récupérer `cpython-source-deps` ou `cpython-bin-deps` via Python ou Git. Elle référence
   OpenSSL 3.5.9, SQLite 3.50.4, zlib 1.3.1 et XZ 5.2.5, ainsi que des binaires libffi et Tcl/Tk.
   Pointer MSBuild sur les entrées contrôlées et bloquer toute acquisition implicite.
2. Produire le layout Release x64 standard, avec DLL privées, `Lib`, venv/ensurepip,
   extensions et licences prévues. Vérifier l’état GIL et l’ABI par exécution. Fixer l’option
   d’optimisation, les chemins de source et facteurs influençant le build. Contrôler les
   outils de layout, lignes de commande, options de linkage et numéros de version.
3. Refaire la construction sur le second environnement depuis les mêmes entrées. Comparer le
   manifeste complet des deux sorties, fichier, taille et SHA-256. Pour tout écart, consigner
   la cause et vérifier ce qui concerne chemins PDB, métadonnées PE, profil PGO ou éventuelle
   signature. Vérifier la reproductibilité du payload et expliciter chaque écart d’octets.
   Attribuer et authentifier le manifeste final avec l’identité de fabrication du projet.
4. Conserver les journaux et captures des deux builds, les attestations des entrées, le SBOM
   rapproché des DLL et les notices. Effectuer les essais sur le payload exact destiné à MEP-024.

Le précontrôle réellement exécuté sous Windows client depuis le tarball PSF était
`PCbuild\build.bat -E -p x64 -c Release`. Sans téléchargement d’externes, l’appel s’est arrêté
avant compilation avec « Cannot locate MSBuild.exe on PATH or as MSBUILD variable », code 2,
y compris avec Git explicitement accessible. Aucun répertoire VS ou SDK correspondant n’a
été identifié sur ce poste. Aucune construction complète, double construction ou
validation de correctif natif n’est déduite du précontrôle.

## Banc pour l’admission et la remise

Provisionner une VM Windows Server 2022 Standard AMD64 à jour selon REF-WIN-01, dédiée,
avec snapshot propre, 2 vCPU, 4 Gio RAM et disque local de 40 Gio. Préparer un compte de
service non administrateur, des entrées authentifiées hors réseau et une chaîne TLS privée
locale pour `assess-teams.test:8443`. Désactiver la sortie Internet en conservant la boucle
locale et les services internes contrôlés. Relever édition/build, état réseau, événements
adaptés et dépendances hôte. N’utiliser aucun Python global dans les commandes.

Sur le candidat admis par la revue de provenance et de sécurité, exécuter le protocole C3
du début à la fin. Mesurer venv, ABI/GIL, `sys.path`, extensions natives et chemins des DLL
effectivement chargées. Réutiliser les quinze wheels, avec hash strict, contrôle réseau et
destination neuve. Rejouer Django/ORM/SQLite, la route via Waitress/Caddy en TLS local vérifié,
et les quatre commandes workers avec base et SMTP de test. Vérifier également les refus
d’archive/DLL/licence/ABI et les échecs de confiance TLS. Répéter la préparation depuis des
environnements indépendants et vérifier l’identité de la sortie. Joindre à MEP-024 le résultat
signé ou attesté, le manifeste exact, les licences, paramètres et limites.
[REF-WIN-01](../installation-prerequisites.md) · [wheelhouse](../python-wheelhouse/protocol.md) ·
[qualification MEP-024](../autonomous-package/qualification.md).
