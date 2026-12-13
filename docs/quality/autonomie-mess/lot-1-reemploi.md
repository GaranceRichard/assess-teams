# Lot 1 — Réemploi des preuves internes et conditions de recette

[Décision à prendre](lot-1.md) · [Ordres 040](lot-1-ordres.md) · [Chronologie](lot-1-capture.md)

## F6 — Ce que S10 peut reprendre

La [matrice 033, S10/R08](../mep-033/matrice.md) demande de rattacher la preuve multiprocessus.
Les [preuves ORG-004](../../backlog/planning/realisation-org-004/preuves.md) rapportent 22 cas réussis,
11 variantes dans chacune des configurations développement et production. Qualification `9d8cc6f`,
correctif CA09 `3b9e1ee`. Les trois fichiers de test ci-dessous restent identiques depuis cette
qualification. Cette comparaison ne porte pas sur toutes les entrées d’exécution du candidat.

Le [test](../../../backend/tests/test_organization_delete_concurrency.py) lance un interpréteur par cas.
L’[orchestrateur](../../../backend/tests/organization_delete_concurrency.py) crée le fichier, les données et
deux [processus](../../../backend/tests/organization_delete_process.py) indépendants. Les deux chargent
la même organisation et utilisent le même Superadmin fictif avec sessions et CSRF séparés.
Le Coach est assigné dans les données. Aucun second acteur humain distinct n’est démontré.
La première tentative d’écriture est signalée, puis son succès en transaction suspend le premier pair.
Le second annonce sa tentative avant libération du premier. Résultats puis contrôle d’intégrité, FK,
présence de l’organisation et activité de suppression sur nouvelle connexion.
Le délai local de 3 000 ms de ce banc limite toute transposition aux mesures 071.

| Opération concurrente | Opération engagée en premier | DELETE engagé en premier | Portée du réemploi |
| --- | --- | --- | --- |
| Création d’équipe | 201 puis suppression 400 | Suppression 204 puis création 404 | Deux sens du conflit métier sur organisation initialement libre. Présence du parent et nombre d’activités contrôlés. Ajouter la relecture explicite de l’équipe et de ses liens au dossier cible. |
| Intention de notification | Intention créée, suppression 400, une intention | Suppression 204, contrainte FK, aucune intention | Les codes 201/409 sont construits par le pair autour de l’ORM. Ce témoin de worker ne prouve ni retour HTTP 409 ni exécution d’une passe SMTP. |
| Planification | 201, suppression 400 | Suppression 400, planification 201 | L’équipe existe déjà. Un plan subsiste. L’ordre inverse ne démontre pas un DELETE réussi. |
| Début de passation | 200, suppression 400 | Suppression 400, démarrage 200 ou 500 | Dépendances préexistantes. Sur 500, état initial sans question vérifié avant nouvelle tentative explicite séparée. Au final run en cours et deux questions. Le 500 reste un refus. |
| Log avec contexte préchargé | Trace puis suppression 204 | Suppression 204 puis trace tardive | Les deux écritures sont compatibles. Le 201 interne désigne la création du Log. FK nulle, ID d’origine et nom conservés dans les deux sens. |
| Deux DELETE | Une variante symétrique | 204 puis 404 | Une seule suppression et une activité, aucun double effet. |

Le premier signal `written` ne prouve pas un commit. Pour équipe et intention, la combinaison de la
sérialisation sur fichier, du refus attendu et de la relecture étaye le résultat des deux ordres.
Les tests ne donnent ni instant de validation ni reçu de rollback par transaction. Un refus technique
ne tient jamais lieu de refus métier. Un Log tardif conservé n’est pas une dépendance orpheline.

**Décision produit F6.** Réemployer les 22 cas multiprocessus S10 dans leur portée démontrée.
Lors de la remise, annexer cette correspondance au [PV 033](../mep-033/pv.md),
avec références exactes du candidat, protection CA09 et migration `journals.0011` vérifiées.
Joindre les [contrôles 034](../mep-034/journaux.md) sur l’origine détachée des deux journaux et leurs
droits, puis [071](../mep-071/matrice.md) pour contention, arrêt et relecture. Le catalogue 071 ne
déclenche pas le DELETE d’organisation. Son alias DELETE utilisateur n’exerce pas S10. Si le produit
exige en plus les deux courses sur cible, un vrai worker, deux identités ou des marqueurs de validation
directs, laisser ces exigences bloquantes jusqu’à preuve dédiée. Aucune duplication systématique proposée.

## C1 et C2 — TEC-08

[Ordres et attentes](../mep-071/matrice.md) · [Banc 071](../mep-071/validation-banc.md) ·
[Qualification 010](../../operations/sqlite/contention-validation.md) · [Gardes](../../../backend/tests/test_sqlite_replay_safety.py)

| Variante | Démontrable avec l’existant | Démonstration manquante ou limite |
| --- | --- | --- |
| 08-A | Deux ouvertures et contrôles de réglages, `api_nominal` testé avec 201. | Prouver fichier commun aux services, archivage admissible `archive_nominal` 204 et effets liés. |
| 08-B | `write_short` contrôle tentative entre tenue et libération prévue à 200 ms, puis succès. | Le temps entre messages inclut l’ordonnancement. Prouver l’attente réelle sur le verrou et l’effet unique. |
| 08-C | `write_busy` tient l’écrivain jusqu’au 500, état projeté inchangé. | Rattacher diagnostic natif à la corrélation, vérifier refus sans rejeu, absence de tout effet et libération sous garde de 30 s. |
| 08-D | Lecteur maintenu et rollback de copie observés dans `commit_rollback`. | Démontrer `api_commit_rollback` sur l’action prévue, Journal écrit avant tentative et absence complète après annulation. |
| 08-E/F | Deux fonctions × lecteur/écrivain × libération/épuisement/relecture, soit 12 variantes. `password_writer_release` testé avec reprise et une acceptation. | Onze autres variantes sans démonstration du kit. Relier tentative, pause réelle, résultat et éligibilité relue. Les agrégats de file ne montrent pas le compteur de chaque récupération. |
| 08-G | Le témoin `smtp_busy` conserve une seule acceptation DATA et la réservation `sending`. | Rapprochement du relais, passage à `unknown` et décision O04 à établir séparément avec M1/M3. Aucun rejeu après acceptation. |
| 08-H | Les tests 010 isolent BUSY natif y compris étendu, LOCKED, IOERR, panne non classée, imitation textuelle, bloc englobant, autocommit désactivé, échec après commit et budget expiré. | Ce sont des gardes internes dont certaines entrées sont simulées. Joindre leur portée exacte, consigner séparément les branches vues sur cible. Aucune panne disque réelle déduite. |

Les [gardes du service](../../../backend/config/sqlite_contention.py) et le test de sécurité du rejeu sont
inchangés depuis `6ed187e`. Réemploi documentaire proposé pour 08-H, sous contrôle des entrées du
candidat. Seules les transactions admissibles entièrement annulées peuvent être reprises, au plus
trois tentatives et pauses de 50 puis 100 ms, sous fenêtre d’admission de 6 s. Un verrou long peut
épuiser le budget avant la troisième. Distinguer `exhausted` de `wait_budget_exhausted`.
La pause du [pilote](../../../scripts/recette_mep071/contention.py) sur `retry_after_rollback` consomme
aussi ce budget. Elle ne mesure pas le sommeil seul. Le marqueur de première écriture ne se réarme
pas par tentative. Vérifier indépendamment annulation, nombre, pauses, sortie et absence de réseau indu.

### Anomalie d’instrumentation TEC-08

**Écart potentiel `skipped`/`discarded` à confirmer et à traiter dans un mandat ciblé.**
Le constat repose sur la lecture du code, sans exécution. Les deux `password_*_recheck` désactivent l’utilisateur
puis attendent `skipped`. Pour une demande encore due, admissible et fraîche du compte ainsi désactivé,
[`claim_password_email`](../../../backend/identities/application/password_delivery.py) supprime la demande
et renvoie `discarded`. Le [témoin 010](../../../backend/tests/sqlite_contention_process.py) rend la demande
elle-même `failed`, ce qui explique `skipped` dans [ce cas](../../../backend/tests/sqlite_contention_worker_cases.py).
Exiger la bonne précondition, la disposition exacte et zéro remise de récupération. Distinguer l’intention
propre à la désactivation. Si l’écart est confirmé, traiter l’attendu du kit dans ce mandat, sans changer le métier.

### Preuve de la commande due

Pour l’[échéance](../../../backend/assessments/application/schedule_notifications.py), contrôler équipe,
date, destinataires, passage unique à la prochaine échéance, run et intentions. En cas de refus,
aucun callback du bloc annulé. Le [pair](../../../scripts/recette_mep071/actions.py) appelle la fonction,
intercepte BUSY et construit un statut 1. La [commande](../../../backend/assessments/management/commands/send_due_evaluation_notifications.py)
doit encore être observée sous verrou borné sur clone, avec `CommandError`, sortie non nulle, diagnostic
et arrêt sans rejeu. Le test interne substitue la fonction de passe. Réemployer le verrou prévu en L3.

## R2 — Identité du point, externes et remise

Sur chacune des trois chaînes [TEC-14/15](../mep-072/protocole.md), témoin A stable relu avant la
charge à deux clients, `o07_confirmed` et un seul déclenchement intégré. Le [lanceur](../../../scripts/recette_mep071/backup_handoff.py)
passe `--inventory-confirmed` sans aucun `--required-file`. La commande isolée du guide ne doit pas
provoquer une deuxième sauvegarde. Le [contrat O07](../../operations/sqlite-backup.md) exige la liste
réelle. Sans inventaire attesté, ou avec un externe requis aujourd’hui, bloquer la capture nominale.

Si nécessaire, faire autoriser séparément la transmission ordonnée au même `create` de chaque
[argument répétable](../../../backend/tools/sqlite_backup.py). Figer sources, producteurs, chemins
absolus protégés, ordre, tailles et SHA-256 non secrets dans une pièce privée ancrée. Comparer à la
liste transmise puis à l’[inventaire fermé](../../../backend/tools/sqlite_backup_bundle.py), y compris
après transfert et restitution aux emplacements approuvés. Tester absence, substitution, inversion,
doublon et changement pendant capture. Une liste vide exige la preuve qu’aucun externe n’est requis.

Exiger code 0, UUID et ancre indépendante du manifeste, `restore_qualified=false`, deux `verify`
de part et d’autre du transfert protégé, identité des octets et durées séparées. Créer B ensuite.
Avant O08, viser le point et les absences. Après restauration, comparer A présent, B absent, C-n,
Beta, relations, fichiers, files et acceptations du relais avec [la matrice 072](../mep-072/matrice.md).
Conserver workers suspendus, R0 et pièces privées. Le point vérifié seul ne qualifie pas la reprise.
