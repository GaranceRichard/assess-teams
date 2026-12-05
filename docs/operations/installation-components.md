# MEP-061 — Pose locale des composants et des dépendances

[Critères canoniques](../backlog/source/mess/f13.md#mep-061--installer-les-composants-et-dépendances) ·
[Préparation MEP-060](installation-prerequisites.md) ·
[Précontrôle MEP-024](autonomous-package/protocol.md) ·
[Pose hors ligne MEP-059](python-wheelhouse/protocol.md).

## Préparation du changement — MEP-061

- Périmètre : poser le package applicatif, le frontend compilé et les wheels acquis dans les chemins MEP-060.
- Objectif : produire un lot contrôlé et relançable sous la même identité de package, avec un résultat observable pour chaque étape.
- Effets attendus : appliquer le précontrôle MEP-024 du runtime externe, réutiliser le pip de préparation et le verrou MEP-059, contrôler les copies avant publication et journaliser la pose et les refus.
- Risques : installation partielle déclarée réussie, contenu existant écrasé, résolution réseau, runtime utilisé sans admission ou fuite d'une donnée de configuration.
- Vérification : tester la pose, les refus, l'interruption et la reprise sur copies jetables, puis exercer la pose des quinze wheels sur le banc compatible MEP-059. Aucun parcours utilisateur modifié. Le pré-push applique les contrôles transverses de la matrice.
- Fichier : `scripts/distribution/installation_plan.py`
- Fichier : `scripts/distribution/installation_components.py`
- Fichier : `scripts/distribution/installation_release.py`
- Fichier : `scripts/distribution/package_common.py`
- Fichier : `scripts/distribution/python_wheelhouse.py`
- Fichier : `scripts/distribution/test_installation_components.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`

Le contrôle MEP-024 reste obligatoire à l'entrée publique. Les essais
techniques sur le banc MEP-059 exercent la pose et la reprise sans créer
de document d'admission. I01 porte l'admission du runtime client. I03
porte l'installation dans le profil Windows Server/MESS avec les
identités, chemins et ACL réels. L'initialisation des données relève du
PBI MEP-062.

Le premier essai sur le package réel a confirmé sa structure
`web/frontend` et `web/static/swagger-ui`. Pour respecter les racines de
MEP-021, le code posera le contenu React directement dans
`paths.frontend` et Swagger dans `paths.static/swagger-ui`. La copie
intégrale du package reste vérifiable dans la version installée.
Le nouvel essai contrôlera les deux emplacements et la reprise de pose.

Les racines préparées peuvent porter des ACL explicites. La pose garde
ces répertoires et ne publie que les entrées absentes après comparaison
avec le package. Le test de reprise partielle vérifie la conservation
de la racine et la complétion d'un sous-ensemble déjà conforme.

## Utilisation

Lancer depuis le checkout de préparation fiable, avec son Python et son
pip acquis. Le contrôle et la pose s'exécutent sur l'hôte Windows qui
accède aux chemins d'installation et au runtime externe privé.

```powershell
backend/.venv/Scripts/python.exe scripts/distribution/installation_components.py <package> `
  --source <sha-git> --manifest-sha256 <empreinte-manifeste> `
  --configuration <fichier-absolu> --runtime-admission <fichier-admission> `
  --runtime-admission-sha256 <empreinte-admission>
```

La commande vérifie le package et le runtime via MEP-024 puis réutilise
la préparation de MEP-060 et la pose MEP-059. Le pip du poste de
préparation est injecté uniquement pour la pose. Les wheels sont
installées depuis le package vérifié avec contrôle des empreintes,
configurations pip externes désactivées et garde réseau active.

Le package intact et les dépendances sondées sont publiés dans
`paths.releases/<empreinte-manifeste>/package` et
`paths.releases/<empreinte-manifeste>/site-packages`. Le reçu
`installation.json` lie les fichiers de dépendances au SHA, au manifeste
et à l'empreinte d'admission. React et Swagger sont posés aux destinations
déclarées. Les répertoires préparés et les données persistantes sont conservés.
La collecte des autres statiques, les processus et l'initialisation des
données relèvent de leurs étapes respectives. [Initialisation MEP-062](installation-database.md).

Chaque tentative de pose produit un journal JSONL sous `paths.logs`.
L'empreinte et la dernière étape distinguent un refus, une reprise et
une pose complète. Une relance vérifie la version et ses dépendances
avant réutilisation et complète les assets conformes manquants. Un
contenu divergent est refusé avant remplacement. Une interruption
brutale peut laisser une zone temporaire sans état de succès.
Le code 0 et l'événement `completed` attestent la pose des composants.

## Preuves et qualification restante

- Banc Windows 10.0.26300 AMD64, package authentique MEP-024 du SHA
  `e24cf9d` (648 fichiers), interpréteur de banc MEP-059 3.13.17 retrouvé
  par ses empreintes. Pose réelle des quinze wheels et imports natifs
  YAML/rpds avec `NETWORK_ATTEMPTS=0`.
- Une interruption avant la publication des assets laisse un journal
  d'échec. La relance vérifie et réutilise la version, termine la pose
  et préserve la base témoin. Un essai des assets réels couvre aussi
  la complétion d'un frontend partiel, la racine conservée et Swagger.
- L'entrée publique refuse l'absence d'admission et une copie privée
  de son composant backend avant préparation. Les tests automatisés
  couvrent aussi l'échec pip, les dépendances altérées et le contenu
  frontend divergent.
- I01 reste l'admission du runtime du MESS. I03 reste la pose avec ce
  runtime sur Windows Server/MESS et la vérification des droits et du
  fonctionnement hors ligne sur la cible.

La préparation a précédé les modifications. La revue du README, des
règles agents, de la charte, de la DoD, de la stratégie de tests, des
fondamentaux et d'OpenAPI confirme le périmètre exploitation. Les
preuves MEP-021/024/059, le contrat HTTP et les parcours publics sont
conservés. Les contrôles transverses du pré-push et la CI exacte sont
ceux déterminés par la matrice du dépôt.

Les 39 tests du composant distribution passent dans l'environnement
temporaire du gate. Le scénario local de pose n'exerce aucun parcours
navigateur. Les E2E relèvent du gate de publication transverse.

## Préparation du changement — exécution CI des tests MEP-061

- Périmètre : exécuter les tests de pose dans la suite backend aux côtés des tests MEP-060.
- Objectif : utiliser Django depuis le runtime backend existant dans les tests qui importent la configuration.
- Effets attendus : le gate backend découvre les deux modules de tests d'installation et le gate dépôt conserve ses tests portables.
- Risques : perdre des cas au changement de lanceur ou faire dépendre le gate dépôt des bibliothèques backend.
- Vérification : exécuter les seize scénarios d'installation via pytest et les 23 scénarios de distribution avec Python sans Django.
- Fichier : `backend/tests/test_distribution_installation.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`

Les deux tests pytest passent et exécutent les seize scénarios
d'installation. Les 23 tests du contrôle dépôt passent avec le Python
sans Django. Les commandes et critères de publication sont conservés.

La CI MEP-060 sur bb864a7 a révélé que le sous-processus doit
partir du répertoire backend pour conserver des chemins compatibles
avec la fusion de couverture. Les deux modules seront rejoués depuis
cette racine et leurs données de couverture seront inspectées.

Les deux modules réussissent sous couverture avec le backend comme
racine. Toutes les sources enregistrées se résolvent et le rapport
XML est généré à partir de cette racine.
