# MEP-024 — Consolidation du lot d’outillage cible

Le responsable produit a approuvé le [plan de consolidation](README.md#plan-minimal-de-consolidation-mep-024--soumis-à-décision-produit).
La réalisation part de `1ab1d7c` après livraison de MEP-026 et MEP-027. Les deux CI de
publication ont réussi. Les clôtures historiques et les réserves I01 et I03 conservent leur portée.

## Préparation du changement — lot d’outillage et Python privé unique

- Périmètre : assembler et vérifier les outils réellement livrés au SHA et les rendre invocables depuis le package authentifié, avec le Python privé admis et le pip hors ligne de la remise.
- Objectif : supprimer l’exigence d’un checkout et d’un deuxième Python sur l’hôte MESS tout en conservant les contrôles I01 ainsi que les refus des commandes publiées.
- Effets attendus : Windows PowerShell vérifie le package et les octets du programme privé avant la sonde ABI existante. Après succès, le même Python amorce les dépendances verrouillées dans un espace temporaire et lance les outils. Le pip local est isolé, livré séparément du wheelhouse produit et inutilisé par l’API et les workers.
- Risques : exécution avant authentification, imports depuis l’hôte, roue d’amorçage substituée, régression des anciens lots, espace temporaire insuffisant ou changement de contrat de mise à jour et restauration.
- Vérification : exercer les vrais refus d’altération et d’admission avant exécution, puis la pose avec les roues et le pip locaux depuis un arbre sans checkout. Vérifier les appels de préflight, initialisation, diagnostic, cycle et mise à jour avec leurs contrats actuels et la garde réseau existante.
- Fichier : `distribution/tooling/pip-26.3-py3-none-any.whl`
- Fichier : `scripts/distribution/invoke-package.ps1`
- Fichier : `scripts/distribution/package_tool.py`
- Fichier : `scripts/distribution/package_tooling.py`
- Fichier : `scripts/distribution/package_sources.py`
- Fichier : `scripts/distribution/package_assemble.py`
- Fichier : `scripts/distribution/package_verify.py`
- Fichier : `scripts/distribution/installation_plan.py`
- Fichier : `scripts/distribution/python_wheelhouse.py`
- Fichier : `scripts/distribution/test_package_tooling.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`

## Validation prévue

Le plan local couvre le composant assemblage et les entrées d’outillage, puis l’intégration avec
le manifeste, le vérificateur Windows, le chargeur de configuration, les wheels et la pose.
Le banc d’intégration attend un CPython Windows AMD64 3.13 de test, distinct de toute décision
d’admission MESS, et un package sans Git ni venv. Les contrôles de non-régression backend existants
couvrent initialisation, diagnostic, cycle, mise à jour et restauration selon les entrées affectées.
Les écrans, les assets et le contrat HTTP ne changent pas. Les parcours E2E métier sont hors
du feedback ciblé. Le pré-push et la CI décident de leur périmètre obligatoire sur le diff réel.
Le README produit conserve ses liens vers le guide. Les preuves et statuts existants sont préservés.

## Composition et confiance

Le manifeste format 2 d’un candidat consolidé inventorie les scripts d’installation et de
maintenance dans `scripts/distribution`, les lanceurs d’application dans `scripts/operations`,
la roue pip dans `distribution/tooling` et les quinze wheels applicatives inchangées dans
`python`. Les sources outillage proviennent directement des blobs Git du SHA candidat.
Le build, les tests et la qualification restent sur le poste de préparation. Les archives
historiques conservent leur manifeste d’origine.

La roue originale `pip-26.3-py3-none-any.whl` est reprise de l’archive locale de preuves I01
et porte le SHA-256 `f3b60b20ffaadd4415ed7957212a38ac63fa4c5fa375bd0f4a797777940fad13`.
Le [fichier publié et son attestation PyPI](https://pypi.org/project/pip/26.3/#files) indiquent
cette même empreinte et le dépôt éditeur `pypa/pip`. Les auteurs, la licence MIT de pip et
les notices originales de ses dépendances embarquées sont dans la roue. La roue reste dans
le lot d’outillage. Elle ne fait partie ni du runtime fourni par le MESS ni du site-packages
de la version applicative.

## Utiliser le lot

1. Sur un poste de préparation, le plan en lecture seule MEP-060 peut encore s’exécuter
   indépendamment d’I01. Sur cible, authentifier l’arbre avec le vérificateur PowerShell obtenu
   par canal de confiance et l’empreinte du manifeste. Ce contrôle est disponible avant la
   livraison du runtime et authentifie aussi le lanceur.
2. Reprendre le [bloc PowerShell du guide](../installation-guide.md). Chaque appel au lanceur
   authentifié revérifie le package et l’admission transmise séparément. Il réutilise le contrôle
   PowerShell des octets, du PE AMD64 et la sonde CPython isolée d’I01 sans modification.
   La sortie normale du précontrôle reste hors du rapport produit par la commande.
3. Après le verdict favorable du précontrôle, ce même CPython exécute pip depuis la roue locale
   vérifiée. Les wheels MEP-059 sont contrôlées et posées dans un espace temporaire privé pour
   charger Django et le validateur de configuration avant la pose persistante. Le code du
   validateur et la transaction d’installation restent ceux de MEP-060 et MEP-061.
   Un processus du même CPython exécute la commande. Il termine avant le retrait de l’espace
   temporaire pour libérer les modules natifs Windows. Prévoir de la place pour cet amorçage et
   des racines locales courtes pour les versions et les statiques, dont les notices Swagger.
4. Les étapes `plan`, `install`, `initialize`, `diagnose`, `cycle` et `upgrade` conservent
   les arguments de leurs commandes publiées. Passer des chemins absolus. Utiliser le même
   chemin de runtime que celui du JSON d’instance. Conserver le package, les ancres et la
   preuve d’admission sous ACL pour les interventions de cycle. Pour l’upgrade, vérifier
   d’abord le package d’arrivée et reprendre l’admission associée au runtime en service.
   La [restauration](../sqlite-restore.md) utilise les outils du backend et les wheels posées.
   La commande `rollback` orchestre le [retour après mise à jour](../installation-rollback.md).
