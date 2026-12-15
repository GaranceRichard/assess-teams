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
