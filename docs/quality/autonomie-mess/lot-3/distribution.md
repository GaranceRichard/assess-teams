# Nomenclature de distribution REF-WIN-01

[Entrée du dossier](README.md) · [Couple TEC-16](tec-16.md) · [Topologie](topologie.md) ·
[Procédures et preuves](procedures.md)

La remise applicative est un ZIP MEP-024 format 2 accompagné de son reçu externe et d’un canal
de confiance distinct. Chaque fichier distribué figure dans `manifest.json` avec taille et SHA-256.
Les inventaires de composants relient ces chemins à la provenance, à la version et aux notices.
Le bordereau P0 conserve ces références par instance et par clone. Le poste de fabrication peut
utiliser le dépôt et ses outils. Sur l’hôte de recette, PowerShell et le seul Python privé admis
suffisent à la chaîne livrée, avec les composants Windows et les services internes décrits ci-dessous.

| Composant ou pièce | Provenance, version et preuve de compatibilité | Disponibilité et geste |
| --- | --- | --- |
| ZIP, reçu, arbre et manifeste MEP-024 | Version applicative 0.0.0 sur les références du lot. SHA Git complet, arbre Git, SHA-256 du manifeste, taille et SHA-256 du ZIP, compte des fichiers. | Archives de préparation sur banc. Distribution fournit et ancre la remise retenue. Vérifier avant expansion puis authentifier l’arbre. |
| Backend, commandes Django, schéma JSON v1, migrations, licences | Blobs du SHA exact sous `backend/`, `LICENSE` et `NOTICE`. Le manifeste lie les sources, commandes et octets. Statics admin/DRF dans les wheels. | Inclus. Poser, initialiser et collecter selon MEP-028. |
| Frontend normal MEP-058 et Swagger local | React compilé et Swagger UI 5.35.0 reconstruit, provenance, licences et métadonnées dans `web/manifest.json` et sous-arbres `legal`. | Inclus. Rapprocher l’empreinte du payload et le SHA. Utiliser Caddy et tester assets différés, liens profonds et Swagger. |
| Dépendances MEP-059 | Quinze wheels originales Windows 3.13 AMD64, avec versions, URL et SHA-256 dans l’inventaire de la remise. Django 5.2.19, DRF 3.16.1, drf-spectacular 0.28.0, Waitress 3.0.2. PyYAML 6.0.3 et rpds-py 2026.9.1 portent le tag natif cp313. | Inclus sous `python/`; vérifier pins et fermeture avant pose locale. Installer dans le `site-packages` de la seule release concernée, via le runtime admis. |
| Caddy MEP-057 | 2.11.9 Windows AMD64, binaire SHA-256 `2622e239c79df700b0eb92cbd950d1edee365e155a7859f358f0e55f002df591`. ZIP amont, checksums, SBOM, licences Caddy/Go et notices des 148 modules sous `hosting/caddy`. | Inclus. Le frontal lit sa configuration, ses assets et sa paire TLS. |
| Vérificateur Windows indépendant | Copie de confiance de `verify-package.ps1`, SHA-256 `c48f017117280a1902091e7fd86b9502247724e10a853bb19cd4c9ad12c569d6` pour les remises vérifiées dans le dossier. | Distribution fournit séparément le SHA du vérificateur, l’ancre de manifeste et l’identité du ZIP. L’exemplaire inclus sert après authentification. |
| Outillage local | `scripts/distribution`, `scripts/operations` et pip 26.3 sous `distribution/tooling`, SHA-256 `f3b60b20ffaadd4415ed7957212a38ac63fa4c5fa375bd0f4a797777940fad13`. | Inclus selon le SHA. Vérifier la présence de `plan/install/initialize/diagnose/cycle/upgrade/rollback`. O07/O08 utilisent le backend de confiance et les wheels posées. |
| Qualification TEC-17 et dossier de pose | SHA exact, run exhaustif réussi et artefact `qualification.json`, provenance, décision de remise P0, preuve de configuration, reçu de pose et PV cible. | Distribution porte la qualification et le bordereau. L’exploitation produit le reçu et le PV en I03. |
| Instruments MEP-071 v1.0.1 | Remise distincte ancrée. ZIP SHA-256 `732579d6b8c90a520bacc82f29440fcb1a7491f5e1db81f53f8343b74b3f669a`. Manifeste SHA-256 `195db2f8cc779777ce7fa050e629e5d372b516f9c3b4a382cc87ac81284a249b`. | Distribution fournit ZIP, reçu, carte des scénarios et autorisations par clone. Vérifier puis exécuter `verify` et `cases`. Les fonctions Django nécessitent les octets posés et un permis concordant. |
| Procédures et pièces de recette | Guides MEP-024/028/060–066, MEP-025/026/027/071, P0/R0, trames, témoin négatif scellé, bordereau, traces et mesures. | Projet. Copier les textes et annexes utiles avec liens locaux et empreintes. Préparer côté projet les jeux et témoins du Lot 4, puis le bordereau et l’index opérateur du Lot 9. |
| Configuration et matériels privés | JSON MEP-021 version 1, chemin runtime, secrets Django/SMTP, certificat/clé, chaîne d’autorité, bootstrap éphémère et paramètres Caddy/Planificateur. | Projet fournit modèles et instructions. MESS fournit les valeurs et pièces sensibles par canal privé, rôles et ACL. L’opérateur produit `cycle.json` sur site. |
| Hôte, runtime et clients | REF-WIN-01, Windows Server 2022 AMD64 et NTFS local, Windows PowerShell et Planificateur. Un CPython 3.13 AMD64 cp313 avec GIL, SQLite, TLS et fuseaux. Version finale liée à I01. Navigateurs et flux privés selon I03. | MESS fournit l’hôte, les postes, le binaire et le dossier I01, les comptes et services d’infrastructure. Les octets 3.13.17 de banc portent un refus de distribution. |
| Lots opérationnels | Lots O07 format publié, UUID et ancre de manifeste, inventaire ordonné des externes. Pour MEP-065, trace O06 achevée ancrée, ancienne release conservée et dossier d’autorisation. | Produits à l’exploitation sous ACL. Vérifier avant et après transfert. Conserver le point et son ancre séparés. |

[Inventaire MEP-057](../../../operations/distribution-inventory/README.md) ·
[Wheels et notices MEP-059](../../../operations/python-wheelhouse/protocol.md) ·
[Contrat du manifeste](../../../operations/autonomous-package/protocol.md) ·
[Remise 071](../../mep-071/guide-remise.md) ·
[Conditions de répétition](../criteres-sortie.md#2-contenu-à-remettre-à-lopérateur-de-répétition).

## Remise documentaire hors ligne à l’architecte organique

Inscrire le [parcours de l’architecte organique](procedures.md#parcours-de-larchitecte-organique-du-mess)
au bordereau P0 comme point d’entrée de la reprise. Remettre le dossier documentaire
local auxiliaire du ZIP MEP-024 avec son SHA Git et les empreintes de ses fichiers.
Conserver l’arborescence `docs/` pour les liens relatifs. Inclure le [guide de reprise O08 R1](../../../operations/sqlite-restore-shared-runtime.md),
les guides de pose et de cycle, les procédures O07/O08 et les prérequis d’admission.
Joindre par canal habilité les ancres approuvées, la décision, l’inventaire ordonné
des externes et les chemins des pièces privées.

Depuis une copie locale isolée, ouvrir le point d’entrée et vérifier l’accès à la
séquence de préparation, à la commande O08 R1 et aux critères d’arrêt. Le bordereau
identifie la release à restaurer et le package d’outillage, chacun par son SHA Git
et son ancre de manifeste. Toute pièce manquante relève du propriétaire indiqué
dans le parcours. L’usage cible requiert ses preuves de comptes dédiés, I01 et I03.

## Bordereau pour l’exploitation

Pour chaque paquet et dépendance externe, relever objet, version, fournisseur, référence de provenance,
taille, empreinte, mécanisme de vérification, propriétaire, destination physique et résultat. Lier
les décisions d’admission, d’installation et de reprise au SHA et au chemin exacts. Garder les
secrets, l’inventaire privé O07, les fichiers d’authentification et les pièces détaillées I01 dans
les emplacements privés attribués. Les preuves partagées contiennent les codes, phases, empreintes
publiques et références de décision. Les reçus placés à côté des archives documentent la fabrication.
Les ancres reçues par le canal de confiance authentifient la remise au destinataire.
