# MEP-028 — Preuves du guide d’installation

[Guide REF-WIN-01](installation-guide.md) · [Critères F16](../backlog/source/mess/f16.md#mep-028--rédiger-le-guide-dinstallation) ·
[Registre E04](../backlog/tracking/mess-e04.md).

## Vérification du 5 décembre 2026

Le contrôle a repris le package MEP-024 du SHA `e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f`,
manifeste `59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170`.
Le vérificateur PowerShell a confirmé l’intégrité des 648 fichiers. L’aide des quatre entrées
publiques MEP-060/061/062/025 a permis de vérifier les arguments du guide. L’instance jetable
a repris l’exemple fictif MEP-021 et le CPython 3.13.17 du banc MEP-059, dont l’empreinte a été vérifiée.

| Critère | Observations et preuves |
| --- | --- |
| CA01 — Complétude | Le guide enchaîne préparation, préflight, pose, SQLite, bootstrap, TLS et vérifications. Il renvoie aux contrats [MEP-021](configuration/unique-loading.md), [MEP-024](autonomous-package/protocol.md), [MEP-060](installation-prerequisites.md), [MEP-061](installation-components.md), [MEP-062](installation-database.md) et [MEP-025](installation-diagnostic.md). |
| CA02 — Reproductibilité | Plan et préparation exécutés sur instance jetable, quinze wheels posées avec `NETWORK_ATTEMPTS=0`, imports YAML/rpds et bootstrap explicite vérifiés. Collecte de 163 fichiers statiques puis démarrage de Waitress et Caddy selon le guide. Health, OpenAPI, React, Swagger, admin et DRF ont réussi sur HTTPS. Le contrôle du runtime et des commandes a réussi et l’empreinte SQLite est restée identique après les sondes. |
| CA03 — Diagnostic | Le client a refusé le certificat sans confiance explicite. Les [refus MEP-025 publiés](installation-diagnostic.md#preuves-sur-banc-et-qualification-cible) couvrent admission absente (11), pose incomplète (12), base non migrée (21), compte absent (22), API arrêtée (30) et statique absent (33). Le guide renvoie aux conditions de reprise, dont les [refus et relances MEP-062](installation-database.md#preuves-sur-banc-et-qualification-cible). |
| CA04 — Sécurité et autonomie | Chemins et noms fictifs, fichiers privés séparés et secrets jetables hors documentation. Le guide exige les empreintes externes, le runtime admis et une chaîne TLS approuvée. Le frontal charge un certificat local et la pose réutilise les entrées transférées. |

Le contrôle nominal de pose, d’initialisation et de diagnostic a exercé les fonctions de banc
avec le runtime de test, dans le périmètre des preuves MEP-061/062/025. Il a utilisé des ports
de boucle locale et une résolution privée du nom de test. Aucun dossier d’admission n’a été
produit sur le banc. La qualification cible I03 exige le runtime admis par le MESS (I01),
le candidat exact et les identités, ACL, certificats, flux et chemins du site. [TEC-01](../quality/technical-acceptance-installation.md#tec-01).

## Revue documentaire

Le plan a été rédigé avant le guide. La revue a couvert le README, l’index, les règles agents,
la charte, la DoD, la stratégie de tests, les fondamentaux, le contrat API et le suivi MESS.
L’impact est documentaire. Les suites backend, frontend et E2E sont hors périmètre du diff.

## Clôture fonctionnelle approuvée le 2026-12-05

Le responsable produit approuve la clôture fonctionnelle de MEP-028 au titre des critères F16,
sans dérogation, au 2026-12-05. Le registre E04 inscrit MEP-028 **Réalisé** à cette date.
La décision s’appuie sur les preuves de banc ci-dessus et sur le guide publié dans
`9d81b90a04c2640375e4d9c8c69c190257f3c7b9`. [CI du guide](https://github.com/GaranceRichard/assess-teams/actions/runs/47572424589).

L’admission du runtime externe par le MESS (I01) et la qualification sur le site cible (I03)
restent ouvertes avec l’intégralité de leurs exigences. La recette doit porter sur le candidat
exact, avec le runtime admis et les identités, ACL, certificats, flux et chemins du site.
[Protocole I01](distribution-inventory/runtime-i01-protocol.md) ·
[Recette TEC-01](../quality/technical-acceptance-installation.md#tec-01).

## Préparation du chantier et plan de validation

Le changement porte sur la procédure d’installation REF-WIN-01 et ses liens de navigation.
Le guide suit les interfaces publiées de MEP-021/024/060/061/062/025 et réutilise leurs preuves.
La chaîne relie la configuration, le manifeste et l’admission à la version posée, puis à SQLite
et aux sondes HTTPS via Caddy et Waitress. Les principaux risques sont un chemin ambigu, un
démarrage non reproductible et une confusion entre preuve de banc et admission sur site.

Vérifier les arguments des commandes publiques et les exemples de démarrage avec les outils
disponibles. Rapprocher les étapes et les refus des essais propriétaires. Aucun comportement
applicatif ni parcours utilisateur ne change. Les suites backend, frontend et E2E sont hors
du plan de feedback. Appliquer les contrôles documentaires, le pré-push du diff réel et la CI
indépendante du SHA publié.
