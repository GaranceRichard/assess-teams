# Partage en lecture seule du runtime privé pour O08

## Préparation du changement — Mandat O08 R1

- Périmètre : O08 autonome sur REF-WIN-01, pour un lot O07 fermé et un clone du même hôte. MEP-065 conserve la trace O06 et le point pré-upgrade.
- Objectif : restaurer avec l’unique runtime privé admis dont l’arbre et les octets sont communs à la source et au clone.
- Effets attendus : une décision distincte et ancrée lie les deux configurations, leurs contrôles, le lot et son ancre, le chemin exact du runtime, son admission I01 et une fenêtre UTC. Le chemin O08 disjoint reste disponible par sa commande historique.
- Risques : exécution avant précontrôle, substitution entre validation et pose, droits effectifs d’écriture ou suppression, alias NTFS et recouvrement des fichiers modifiables. Un refus doit préserver la source, le lot et la destination SQLite.
- Vérification : régression O08 partagée et disjointe, refus indépendants, restauration O07/O08 et retour MEP-065, backend renforcé et chaîne fictive Windows avec ACL et cycle services seuls. Les gates de livraison utilisent le diff réel.
- Fichier : `backend/tools/sqlite_restore.py`
- Fichier : `backend/tools/sqlite_restore_destination.py`
- Fichier : `scripts/distribution/restore-shared-runtime.ps1`
- Fichier : `scripts/distribution/restore_runtime_guard.ps1`
- Fichier : `scripts/distribution/restore_runtime_handles.ps1`
- Fichier : `scripts/distribution/installation_restore.py`
- Fichier : `scripts/distribution/restore_selection.py`
- Fichier : `scripts/distribution/package_tooling.py`
- Fichier : `backend/tests/test_distribution_restore.py`
- Fichier : `backend/tests/test_distribution_restore_acl.py`


[Parcours de l’architecte organique du MESS](../quality/autonomie-mess/lot-3/procedures.md#parcours-de-larchitecte-organique-du-mess).

## Décision et fenêtre de maintenance

L’autorité habilitée fournit le SHA-256 d’un JSON UTF-8 par canal de confiance. Elle
autorise le point, le clone et les effets absents, puis consigne l’arrêt O02 et le
gel des interventions sur le runtime. Conserver le JSON, l’admission I01 et leurs
ancres dans le dossier privé. L’admission I01 reste une décision indépendante.

| Champ | Valeur attendue |
| --- | --- |
| `format`, `decision`, `reference` | Entier 1, chaîne `o08-shared-runtime`, référence opaque de 1 à 80 caractères ASCII alphanumériques, point, tiret ou soulignement après le premier caractère |
| `source`, `clone` | Objets avec `configuration`, `configurationSha256` et `control`. Chemins absolus des JSON MEP-021 et des racines de contrôle, et SHA-256 des configurations |
| `bundle`, `point`, `manifestSha256` | Chemin absolu du lot après transfert éventuel, UUID du point et ancre du manifeste fournie à la capture |
| `runtimeRoot`, `runtimeAdmissionSha256` | Chemin canonique absolu identique dans l’admission et les deux configurations, SHA-256 du JSON I01 qui inventorie taille et empreinte de chaque fichier |
| `sourceCommit`, `packageManifestSha256` | Identité du package posé sur le clone, confirmée indépendamment de son contenu |
| `toolsSourceCommit`, `toolsManifestSha256` | Identité du package qui fournit l’outillage O08 authentifié. Ce package peut être distinct de la release à restaurer |
| `windowStartUtc`, `windowEndUtc` | Bornes UTC de la forme `2026-12-14T18:30:00Z`, fin exclue |

La configuration source correspond aux octets capturés par O07. Utiliser des chemins
Windows absolus et canoniques dans les deux configurations partagées. Isoler
configuration, données et auxiliaires SQLite, secrets, TLS, releases et wheels posées,
assets, contrôle et tâches, logs, temporaires, sauvegardes et externes. Garder le runtime
hors du parent privé du lot. Fournir les fichiers requis sur le clone dans l’ordre privé
du lot. Le contrôle refuse les alias, jonctions, recouvrements et liens physiques des
fichiers du runtime et des références privées contrôlées.

## ACL du runtime et exécution hors ligne

Confirmer l’accès filtré, l’arrêt ou la suspension des producteurs, le gel du runtime et
l’absence de SQLite et de ses auxiliaires à destination. Utiliser NTFS sur un disque
local fixe. L’autorité Windows prépare une DACL protégée à la racine et vérifie
l’arbre entier. La lecture et l’exécution sont accordées aux SID individuels de
l’opérateur et des comptes API configurés, à SYSTEM et, si nécessaire, à OWNER RIGHTS.
SYSTEM est le seul SID admis avec des droits de modification. Si le propriétaire diffère
de SYSTEM, une ACE OWNER RIGHTS applicable et sans écriture neutralise son droit
implicite de modifier la DACL. Le frontal Caddy utilise ses propres chemins.
L’opérateur utilise une console Windows sans élévation. L’autorité maintient les
interventions privilégiées suspendues pendant la fenêtre et vérifie séparément
les ACL effectives du lot, du parent, de la pose et du répertoire de données.
[SID et droits du propriétaire](https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/security-identifiers).

Utiliser le vérificateur MEP-024 authentifié indépendamment pour vérifier l’intégrité
du package d’outillage avant d’utiliser son lanceur. O08 vérifie séparément la
release posée et ses wheels. Le lot peut donc conserver la release qui l’a produit.
Préparer les variables depuis le bordereau et la décision.

| Variables | Provenance |
| --- | --- |
| `$toolsPackage`, `$toolsSourceCommit`, `$toolsManifestSha`, `$verifier` | Arbre extrait, identité et ancre du package d’outillage, vérificateur authentifié séparément. Les valeurs concordent avec les champs `tools*` de la décision. |
| `$decision`, `$decisionSha` | JSON UTF-8 approuvé et SHA-256 transmis par l’autorité par canal de confiance indépendant. |
| `$admission`, `$admissionSha` | Dossier I01 et ancre indépendante concordant avec `runtimeAdmissionSha256`. |
| `$cloneRequiredFiles` | Tableau PowerShell des chemins absolus des externes restitués dans l’ordre O07. Utiliser `@()` si le lot n’en déclare aucun. |

```powershell
& $verifier -IntegrityOnly -Package $toolsPackage -Source $toolsSourceCommit -ManifestSha256 $toolsManifestSha
if ($LASTEXITCODE -ne 0) { throw 'Package O08 refuse' }
$launcher = Join-Path $toolsPackage 'scripts/distribution/restore-shared-runtime.ps1'
$anchors = @{ Decision = $decision; DecisionSha256 = $decisionSha; RuntimeAdmission = $admission; RuntimeAdmissionSha256 = $admissionSha }
& $launcher -Verifier $verifier @anchors -RequiredFile $cloneRequiredFiles
if ($LASTEXITCODE -ne 0) { throw 'Restauration O08 refusee' }
```

Le lanceur vérifie décision, chemins et ACL avant que MEP-024 lise et sonde les octets
admis. Il garde ouverts les descripteurs du runtime et de son chemin sans partage
de suppression et conserve les fichiers du runtime ouverts en lecture. Avant la pose
SQLite exclusive, O08 revérifie fenêtre, ACL, octets et isolation. Le résultat JSON
lie la restauration à la décision, à l’admission et à la fenêtre.

Après interruption, contrôler SQLite, ses auxiliaires et tout fichier `.restore-*`.
Préserver l’état partiel sous ACL. Si la base existe, faire viser une nouvelle
destination. Garder la source et le lot sous contrôle d’empreintes.
La [commande historique](sqlite-restore.md#restaurer-la-base) couvre les chemins disjoints.
[MEP-065](installation-rollback.md) conserve sa trace O06 achevée et son point pré-upgrade.

## Services seuls et suite du Lot 4

Appliquer la [séquence de démarrage et de mesure](sqlite-restore.md#redémarrer-et-mesurer).
Joindre les neuf sondes, le statut des trois tâches inactives et désactivées, la
comparaison des données et l’arrêt sûr. Rapprocher les effets externes, dont les
remises SMTP, avant toute autorisation de reprise. Garder le runtime protégé jusqu’à
la fin de l’intervention.

Après validation de R1, J2 exige un point et une ancre identifiés, une destination
vierge et la preuve services seuls. J3 exige deux clones vierges par jeu historique
concerné, avec comparaison des dictionnaires, états et oracles. Garder les témoins
incompatibles en quarantaine. [Mandat O08](../quality/autonomie-mess/mandat-o08.md).



## Preuves du banc présentées au produit

Le 15 décembre 2026, le banc Windows AMD64 10.0.26300 a utilisé un seul CPython
3.13.17 privé sur NTFS. Deux poses hors ligne de la release historique du Lot 3
`a18a011ea5e3a68544e2f950ec882d57c1e337e8` ont installé chacune les quinze wheels,
avec `NETWORK_ATTEMPTS=0`. Le correctif a été exercé depuis un package de banc distinct.
Le lot fictif a été fermé par O07 et vérifié avant transfert puis sur la copie.
Le Planificateur a exécuté les services sous le jeton interactif non élevé du banc.
Les réserves sur les comptes dédiés, I01 et I03 restent ouvertes pour le MESS.

| Témoin | Résultat |
| --- | --- |
| TEC-15 N, point fictif `7c93aecd-a4f4-4ba5-b29c-8e78be26e998` | `restored` en 5 772 ms. Empreinte SQLite installée égale à celle du lot. Intégrité et clés étrangères vérifiées. A sur le clone, A et B sur la source intacte. |
| Ancre O07 et données | Manifeste `14953fe685215594fdb958a3dc204ad23f3c3c91ce9fc426f19f2b3fe093be56`, SQLite `a679831b947e111ff16355b592d4427c295ed7af0a7d11a51c7ee4bdd90055bf`. |
| Schéma et migrations | `9805075358ff717e16c721448c37e8168ff4fe92faa8e867da99a1a7abafc8df` et `1310a2517ed40308e4c2f013b3f3f45d06945694e092daff95b058080d48c216`. |
| Services seuls | Neuf sondes MEP-025 réussies. Notifications, réinitialisations et échéances inactives et désactivées. Arrêt sûr avec libération des ports. |
| TEC-15 F4, UUID conflictuel | Point valide différent du dossier autorisé, code 1 `RESTORE_POINT_MISMATCH`, SQLite absent. Une décision altérée et une admission absente ont été refusées dans deux autres essais. |
| Refus spécifiques à R1 | Une ACL inscriptible et un fichier du runtime substitué ont été refusés séparément. Les cinq refus du lanceur ont préservé la source, les octets du lot et la destination vierge. |
| ACL et chemins, témoins jetables séparés | Lecture et exécution autorisées, écriture et modification de la DACL refusées sous le jeton effectif. Jonction, lien physique et segment relatif refusés. Refus indépendants pour runtime dans le parent du lot, runtime fourni comme externe et recouvrements parent/enfant. |
| TEC-15 F6, intégration automatisée | Base préexistante et auxiliaire préexistant testés séparément avec un témoin de contenu. Refus `DESTINATION_EXISTS` sans écrasement. |

Les intégrations automatisées couvrent aussi une interruption après la copie de travail,
le nettoyage, la reprise, la relecture et le refus d’une seconde pose. Elles rejouent
O08 avec chemins disjoints et MEP-065 avec son lot pré-upgrade, sa trace et ses refus.
Le banc valide R1 avec des données fictives. I01, I03 et le candidat MESS exact gardent
leurs décisions et preuves propres. Les campagnes TEC-16, F3 et R3 relèvent de leurs mandats.

## Revue documentaire et plan de livraison

La préparation de cette procédure a précédé le code. Le README et les références qualité,
architecture et API ont été relus. La correction concerne un geste d’exploitation privé,
sans changement de contrat HTTP, du frontend ni des migrations. Les essais de développement
ont donc visé SQLite, le package Windows, le cycle et le diagnostic. La matrice classe
les scripts de distribution comme transverses et impose le périmètre complet au pré-push
et à la CI sur le SHA publié. Le visa produit précède cette publication.

Le visa du 15 décembre 2026 porte sur `44768aaefdd2cfb5613826b64d7e2db05efae18a`.
Les huit fichiers techniques du banc ont les mêmes octets que ce commit. Le manifeste
d’outillage du banc est `e74ee51cb91d7b52cfa00df84a3d58cd82f94eea5fb0a29177580e6eec32b013`.
Le backend Windows a compté 1 996 réussites et un test réservé à POSIX ignoré sur dix
partitions vérifiées, avec 97,19 % de couverture. Le pré-push et la CI restent exigés
sur le candidat de livraison. [Visa et réserves](../quality/autonomie-mess/mandat-o08.md#visa-produit-du-15-décembre-2026).


## Préparation du changement — Témoin de transfert O07 sur POSIX

- Périmètre : fixture du transfert O07 dans le test de restauration autonome.
- Objectif : reproduire un parent de lot privé sur le runner Linux de la CI.
- Effets attendus : vérifier avant et après transfert les octets du même lot sous un parent en mode 0700.
- Risques : le mode créé implicitement sur POSIX déclenche le refus de stockage privé avant le contrôle attendu.
- Vérification : rejouer le test de transfert, les suites backend et le pré-push exhaustif. Confirmer le SHA de correction dans la CI.
- Fichier : `backend/tests/test_distribution_restore.py`

Sur le SHA `9f58510efe9dc669169a76979e7d4b19d7976110`, la partition Linux 5/10 a
renvoyé `PRIVATE_STORAGE_REQUIRED` sur le parent de transfert créé par la fixture.
Les contrôles du produit ont exercé le refus attendu pour ce répertoire. La correction
porte sur la préparation du témoin. [CI du premier push](https://github.com/GaranceRichard/assess-teams/actions/runs/49688965911).
