# L1–L3 — Qualifier la purge sans perdre le point de reprise

[P0 et R0](README.md) · [MEP-020](../../../operations/journal-purge.md) · [TEC-13](../../mep-034/journaux.md) · [Preuves](banc.md)

## L1 · Identifier la fenêtre avant de lancer

Appliquer le [contrôle à deux et la comparaison intégrale](controle.md) sur chaque paire saine.

- Sur copies fictives indépendantes, reprendre [les restaurations G-J](../lot-4/restaurations.md),
  liste de migrations, schéma et origine des ID. Fermer les producteurs, y compris lectures HTTP.
  Comparer l’empreinte du fichier local à celle de la copie admise et signer l’entrée.
  Refaire l’[inventaire UTC](../../mep-034/journaux.md#inventaire-en-lecture-seule) et
  [E1–3](../lot-4/lectures.md) avant et après chaque invocation. Relever l’intégrité complète,
  FK, valeurs des snapshots, relations, notes, fichiers, activités, files et anciens reçus.
  Ne pas copier de valeur d’autorisation dans les relevés.
- La suppression concerne tous les LogEntry techniques, globaux, rattachés ou détachés,
  de cette instance. Pour chaque UUID, calculer indépendamment `cutoff = reference_at UTC − retention_days × 24 h`. Trier par ID croissant, sélectionner `cursor < id ≤ upper_pk` et
  `created_at < cutoff`, retenir au plus `min(batch_size, max_rows − matched_count)`.
  Comparer les ID exacts et chaque ligne conservée. `cursor` reste le dernier ID traité.
  La simulation crée son reçu et avance le curseur, sans supprimer de Log.
- Dérivé `history-gj2-gj-pause`, UUID de **purge** `bf7a1b9a-b815-4ee7-bfb0-ac412becdecb`.
  Durée 7 jours, plafond ID 5, lot de 1. Borne `2026-12-07T18:10:11.619453Z`.
  Le lot Alpha ID 2 est déjà validé. Curseur 2, un lot, un candidat et une suppression.
  Après reprise du même reçu, seul Beta ID 3 à −1 µs disparaît. Garder 1 détaché à +1 µs,
  4 global à égalité, 5 Alpha à +1 µs et 6 global à −1 µs au-delà du plafond.
  Attendre curseur 3, deux lots, deux suppressions cumulées et `window_exhausted`.
  Une exécution neuve ne prouve pas cette égalité.
- Dérivé `history-gj2-gj-ante`, aucun reçu. Pour les cartes ci-dessous vérifier avant départ
  que les cinq lignes 1–5 sont désormais antérieures à la borne à sept jours. L’ordre attendu
  est détaché, Alpha, Beta, global, Alpha. L’activité ancienne reste intacte. Si le jeu
  ou la durée approuvée diffère, recalculer avant l’essai et bloquer toute carte sans ses témoins.

## L2 · Budget, refus et reprise

Pour chaque copie, rapprocher la décision de conservation et l’absence de gel avec l’autorité.
**Sans visa de destination**, même avec un ancien reçu syntaxiquement valide, refuser le départ,
noter zéro processus et vérifier la même empreinte. Faire ce contre-essai avec visa absent puis
UUID différent du bordereau. La commande ne consulte aucun registre de visas. Ne jamais passer
un autre UUID valide pour provoquer un refus. Le visa doit couvrir l’autorisation d’origine,
l’UUID, les options, la destination et le créneau. Aucun changement du reçu par SQL.

Charger `Invoke-RecetteDjango` selon [la préparation](README.md). Utiliser le fichier v1 du
clone, `journals.activity` à `keep` et `journals.technical` à l’entier 7 après décision.
Capturer séparément chaque code immédiat, stdout, stderr et relecture. Interrompre en cas d’écart.

```powershell
Invoke-RecetteDjango purge_journals
$LASTEXITCODE
```

Attendre code 0, simulation sur ante, cinq correspondances, zéro suppression et un nouveau reçu.
Pour vérifier la pause simulée, refaire avec `--batch-size 1 --max-batches 1`. Relever son UUID,
reprendre par `purge_journals --resume $receipt` sans `--execute`. Présenter la simulation à
l’autorité. Sur copies séparées, saisir uniquement les options approuvées. Sur pause historique,
sauter la création et utiliser directement le bloc de reprise.

```powershell
$auth = Read-Host 'Référence de banc approuvée'
$maxRows = Read-Host 'Plafond autorisé pour cette carte'
Invoke-RecetteDjango purge_journals --execute --authorization $auth --max-rows $maxRows --batch-size 1 --max-batches 1
$LASTEXITCODE
```

Attendre `started`, puis `paused/batch_committed`, curseur 1 et compteurs à 1 sur ante.
`batch_budget_reached` et code non nul sont obligatoires. Pour L3, s’arrêter ici.
Sinon reprendre après rapprochement du reçu persistant et du visa.

```powershell
$receipt = Read-Host 'UUID suspendu visé'
Invoke-RecetteDjango purge_journals --execute --resume $receipt --max-batches 10
$LASTEXITCODE
```

- Plafond 2, `completed/limit_reached` après ID 2, reliquat 3–5. Une nouvelle fenêtre exige
  une nouvelle décision. Plafond 8, `completed/window_exhausted` après ID 5 et lecture vide.
  Code 0, compteurs 2 ou 5 respectivement. Répéter la reprise terminée à politique identique,
  aucune nouvelle suppression. Ne jamais additionner les sorties cumulatives.
- Refaire une seule variation par copie. Sur nouveau départ, `keep` → `retention_keep`,
  `--scope activity` → `scope_forbidden`, `--execute` seul → `authorization_required`,
  `--max-batches 0` → `invalid_bound`. Sur reprise destructive, durée 8 → `policy_changed`,
  puis autre copie `keep` → `retention_keep`. Rétablir 7 avant reprise autorisée.
  Ajouter `--batch-size 2`, `--max-rows 2` ou une autorisation → `resume_options_forbidden`,
  omettre `--execute` → `mode_changed`. Avec UUID attesté absent → `unknown_run`.
  Chaque refus exige sortie non nulle et aucun effet durable, même si `started` est émis.

## L3 · Interrompre, bloquer, libérer

Sur ante au plafond 8 après la pause, conserver les mêmes options, base et UUID.
Vérifier le sélecteur, le mode, l’espace et les bornes. Chaque carte est indépendante.
Pour la chaîne complète, les enchaîner sur le reçu du signal à curseur 2.

```powershell
& $runtimePython -I -S -B -u "$kit7\interruption.py" $backend $dependencies $cloneDatabase $receipt --execute
$LASTEXITCODE
```

Le complément hérite de la commande et intercepte uniquement son rapport après retour de
la transaction. Il envoie SIGINT à son propre processus au premier lot encore en pause,
avant le lot suivant. Exiger rapport, PID, UTC, `SIGINT 2`, `execution_stopped`, code non nul,
processus terminé et état durable 2/2/2, ID 3–5 présents. Un budget écoulé, `missed_barrier`
ou une interruption après achèvement ne prouve rien. Pour le témoin manuel Ctrl+C de 034,
conserver séparément la preuve du point. Le signal programmé ne qualifie pas le clavier.

### Verrou commun à L3 et TEC-08 F

Sur copie locale fermée sans auxiliaires, confirmer le mode DELETE, les chemins physiques,
la même empreinte et l’arrêt des autres producteurs. Préparer les commandes en consoles B/C.
En A saisir `$secondes` selon la carte, 1 à 30 inclus, puis lancer une seule fois.

```powershell
$empreinte = (Get-FileHash -LiteralPath $cloneDatabase -Algorithm SHA256).Hash
& $runtimePython -I -S -B -u "$kit7\verrou.py" $cloneDatabase $empreinte $secondes
$LASTEXITCODE
```

- `reserved` prouve `BEGIN IMMEDIATE` sans écriture de données. À ce signal seulement,
  lancer en B la reprise L2 sous verrou de 11 s. Attendre `started`, `execution_stopped`
  non nul avant `released`, reçu, empreinte et lignes intacts. Une empreinte erronée
  ou 31 s doivent donner `aborted` avant réservation.
- Pour la concurrence, préparer B et C avec le même UUID et deux PID distincts. Réserver 4 s,
  lancer les deux reprises dès `reserved` et observer deux `started` avant `released`.
  Réserver une durée adaptée si ce recouvrement manque. Exiger sérialisation ou refus explicite
  de contention sans mutation partielle. Après fermeture, rapprocher le reçu en base,
  reprendre seulement si encore suspendu. Attendre 5/5/5 au total et aucun double compte.
- Pour [08-F](../lot-5/tec-08-s10.md), remplacer G-J par G-N avec échéance réellement due.
  Réserver 20 s et lancer en B `Invoke-RecetteDjango send_due_evaluation_notifications`.
  Avant libération, exiger BUSY natif, `CommandError`, code non nul, `stopped_without_replay`,
  aucun changement de date, run, activité ou intention. Ne pas confondre fin de budget et
  épuisement des trois essais. Aucune relance du métier pour conclure.
- Sortie normale du verrou par rollback et fermeture, `released` puis 0. À 30 s interrompre
  seulement A si nécessaire. Sans libération prouvée, isoler. Contrôler absence de PID et
  nouvelle acquisition de 1 s à empreinte relue, puis intégrité et [R0](README.md).

### Deux défauts transactionnels séparés

Uniquement en préparation projet hors cible, sur copie fermée de **ante** vérifiée. Fixer
`$source` et son `$shaSource` d’origine, `$sortie` absolue neuve en quarantaine, `$phase`
à `initial` puis `final` avec autre sortie. Ne remettre aucun générateur sur la cible.

```powershell
& $runtimePython -I -S -B "$kit7\negatifs.py" $source $shaSource $sortie $phase
$LASTEXITCODE
```

Exiger 0 et SHA de sortie. Sceller par canal séparé avec provenance, schéma, écart,
visa spécifique et ordre de destruction. Isoler toute sortie incomplète. Jamais de promotion
O07/O08 de ces fichiers. Sur clones négatifs hors services, vérifier l’ancre et configurer
le fichier négatif déjà présent. Aucune modification SQL de préparation sur site.

| Carte | Départ autorisé et oracle |
| --- | --- |
| initial | FK absente sur ID 3 avant départ. Commande de création L2, `integrity_failed` avant reçu, code non nul, cinq lignes conservées. |
| final | Intégrité initiale valide. Déclencheur privé sur suppression ID 2, FK différée invalide sur ID 3. Plafond 2, pause après ID 1, puis reprise. Le contrôle final doit refuser `integrity_failed`, code non nul. Comparer octet pour octet à la pause, ID 2 et 3 intacts, FK redevenues valides, curseur 1 et compteurs à 1. |

Ne pas réparer ni reprendre la copie négative. Conserver sous quarantaine selon décision.
Repartir d’une copie saine sans déclencheur pour le retour nominal. Toute divergence de reçu,
de lignes ou d’intégrité hors injection interdit la reprise.
