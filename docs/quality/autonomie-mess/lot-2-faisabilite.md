# Lot 2 — Faisabilité de la reprise avec un seul Python privé

Rapport soumis à décision produit le 13 décembre 2026. Le [mandat](plan-realisation.md#lot-2--faisabilité-de-la-reprise-avec-python-unique-et-écart-de-schéma-réel)
est celui de `b37b5b316d58e37453edabaf9c9f2a58579b7074`, base vérifiée sur `origin/main`.
L’étude couvre 032, les clones O08 et TEC-14 à 16. L’ordre des commits C-n relève du lot 1.

**Conclusion.** O06 et MEP-065 prévoient le même CPython privé admis et ont une preuve de principe
sur banc. L’O08 autonome refuse le partage de ce chemin, y compris en lecture seule.
Aucune paire MESS admissible n’est établie. Le nominal TEC-16 reste bloqué par les pièces de remise
et d’admission. F3 a un blocage supplémentaire. Le seul delta récent identifié est réel, mais
sa version de départ précède la distribution et O07, indispensables au parcours publié.

## 1. Remises disponibles et niveau de preuve

Les cinq ZIP locaux ci-dessous sont au format 2, en version produit `0.0.0`. Pour chacun, le SHA Git,
l’arbre Git du manifeste, la taille, le SHA-256 du ZIP et du manifeste concordent avec le reçu.
Toutes les entrées des ZIP concordent avec leurs manifestes. Les reçus indiquent
`APPLICATION_PACKAGE_PREPARED` et `installable: false`.

| SHA Git complet | Octets / fichiers gérés | SHA-256 ZIP | SHA-256 manifeste |
| --- | --- | --- | --- |
| `e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f` | 48 200 236 / 648 | `98c30162ed36df96cca4c1d9875a815c73634c3ae77b5b44d26525bcb65f51b9` | `59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170` |
| `8299bd5616fefca674c75d11d99d8047a9215192` | 50 185 623 / 692 | `644eb8d92188615a1896fa9cea4c8f446d5d02089c223fc1cfaae7b5fb49ddc3` | `76cc000552c43d82c895051be1c65165c43695f286153a9e947b0e92e82399ab` |
| `bd24277b118012921991249428783d9c3cacbb5d` | 50 188 066 / 693 | `0f11ca341303349b123b091f0452f4ab8e38d3e1e49126a3cf5a590f04f1c431` | `dfe12935c5416efac66d0ae9053ee2d2229923de35f21de701f97dcb996d24bc` |
| `ef0306142c8e64bd4add5c0d7b336b1217114a2a` | 48 215 528 / 655 | `575cb83c0c2e5bc559babac70e448d3bafef416bd1c48e6bc479d6a25676285e` | `199dfd89f0aaa8a0410703275e16a944543def28b9626a4868711841931f6d60` |
| `e1ab04ff1ba4946b7f3d78d01f323db44fa7df7a` | 48 215 272 / 655 | `2ad59f8f7443d01fc90c74aac3c99649645dc1940809347970f403f0f2b54f4d` | `7d7f5a8275583826b2876dc1f30cfab5eba23117c57ca9b20faf66a0cd65d4c0` |

Les trois premières remises se trouvent dans les répertoires temporaires `assess-teams-mep024-*`.
Les deux autres proviennent de `mep027-bench-final` et `mep027-bench-20261207`. Le vérificateur
PowerShell issu du Git publié, SHA-256
`c48f017117280a1902091e7fd86b9502247724e10a853bb19cd4c9ad12c569d6`, accepte les quatre premiers
arbres avec `-IntegrityOnly` et les ancres de manifeste publiées séparément. L’arbre préexistant
d’`e24cf9d` était incomplet. Une extraction neuve de son ZIP authentifié par l’ancre publiée passe
les 648 contrôles. La cinquième remise reste rapprochée de son reçu local, avec ancre indépendante
manquante. L’authentification de la **remise MESS** requiert encore le canal de confiance convenu
pour le SHA, le manifeste et le vérificateur, ainsi que le dossier d’admission I01.
[Inventaire MEP-032](../mep-032/protocole.md#inventaire-local-des-remises-préexistantes) ·
[Banc MEP-027](../../operations/sqlite-restore.md#qualification-indépendante-sur-banc-windows) ·
[Contrat MEP-024](../../operations/autonomous-package/protocol.md#vérifier-après-copie-sans-nodenpm).

Les cinq ZIP contiennent les wheels de production, dont Django 5.2.19, Waitress 3.0.2 et des wheels
natives `cp313-win_amd64`, ainsi que Caddy et le vérificateur sous `verification/`. O07 figure dans
les cinq. O08 figure dans les quatre remises après `e24cf9d` du tableau. `8299bd5` et `bd24277`
livrent en plus le lanceur PowerShell, pip 26.3 local, `diagnose`, le cycle et O06. Les cinq manifestes
omettent MEP-065. La fonction provient d’une remise d’outillage distincte sur le banc 065.
MEP-071 v1.0.1 est un lot d’instruments. Le banc documente Python 3.12.10 pour cet instrument.
Son usage cible reste à rapprocher du seul CPython 3.13 admis et des wheels de la release.
[Outillage 024](../../operations/autonomous-package/tooling.md) · [Inventaire MEP-071](inventaire.md#vérification-du-lot-mep-071-v101).

**Autres pièces.** Les trois ZIP historiques `assess-teams-REFUSED.zip` de `Assess-teams-artifacts/MEP-024`
(format 1, `2d9eec7`, `53a9672`, `86e625c`) datent d’après la migration 0011 et sont exclus de la remise
format 2. Les SHA des bancs O06 (`d85d99b`, `409fddc)) et 065 (`87c55f5`, `c68c849`) sont lisibles
dans Git, avec ancres de manifeste publiées. Leurs ZIP et reçus de remise restent à retrouver dans
les dépôts de preuves consultés. `409fddc`, `87c55f5`, `c68c849` et `ef03061` sont des références
de banc hors de l’ascendance de `main`. Les vérifications GitHub donnent zéro release et zéro tag
distant dans ce dépôt. Les preuves de banc documentent des poses sous CPython 3.13.17 / SQLite 3.50.4,
avec banc I01 refusé pour la distribution. Aucune admission MESS ni ACL du site correspondantes
n’a été fournie.
[Banc O06](../../operations/installation-upgrade.md#qualification-indépendante) ·
[Banc 065](../../operations/installation-rollback.md#qualification-indépendante-du-10-décembre-2026) ·
[Verdict I01](../../operations/distribution-inventory/runtime-i01-report.md).

### Qualification exacte TEC-17

Les JSON de `e24cf9d` et `bd24277` portent le SHA exact, `exhaustive: true` et `success: true`.
Ils proviennent de la CI `quality.yml` au push. Le gate TEC-17 requiert `exhaustive.yml` réussi,
en `schedule` ou `workflow_dispatch`. La nightly du SHA `e24cf9d` a échoué. Pour `8299bd5` et
les SHA de banc hors `main` cités ci-dessus, aucun run exact probant n’a été trouvé.
Sources Git avec attestations qui satisfont les critères du gate à la date de consultation,
sans promotion exécutée ni archive MESS attestée pour ces SHA :

- `264723b76566c478d9c19a31db517df4d24017de`, avant 0011. [Run 43726559314](https://github.com/GaranceRichard/assess-teams/actions/runs/43726559314).
- `1ab1d7cc4181f4c399fd6df4a389a337d7b0e5e1`, source publiée d’O06. [Run 48421559047](https://github.com/GaranceRichard/assess-teams/actions/runs/48421559047).
- `1cd9e46763bef70448e03968fe3c1600b889f846`, source publiée de MEP-065, et `a18a011ea5e3a68544e2f950ec882d57c1e337e8`, son descendant, au même graphe.
  [Run 48680909530](https://github.com/GaranceRichard/assess-teams/actions/runs/48680909530) · [Run 49038783161](https://github.com/GaranceRichard/assess-teams/actions/runs/49038783161).

Les reçus d’installation et la qualification cible restent propres à chaque pose. La CI réussie
du SHA du mandat atteste sa publication documentaire.
[Gate TEC-17](../technical-acceptance-installation.md#tec-17) ·
[Push e24cf9d](https://github.com/GaranceRichard/assess-teams/actions/runs/47014705729) ·
[Nightly e24cf9d](https://github.com/GaranceRichard/assess-teams/actions/runs/47073602137) ·
[Push bd24277](https://github.com/GaranceRichard/assess-teams/actions/runs/48556872248).

## 2. Couples et delta de schéma

Tous les SHA du tableau ci-dessous sont en version `0.0.0`. Sur chaque flèche d’ascendance vérifiée,
O06 exige aussi deux SHA et manifestes distincts, une décision de couple, les migrations historiques
octet pour octet et un plan en avant et atomique calculé sur la copie O07. La filiation donne la direction lorsque les numéros sont identiques. [Admission O06](../../operations/installation-upgrade.md#préparer-le-changement-autorisé) ·
[Contrôle des fichiers](../../../scripts/distribution/upgrade_release.py) ·
[Plan SQLite](../../../scripts/distribution/initialize_sqlite.py).

| Couples examinés | Filiation et delta | Conclusion et pièces résiduelles |
| --- | --- | --- |
| `e24cf9d → 8299bd5`, `e24cf9d → bd24277`, `8299bd5 → bd24277` | Ancêtres directs ou indirects. Zéro fichier de migration divergent. Direction inverse exclue. | Octets authentifiables. Bancs séparés. Nominal à réexaminer avec une remise MEP-065 compatible, I01/I03 et dossier exact. F3 exclu. |
| `d85d99b → 409fddc` | Ascendance vérifiée, même graphe. | Banc O06 réussi, neuf sondes avant/après et externe relu. ZIP et reçu à retrouver. F3 exclu. |
| `bd24277 → 87c55f5` | Ascendance vérifiée, même graphe. | Banc O06 + 065 réussi avec outillage `c68c849` séparé. Ce dernier est hors descendance de `87c55f5`. ZIP et reçus d’arrivée et d’outillage à retrouver. F3 exclu. |
| `bd24277 → 1cd9e46` ou `a18a011` | Ascendance vérifiée, même graphe. | Pistes de préparation pour le nominal. Sources d’arrivée et attestations exactes disponibles, ZIP d’arrivée et preuve d’admission à constituer. F3 exclu. |
| `264723b → 757c129`, `264723b → bd24277`, `264723b → 1cd9e46` ou base du mandat | Ascendance vérifiée. Une feuille ajoutée, aucun fichier historique modifié. | Delta réel et marche avant plausible sur schéma source conforme. Au départ, sources et attestation Git, sans package 024 format 2, O07, pose 061, cycle 063 ou diagnostic 025 livrés. O06 appelle O07 dans le backend précédent. Le couple opérationnel est exclu dans le périmètre actuel. Toute version plus ancienne partage ce défaut de distribution. |

L’écart est [`journals/0011_organization_origin.py`](../../../backend/journals/migrations/0011_organization_origin.py),
introduit par `757c1296510ab763e27b3cfce7d5e28bfc0d8db5` après `0010_journalpurgerun`. Il ajoute et
indexe `organization_origin_id` dans `journals_activityentry` et `journals_logentry`, puis renseigne
l’origine des entrées encore liées à une organisation. Comptage Git des fichiers `*.py` sous
`migrations`, initialisateurs compris, 42 avant et 43 après. Les trois bases de clone fermées du
banc O08 final ont été lues en lecture seule. Chacune contient 56 lignes dans `django_migrations`,
dont 0011, les deux colonnes et les deux index attendus. Les SHA-256 des bases sont stables avant
et après lecture. Le schéma pré-0011 est déduit de Git. Aucune base authentifiée correspondante
n’a été retrouvée. Les lots source du banc O08 étaient protégés par ACL. La preuve de banc de 065
documente l’identité du lot pré-upgrade et le retour au même graphe.
[PV MEP-072](../mep-072/pv.md#décision-produit-du-12-décembre-2026).

## 3. Chemins, droits et admission

```text
Racine runtime locale unique, privée et admise I01 (exécution/lecture)
  ├─ Source      : configuration, contrôle O02/O06, releases et wheels,
  │                assets, SQLite et auxiliaires, secrets/PKI, journaux
  └─ Clone 065   : mêmes catégories sous racines propres, runtime exact partagé
       │
Lot O07 fermé, parent privé séparé, UUID + SHA de manifeste capturés à part
  ├─ O08 direct  : destination isolée sur tous les chemins, runtime compris
  └─ Clone 065   : O08 interne, seule exception = la racine runtime exacte
```

- **O08 direct / TEC-15.** O07 vérifie le lot et ses ancres. O08 confronte les chemins du clone aux
  chemins enregistrés de la source et au parent du lot, puis les octets du runtime, de l’application,
  du frontal et des statiques. Au même chemin CPython, le chevauchement donne `DESTINATION_NOT_ISOLATED`,
  même si la source est arrêtée et le runtime en lecture seule. Le CLI ne transmet aucun
  `shared_runtime`. La destination exige un SQLite et des auxiliaires absents, une racine de données
  privée et un volume NTFS local pour la pose exclusive. L’alias de chemin ou la jonction est exclu.
  [Garde](../../../backend/tools/sqlite_restore_destination.py) · [Entrée O08](../../../backend/tools/sqlite_restore.py).
- **O06.** Prépare l’arrivée par empreinte avec le même CPython et l’ancre I01 du cycle actif.
  Le package d’entrée est hors des racines configurées et du contrôle. Le verrou et `upgrade.pending`
  encadrent drainage, sauvegarde/vérification O07, compatibilité, migration, assets, tâches et
  diagnostic. La release précédente, son reçu, les wheels posées et leurs octets sont conservés.
  [O06](../../operations/installation-upgrade.md) · [Inventaire de capture](../../../scripts/distribution/upgrade_backup.py).
- **MEP-065.** Exige une trace O06 *achevée* et ancrée, correspondant au cycle actif, à la même
  admission, à l’UUID et à l’empreinte du lot pré-upgrade. Les deux contrôles privés sont verrouillés.
  `ensure_isolated` exige la même racine de runtime et refuse tout autre chevauchement. O08 interne
  conserve la protection du parent du lot et des destinations inscriptibles. Le clone réutilise
  l’ancienne release exacte conservée par O06 avec `installation.json` et `site-packages` d’origine.
  Une pose séparée a déjà divergé sur des lanceurs pip, les RECORD et le reçu. Après copie, la source
  est drainée avant démarrage du clone en services seuls. Les trois tâches métier restent suspendues
  et les marqueurs protègent les deux instances jusqu’à décision.
  [Garde 065](../../../scripts/distribution/rollback_history.py) · [Instantané 065](../../../scripts/distribution/rollback_snapshot.py).
- **ACL et externes.** Déploiement autorisé pour poser et enregistrer, comptes distincts et non-admin
  pour API/workers et frontal. Runtime lisible/exécutable et sans écriture par ces comptes. Frontal
  en lecture sur ses assets et sa TLS selon le rôle, sans accès SQLite. API/workers ont les droits
  SQLite et auxiliaires requis. L’exploitant habilité écrit le lot et ses traces en stockage privé,
  puis protège le lot fermé. Exiger l’inventaire réel et ordonné des persistants externes avant
  capture. O06 ajoute l’arbre de release, `cycle.json` et Caddy pour la preuve d’origine. Le clone
  reconstitue ses propres contrôles, secrets valides, TLS, ports et origines. Énumérer les autres
  externes, restituer sur chemins distincts avec tailles/empreintes et `--required-file` dans l’ordre.
  Geler les producteurs concernés, filtrer le frontal et suspendre SMTP jusqu’au rapprochement.
  Le contenu réel des externes, les ACL, I01 et I03 restent dus par les autorités du site.
  [Cycle](../../operations/installation-cycle.md) · [Préparation 065](../../operations/installation-rollback.md#préparer-le-clone).

## 4. Verdicts et décisions produit

| Scénario | Verdict de faisabilité |
| --- | --- |
| TEC-14 / O07 | Capture et double vérification réutilisables avec le Python de la source, sous réserve d’admission, d’inventaire complet et des preuves de charge/point. Le rapprochement C-n reste au lot 1. |
| TEC-15 nominal et F3 O08 | Blocage au partage de la racine runtime. Après résolution du montage, le témoin à table indépendante en base jetable utilise le même package et passe O07. O08 doit refuser le lot d’épreuve avec code 1 `RELEASE_SCHEMA_MISMATCH` avant pose SQLite. |
| TEC-16 nominal O06/065 | Faisable en principe avec un runtime admis et un graphe identique, avec preuves à produire sur les trois chaînes du protocole. Bloqué à présent faute de paire admise, des pièces exactes et des visas. |
| TEC-16 F3, MEP-025 | Bloqué faute de deux schémas produits admissibles et authentiques. Le montage prescrit deux bases fermées préparées avec chacune sa release via O07/O08. Exécuter le diagnostic de la précédente, avec son reçu et ses ancres, en ne changeant que `sqlite.file`. Le témoin ancien passe migrations, compte et workers, avec code 30 possible si HTTPS est arrêté. La base récente doit rendre 21 après 10/11/12/20, avant HTTPS, sans modification ni lancement de l’ancienne release sur elle. |
| Retour 065 et mauvais point | 065 impose le point pré-upgrade. Le lot post-upgrade est un refus de provenance F5. Le lot à table indépendante est refusé par le plan O06 avant trace achevée. Le diagnostic F3 vise le garde de schéma commun, le nominal 065 prouve le retour sur trace. |

[Matrice des témoins 072](../mep-072/matrice.md#montage-minimal-de-contre-épreuve-avant-remise) ·
[Sonde en lecture seule](../../../scripts/distribution/diagnostic_runtime.py).

Les estimations sont en jours-personne (j-p), hors disponibilité de l’autorité I01/I03,
du banc, et hors exécution des fenêtres de recette. Le produit peut statuer séparément sur trois axes.

| Décision | Option minimale et coût résiduel |
| --- | --- |
| Préparer le nominal TEC-16 | Autoriser ultérieurement la constitution d’une paire à graphe identique, avec authentification et preuves de pose/reprise. Environ **2–4 j-p** Distribution/Exploitation, plus les trois chaînes de validation, les contrôles Windows effectifs et le dossier TEC-17/068. L’admission unique est le préalable. |
| Traiter le blocage O08 | Autoriser l’étude documentaire d’un transfert séquentiel de **l’unique** runtime sur clone de banc sacrifiable, source arrêtée et indisponible pendant le transfert, octets identiques, admission authentifiée au nouveau chemin et retour maîtrisé. La garde compare les chemins capturés et l’admission est liée à la racine. Le déplacement et le maintien des garanties restent à valider et à faire accepter par Exploitation. **1–2 j-p** de cadrage et **1–2 j-p** de validation ultérieure. Si la source doit rester immédiatement relançable, demander un mandat distinct pour examiner une exception O08 limitée au runtime exact admis et en lecture seule, avec preuves ACL et refus de tout autre partage. **3–5 j-p** indicatifs avec intégration, rapport et qualification du lot modifié. D’ici là, garder O08 autonome bloqué dans cette topologie. |
| Obtenir le delta F3 | Recherche historique bornée chez Distribution, **0,5–1 j-p** pour retrouver un éventuel lot d’origine antérieur à 0011 et son outillage exact. Faible perspective vu l’ordre Git de livraison. À défaut, attendre une vraie évolution de schéma compatible O06, échéance inconnue, puis **2–4 j-p** de préparation/authentification et preuve ciblée sur les deux bases après résolution O08. Garder F3 bloqué jusque-là. |

Aucun candidat retenu. Le visa produit sur ces arbitrages précède la publication de ce rapport.
I01, I03, C11 et les statuts canoniques relèvent de leurs décisions existantes.

## Revue et validation

Diff de prose dans le dossier propriétaire du mandat. Revue du README, des règles agents, de la
charte, de la DoD, de la stratégie, des fondamentaux, du contrat API et des dossiers O06/O08/065/032/072.
Aucun effet sur les entrées publiques, le code, les modèles et les contrats HTTP. Contrôles retenus
sur les preuves, la cohérence des verdicts, les liens, la limite de lignes, les secrets et le diff.
Tests backend, frontend, intégration, E2E, couverture, build, recette et qualification nouvelle
hors périmètre en l’absence de changement applicatif. Les preuves de banc ont été consultées sans
rejouer les opérations. Pré-push et CI du diff documentaire attendent la décision de publication.
