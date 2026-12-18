# Qualification résiduelle J2 et J3 du lot 4

[Socle visé](README.md#décision-produit-du-14-décembre-2026) · [Bordereau O07](bordereau.md) ·
[Conditions de reprise](../mandat-o08.md#suites-de-r1-pour-le-lot-4)

## Préparation du banc

- Vérifier l’archive approuvée, les ancres O07, les inventaires et la release de constitution.
  Vérifier la CI de livraison O08 R1 et assembler l’outillage au SHA livré.
- J2. Utiliser G-R comme témoin de retour. Vérifier les jalons avant et après capture, l’empreinte,
  les migrations, les chemins et les auxiliaires. Exercer un refus préservant les entrées puis
  relever les neuf sondes, les trois tâches suspendues et l’arrêt sûr en services seuls.
- J3. Couvrir les vingt points historiques sains du bordereau. Comparer deux destinations
  vierges par point à l’état durable d’origine et aux fiches historiques. Maintenir la quarantaine.
- La configuration d’origine utilise un compte de démonstration au SID non résolvable. Pour
  le runtime partagé, capturer avec O07 une copie vérifiée de l’état initial sous configuration
  et identité propres au banc. Lier les UUID et ancres, comparer le schéma et toutes les lignes,
  puis comparer les clones au point réancré. Exercer le refus R1 de la configuration historique
  et le parcours disjoint sur G-R original. Préserver les lots approuvés.
- Valider progressivement O07/O08, SQLite, chemins et ACL, puis MEP-025/063 sur G-R. Les oracles
  couvrent les états durables et les files figées. Le diff de documentation suit les contrôles
  ciblés, le pré-push et la CI documentaire. Les autres suites applicatives, couvertures
  et E2E sont hors du plan de ce diff.
- Limiter la pose à la boucle locale et suspendre les passes. Garder preuves détaillées,
  configurations, décisions et sauvegardes sous ACL hors Git. Interrompre la variante si
  un point, un fichier requis, un état ou une garde d’isolation diverge.


## Références du banc

- Outillage R1 issu de `e8cd7e81f84effac76b25641cb515e7d68c760cf`, manifeste MEP-024
  `76f16b686399cfb07b30c7ef90e835c2ad5a1b236f1676e14d86923f59019e49`.
  [CI de livraison de R1](https://github.com/GaranceRichard/assess-teams/actions/runs/49700052177).
- Release restaurée `a18a011ea5e3a68544e2f950ec882d57c1e337e8`, manifeste
  `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`.
  CPython privé 3.13.17 sur NTFS local. Les quinze wheels ont été posées hors ligne.
  Le partage R1 a porté sur ce seul arbre runtime, scellé pendant les essais. Les fichiers
  TLS étaient des copies privées du certificat de boucle locale, réservées à chaque pose.
- L’archive initiale a été rapprochée du visa du socle. Les points d’origine et leurs
  manifestes restent sous leurs ancres initiales. Les points dérivés lient
  la même image durable à une configuration de banc dont le compte possède un SID local.

## Résultat J2 — Retour au point G-R

| Contrôle du 18 décembre 2026 | Résultat |
| --- | --- |
| Sélection d’origine | [Point G-R](bordereau.md#points-o07) `ea325719-4d08-48aa-8555-916404e74bb5`. O07 vérifié sur le point d’origine et la copie conservée. |
| Refus et retour disjoint | Compte de la capture sans SID résolvable, refus R1 avant pose. Le parcours disjoint a ensuite restauré ce point approuvé sur une pose isolée en 5 708 ms. |
| Filiation et restauration R1 | Dérivé O07 `b4f11f57-cddf-4c74-b54a-025a02f45f00`, manifeste `64a5d12a37dc03e9bb6efd0e09f88133d517e746070e107de27f6e8e36e29b30`. Restauration en 8 324 ms sur une autre pose dont la base et les trois auxiliaires étaient absents. |
| Données et isolation | Équipe 5 présente sur les deux restaurations. Équipe 6 présente sur la source postérieure seulement. Empreinte SQLite `d410566c91e8ac2c7795e91b648a6a562d2cf52c194fa59964c4ccce32e678fe` identique aux deux lots et aux deux poses avant ouverture. Schéma et 56 migrations conformes, intégrité complète réussie et zéro violation FK. Le retour `DESTINATION_EXISTS` a préservé les octets du clone occupé. Source et lots sont restés identiques. |
| Services seuls | Cycle Windows avec enregistrement des tâches adapté au jeton interactif du banc. Neuf sondes MEP-025 réussies et état `running-with-workers-suspended`. Notifications, récupérations et échéances inactives et désactivées. Arrêt sûr, ports libérés et état durable relu à l’identique. La projection 071 après arrêt concorde avec l’oracle approuvé. |

## Résultat J3 — Doubles restaurations

Le périmètre reprend les vingt points sains dont le nom commence par `history-` dans le
[bordereau approuvé](bordereau.md#points-o07). Il couvre G4 15b, 15c et 15d, G5, G-J,
G-N historique, NOTIF-002, S04–S09, R7, et le point ancien sain de S07.
Les points de refus métier qui contiennent une base saine conservent leurs propres états.

Pour chaque point, le manifeste d’origine a fourni l’ancre du contrôle O07. Le point dérivé
a été vérifié à la capture et après transfert. Les deux restaurations ont utilisé des
racines distinctes, une SQLite absente et le même runtime scellé. Chaque reçu lie
la décision, le clone et l’ancre. Les inventaires O07 de ces points déclarent zéro fichier
externe supplémentaire. Les références privées propres aux poses font partie de l’inventaire.

Le rapprochement compare toutes les lignes et le schéma en lecture seule, puis la projection
`inspect --full` 071 à l’oracle du dossier visé. Les alias et identifiants, les notes et leurs
auteurs, les versions, le Journal et les files sont ainsi rapprochés sur le même état fermé.
L’empreinte logique inclut aussi les données hors projection, dont le reçu de purge.
Le calendrier et les intentions sont relus à l’état capturé, avec la date de référence
des oracles. Les services et les passes restent suspendus pendant les lectures J3.

Les **40 restaurations R1** ont abouti. Pour chacun des 20 points, les deux SQLite
posées correspondent à l’empreinte du manifeste dérivé, avec intégrité réussie, zéro
violation de clé étrangère et 56 migrations. Les vingt comparaisons à l’origine et
les quarante comparaisons 071 sur les clones concordent. Les vingt images O07 dérivées ont également le même SHA-256 SQLite que leur point d’origine.

| Point d’origine du bordereau | UUID O07 dérivé | Ancre SHA-256 du manifeste dérivé |
| --- | --- | --- |
| history-g4-15d-g4-15d-homonyme | c8a2e357-5f04-46fd-ac42-669c72469498 | 3556bc5ab0d07c63e85fd98a53282fb4452499d97fcd9c7821504c5272c5f114 |
| history-g4-15d-g4-15d-sain | 8acf9070-f13e-471a-a3e4-a1060c8be4f2 | 745a918fd22acf70fe4d2950a2ed94802159601ec3313ae043758f404370be6f |
| history-g4-g4-15b | 3025077c-c745-4367-81fc-8f357b85b489 | dca48cab6e9fd5f99e037cfef65411cec64cde0250a9307785fddb147199bc2f |
| history-g4-reject-g4-15c-initial | 5fd6aae6-6718-4e10-b108-76098b3fdaab | 7a3f6148841ff5cbef1351dc08874fc2e2afc927e58eafe24b92cd67e00b4951 |
| history-g4-reject-g4-15c-outcome | e8a4408e-c23c-4744-9750-09c159e23710 | 90c8014ac8b2cd8a59290955497cc08a9c57b73cec6b2485952bdf62a5fbacd8 |
| history-g4-revise-g4-15c-initial | c149a957-7aa0-47eb-9421-8ae3f00cb712 | 477025f03a4fae17e5b1653a3e6c7414310c27e0db5d6e96fd1e63981ebbbeaa |
| history-g4-revise-g4-15c-outcome | 35bcfea0-3a2a-4068-82e9-1f705c190f94 | b062df1206fb46bf043554b4b2f3a278dda142600fc7ff9b7c4760c7db2b5abf |
| history-g5-g5 | 5e744e09-6e17-433a-8589-339e2c159cf4 | eb8a9b1e06a9bc3f63ee19b90356c8c4f33b5ddd3668e1c4e142867087e3b46a |
| history-gj2-gj-ante | e4df6264-9bb4-4090-bc47-429606131a4e | dd09d7e2b7512f516af5c460c4d7f296fed4e7ddd0d445d9efac1842f6b26b71 |
| history-gj2-gj-pause | cb11a938-f259-43ea-bfe0-309a9364012b | 6bbd9e8a860e9ec764c3fab28ab7419ac218b0ad83eaf390899c48078f507e57 |
| history-gj2-gj-resume | 6a5b806d-dbb7-4e9d-9f77-bd8f6a6522eb | 015f179d607dd082cc0c6170551db5147a0fdd4cffe71090eb778feff5907d86 |
| history-gn-gn-historique-apres | 658e0853-463b-4c86-8e61-2b5343cfbbd2 | 62ccae2d7ce79ef5ccb2f4366a9e875dcd3e75044413043918271e41e8fe4d0b |
| history-gn-gn-historique-avant | b2d28c25-6c5c-4eed-97e2-af7472ff43ea | ae0c415ce942cb61f1d197a87343252ed590cf990a0a9d20afde70e4dc83eeac |
| history-notif-notif-provenance-apres | 282ec4c7-13a4-4dda-90e2-3e19e127fa50 | 80fee4344b5b8a121fa175f17a914e28dffb4bfb0284a1e8ee43ff9b310eca3b |
| history-notif-notif-provenance-avant | d1fb9a7a-8b36-4965-885f-7321b350e7af | 3ed897fdb319f159f2aad66e202ff31f29ee9b1389c7d657b18cac7d864ba131 |
| history-org-s04-s09-after | b6bee974-6ee1-4635-979e-939ee0e49b8b | d056ad57cad47357d8349da4546127d9bdf7cf9db45c090de82047d8c8ac2e09 |
| history-org-s04-s09-initial | ea8d4e7d-fb84-4158-9909-483679d84be6 | 37de1b70be8d88a321cdb7d12e9f27308466d5065d4f01ecf396734a55e4f63e |
| history-r7-r7-after | 526d231e-b9dc-4e38-a974-d05ed178840d | 8c0ba4838fa8b2c318725f2ec780c70532ff87fee76134cb57706c576f387ee5 |
| history-r7-r7-initial | bea50070-2f88-40ad-92a4-1e1525ea2b2d | 34eebee303c4f4f65b3377e470a60ce183a9405c2c5e6dd2e9b673ed8ce4d9a0 |
| history-s07-s07-ancien-compatible | 8e4c9533-9c34-42ec-85c7-90ba2319c88d | 9d70380993e0cfb8547c0894798dcd039e1b7e20af90e224c496663a69acb3ae |

## Réemploi sur banc

1. Identifier l’UUID et l’ancre attendus dans le bordereau d’origine et le registre du dérivé.
   Récupérer les lots et ancres sous ACL et vérifier O07 avant et après transfert.
2. Préparer un clone vierge à chemins isolés avec la release vérifiée et le runtime compatible.
   Utiliser l’[outil O08 R1](../../../operations/sqlite-restore-shared-runtime.md) si le compte,
   les chemins et les octets correspondent, avec une nouvelle décision ancrée et une fenêtre UTC.
   Si la configuration historique porte un compte non résolvable, exercer le parcours disjoint
   ou réancrer une copie vérifiée avec la configuration autorisée du nouveau banc. Reporter
   les deux ancres et comparer l’empreinte logique avant de réutiliser le dérivé.
3. Confronter l’empreinte récupérée au manifeste, puis les lignes et la projection 071 à l’oracle.
   Démarrer en services seuls lorsque le scénario le demande. Les autorisations et les preuves
   de reprise des passes, de remise SMTP et de purge suivent la carte du scénario consommateur.

Les témoins incompatibles restent dans le stockage négatif du socle sous ACL. Leur provenance
et leurs refus restent décrits dans les [fiches historiques](historique.md) et dans les
[preuves du socle](banc.md#résultats-de-banc-approuvés).

## Dossier soumis au visa produit

| Critère résiduel | Verdict technique sur banc |
| --- | --- |
| J2, retour et isolation | G-R approuvé rétabli sur deux poses, par le parcours disjoint pour le point original et par R1 pour son dérivé. La source et les lots sont préservés, l’intégrité et les états attendus concordent, le refus d’écrasement et le cycle services seuls sont attestés. |
| J3, reproductibilité | Vingt points historiques sains restaurés sur deux destinations chacun. États complets, projections et dictionnaires rapprochés des oracles du socle. Quatre témoins incompatibles inventoriés en quarantaine. |
| Réemploi | Scénarios, ancres, reçus et limites rassemblés dans le lot de preuve et référencés dans le [registre MEP-072](../../../backlog/tracking/mess-e04.md) et le [plan MESS](../../../backlog/planning/mess-dependances.md). |

L’archive de revue « preuves-lot4-j2-j3.zip » porte le SHA-256
`aae7d81e4c9c65849277287782c79370f277678a55bd09e81225cd1f7d3e9305`. Le registre des 21 dérivés porte le SHA-256
`148c198b43b76ff62a3213495249c7bc919fcea6949c05f0932ed5cbe3a32d8e`. Le stockage privé réunit
les dérivés O07, le registre, les reçus, les décisions, les relevés et le package exact d’O08 R1.
Transmettre les ancres par le canal de confiance et les fichiers protégés par le canal
habilité, conformément au visa du socle.

La demande de visa porte sur J2/J3 sur banc et sur l’usage des jeux pour les travaux
résiduels MESS 1.0. Le produit a accordé ce visa le 18 décembre 2026.
I01, I03, C11 et R3 restent ouverts. [Décision de clôture](README.md#visa-produit-et-clôture-du-18-décembre-2026).
Les campagnes et le GO/NO-GO MESS relèvent du candidat et du site exacts.

## Revue documentaire

La préparation du banc et le plan d’essai ont précédé les restaurations. La revue a couvert
le README produit, les règles agents, la charte, la DoD, la stratégie de tests et les contrats
d’architecture et d’API. Le diff apporte des preuves de qualification et leur suivi dans
le backlog MESS. Le plan d’impact retient les contrôles documentaires.
Les vérifications applicables à l’exécution ont porté sur les lots O07, O08, SQLite, les
projections 071 et le cycle de services de G-R. Les suites backend, frontend, E2E et leurs
couvertures relèvent des changements applicatifs ou de la qualification du candidat.
