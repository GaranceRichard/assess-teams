# MEP-062 — Initialisation de SQLite et des données

[Critères F13](../backlog/source/mess/f13.md#mep-062--initialiser-sqlite-et-les-données-nécessaires) ·
[Préparation MEP-060](installation-prerequisites.md) ·
[Pose MEP-061](installation-components.md).

## Préparation du changement — MEP-062

- Périmètre : initialiser la base persistante d’une version posée par MEP-061, avec la configuration MEP-021, les contrôles MEP-024/060 et le runtime externe prévu par le package.
- Objectif : fournir une commande d’exploitation relançable qui applique les migrations Django et peut créer explicitement le premier Superadmin par `createsuperuser`.
- Effets attendus : utiliser uniquement `sqlite.file` avec les réglages de production, préserver les comptes et les données existants, borner la transaction SQLite et retourner un refus expurgé en cas d’échec.
- Risques : démarrage sur une version partiellement posée, base étrangère ou d’une version ultérieure, écriture refusée, migration partielle, compte dupliqué après relance et fuite de secrets.
- Vérification : tester la commande, le processus Django isolé, SQLite réelle, les refus et le rollback, puis réutiliser le package et les wheels MEP-024/059 sur le banc MEP-060/061. Le pré-push et la CI appliquent la matrice transverse. Aucun contrat HTTP ni parcours navigateur modifié.
- Fichier : `scripts/distribution/installation_database.py`
- Fichier : `scripts/distribution/initialize_sqlite.py`
- Fichier : `scripts/distribution/initial_superadmin.py`
- Fichier : `backend/tests/test_distribution_database.py`
- Fichier : `backend/tests/test_distribution_database_refusals.py`
- Fichier : `backend/tests/distribution_database_helpers.py`

L’entrée exploitation vérifie la pose et l’admission MEP-024. Le banc appelle séparément
l’étape SQLite sur des chemins jetables et utilise l’interpréteur déjà qualifié pour les wheels.
I01 couvre l’admission du runtime MESS. I03 couvre l’exécution sur Windows Server/MESS sous
les identités et ACL effectives, avec le fichier SQLite de l’installation de recette.


## Exécution

Depuis un checkout de préparation fiable, avec son Python et la pose MEP-061 terminée,
exécuter sur l’hôte qui accède au runtime externe et aux chemins MESS. Utiliser le SHA complet,
l’empreinte du manifeste et la référence d’admission approuvés lors de la pose.

```powershell
& backend/.venv/Scripts/python.exe scripts/distribution/installation_database.py `
  --configuration $configuration --source $source --manifest-sha256 $manifestSha256 `
  --runtime-admission $admission --runtime-admission-sha256 $admissionSha256
```

Pour demander le premier Superadmin, ajouter `--bootstrap-superadmin-file $bootstrapFile`.
Le chemin doit être absolu. Le fichier JSON UTF-8 contient les trois champs `username`, `email`
et `password` renseignés par l’exploitant. Le créer dans un emplacement séparé protégé par ACL,
lisible par l’identité d’initialisation. Le chemin seul figure dans les arguments. Transférer
l’identifiant au titulaire par le canal privé prévu et retirer le fichier de bootstrap dès usage.
Le mot de passe suit les validations Django. Les valeurs de l’amorçage local de développement
sont refusées. Un Superadmin actif, staff et doté d’un mot de passe utilisable est conservé à
chaque relance. Si seuls des Superadmins inutilisables existent, l’option bootstrap est refusée.

La commande vérifie les répertoires MEP-060, la version, le reçu, les dépendances et les assets
MEP-061, ainsi que le runtime via le contrôle MEP-024. Django tourne de façon isolée avec le code
et les dépendances de la version posée. La configuration MEP-021 fixe seule la destination `sqlite.file`.

Les migrations et le bootstrap demandé partagent une transaction SQLite. Les contrôles comparent
l’historique appliqué, les tables et les colonnes attendues et vérifient l’intégrité SQLite et les
clés étrangères. Les migrations non atomiques ou inverses sont refusées. Les migrations et les
comptes déjà présents sont conservés en cas de refus. Une première tentative échouée peut laisser
un fichier SQLite vide, réutilisable à la relance. La commande conserve DELETE/FULL, DEFERRED,
le timeout de 5 s et `CONN_MAX_AGE=0`.

Le code 0 et `status: initialized` attestent la fin de cette étape après commit. Les refus renvoient
un code non nul et un diagnostic expurgé par étape. Les sorties brutes de Django, le document privé
et les identifiants restent hors du rapport. Le diagnostic complet d’installation relève de MEP-025.


## Preuves sur banc et qualification cible

Le banc Windows 10.0.26300 AMD64 a repris le package MEP-024 du commit
`e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f`, manifeste
`59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170` (648 fichiers).
L’archive et le binaire CPython 3.13.17 ont été vérifiés selon les empreintes MEP-059.
Le préflight MEP-060 puis la pose locale MEP-061 ont réutilisé les quinze wheels verrouillées
avec `NETWORK_ATTEMPTS=0` et des imports natifs vérifiés. Le banc a ensuite exécuté l’étape SQLite
sur les composants posés, dans un espace jetable. L’appel à l’entrée publique sans admission I01
a refusé l’opération avant toute création de base.

| Critère | Résultat sur banc |
| --- | --- |
| CA01 | 56 migrations appliquées dans `sqlite.file` sous le répertoire persistant préparé. Réglages SQLite de production vérifiés et aucun compte implicite. |
| CA02 | Un Superadmin actif, staff, sans rôle métier et avec un mot de passe utilisable après demande explicite. |
| CA03 | Deux relances, dont une avec la même option et le fichier privé retiré, gardent la base et le compte octet pour octet. |
| CA04 | Fichier SQLite en lecture seule, schéma étranger et conflit réel de la migration `identities.0003` refusés sans modification de la base. Après résolution du conflit sur le banc, la relance a réussi. |

Les 126 tests ciblés couvrent MEP-060/061/062, la configuration d’installation et SQLite.
I01 reste l’admission du runtime client. I03 reste l’exécution du même enchaînement sur
Windows Server/MESS avec ce runtime et les chemins, identités de service et ACL effectifs,
y compris le refus sous une identité sans droits sur la base. Le registre conserve le statut
Ouvert dans l’attente de cette qualification.

Le document a été préparé avant le changement. La revue a couvert le README, les règles agents,
la charte, la DoD, la stratégie de tests, les fondamentaux et OpenAPI. Le README rend la nouvelle
étape d’installation accessible. Les vérifications HTTP, build frontend et E2E relèvent des gates
transverses. Les validations locales ciblées portent sur la commande et ses dépendances.
