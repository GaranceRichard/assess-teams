# Lot 7 — Relevé du banc Windows du 29 décembre 2026

[Visa produit et réserves](README.md) · [Remises](smtp.md) · [Purge](purge.md)

## Origine et portée

- Base initiale `2131b6b`, reprise sur `5bd7858` (étude documentaire R3). Package du lot 4
  `a18a011ea5e3a68544e2f950ec882d57c1e337e8`, manifeste
  `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`.
  CPython privé 3.13.17, Django de la remise, configuration production v1, SQLite locale,
  TLS 1.3 en boucle locale. Aucune modification du produit ou du ZIP 071.
- Vérification des 698 fichiers avant les essais. À la relecture après interruption,
  le cache temporaire ne contenait plus 21 `__init__.py` vides. Pour la contre-vérification
  uniquement, copie privée distincte complétée par les fichiers du worktree à empreintes
  identiques. Les 698 SHA concordent. Refuser le cache incomplet pour une nouvelle campagne.
- Reprendre les [ancres J3](../lot-4/restaurations.md) de `history-gn-gn-historique-avant`,
  `history-gj2-gj-ante` et `history-gj2-gj-pause`. Contrôles du manifeste, des octets
  source et copie, intégrité et FK avant essai. Le point G3 C du [socle](../lot-4/bordereau.md)
  a servi au repérage seulement. Les originaux ont été revérifiés. Les essais utilisent
  des copies privées des fichiers fictifs autorisés pour les travaux résiduels du lot 4.
  Ils ne délivrent aucun visa de reprise sur une autre destination.
- Archive de preuve privée `preuves-lot7.zip`, 65 entrées relues, SHA-256
  `8c7e90ae504c1e247a9b70a0d20e9dbe04194a72c45459b922e700238e23f7ef`.
  Exploitation projet conserve `manifest.sha256`, 44 traces de passes, six extraits SQLite,
  sept sources d’instrument et les sept auxiliaires de constitution du banc. Ni base ni clé
  dans l’archive. Les auxiliaires sont des références de banc, hors remise d’exécution cible.
  Transmettre l’ancre séparément. Les relevés ci-dessous permettent une revue sans ouvrir les
  traces privées. Les dates indiquées sont UTC.

## M1 · De l’intention à la boîte

Vingt cartes `smtp/pilot-<type>-<carte>.log` sur autant de copies G-N. Neuf cartes pour
chacune des files N et R, plus deux témoins P et D. ID initial privé en deuxième partie du
relevé, rapproché du seul Message-ID attendu à DATA et dans le processus boîte distinct.
Chaque ligne nominale part de `pending`, zéro tentative, une acceptation, un 250, une
réception avec destinataire et message vérifiés, puis aucun nouvel envoi au contrôle.

| Alias et copie | PID worker / relais / boîte | Acceptation → réception | État durable |
| --- | --- | --- | --- |
| N invitation · gn-a10a37b7 | 13108 / 8236 / 11436 | 13:03:16.973112 → 13:03:17.032889 | `sent`, 1 |
| P confirmation · gn-c8b3232d | 1720 / 14244 / 15344 | 13:06:09.060485 → 13:06:09.118492 | `sent`, 1 |
| D échéance · gn-09b024d4 | 13140 / 7236 / 8124 | 13:06:11.701583 → 13:06:11.751192 | `sent`, 1. Commande due 1 puis 0 |
| R récupération · gn-f677c62a | 2296 / 20308 / 17960 | 13:03:17.209696 → 13:03:17.269062 | Une remise, travail retiré |

N et P utilisent les fonctions d’invitation et de confirmation du package. D isole le plan 1
en désactivant l’équipe du plan 3 sur la copie de banc avant la vraie passe. Plan 2 archivé.
Une passation, aucune seconde intention ou avance. R utilise le client Django avec CSRF.
Même réponse 202 pour l’adresse absente, travail `pending` puis `discarded=1`, zéro remise.
La boîte volatile reçoit le message complet par tube et ne le conserve pas. La preuve s’arrête
à cette boîte, sans lecture humaine, TLS du site ni cycle de tâches Windows.

## M2 · Refus, reprise et réservation

Les 24 essais initiaux `smtp/<N ou R>-<carte>.log` couvrent aussi port fermé (`off`),
plafond (`exhaust`) et inéligibilité (`inactive`). Ils utilisent des intentions de banc et
une boîte en mémoire dans le relais. Les 20 cartes du pilote ci-dessus ajoutent la preuve
distincte de réception. Ne pas additionner les acceptations de copies différentes.

| Carte | Constat sur chaque file |
| --- | --- |
| `off`, `450`, `timeout` | `retry` au premier essai. `connection_refused`, `recipient_refused` ou `connection_unavailable` selon la phase. Contrôle anticipé sans effet. Reprise après attente réelle, une acceptation. |
| `550` | `failed` à 1, contrôle sans effet, action de reprise des échecs puis un succès. |
| `exhaust` | N gn-372a485b, refus à 12:56:06, 12:57:08, 12:59:10, 13:03:12 et 13:11:13. R gn-2112e738 à 12:56:55, 12:57:57 et 12:58:59. `failed` stable à 5 et 3, zéro acceptation. |
| `hold` | N 21544 et 14688, R 20908 et 3100. Second worker terminé avant le premier, `sending` à 1 inchangé. Une acceptation et une boîte par copie. |
| `inactive` et archive | N annulée et R retirée sans remise. Intention de l’équipe archivée égale colonne par colonne sur les copies. Pour les dix provenances anciennes ou ambiguës, reprendre [J4](../lot-4/banc.md) uniquement à entrées identiques. |

## M3 · Dernier état certain

- `drop`, copies gn-4c4a5c9b et gn-57c97c2c. DATA puis rejet, `unknown`. La passe et la
  reprise ordinaire laissent l’état intact. La reprise dédiée seule ramène à `pending`,
  zéro tentative. Deux DATA au total, une seule acceptation et une seule boîte par copie.
- `lost`, gn-f8befa62 et gn-10585a1f. Une boîte sans 250 reçu par le worker, `unknown`.
  Confirmation sans renvoi. `blind`, gn-7e174c86 et gn-3e6bdd34, observation volontairement
  incomplète, `unknown` conservé. Aucune seconde soumission.
- `stop` N, gn-b5e53110. Acceptation 13:03:16.836109, boîte 22640, PID 6204 arrêté
  à 13:03:16.912943. R, gn-1c04148e, acceptation 13:03:17.244091, boîte 164, PID 7236
  arrêté à 13:03:17.317107. Les deux restent `sending` à 1 lors du premier contrôle.
  `unknown/worker_interrupted` à 13:08:17.811786 et 13:08:18.222023. Action ordinaire
  sans effet, confirmation O04, N `sent` à 1, R retirée. Aucun second DATA.
  Actions de l’administration exercées sur les sélections de banc, hors navigateur.

## L1–L3 · Relectures durables

Extraits `sqlite/<copie>.json`. Les 25 autres tables de chaque copie ont été comparées
intégralement à leur point d’entrée, sans différence. Intégrité SQLite valide et FK à zéro
sauf défaut initial voulu. La simulation écrit un reçu. Elle ne supprime aucune donnée.

| Copie | Action et état constaté |
| --- | --- |
| gj-943ce5ad | Même reçu `bf7a1b9a-b815-4ee7-bfb0-ac412becdecb`. Refus durée 8, keep en reprise et au départ, activité, autorisation absente, UUID inconnu, mode et option de reprise. Empreinte identique après chaque refus. Reprise à 7 jours, seul ID 3 supplémentaire supprimé. ID 1/4/5/6 conservés. `window_exhausted`, curseur 3, cumul 2 inchangé après répétition. |
| ante-10ec7ce8 | Simulation `c95a7518`, 5/0. Exécution `e97d2f0a`, budget 1 non nul et pause, reprise jusqu’à `limit_reached`, 2/2. Reliquat 3–5. |
| ante-1a142415 | UUID `9419e08f-65e1-4628-b9a9-af57de37cdf7`. Pause à 1. SIGINT du PID 11596 à 12:59:05.954065, refus non nul, curseur 2, ID 3–5 présents. Verrou 12440 tenu 11 s, reprise refusée sans mutation et nouvelle réservation possible. Verrou 17136, deux `started` sur le même reçu avant libération, PID 2804 et 3268, sorties 0, total 5 et fichier sain. |
| ante-b0b81e34 | Défaut initial FK, `integrity_failed` avant création, aucun reçu, cinq lignes intactes. |
| ante-3398615b | Défaut final FK sur deuxième suppression, `integrity_failed` après `started`. Fichier identique à la pause, curseur 1, ID 2–5 présents, aucun défaut FK persistant. |
| gn-6b2d0cbf | Verrou 3012, 13:00:02.040803 → 13:00:22.041796. Vraie commande due, SQLite 5, `retry_after_rollback` puis `wait_budget_exhausted` à la deuxième tentative (11 232 ms), `stopped_without_replay`, `CommandError` et sortie 1. Fichier inchangé et réacquisition réussie. |

Le premier essai 08-F a perdu la sortie de libération sur erreur d’encodage du collecteur.
Seule la copie suivante avec diagnostic complet ci-dessus est retenue. Les extraits SQLite
attestent l’état final. Les PID et événements transitoires sont consignés ici à partir des
sorties de banc. Refaire les cartes avec captation des deux consoles sur le candidat.
Le succès de cette réutilisation du verrou ne tranche pas les douze combinaisons de 08-E/F.

## Contrôles complémentaires et bordereau

Pour la relecture des fiches, le cache de banc ne contenait plus non plus la commande Django
`shell` ni `pyexpat` pour une repose par pip. Les lectures complémentaires ont utilisé
les quinze wheels extraites après comparaison de leurs empreintes au manifeste dans un dossier
isolé du banc. Aucun de ces répertoires temporaires ne fait partie de la remise.

- L’inventaire 034 confirme `.619452`, `.619453` et `.619454`. La lecture des files distingue
  N confirmée de l’archive à zéro tentative. Le pilote refuse l’ID déjà remis (`job_mismatch`),
  l’interrupteur refuse un reçu étranger (`receipt_mismatch`), sans mutation de la base.
- La [lecture comparative](controle.md) confirme 25 tables et les suppressions attendues
  de 1, 2 et 5 lignes. L’attendu erroné « aucun » sur pause → fin est refusé (`logs`).
  Toutes les empreintes d’entrée et de sortie de ces lectures concordent.
- Reçu simulé `6689af56-7b15-49c5-9881-2e5c03c6a6ed`. Budget nul refusé, pause après
  un lot, changement vers exécution refusé à empreinte constante, reprise en simulation,
  `window_exhausted` à cinq lots et zéro suppression.

- Expiration réelle de R sur gn-eccb7dd0, 18:18:02 → 18:33:03 UTC. Trois états fictifs
  préparés sur copie, `pending`, `failed` et `unknown`. Les actions de reprise après la fenêtre
  laissent les deux derniers inchangés, zéro tentative. La passe écarte uniquement le premier,
  `discarded=1` et `sent=0`. Ce contrôle complémentaire sur le runtime de banc après interruption
  figure dans `expiration.log` sous ACL, hors de l’archive initiale.

### Version des instruments

Octets LF de la remise de banc. Faire authentifier ces valeurs hors du répertoire livré.
Les cinq premiers fichiers sont à placer ensemble dans `$kit7`. Les deux derniers sont
réservés au projet. Un changement impose le rapprochement des essais concernés.

| Source | Octets | SHA-256 |
| --- | ---: | --- |
| boite.py | 768 | `ea3507f8b6f27fab28a92211bba5eea4e8b6cdb9c264c9e9ee7355160bdf919e` |
| interruption.py | 1769 | `def0aeb261725f9e839a859db5643ba672bbdbc3d4c5c78fffa850c10813ee53` |
| pilote.py | 5329 | `a7df928a10b3b6d75eb369d554d67e18de363037168be9d16642a45c965b80dd` |
| relais.py | 4421 | `6c9d9be29758462050c04bbfc0e8ab53e8bcce805c53553647e5de1b75332f39` |
| verrou.py | 1466 | `78c4b493fd4679ad45a296d75d10db7dccd053fd6c67aa39590d42a3c2c7e665` |
| negatifs.py | 2561 | `6c5b5aa59e7c8c496da96a814ae9fb48695c2fda0d8a80da70e707ffae0f90c3` |
| test_instruments.py | 5421 | `10c009d9bf86b17b83ac1f02f2ce03bc23ce3dddc6ccf321634149a6796b86b2` |

Sur poste de contribution, depuis la racine avec l’interpréteur du projet, exécuter
`python -B -m unittest discover -v -s scripts/recette_lot7`. Les six tests couvrent notamment
le mauvais destinataire, le mauvais Message-ID, la confidentialité, la libération sur
interruption, l’empreinte et les défauts FK. Refaire les frontières de processus selon
les cartes sur le package isolé. Ne pas exécuter les tests de contribution sur la cible.
