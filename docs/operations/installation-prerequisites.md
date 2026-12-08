# MEP-055 — Prérequis et profil de référence

Contrat courant de MEP-055, consolidé à partir des livraisons MEP-021, MEP-022 et MEP-057.
[Source F11](../backlog/source/mess/f11.md) · [contrôles et limites](installation-prerequisites-validation.md).
Les neuf approbations externes D01–D09 ne sont pas un processus produit demandé et ne conditionnent
plus le développement. Leurs analyses restent accessibles dans le [dossier historique](installation-prerequisites-arbitration.md).
Le profil ci-dessous fixe la **convention technique publiée** pour les contrôles d’hôte et de candidat.
La [revue et la décision documentaire](installation-prerequisites-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) couvrent cette convention. L’installation et l’homologation MESS demandent des preuves sur la cible.

## Contraintes acquises

- Hébergement on-premise, SQLite permanente ; aucun Docker, Node/npm, Vite ou build frontend sur cible.
- Installation et usage sans Internet ; réseau interne pour clients, DNS, temps et SMTP permis.
- Build normal React et dépendances préparés ailleurs ; aucun CDN, police ou script distant obligatoire.
- Même fichier SQLite local pour API et workers sur un hôte ; ni SMB/NFS, dossier synchronisé ni multi-hôte.
- DELETE/FULL, timeout 5 s, DEFERRED, CONN_MAX_AGE=0 et FK actives selon les [preuves SQLite](sqlite/README.md).
- HTTPS, sessions/CSRF, origine exacte et pairs de proxy selon le [contrat HTTP](../architecture/http-security.md).
- Secrets forts hors sources, package et preuves ; aucun compte ou seed développeur sur cible.
- LICENSE/NOTICE et droits de redistribution conservés ; inventaire fermé avant package.

## Profil technique de référence REF-WIN-01

Windows Server est la référence technique du projet. Le profil peut évoluer sur incompatibilité
démontrée, avec version du profil et requalification explicites. Les séries ci-dessous décrivent
le profil. Les versions, binaires, empreintes et refus exacts sont dans l’[inventaire MEP-057](distribution-inventory/README.md).

| Axe historique | Convention testable du projet | Preuve ou limite à conserver |
| --- | --- | --- |
| D01 — hôte | Windows Server 2022 AMD64, un hôte API/workers/SQLite, banc isolé de 2 vCPU, 4 Gio RAM, disque local de 40 Gio | Relever édition/build/correctifs et espace réellement libre. Les ressources du banc ne fixent aucun minimum MESS. |
| D02 — runtime | CPython standard 3.13 AMD64 provisionné par le MESS hors du package, dans un répertoire local privé à l’application, ABI `cp313` avec GIL, sqlite3, TLS et tzdata locaux | MEP-057 identifie le banc et ses versions. MEP-059 démontre l’installation et les imports des wheels sur ce banc. Le runtime final reste soumis à I01. |
| D03 — HTTP | Waitress WSGI 3.x sur 127.0.0.1:8000, Caddy 2.x local pour TLS, assets React/Django et proxy API/admin | Versions inventoriées par MEP-057. Routage, droits et intégration sur cible restent à éprouver (I03). |
| D04 — confiance | Origine de banc `https://assess-teams.test:8443`, certificat/clé privés fournis localement, chaîne de test installée sur clients/Python | Aucune demande ACME Internet ; contrôle chaîne/nom/expiration et renouvellement local ; PKI réelle du site distincte |
| D05 — flux | Client→frontal TCP 8443 ; frontal→API loopback 8000 ; SMTP interne de test TCP 587 STARTTLS ; aucun sortant Internet | DNS ou résolution locale de test, temps interne ; backend fermé aux clients, liste exacte des pairs et captures expurgées |
| D06 — identités | Compte de service non admin pour API/workers ; installation habilitée distincte ; frontal sans accès base/secrets applicatifs | ACL positives/négatives à vérifier ; secret injecté en privé, Superadmin Django initial créé explicitement par MEP-062 |
| D07 — persistance | `C:\AssessTeams\releases` et `runtime` ; `C:\ProgramData\AssessTeams\config`, `data`, `logs`, `tmp`, `backups` | Racines paramétrables, SQLite dans data ; ACL répertoire et journal rollback ; backup protégé, séparé du remplacement du code |
| D08 — courriel | Relais interne de recette avec TLS reconnu, expéditeur fictif autorisé et boîte de test ; hôte/credentials injectés | Aucun relais MESS présumé disponible ; panne persistée sans annuler le succès métier, remise incertaine jamais rejouée aveuglément |
| D09 — exécution | Planificateur Windows : deux workers de remise chaque minute sans chevauchement et sans `--watch`, échéances quotidiennes à 02:00 America/Toronto | Cadences de référence MEP-022, paramètres adaptables, état/codes visibles et reprise bornée. Services et tâches relèvent du [cycle MEP-063](installation-cycle.md). |

[Waitress](https://docs.pylonsproject.org/projects/waitress/en/stable/) documente Windows et CPython 3.13.
[Caddy](https://caddyserver.com/docs/caddyfile/directives/tls) permet les certificats fournis localement.
Les essais d’intégration doivent éprouver le pair transport réel, Host avec port,
X-Forwarded-Proto unique et CSRF selon le contrat HTTP.

Pour le banc, les certificats et la confiance sont préparés hors ligne, sans désactiver la vérification TLS.
L’origine et ses ports, les pairs de proxy, la PKI locale, les comptes, les racines de chemins,
le relais/expéditeur SMTP et les cadences du banc peuvent être adaptés dans les limites du contrat.
Le backend reste en loopback. L’API, les workers et les commandes partagent la même configuration
et la même base locale. Le frontal, les ACL et le Planificateur doivent refléter les valeurs
effectives sur l’hôte. Une différence de plateforme ou d’ABI hors profil exige une requalification
avant admission. Les [contrôles nominaux et refus](installation-prerequisites-validation.md#critères-de-conformité-et-vrais-refus)
précisent les preuves attendues.
Le backup sur le même disque ne protège pas contre sa perte ; une cible réelle doit disposer d’une copie
séparée protégée. Les essais de destruction/reprise utilisent exclusivement des clones fictifs.

## Configuration et points d’intégration

| Capacité | Acquis | Intégration ou qualification restante |
| --- | --- | --- |
| Configuration | [MEP-021](configuration/unique-loading.md) charge le JSON v1 désigné par `ASSESS_CONFIG_FILE` en production pour API, workers et commandes Django. | Provisionner les entrées et vérifier le même fichier effectif pour tous, les ACL, les flux et les services. |
| Runtime/serveur | [MEP-057](distribution-inventory/README.md) inventorie le profil et ses binaires. [MEP-059](python-wheelhouse/qualification.md) prouve les wheels sur son banc. | La préparation MEP-024 avance indépendamment. L’installation exige un runtime externe admis (I01). Services MEP-063 et qualification Windows Server/MESS (I03) restent à exercer. |
| Frontend/statiques | Build React normal préparé hors cible par MEP-058, `STATIC_ROOT` configuré par MEP-021. | Vérifier collecte et service local des assets sur le candidat. |
| Swagger hors ligne | [MEP-058](frontend-distribution/reconciliation-c2.md) fournit les assets locaux reconstruits. Le CDN par défaut relevé historiquement ne satisfait pas C02. | Vérifier Swagger, son schéma et ses assets locaux dans le package et la recette hors ligne (MEP-025/068). |
| Persistance | MEP-021 applique `sqlite.file` en production. Journal rollback et transactions acquis. | Répertoires MEP-060, bootstrap/migrations MEP-062, upgrade MEP-026. Aucun déplacement implicite. |
| Notifications/purge | Files durables, commandes existantes, purge bornée et simulation. [MEP-022](operations.md) définit les opérations. | MEP-063 supervise les tâches. La purge métier reste soumise à son autorisation. |

## Objectifs d’exploitation — C11

Le [contrat MEP-022](operations.md) définit le protocole de référence et des **rôles opératoires**, sans devoir obtenir un RACI signé
par une organisation externe. Installer, surveiller, intervenir et autoriser une restauration sont des
responsabilités à rendre explicites ; les personnes du site réel seront attribuées avant son exploitation.

- Charge : jeux fictifs FON/TEC, nombre d’acteurs/écrivains, mix, paliers, durée, répétitions et instruments
  fixés avant mesure ; invariants d’intégrité et refus sûrs obligatoires, débit/latence/limites publiés.
- Disponibilité : observer processus, health et codes, mesurer les interruptions du banc ; aucun SLA MESS déduit.
- Sauvegarde : inclure base cohérente, version/schéma et références de configuration privée ; vérification
  d’intégrité et restauration indispensables ; fréquence/conservation technique paramétrables, aucune purge métier par défaut.
- Reprise : mesurer durée entre déclenchement et contrôles de service réussis, point récupéré et jalons
  post-backup non récupérés ; restaurer un clone au point explicitement choisi, jamais accepter une perte réelle par défaut.
- Les éventuels objectifs contractuels de charge, disponibilité, RPO/RTO et conservation du site restent
  **à décider s’ils sont requis** ; leur absence interdit de promettre ces garanties, sans bloquer les outils du projet.

## Compatibilité réelle et qualification

MEP-055 produit le contrat de prérequis. Les preuves d’inventaire et de roues Python sont bornées
au banc documenté. [I01](distribution-inventory/runtime-i01-report.md) reste ouverte : le CPython 3.13.17
contrôlé pour l’ABI est refusé pour la distribution. [I03](distribution-inventory/qualification.md#réserves-explicites-sans-risque-accepté)
reste ouverte : Windows Server 2022, l’intégration TLS/routage, les ACL, les services et le Planificateur
n’ont pas été qualifiés sur la cible. MEP-025 porte le diagnostic. MEP-032/068 puis MEP-034/071/072
portent les PV du candidat sur l’environnement effectivement testé.
Le GO MESS exige l’accès à l’environnement réel, les responsabilités d’exploitation et la comparaison
profil/site : versions, ressources, réseau, certificats, SMTP, ACL, persistance et reprise.
Toute différence non éprouvée reste non démontrée. Aucune approbation D01–D09 ni recette globale n’est inventée.

## Préparation du changement — contrôles indépendants MEP-060

- Périmètre : préparer les contrôles du package MEP-024, de la configuration MEP-021 et des répertoires attendus.
- Objectif : identifier les entrées valides et les destinations manquantes avant de disposer du runtime client.
- Effets attendus : produire sur le poste de préparation un plan en lecture seule lié au SHA et au manifeste du package.
- Risques : exposer des secrets, accepter un format historique refusé ou confondre contrôle de préparation, ACL effectives et installation.
- Vérification : réutiliser la preuve MEP-024 et les tests du chargeur MEP-021. Exercer un plan répété, une collision de chemin et un manifeste falsifié.
- Fichier : `backend/config/installation.py`
- Fichier : `scripts/distribution/installation_plan.py`
- Fichier : `scripts/distribution/test_installation_plan.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`

Le contrôle sur le poste de préparation utilise le vérificateur MEP-024 en
lecture seule et le schéma, la lecture JSON et les règles de chemins MEP-021.
Il indique les destinations existantes ou absentes sans lire le contenu des
fichiers de secrets et sans créer de répertoire. La validation complète des
réglages, les ACL effectives et la préparation sur cible restent à exercer.
Le runtime demeure un prérequis fourni par le MESS.

Les contrôles locaux passent sur le package MEP-024 du SHA e24cf9d et une
configuration fictive. Deux plans identiques laissent une base témoin intacte.
Le manifeste incorrect est refusé. Les 26 tests distribution et les 144 tests
ciblés du chargeur et des chemins passent.

### Suite MEP-061

La pose consommera le package authentifié et les chemins préparés par MEP-060.
Avant modification, elle devra contrôler le runtime externe admis et vérifier
les droits effectifs. Elle réutilisera le wheelhouse et le mécanisme de pose
hors ligne MEP-059, avec les mêmes pins et empreintes. Les fichiers seront
préparés dans un emplacement neuf avant activation. Une reprise vérifiera
l’identité du lot et distinguera une pose terminée d’un échec partiel.
MEP-062 conserve les migrations et le bootstrap de la base.

## Préparation du changement — finalisation indépendante de MEP-060

- Périmètre : ajouter la préparation effective des destinations au plan en lecture seule de `46b076d`.
- Objectif : valider le contrat complet MEP-021 et le package format 2 MEP-024 avant de créer les répertoires d'installation.
- Effets attendus : vérifier les droits de l'identité qui lance la préparation, créer uniquement les répertoires absents et préserver les données et fichiers privés à chaque relance.
- Risques : droits insuffisants, ancêtre occupé, écriture dans le package vérifié, exposition de configuration ou répertoires partiellement créés en cas d'interruption.
- Vérification : tests du plan et de la préparation, test sur package format 2 authentique et refus d'intégrité, puis suites du chargeur MEP-021. Aucun parcours navigateur modifié. Le pré-push applique la matrice du dépôt, y compris les contrôles transverses imposés.
- Fichier : `scripts/distribution/installation_plan.py`
- Fichier : `scripts/distribution/test_installation_plan.py`

Le banc jetable démontre les refus et la relance sous le compte de préparation.
Les ACL des identités attribuées, leur héritage Windows Server et l'exécution sur
le site restent à qualifier sous I03. Le runtime est préprovisionné et admis
séparément avant la pose MEP-061.

Sur le poste de préparation, lancer
`python scripts/distribution/installation_plan.py <package> --source <sha> --manifest-sha256 <empreinte> --configuration <fichier-absolu>`.
Sur cible, utiliser le [lanceur vérifié du guide](installation-guide.md) après contrôle I01.
Ajouter `--prepare` pour appliquer la configuration complète et créer les destinations absentes. Les fichiers privés sont fournis séparément. Les
sondes de droits écrivent uniquement des témoins temporaires, puis les
retirent avant la préparation. Une interruption peut laisser des répertoires
vides que la relance réutilise. Les répertoires de runtime et les fichiers
SQLite ne sont pas créés par cette étape.

Preuves du banc Windows : 31 tests de distribution et 150 tests ciblés du
contrat, des chemins et des consommateurs MEP-021 réussis. Sur le package
format 2 de `e24cf9d` (648 fichiers), le refus réel d'une ACL Windows et celui
d'une empreinte externe falsifiée ont arrêté la préparation. Après retrait
du refus ACL, deux préparations ont laissé la base témoin inchangée. Ce test
a aussi révélé les tentatives répétées de création d'un répertoire temporaire
sous ACL restrictive. Chaque sonde a maintenant un nom unique et une seule
tentative de création.

La préparation propriétaire a précédé les modifications. La revue du
README, des règles agents, de la charte, de la DoD, de la stratégie de tests,
des fondamentaux et d'OpenAPI confirme le périmètre exploitation. Aucun
parcours public, modèle ou contrat HTTP n'est modifié. Les preuves
historiques MEP-021/024/059 et les réserves I01/I03 restent applicables.

Le pré-push place ses répertoires temporaires sous le worktree. Le refus de
MEP-021 des références privées sous les sources doit rester effectif. Le
harnais MEP-060 placera sa fixture dans le répertoire temporaire système,
comme le harnais MEP-021, et sera rejoué sous l'environnement du pré-push.

## Préparation du changement — exécution CI des tests MEP-060

- Périmètre : rattacher les tests de préparation qui chargent Django à la suite backend existante.
- Objectif : corriger le refus CI du SHA ef28bb8 observé sur le job dépôt sans Django.
- Effets attendus : le job dépôt conserve les tests portables MEP-024/059 et le job backend exécute les cas MEP-060 avec son runtime habituel.
- Risques : perdre la découverte des tests en changeant leur point d'entrée ou créer un doublon de suite.
- Vérification : lancer la suite distribution avec Python seul, le passage MEP-060 via pytest et le pré-push sur le candidat corrigé.
- Fichier : `scripts/distribution/test_python_wheelhouse.py`
- Fichier : `backend/tests/test_distribution_installation.py`

Le scénario est exécuté dans un sous-processus avec le Python de pytest.
Cette séparation conserve les imports et l'environnement de découverte
des tests d'installation sur Windows et sur le runner Linux.

Le contrôle dépôt passe avec Python sans Django (23 tests). Le test
backend passe et exécute les huit scénarios MEP-060. Les deux entrées
conservent les refus historiques et les preuves du banc Windows.

## Préparation du changement — couverture fusionnée du préflight

- Périmètre : aligner le répertoire de travail du sous-processus MEP-060 sur celui du backend.
- Objectif : corriger la fusion CI de bb864a7 qui interprète des chemins relatifs du dossier distribution depuis backend.
- Effets attendus : découvrir le même module depuis son chemin explicite et conserver la mesure backend.
- Risques : manquer le module de préparation ou inclure des chemins sans source dans le résultat fusionné.
- Vérification : exercer le défaut avant correction, puis inspecter et générer un rapport des données du sous-processus.
- Fichier : `backend/tests/test_distribution_installation.py`

Le défaut se reproduit avec deux chemins hors backend avant correction.
Après correction, toutes les sources enregistrées se résolvent et le rapport XML est généré.
