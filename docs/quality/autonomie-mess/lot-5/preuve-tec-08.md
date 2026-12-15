# TEC-08 — Confirmation expérimentale et correction du kit

[Mandat ciblé](mandat-tec-08.md) · [Constat initial](tec-08-s10.md#anomalie-tec-08-confirmée-sur-pièces)

## Banc et preuve originale

Le 15 décembre 2026, la remise applicative du Lot 4 issue de
`a18a011ea5e3a68544e2f950ec882d57c1e337e8` a passé le contrôle d’intégrité des 698 fichiers,
avec le manifeste `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`.
Le banc emploie le Python privé CPython 3.13.17, SQLite 3.50.4 et Django 5.2.19.
Chaque essai part d’une pose MEP-062 neuve, avec deux ouvertures Django conformes aux réglages
de production, un SQLite distinct et les autres écrivains suspendus. Une demande 202 via l’API
reproduit le volet récupération de G-N. Le Coach fictif actif a une adresse unique et un mot
de passe utilisable. Sur chaque pose, le job 1 du compte 2 est `pending`, à zéro tentative,
dû et frais. Le relais local compte les acceptations SMTP.

Le ZIP historique v1.0.1 du SHA `e012f5535e26a0f6e9bc87e3d941ceeb2facbe7e` garde son emplacement
de remise. ZIP `732579d6b8c90a520bacc82f29440fcb1a7491f5e1db81f53f8343b74b3f669a`, manifeste
`195db2f8cc779777ce7fa050e629e5d372b516f9c3b4a382cc87ac81284a249b`.
Les empreintes concordent avec les ancres du Lot 1. Après extraction, `verify` a contrôlé les
31 fichiers du ZIP. Les essais originaux appellent `run.py inject` de cette extraction.

| Variante | Frontière de la première tentative | Diagnostic/reprise | Issue service/kit |
| --- | --- | --- | --- |
| `password_writer_recheck` | Écrivain tenu avant UPDATE, BUSY natif 5, rollback. Aucune tentative de commit avant le rollback. | 5 644 / 5 741 ms. Reprise résolue à la tentative 2. | `discarded` / exit 1 `UNEXPECTED_WORKER_STATE`. |
| `password_reader_recheck` | Lecteur tenu, tentative de commit, BUSY natif 5 et rollback sans commit de réservation. | 5 641 / 5 733 ms. Reprise résolue à la tentative 2. | `discarded` / exit 1 `UNEXPECTED_WORKER_STATE`. |

Le pilote constate la reprise hors transaction, libère le verrou et reçoit le 200 de
désactivation avant de permettre la deuxième tentative. Le rollback, la fraîcheur du job
et l’absence d’autre producteur écartent la consommation concurrente et l’expiration.
Le `result` du pair reste disponible dans `events.jsonl` malgré le refus du pilote.
Le job a disparu, le compte est inactif, une seule activité revient au Superadmin et
la notification de désactivation est en attente à zéro tentative. Le relais a compté
zéro acceptation. Tous les pairs ont été joints. Une nouvelle connexion confirme
`integrity_check=ok` et zéro violation de FK. Les durées incluent la contention et les
pauses du banc.

| Trace originale sous ACL | SHA-256 de `events.jsonl` |
| --- | --- |
| Écrivain | `58c9d113a9c144239a7a9e1b308cca1376545032fdc4cf32c46566d8f088d32c` |
| Lecteur | `878ed8e654886240448d5a62bb40688b8240ee6815a46091ce352cdf4153bffc` |

## Correction et régression

L’attendu du pilote après désactivation passe à `discarded` pour la récupération.
Le constructeur du ZIP identifie la candidate instrumentale par la version **1.0.2**.
Les sources applicatives, les paramètres SQLite, les délais et les gardes du kit gardent
leurs valeurs. Les quatre cas du test isolé échouent avant correction, puis passent
après correction. Ils couvrent l’acceptation de `discarded` et le refus de `skipped`
dans chaque mode.

Huit tests ciblés passent, dont les deux intégrations sous lecteur/écrivain, le témoin
`password_writer_release` avec une seule acceptation SMTP et la vérification du manifeste
avec refus d’altération ou de fichier intrus. Le test historique MEP-010 en configuration
production passe sur un fichier séparé. Il constate `skipped` lorsque le **job** est passé
à `failed`. Ruff, le contrôle de formatage ciblé et la préparation propriétaire passent.


La suite Python MEP-071 passe avec **34 tests** sur une racine temporaire dédiée hors des
sources. Le premier lancement sous le worktree a déclenché la garde de pose des fichiers
privés. La relance conserve cette garde. Ruff et le contrôle de formatage passent pour
les 27 fichiers Python de l’instrumentation.

## Archive candidate et essais hors checkout

Deux assemblages indépendants depuis `8d6ea7cb97c914d2af9802b0c6b71fe6ef2cb42f`
ont produit le même ZIP. Le manifeste extrait et les 31 fichiers ont passé `verify`.
Le ZIP et ses empreintes identifient la candidate soumise au visa produit. Les preuves
expurgées de cette comparaison sont à conserver avec la [remise v1.0.2](../../mep-071/validation-banc.md#autorisation-et-remise-v102),
à côté du bordereau du SHA publié.

| Pièce de la candidate 1.0.2 | SHA-256 |
| --- | --- |
| ZIP, 80 403 octets | `42a90242a58e711652c08b037002d285371c9d7f0f43ebaa251cf08f3363d316` |
| Manifeste | `628de5ebf412c0a676a72e3d79659542282868e8e5a84f876271056208b078d4` |

L’entrée de l’archive extraite `run.py inject` a été utilisée hors checkout, avec la même
remise applicative et des poses neuves équivalentes. Chaque première tentative s’est
annulée avec BUSY natif 5. La seconde a abouti dans la fenêtre de 6 s.

| Variante | Diagnostic/reprise (ms) | Résultat du pair et du kit | Acceptations SMTP | SHA-256 de la trace |
| --- | --- | --- | ---: | --- |
| `password_writer_recheck` | 5 663 / 5 802 | `discarded`, exit 0 | 0 | `0afd983cc49e6fa18858dbec7cf38fc546611ccd83056290573829cb8918c1ea` |
| `password_reader_recheck` | 5 662 / 5 752 | `discarded`, exit 0 | 0 | `5fb3a25185f837adb1a06e22a4b512d33b32a01bb118d7b15ab52ddcfdd2cdac` |
| `password_writer_release` | 5 666 / 5 733 | `sent`, exit 0 | 1 | `0d3df67c7c1b311d40e7f7e3e2d02a55ec17e11591a8fb108527b8d0ebcddadd` |

Les deux relectures corrigées reproduisent les mêmes effets durables que les essais
originaux. Le compte devient inactif, le job disparaît, l’unique activité de
désactivation est attribuée et sa notification reste en attente à zéro tentative.
Le témoin de libération conserve le compte actif et envoie une seule fois. Les cinq
poses ont passé l’intégrité et le contrôle FK sur nouvelle connexion.

## Revue de livraison

La préparation propriétaire a précédé les essais et le changement. La correction du
pilote consiste en une seule valeur attendue. La version et la date du constructeur
distinguent cette candidate de la remise historique. Le test de régression exerce les
deux modes, dont le refus de `skipped`. La revue du README produit, de la charte,
des règles, de la DoD, de la stratégie de tests et de l’architecture/API ne relève
aucun impact sur ces documents. Le mandat et cette preuve couvrent le diff. Les
contrats applicatifs, les statuts canoniques et les protections SQLite conservent
leur portée. Le plan Git classe les scripts de validation en exhaustif, avec les
gates dépôt, backend, frontend et E2E avant publication. Les options B et C restent
hors mandat et R3 demeure bloqué.

Le 15 décembre 2026, le produit a approuvé le correctif et le passage du kit en v1.0.2.
La [remise v1.0.2](../../mep-071/validation-banc.md#autorisation-et-remise-v102) rattache
le ZIP final et ses vérifications au SHA exact validé en CI. Les empreintes ci-dessus
restent celles de la candidate et de ses essais.
