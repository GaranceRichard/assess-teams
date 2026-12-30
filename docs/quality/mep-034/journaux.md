# MEP-034 — Journaux, rétention et reprise de purge

[Matrice 13](matrice.md#smtp-et-journaux) · [Contrat des journaux](../../architecture/journals-api.md) · [MEP-042](../../operations/configuration/journal-retention.md) · [MEP-020](../../operations/journal-purge.md).

Les [cartes L1–L3 du lot 7](../autonomie-mess/lot-7/purge.md) complètent ces gestes par les oracles G-J, le signal entre lots, le verrou borné et les défauts isolés.

## Contrôler la séparation et la confidentialité

1. Avec G-J, créer une équipe fictive puis tenter le doublon. Noter code 201/400 et `X-Correlation-ID` de chaque action. Rapprocher l’activité légitime (unicité, acteur, organisation, action, snapshot) et le Log HTTP de succès. Le refus laisse l’équipe et le Journal inchangés et ajoute seulement le Log technique du refus. Contrôler méthode, statut, source, niveau contrôlé, absence de corps ou credentials. Les GET de comparaison peuvent ajouter leurs propres Logs après la lecture.
2. Avec le [client de recette](transport.md#tec-04--client-https-natif-et-refus-csrf), appeler `GET /api/admin/activity-journal/?organization_id={id}&page=1` et `GET /api/admin/logs/?organization={id}&method=POST&status_code=400&page=1`. Utiliser `from` et `to` ISO UTC pour la fenêtre, observer les bornes inclusives de la lecture et le refus 400 pour plage inversée. Comparer Admin Alpha, Beta et Superadmin. Les Logs globaux et sans FK vivante sont réservés au Superadmin. Ni recherche ni page ne révèle Alpha à Beta. Les requêtes directes Coach et Viewer donnent 403. Effectuer un contrôle de page invalide selon le contrat. Pour le témoin ORG-004, habiliter le Superadmin à supprimer sur un clone une organisation fictive sans dépendances bloquantes. Rechercher ensuite par `organization_origin_id` dans les deux journaux. Corréler origine et nom conservés avec FK détachée. Si la suppression est refusée par le contrat d’organisation, conserver le refus et utiliser la pièce de fixture approuvée pour la consultation d’un historique détaché. Aucun changement du contrat de suppression.
3. Consigner les sources distinctes (SQLite, frontal, OS, services, relais et sauvegardes), leurs accès et leur politique approuvée. La commande de purge concerne uniquement la table LogEntry de l’instance, incluant lignes globales et détachées. Les autres preuves ont leur propre conservation.

## Constituer et remettre le lot historique G-J

Les écrans et les API permettent le G-J courant. Les timestamps historiques exacts de purge et les défauts d’intégrité exigent des copies préparées hors ligne avant le transfert. Valider avec produit et exploitation ce lot minimal d’entrées, sur le schéma et la release exacts du candidat.

| Entrée privée du lot | Contenu et admission |
| --- | --- |
| G-J courant | Créer depuis P0, sauvegarder selon [O07 MEP-064](../../operations/sqlite-backup.md#exécuter-o07). Vérifier lot, SHA-256 et compatibilité de destination. Reprendre les reçus du guide et restaurer par [MEP-027](../../operations/sqlite-restore.md#restaurer-la-base) vers un nouveau chemin du clone. |
| G-J historique sain | Reprise de données fictives seulement, par le moyen de préparation privé approuvé et livré avec cette décision. Inventorier les cas global, Alpha, Beta et détaché. Fournir plusieurs Logs avant borne, d’autres après, une activité ancienne, relations, snapshots et files. Inclure assez de candidats pour faire plusieurs lots et un reliquat. Préserver les dates et l’heure de l’hôte. Vérifier intégrité, migration et associations avant mise en lot O07. |
| G-J à borne exacte | Remettre un lot avec reçu `paused` obtenu de la commande MEP-020 sur ce banc, échéance UTC et `upper_pk` stables. Inventorier les témoins juste avant, égaux à, et juste après `cutoff` dans la fenêtre. Inclure un témoin d’ID postérieur à `upper_pk` avec date ancienne pour isoler la condition ID. La préparation amont doit montrer l’origine de ces lignes et l’état du véritable reçu. L’autorisation réelle portée par ce reçu doit couvrir la reprise sur le clone destinataire. Garder le reçu intact. La nouvelle exécution recalcule son horloge et ne peut reproduire exactement la borne d’une simulation. Tester l’égalité exacte par reprise du reçu de cette fixture. Comparer les IDs par rapport au reçu de chaque exécution. Aucune retouche des dates sur cible. |
| Copies jetables pour l’intégrité | Pour le refus d’entrée, copie fictive en défaut connu avec oracle attendu. Pour le refus du contrôle final, fournir un mode de déclenchement maîtrisé à la frontière du dernier lot et la carte de constat (état déjà commité, lot final annulé). Les copies négatives ne sont jamais promues comme lot MEP-064/027 valide. Consigner leur transport séparé, leur provenance et leur attestation d’isolement avant l’essai. |
| Contrôle de pause, reprise et contention | Exploitation confirme la méthode d’interruption contrôlée entre lots, le lancement de deux reprises du même reçu et un verrou temporaire sans écriture de données. Le budget de lots publié offre une pause déterministe indépendante du contrôle de signal. Prévoir une autorisation distincte pour chaque manipulation et une limite de durée avec libération garantie. |

La remise hors ligne inclut manifeste indépendant et ancré, identifiant de clone réservé, compatibilité candidat/schéma, inventaire UTC/IDs, décision de conservation, procédure de provisionnement et oracles prêts à lire. Séparer données de preuve et stockage du lot. Aucun seed développeur ni SQL de modification sur la cible. En l’absence de lot ou de carte, consigner les variantes concernées comme bloquées à l’ouverture. La préparation des moyens relève de la [décision produit](protocole.md#moyens-et-décision-produit).

### Inventaire en lecture seule

Sur clone sain sous l’identité habilitée, vérifier sous P0 que le fichier SQLite configuré existe déjà avec `Test-Path -LiteralPath $cloneDatabase -PathType Leaf` après avoir saisi dans `$cloneDatabase` son chemin absolu approuvé. Si le contrôle échoue, arrêter avant d’ouvrir Django. Reprendre `Invoke-RecetteDjango` de [TEC-05](transport.md#tec-05--acl-et-démarrage-des-consommateurs). Arrêter les producteurs avant comparaison. Utiliser Console/Django pour éviter les Logs supplémentaires des lectures HTTP pendant la purge. Le bloc ne sort ni contenu de Log ni valeur d’autorisation. Le clone doit être attesté fictif avant emploi. Pour un grand relevé, ne conserver que les IDs et bornes nécessaires.

```powershell
$inventory = @'
import json
from datetime import datetime
from django.db import connection
from journals.models import ActivityEntry, LogEntry
from journals.purge_models import JournalPurgeRun

with connection.cursor() as cursor:
    cursor.execute('PRAGMA quick_check(1)')
    healthy = cursor.fetchone() == ('ok',)
    cursor.execute('PRAGMA foreign_key_check')
    fk_ok = cursor.fetchone() is None

entry_fields = ('id', 'created_at', 'organization_id', 'organization_origin_id')
receipt_fields = ('id', 'reference_at', 'cutoff', 'retention_days', 'upper_pk',
                  'max_rows', 'batch_size', 'cursor', 'matched_count', 'deleted_count', 'batches',
                  'simulation', 'status', 'outcome')
print(json.dumps({
    'quick_check_ok': healthy, 'foreign_keys_ok': fk_ok,
    'logs': list(LogEntry.objects.order_by('id').values(*entry_fields)),
    'activity': list(ActivityEntry.objects.order_by('id').values(*entry_fields, 'action')),
    'receipts': list(JournalPurgeRun.objects.order_by('created_at').values(*receipt_fields)),
}, default=lambda v: v.isoformat(timespec='microseconds') if isinstance(v, datetime) else str(v)))
'@
Invoke-RecetteDjango shell --command $inventory
$LASTEXITCODE
```

Compléter par les projections avant/après G-S/G-N des [fiches accès](acces.md) et [SMTP](smtp.md). Les dates retournées en UTC et les bornes du reçu font foi. Examiner ID, origine, FK, action et valeurs métier/snapshots séparément. Pour une copie en défaut qui ne peut être lue par Django, utiliser l’inventaire initial authentifié et le refus expurgé. Déclarer toute limite de preuve.

## Procéder aux refus, à la simulation et à la reprise

Les consommateurs utilisent tous le fichier JSON v1 privé. `journals.activity` vaut `keep`. La durée finie `journals.technical` et la référence d’autorisation proviennent de la décision réelle du banc. Confirmer sauvegarde et restauration applicables avant toute exécution destructive. À chaque invocation, relever `$LASTEXITCODE`, les JSON expurgés et l’état du reçu avant/après. Utiliser code et diagnostic ensemble.

```powershell
# Sous keep, simulation refusée. Puis passer à la durée finie approuvée sur clone.
Invoke-RecetteDjango purge_journals
$LASTEXITCODE
# Refus d’un autre périmètre.
Invoke-RecetteDjango purge_journals --scope activity
$LASTEXITCODE
# Refus destructif sans référence.
Invoke-RecetteDjango purge_journals --execute
$LASTEXITCODE
# Simulation, sous durée finie approuvée, sans argument d’exécution.
Invoke-RecetteDjango purge_journals
$LASTEXITCODE
```

Attendre respectivement `retention_keep`, `scope_forbidden`, `authorization_required` non nuls, puis simulation terminée avec `deleted=0`. Vérifier avant/après l’absence de suppression et distinguer le reçu ajouté par simulation. Présenter le résultat à l’autorité, puis exécuter uniquement sur le clone et avec les plafonds approuvés. La taille du lot et le plafond doivent laisser des candidats après un lot pour le cas de pause par budget.

```powershell
$auth = Read-Host 'Référence approuvée pour ce clone'
$maxRows = Read-Host 'Plafond total approuvé'
$batchSize = Read-Host 'Taille de lot approuvée'
Invoke-RecetteDjango purge_journals --execute --authorization $auth --max-rows $maxRows --batch-size $batchSize --max-batches 1
$LASTEXITCODE

$receipt = Read-Host 'UUID du reçu destructif suspendu'
$budget = Read-Host 'Budget de lots de reprise approuvé'
Invoke-RecetteDjango purge_journals --execute --resume $receipt --max-batches $budget
$LASTEXITCODE
```

1. Sur pause par budget, attendre `batch_budget_reached` non nul avec reçu `paused`, puis reprendre ce même UUID. Pour une simulation suspendue par budget, reprendre sans `--execute`. En reprise, la durée, la taille et le plafond sont figés. Reprendre sans repasser les options initiales. Dans les deux modes, code 0 exige `completed`, avec `limit_reached` ou `window_exhausted` distingués. La réplication d’une reprise terminée, sur politique inchangée, ne double rien.
2. Avec un reçu suspendu sur copies séparées, tester modification de la durée, puis retour à `keep`, puis restaurer la durée initiale. Chacune des deux reprises hors politique est non nulle, sans nouveau lot. Sur une copie autorisée, reprendre le reçu G-J à borne exacte et vérifier que seules les entrées dont l’ID appartient à la fenêtre et dont la date est strictement antérieure sont supprimées. Les égaux, postérieurs et IDs nouveaux sont intacts. Comparer activités, références, snapshots, files, reçus et traces hors SQLite.
3. Exercer l’arrêt contrôlé prévu et le verrou en appliquant les cartes retenues. Utiliser Ctrl+C sur la console de la seule commande de test quand le point entre lots est attesté. Identifier le reçu, vérifier le processus terminé et relire SQLite. Pour concurrence, ouvrir deux consoles du clone et lancer la même reprise avec le même UUID, en fenêtre contrôlée. Observer sérialisation ou contention explicite. Agréger les deltas à partir du reçu en base. Pour défaut d’intégrité, attendre code non nul et diagnostic sûr. Au contrôle final, vérifier l’annulation du dernier lot et les preuves des lots précédents. Une interruption sans preuve du point ou un signal reçu après la fin ne démontre pas la variante. La base fait foi face à une sortie potentiellement antérieure au commit.

Pour R0, désactiver la tâche de purge de test, retirer le verrou et les points d’interruption, vérifier aucun worker résiduel, décider avec l’autorité du sort du reçu `paused`. Rétablir `keep` si gel de preuve. Isoler les copies d’intégrité et récupérer un clone sain avec le lot vérifié. Vérifier intégrité, santé, état métier, files et politiques. Garder les reçus et les traces expurgées, même après refus ou interruption.
