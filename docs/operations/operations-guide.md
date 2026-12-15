# MEP-066 — Guide d’exploitation REF-WIN-01

[Contrat F16](../backlog/source/mess/f16.md#mep-066--rédiger-le-guide-dexploitation) ·
[Guide d’installation MEP-028](installation-guide.md) ·
[Reprise des sources, du package et des notices Apache 2.0](autonomous-package/fork-reconstruction.md).

## Avant d’intervenir

Identifier l’instance, le SHA Git et l’empreinte du manifeste, le plan de cycle, le fichier JSON v1
et la base SQLite locale. Vérifier l’espace des volumes, les ACL, les comptes distincts API/workers
et frontal, les ports, la confiance TLS et les accès au relais SMTP interne. Reprendre les
[prérequis REF-WIN-01](installation-prerequisites.md) et la [trace commune MEP-022](operations.md#entrées-et-trace-communes-à-chaque-intervention).

Pour les commandes du lot, initialiser `Invoke-AssessTool`, `$identity` et `$runtimeArgs` selon le
[guide d’installation](installation-guide.md#2-configurer-et-exécuter-le-préflight). Les chemins sont
absolus et les ancres sont reçues séparément par canal de confiance. Le vérificateur PowerShell
authentifie le package, puis le lanceur contrôle l’admission avant d’exécuter le CPython privé.
Sur la cible, utiliser le lot MEP-024 format 2, ses wheels et son outillage local. Le seul Python
utilisé est celui du runtime privé admis. La préparation et la construction se font hors cible.
[I01 — Admission du runtime](distribution-inventory/runtime-i01-protocol.md) et
[I03 — Qualification du candidat exact sur cible](autonomous-package/qualification.md#capacités-publiées-et-conditions-restantes)
restent ouvertes. Si l’intégrité ou l’admission est refusée, arrêter avant l’exécution et transmettre
le diagnostic à l’installateur et à l’autorité d’admission. Pour une intervention réelle,
utiliser les procédures validées pour l’instance par l’autorité habilitée.

| Rôle | Responsabilité pendant l’intervention |
| --- | --- |
| Exploitant habilité | Piloter le cycle, surveiller, isoler et diagnostiquer, protéger les traces et exécuter la reprise autorisée. |
| Installateur habilité | Préparer package, configuration, comptes, ACL, certificats et définitions de tâches. |
| Compte API/workers et compte frontal | Exécuter les tâches avec les seuls droits prévus. L’accès SQLite et aux secrets Django/SMTP relève du compte API/workers. |
| Superadmin technique | Examiner les files et appliquer les actions autorisées après rapprochement du relais. Les droits OS sont attribués séparément. |
| Autorité de l’opération | Approuver purge, couple de mise à jour, point/destination de reprise, pertes identifiées et éventuelle bascule. |

Attribuer les personnes, suppléants et contacts d’escalade du site avant exploitation selon
[C11](installation-prerequisites.md#objectifs-dexploitation--c11).

## Démarrer, surveiller, arrêter et redémarrer

Une instance posée et initialisée doit disposer d’un contrôle `$control` préparé et de cinq tâches
enregistrées par l’exploitant habilité. Exécuter uniquement le geste voulu dans le bloc ci-dessous. Reprendre `Invoke-AssessCycle` depuis
[MEP-063](installation-cycle.md#préparer-une-instance), ainsi que `$admission` et, lorsque nécessaire,
`$ca` (PEM d’autorité TLS approuvé). Omettre l’option `--ca-file` et sa valeur si l’autorité
est déjà approuvée par Python. Garder l’accès utilisateur filtré pendant le démarrage.

```powershell
Invoke-AssessCycle start --runtime-admission $admission --ca-file $ca
Invoke-AssessCycle status --ca-file $ca
Invoke-AssessCycle stop
Invoke-AssessCycle restart --runtime-admission $admission --ca-file $ca
Invoke-AssessTool diagnose ($identity + $runtimeArgs + @('--ca-file', $ca))
```

- **Démarrage et redémarrage.** Attendre deux services uniques (Waitress sur loopback, Caddy en HTTPS),
  les sondes positives, une première passe réussie de chaque remise et les départs suivants programmés.
  Le redémarrage commence par un arrêt réussi. Si une garde refuse (marqueur de maintenance, port
  occupé, configuration modifiée), lire la raison et corriger dans la procédure propriétaire.
- **Surveillance.** Contrôler HTTPS et `GET /api/health/` (200, `status=ok`, `database=ok`), état et
  dernier code des tâches, prochains départs, âge et volume des files, latences/5xx/BUSY, espace local
  et expiration TLS. Health sonde la connexion SQLite. Les autres vérifications couvrent application,
  schéma, statiques et workers. Consigner les écarts UTC et les dernières sondes réussies.
- **Arrêt.** Filtrer l’accès, suspendre les producteurs externes (dont la purge) et laisser le
  Planificateur et les services drainer leurs tâches/requêtes. Exiger zéro instance résiduelle et les
  ports libérés. En cas de délai dépassé ou de port encore ouvert, identifier la tâche ou le processus,
  maintenir le filtrage et terminer l’arrêt O02 avant toute copie à froid ou relance.
- **Diagnostic.** Relever la phase, le code, l’état constaté et le premier contrôle en échec.
  Pour `scheduler-*`, examiner l’historique et les définitions Windows. Pour `health` ou `diagnostic`,
  utiliser MEP-025. Ses codes 10–12 orientent vers configuration, admission ou pose, 20–23 vers
  Django, SQLite, bootstrap ou commandes, et 30–33 vers HTTPS, API et statiques.
  [Séquences O01–O03](operations-lifecycle.md) · [Preuves du cycle](installation-cycle.md#preuves-et-limites-de-qualification) ·
  [Codes et preuves du diagnostic](installation-diagnostic.md#exécution).

## Exploiter les files SMTP

Le Planificateur utilise le lanceur posé avec le même JSON et la même base que l’API.
Les tâches `notifications` et `password-resets` exécutent respectivement
`send_pending_notifications` et `send_password_reset_emails` en une passe.
La tâche `due` appelle `send_due_evaluation_notifications` pour produire les intentions d’échéance.
Garder un seul mode de lancement par tâche et respecter les déclencheurs Windows du plan.
Une passe avec code 0 atteste la fin de la commande. Vérifier séparément les remises dans les files.

Si la file vieillit ou si `failed` ou `unknown` apparaît, vérifier relais, TLS, authentification
et expéditeur avec l’exploitant SMTP. Laisser les reprises temporaires prévues agir. Après
un échec permanent, corriger la cause avant l’action administrative applicable. Pour une
remise incertaine, rapprocher la référence avec le relais. Acceptation confirmée → consigner par
l’action prévue, sans renvoi. Absence d’acceptation vérifiée → utiliser l’action de reprise autorisée
si elle s’applique à cette file. Preuve indécidable → maintenir l’incertitude. Pour la récupération,
respecter l’expiration et les règles propres à sa file.
[Commandes et conduites O04](operations-lifecycle.md#o04--smtp-et-échéances) ·
[Contrat et essais SMTP MEP-004](../architecture/email-notifications.md) ·
[Refus des reprises protégées](../architecture/email-notifications-c05.md#qualification-fonctionnelle).

## Purger les journaux techniques et sauvegarder SQLite

Utiliser `$runtimePython`, `$backend`, `$dependencies` et les deux variables d’environnement du
[bloc de gestion Django MEP-028](installation-guide.md#5-collecter-les-statiques-et-ouvrir-https-pour-la-vérification)
pour la release en service. Les commandes ci-dessous simulent la purge et déclenchent O07
indépendamment. Pour vérifier le lot, renseigner `$bundle` avec son chemin absolu et
`$backupManifestSha256` avec l’ancre protégée relevée à la capture.

```powershell
& $runtimePython -I -S -B -c 'import sys; sys.path[:0] = sys.argv[1:3]; from django.core.management import execute_from_command_line; execute_from_command_line([sys.argv[0], *sys.argv[3:]])' $backend $dependencies purge_journals

$entry = "import runpy,sys; sys.path[:0]=sys.argv[1:3]; del sys.argv[1:3]; runpy.run_module('tools.sqlite_backup',run_name='__main__')"
& $runtimePython -I -S -B -c $entry $backend $dependencies create --config $configuration --private-storage-confirmed --inventory-confirmed
& $runtimePython -I -S -B -c $entry $backend $dependencies verify $bundle --private-storage-confirmed --expected-manifest-sha256 $backupManifestSha256
```

Fournir chaque fichier persistant externe à O07 avec `--required-file` et son chemin absolu.
Pour une purge destructive ou la reprise d’un reçu, appliquer les prérequis et les arguments
de MEP-020 dans la même commande Django.

| Geste | Prérequis, résultat et refus |
| --- | --- |
| Simuler puis purger | Appliquer les migrations, vérifier la durée technique approuvée dans la configuration et disposer d’une sauvegarde cohérente avec preuve de restauration applicable. La simulation crée un reçu et laisse `deleted=0`. L’exécution exige `--execute --authorization` avec une décision réelle. Vérifier code 0 et `completed`. `limit_reached` peut laisser des candidats. Avec `keep`, gel de preuves, politique changée ou intégrité en échec, suspendre. Après interruption, examiner le reçu et reprendre avec `--resume UUID` selon la procédure, en conservant `--execute` pour un reçu destructif. [Commande et reprise MEP-020](journal-purge.md#simuler-et-exécuter) · [Preuves](journal-purge-validation.md). |
| Capturer et vérifier | Appeler `tools.sqlite_backup` avec le backend de confiance et les wheels posées (chargement isolé `-I -S -B` selon le modèle MEP-027). Utiliser `create --config` avec confirmations de stockage privé et d’inventaire, puis `verify` avec `--expected-manifest-sha256` ancré à la capture. Préparer `paths.backups` et figer version, configuration et producteurs de fichiers externes. SQLite peut continuer à écrire. Attendre code 0, UUID et empreinte. Conserver lot privé et ancre séparée, puis vérifier de nouveau après transfert. En cas d’espace insuffisant, d’empreinte divergente ou de copie interrompue, isoler l’incomplet et conserver les lots valides. [Arguments O07 MEP-064](sqlite-backup.md#exécuter-o07) · [Preuves](sqlite-backup-validation.md) · [Modèle de chargement](sqlite-restore.md#restaurer-la-base). |

## Mettre à jour, restaurer ou revenir au couple précédent

| Situation | Procédure et résultat attendu | Refus et reprise |
| --- | --- | --- |
| Avancer vers une version autorisée (O06) | Authentifier le package d’arrivée et le couple exact, filtrer l’accès, suspendre la purge et inventorier les fichiers externes. Exécuter `Invoke-AssessTool upgrade` avec les ancres de départ et d’arrivée, le contrôle et les confirmations documentées. Attendre `updated`, code 0, sondes et observations O03. Conserver l’ancienne release, le lot O07 et l’empreinte de la trace finale. [Commande MEP-026](installation-upgrade.md#exécuter-la-mise-à-jour) · [Preuves](installation-upgrade.md#qualification-indépendante). | Avant arrêt, vérifier les ancres et les prérequis. Après arrêt, conserver filtrage, marqueur et preuves. Si la migration a commencé, identifier le couple effectif avec l’autorité avant d’agir. Une trace inachevée relève d’O06. |
| Restaurer un point choisi (O08) | Faire autoriser le point et les effets postérieurs absents. Poser sur un clone isolé la version compatible, avec chemins propres, secrets valides, fichiers externes et destination SQLite neuve sans bootstrap. Choisir la commande historique pour des chemins disjoints ou le [parcours O08 R1 avec runtime partagé](sqlite-restore-shared-runtime.md) sur le même hôte. Démarrer et observer avec `--services-only`. Attendre `running-with-workers-suspended` et contrôler données, fichiers et trois tâches suspendues. [Commande MEP-027](sqlite-restore.md#restaurer-la-base). | Empreinte, schéma, destination occupée ou isolation refusés → garder le clone isolé et préserver son état. Corriger la cause, contrôler la destination et choisir un chemin neuf si nécessaire. |
| Revenir après une mise à jour achevée | Ancrer la trace O06 et son lot O07. Préparer un clone distinct à partir de la release précédente conservée, avec ses octets et reçu d’origine, le même Python privé et une autorisation de reprise. Exécuter `Invoke-AssessTool rollback` avec les deux contrôles, le point et les empreintes. Attendre `recovered-services-only`, code 0. La source mise à jour reste conservée et arrêtée. Contrôler le point métier et les effets externes. [Commande MEP-065](installation-rollback.md#exécuter-le-retour). | Si trace, point ou octets divergent, contrôler les ancres et la release conservée. Si drainage ou démarrage échoue, lire la phase et le nettoyage, vérifier les deux instances et terminer l’arrêt selon O02. Conserver les marqueurs et les preuves pour l’intervention autorisée. |

Avant toute bascule ou remise en service des tâches après O08, comparer commits et effets externes
présents, absents et incertains avec la décision et avec les acceptations SMTP. Garder l’accès
filtré et les tâches suspendues jusqu’au rapprochement et à une décision explicite.
[Continuité O07/O08](operations-continuity.md).

## Traiter un incident et interpréter les seuils

L’exploitant consigne la référence, l’instance et le couple réel, l’UTC de début, la phase, les
états/codes et le dernier contrôle réussi. Il filtre l’accès ou suspend le traitement affecté selon
O02/O03, garde les journaux et artefacts privés sous ACL, puis transmet au responsable concerné
(OS/PKI, relais SMTP, installateur, autorité métier). Le suivi expurgé exclut secrets, données
personnelles, corps HTTP/SMTP et liens de récupération. Consigner décision, contrôles de reprise,
durée écoulée et écart de données. [Rôles et trace MEP-022](operations.md#rôles-opératoires).

- **Bornes techniques.** MEP-063 attend 120 s par défaut pour chaque attente du contrôleur.
  Le Planificateur accepte un intervalle de remise de 60 s à 31 jours. Pour les notifications
  MEP-004, cinq tentatives maximum et bascule des `sending` interrompus vers `unknown` après cinq
  minutes. MEP-020 borne par défaut un reçu à 1 000 candidats et une invocation à dix lots
  de 100 lignes maximum par transaction. Ces valeurs pilotent les outils.
- **Référence de banc.** Échéances à 02:00 America/Toronto sur le profil, observation d’une minute
  dans O03, durées et points récupérés mesurés sur les bancs [MEP-027](sqlite-restore.md#qualification-indépendante-sur-banc-windows) et
  [MEP-065](installation-rollback.md#qualification-indépendante-du-10-décembre-2026). Mesurer la durée
  entre incident et dernier contrôle réussi, puis le point récupéré par les commits relus. Consigner
  l’UTC, la fenêtre de capture et l’incertitude des sondes. [Mesures O08](operations-continuity.md#mesures-et-bornes).
- **Décisions MESS.** C11 laisse à l’approbation du site les objectifs de disponibilité, de charge,
  de capacité, d’alerte, de conservation, de fréquence de sauvegarde, de perte admissible (RPO),
  de durée de reprise (RTO) et les responsabilités nominatives. I01/I03 et les recettes finales
  gardent leurs preuves propres. [Objectifs C11](installation-prerequisites.md#objectifs-dexploitation--c11).

## Clôture fonctionnelle approuvée le 2026-12-11

Clôture de MEP-066 approuvée sans dérogation au titre de F16. Le
[registre canonique E04](../backlog/tracking/mess-e04.md) consigne la réalisation au 2026-12-11.
La décision porte sur le guide publié au SHA `00894a62928b031b70b20c44aae4b5c1f324918a`,
avec les preuves opérationnelles référencées ci-dessus et le
[Quality gate réussi pour ce SHA](https://github.com/GaranceRichard/assess-teams/actions/runs/48780401645).

L’admission du runtime (I01), la qualification sur cible (I03), les
[recettes finales F18 à F20](../backlog/source/mess/e04-recette.md) et les
[décisions contractuelles C11](installation-prerequisites.md#objectifs-dexploitation--c11) restent ouvertes.
