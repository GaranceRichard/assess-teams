# MEP-025 — Diagnostic de l’installation

[Critères F13](../backlog/source/mess/f13.md#mep-025--vérifier-linstallation-et-diagnostiquer-les-échecs) ·
[Assemblage MEP-024](autonomous-package/README.md) ·
[Préparation MEP-060](installation-prerequisites.md) ·
[Pose MEP-061](installation-components.md) ·
[Initialisation MEP-062](installation-database.md).

## Préparation du changement — MEP-025

- Périmètre : vérifier la version posée, la base SQLite initialisée, le Superadmin, les commandes workers et le service HTTPS démarré explicitement.
- Objectif : donner à l’exploitant un verdict reproductible et un diagnostic par étape pour chaque refus.
- Effets attendus : réutiliser les contrôles de manifeste, d’admission, de pose et de migrations, charger les commandes sur le runtime posé et vérifier les réponses HTTP et les statiques effectivement servis.
- Risques : accepter une pose partielle, une base non migrée, un compte inutilisable, un faux succès HTTP ou un runtime sans admission, et divulguer une valeur privée issue de la configuration ou d’une erreur.
- Vérification : tests ciblés de la commande, SQLite réelle et sondes HTTP, puis qualification du lot authentique MEP-024 et des wheels MEP-059 posés sur banc dans un espace jetable. Le pré-push applique le plan du diff réel.
- Fichier : `scripts/distribution/installation_diagnostic.py`
- Fichier : `scripts/distribution/diagnostic_runtime.py`
- Fichier : `scripts/distribution/diagnostic_http.py`
- Fichier : `backend/tests/test_distribution_diagnostic.py`
- Fichier : `backend/tests/test_distribution_diagnostic_http.py`
- Fichier : `backend/tests/test_distribution_diagnostic_runtime.py`

Le plan local couvre les dépendances directes MEP-024/060/061 (manifeste, chemins, reçu,
dépendances et statiques) et MEP-062 (configuration de production, schéma et compte).
Les tests intégrés couvrent les appels HTTPS existants, SQLite et le chargement des commandes
Django. Le banc traverse le frontal et l’API réels. Aucun parcours navigateur, contrat
applicatif, modèle ou migration ne change. Le pré-push et la CI appliquent la matrice.

## Exécution

Effectuer la pose MEP-061 et l’initialisation MEP-062 avec le bootstrap explicite du
Superadmin. Utiliser les chemins et identités du [profil d’installation](configuration/unique-contract.md).
Avec le runtime et les wheels posés, exécuter `manage.py collectstatic --noinput` sous
`config.settings_production` avec `ASSESS_CONFIG_FILE` pointant vers la configuration sélectionnée.
Lancer explicitement Waitress sur l’adresse API configurée et Caddy sur l’origine publique
HTTPS. Acheminer `/api/*` et `/admin/*` vers Waitress, servir `/static/*` depuis `paths.static`
et les assets React depuis `paths.frontend`. Le repli sur `index.html` est réservé aux routes React.
Configurer Waitress pour conserver `X-Forwarded-Proto` transmis par le pair frontal approuvé
et laisser Django vérifier l’adresse de ce pair.

Depuis un checkout de préparation fiable, sur l’hôte qui accède aux chemins posés et au
runtime externe, reprendre le SHA Git complet et les deux empreintes approuvés pour la pose.

```powershell
& backend/.venv/Scripts/python.exe scripts/distribution/installation_diagnostic.py `
  --configuration $configuration --source $source --manifest-sha256 $manifestSha256 `
  --runtime-admission $admission --runtime-admission-sha256 $admissionSha256
```

Les requêtes HTTPS utilisent l’origine du fichier, vérifient le nom et la chaîne TLS,
et refusent les redirections. Ajouter `--ca-file $trustedCaPem` si la chaîne privée
n’est pas déjà approuvée par le Python qui exécute le diagnostic.

Le rapport JSON présente les sondes observées, le SHA source, le manifeste et l’empreinte
d’admission quand vérifiés. Le résumé de configuration contient la version du contrat, le
transport, le moteur de base, le nombre de pairs proxy, l’intervalle de remise et le mode
d’authentification SMTP. Les chemins, l’origine, les identifiants, les valeurs secrètes et
les sorties brutes des sous-processus ou du service restent hors du rapport.

| Code | Vérification et reprise |
| --- | --- |
| 0 | Toutes les sondes ont réussi. Consigner le rapport avec la recette de la cible. |
| 2 | Vérifier les arguments avec `--help`. |
| 10 | Contrôler le fichier MEP-021, les fichiers TLS et les répertoires MEP-060. |
| 11 | Contrôler l’intégrité MEP-024 et l’admission I01 du runtime externe. |
| 12 | Contrôler le reçu, les wheels et les fichiers posés par MEP-061. |
| 20 | Contrôler le démarrage de Django avec le runtime et les wheels posés. |
| 21 | Contrôler `sqlite.file`, ses droits, l’intégrité du schéma et les migrations MEP-062. |
| 22 | Contrôler le Superadmin initial actif, staff et doté d’un mot de passe utilisable. |
| 23 | Contrôler les commandes Django listées ci-dessous dans la version posée. |
| 30 | Contrôler le frontal, la confiance TLS, le serveur API et sa connexion SQLite. |
| 31 | Contrôler `/api/schema/` et le document OpenAPI généré. |
| 32 | Contrôler la racine React, le lien profond `/evaluations` et les fichiers de `assets/`. |
| 33 | Contrôler `/api/docs/`, `/admin/login/` et les fichiers servis de Swagger, Django admin et DRF. |

Le code de sortie désigne le premier échec. Après Health, le rapport peut signaler
plusieurs échecs HTTP. Le diagnostic vérifie les migrations et le compte en lecture seule.
Il charge les commandes `send_pending_notifications`, `send_password_reset_emails`,
`send_due_evaluation_notifications` et `purge_journals` et vérifie que leur aide est générable.
Le [cycle MEP-063](installation-cycle.md) supervise la remise et les échéances et réutilise
ces sondes. La purge garde son autorisation et sa procédure dédiées.

## Preuves sur banc et qualification cible

Le banc Windows AMD64 10.0.26300 a réutilisé le package MEP-024 du SHA
`e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f`, manifeste
`59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170`.
Le CPython 3.13.17 et son archive correspondent aux empreintes MEP-059.
MEP-060 et MEP-061 ont préparé une racine jetable avec les quinze wheels verrouillées,
`NETWORK_ATTEMPTS=0` et les imports natifs validés. MEP-062 a complété le schéma et
créé le Superadmin explicite dont le mot de passe a été vérifié sur le banc.

Le frontal Caddy a servi HTTPS sur TCP avec une autorité locale dédiée. Waitress a
accepté le protocole transmis par le frontal de boucle locale. Les trois commandes
de remise et d’échéances ont été exécutées sur des files vides. La commande de purge
a respecté la politique `keep`.

| Situation contrôlée | Résultat observé |
| --- | --- |
| Installation nominale | Toutes les sondes réussissent. Health et OpenAPI répondent via Caddy et Waitress. Les octets de React, Swagger, admin et DRF correspondent aux sources posées. La base est inchangée après le diagnostic. |
| Admission absente | L’entrée publique sort avec le code 11 malgré la pose de banc et le serveur en écoute. |
| Index React posé ou commande de remise retirés séparément | La vérification de la pose refuse chacun des deux manques avec le code 12. |
| SQLite absente, puis migrations appliquées seulement jusqu’à `identities.0001` | Code 21. La base absente est restée absente et la base partiellement migrée est restée identique. |
| Base migrée sans Superadmin | Code 22. Le bootstrap explicite a permis le scénario nominal. |
| Feuille de style admin retirée de la racine servie | Code 33 alors que les autres sondes HTTP réussissent. |
| Waitress arrêté, Caddy encore en écoute | Code 30. Le rapport indique l’échec de Health. |
| Confidentialité | Les rapports du banc masquent l’origine, les chemins, le compte initial et le secret témoin. Les tests ciblés vérifient aussi les refus à chaque frontière et les arguments invalides. |

Les 16 tests ciblés du diagnostic passent, dont la validation OpenAPI, les refus de
statiques, les migrations réelles et le contrôle des commandes. Les preuves du banc
portent sur le package identifié ci-dessus avec le runtime de test.

L’entrée publique applique l’admission I01. Le banc utilise la capacité indépendante après
vérification d’intégrité et pose avec le runtime technique MEP-059. La qualification sur
Windows Server/MESS demeure requise avec le runtime admis et les identités, chemins, ACL,
certificats et services de la cible I03.

## Revue documentaire et DoD

La préparation a précédé les modifications techniques. La revue a couvert le README, les
règles agents, la charte, la DoD, la stratégie de tests, les fondamentaux et OpenAPI. La
commande d’installation est accessible depuis le README et le protocole TEC-01. Les contrats
applicatifs, le modèle, les migrations et les parcours navigateur existants sont conservés.
Les tests locaux ciblent la commande, SQLite et les sondes HTTP. Les suites complètes backend,
frontend et E2E relèvent du gate exhaustif déclenché par les scripts de distribution.
