# 8e · Refus de sauvegarde et de restauration

[Dossier](README.md) · [Commandes](../../mep-072/protocole.md) ·
[Injections F1–F6 et R0](../../mep-072/matrice.md) · [Partage R1](../../../operations/sqlite-restore-shared-runtime.md)

## Témoins et reproduction

Utiliser le [G-R d’origine](../lot-4/restaurations.md) vérifié avant constitution,
UUID `ea325719-4d08-48aa-8555-916404e74bb5`, SHA-256 du manifeste
`7540b8ca2907ece1c59b70341b18ba4961756fadb923e8f5699f94d98869c3f3`.
SQLite fermée de 544 768 octets, équipe 5 présente, équipe 6 absente, empreinte
`d410566c91e8ac2c7795e91b648a6a562d2cf52c194fa59964c4ccce32e678fe`.
Relever intégrité complète, FK vides et 56 migrations. Comparer le schéma et toutes les lignes
par export SQL trié. Le témoin compte 517 instructions. Les deux points ci-dessous ont été
produits sans charge, sur des sources arrêtées, avec configuration propre et nouveau point.
Ni le G-R historique ni ses décisions ne sont modifiés.

| Source | UUID créé et vérifié par O07 | SHA-256 du manifeste |
| --- | --- | --- |
| Témoin | `bcdab0fe-1d30-4256-a7cf-1c0c56dc68ca` | `fc643ecaa07969116edc22c095620b85fd75e64fec4e08903bd199188707447a` |
| Table seule | `1514644f-1ca6-4fbc-b9f0-249b7e5b3f62` | `ca599c1730239979b5ccc5c40ca701591acd632f59f870e0d5f76d7af59981f1` |

## R4 · TEC-14 sur la source privée de refus

Partir d’un répertoire de sauvegarde vide. Utiliser `create --progress` avec les confirmations
du protocole. Après chaque contrainte, comparer le SHA de la source à celui de G-R et contrôler
l’absence de point fermé. Retirer la contrainte avant la suivante. Les trois essais ont partagé
la même copie de travail, réinitialisée par contrôle d’état. Les originaux sont hors de cette racine.

| Variante | Contrainte et frontière | Résultat observé |
| --- | --- | --- |
| F1 | ACL NTFS temporaire de lecture/exécution pour le compte de création. Écriture témoin refusée, puis permise après restitution. | 1 `INVALID_OR_UNREADABLE_INPUT`, aucun répertoire créé. |
| F2 | Volume partagé laissé libre. Fichier requis NTFS épars dédié de 1 022 595 428 353 octets logiques avec zéro octet de données alloué. Libre mesuré 696 851 750 912 octets. | 1 `INSUFFICIENT_SPACE` avant création, fichier ramené à zéro, 696 851 746 816 octets libres après. |
| F3 | Sur la seule copie, verrou exclusif SQLite sans écriture pour retenir la sauvegarde en ligne. Console dédiée, signal Ctrl+C après `BACKUP status=5 remaining_pages=0 total_pages=0`. | 130 `INTERRUPTED`, aucune sortie de succès. Verrou annulé. Répertoire incomplet sans manifeste, `verify` avec ancre témoin rejeté 1 `MISSING_FILE`. Quarantaine. |

F2 prouve le calcul avec espace réel et taille logique, variante du montage volume/quota dédié
qui reste à présenter en recette. Un premier essai de création du témoin a écrit des blocs
au lieu de réserver uniquement la taille logique. Il a été interrompu et le fichier remis à
zéro. Pour reproduire, préférer le quota isolé de la matrice, ne jamais remplir le disque.
F3 atteste l’entrée dans la boucle SQLite en attente, avant la première page copiée.
Aucune preuve d’interruption à mi-volume. Un retour 0, un signal après fermeture ou une
interruption avant le premier événement de progression invalide l’essai.

## R6 et R7 · TEC-15

À chaque appel, copier le lot dans une racine privée distincte en conservant son nom UUID.
Préparer une autre destination sans base ni auxiliaires, sauf le témoin explicitement indiqué.
Vérifier le package, l’admission, le runtime scellé et les références du clone. Ancrer la décision
de banc pour la fenêtre propre à l’appel. Le lanceur R1 est celui de `e8cd7e8`, release
`a18a011`. Comparer arborescence du transfert présenté et de la destination, empreinte de
la base source et manifeste original avant et après. Revérifier O07 sur les deux originaux.

| Variante | Seule variation sur copie | Résultat et protection |
| --- | --- | --- |
| Témoin | Aucune | 0 `restored`, SHA SQLite identique à G-R, intégrité et export complets concordants. |
| F1 | Ajouter un espace au manifeste sans réancrer. | 1 `MANIFEST_ALTERED`. |
| F2 | Omettre `files/00000` (configuration référencée), sans toucher au manifeste. | 1 `MISSING_FILE`. |
| F3 | Lot « Table seule » ci-dessus. | 1 `RELEASE_SCHEMA_MISMATCH`. |
| F4 opératoire | Aucune décision utilisable. | Zéro appel dans le pilote, répertoire de données vide. Geste de procédure, sans visa simulé du produit. |
| F4 technique | UUID syntaxiquement valide différent du nom du lot. | 1 `RESTORE_POINT_MISMATCH`. |
| F5 | ACL temporaire interdisant la création dans le répertoire de données. Écriture témoin refusée puis permise. | 1 `O08_INVALID_OR_UNREADABLE_INPUT` sous R1. Le préfixe diffère de la CLI disjointe. Le résumé privé conserve le suffixe commun. |
| F6 | Quatre destinations, base seule puis chacun des auxiliaires seul, `-wal`, `-shm`, `-journal`. | Quatre codes 1 `DESTINATION_EXISTS`. Base identique à G-R. Chaque auxiliaire de deux octets est resté seul et inchangé. |

Pour F3 créer uniquement `CREATE TABLE mep072_temoin (id INTEGER PRIMARY KEY)`
dans la base de constitution d’épreuve, avant O07. La différence des exports SQL triés se
limite à cette instruction. Table vide, aucun changement de migration ni de données.
Les deux `create` et `verify` passent. Seul O08 sur la contre-épreuve refuse avant installation.
Cet essai ne qualifie **jamais TEC-16 F3**.

Tous les refus ont préservé les fichiers présentés et le contenu initial du répertoire de
données du clone, sans fichier de staging. Sous R1, conserver le diagnostic exact de F5 et
faire accepter son équivalence de portée ou rejouer la CLI disjointe. Empreinte des témoins
auxiliaires avant et après
`63174ecb58f262e8d0eb62348b79df1ae79c31c14586e1feb47181fec25b710f`.
Ne jamais retirer un auxiliaire pour forcer une reprise. Isoler la destination et refaire
la sélection autorisée sur une nouvelle pose.
