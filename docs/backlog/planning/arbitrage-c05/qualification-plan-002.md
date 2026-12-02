# PLAN-002 — Qualification et clôture

Base `eaeb198ba966724d675f5d94bacda16c96332bb7`. Backlog approuvé `3d58a766ae4636be48aa3f5858d37de7307ee1f3`.
[Critères canoniques](../../source/03d-planification-c05.md#plan-002--protéger-les-échéances-des-équipes-archivées) · [Préparation](../../../architecture/evaluations-api.md#préparation-du-changement--plan-002).

## Chemins de génération

| Entrée | Point de contrôle |
| --- | --- |
| Commande périodique `send_due_evaluation_notifications` puis `deliver_due_schedules` | Présélection des échéances dues des équipes actives, suivie d’un contrôle dans chaque transaction. |
| `deliver_due_schedule`, y compris un plan déjà chargé | Mise à jour technique conditionnelle qui acquiert le verrou SQLite et vérifie l’état courant de l’équipe avant de relire le plan. Si aucune ligne n’est admissible, retour sans effet métier. |
| `notify_schedule_created` après POST ou PUT | Même garde avant la branche d’échéance immédiate ou la confirmation d’une planification future. |
| `ensure_expected_evaluation` appelé par le sérialiseur ou l’échéance | Vérifie l’équipe persistée et son rattachement au plan avant toute création ou actualisation d’une attente. Le POST et le PUT possèdent déjà le verrou d’écriture quand ils appellent ce service. |

## Critères et contre-épreuves

| Critère | Preuve locale |
| --- | --- |
| CA01 · S05/S06 | Équipes déjà archivées avec les quatre cadences et dates échues, du jour, futures et nulles. Deux passages jusqu’à la date future. Les lignes du planning, des passations, des intentions et du Journal sont comparées avant/après. |
| CA02 | Le DELETE canonique retourne `204`. Les plans restent présents et le worker indique zéro plan traité. |
| CA03 | Appel après écriture pour chaque catégorie de date, appel direct avec instance périmée, et génération directe d’attente refusés. |
| CA04 · S10 | Passages mixtes répétés, avec contrôle actif pour chaque cadence. Une occurrence et une intention actives. Les plans archivés gèlent. Aucun rattachement retiré n’est rétabli, même en présence d’un modèle archivé et d’un ancien assigné. |
| CA05 · S05/S06 | Ponctuels terminés et inachevés conservés. Mensuel et trimestriel ancrés au 31 avec plusieurs cycles manqués. Les snapshots contrôlent aussi les états et le maintien des prochaines échéances nulles. |
| CA06 · S13 | Processus Django distincts sur fichier SQLite, DELETE HTTP avec session et CSRF. Archive prioritaire avec reprise après `SQLITE_BUSY`, puis zéro effet. Échéance prioritaire avec attente, date résultante et intention en file conservées. Une trace d’archivage dans chaque ordre. Les deux cas passent en développement et en production. |
| CA07 · S13 | Injection après les écritures d’attente, d’intention et de date. L’exception annule les trois, préserve les logs et laisse la sortie de succès de la commande vide. Les refus d’éligibilité conservent aussi le Journal. |
| CA08 | Régressions PLAN-001, TEAM-005 et PASS-001. Après le DELETE et les passages du worker, une passation commencée reprend sa note déjà saisie et se complète manuellement. |

Les [tests de génération et rollback](../../../../backend/tests/test_archived_schedule_generation.py) et les
[tests multiprocessus](../../../../backend/tests/test_sqlite_contention_operational.py) utilisent des données
fictives sur SQLite isolé, avec transport simulé et file contrôlée.

- Contre-épreuve sur la base applicative sans correctif. Treize cas échouent, dont la campagne mixte avec huit échéances archivées traitées, la confirmation future indue et l’archive prioritaire suivie d’une génération dans les deux configurations. Les deux cas où le worker précède l’archive et le rollback avant commit réussissent déjà.
- Après correctif. La campagne ciblée réussit 101 tests et couvre également deux workers concurrents sur la même échéance, les refus, les notifications, le DELETE, la gestion des plans et la poursuite manuelle des passations.

## Revue documentaire et limites

La préparation dans le document propriétaire a précédé les modifications des tests et du service.
Le README expose déjà les capacités produit concernées. Le correctif préserve les contrats HTTP,
OpenAPI et le modèle Django. Son plan d’impact sélectionne la documentation et le backend complet
avec les essais multiprocessus. La qualification MESS relève de son propre jalon.

La couverture de S05, S06 et S10 s’arrête au comportement pendant l’archive. TEAM-007 devra établir
le blocage durable des plans préexistants dans la même transaction que la réactivation. Les mêmes
chemins de génération devront alors intégrer ce blocage et maintenir les dates et les occurrences.
Dans S13, la remise d’intentions déjà persistées appartient à NOTIF-002. En cas de contention prolongée,
le traitement reprend selon la politique SQLite existante et signale l’échec si le budget est épuisé.

## Clôture fonctionnelle approuvée le 2026-12-02

Le responsable produit approuve définitivement PLAN-002 avec le verdict A. Le [registre canonique](../../tracking/pbis.md)
porte le statut **Réalisé** au **2026-12-02**. L’audit indépendant confirme la conformité aux critères canoniques
et les preuves de concurrence transactionnelle, de rollback et de non-régression. Cette clôture couvre le PBI
de protection des archives. Le calcul piloté par finalisation de FEAT-018 reste hors de ce périmètre.

| Contrôle du SHA `6b4bd3e11fdbedd9d120a082a7e8022ed3e2bd11` publié sur `main` | Résultat |
| --- | --- |
| Pré-push Windows | Documentation, Ruff, formatage et migrations conformes. 1 857 tests réussis, un cas POSIX ignoré sous Windows et 97,42 % de couverture. |
| [CI indépendante 46891516872](https://github.com/GaranceRichard/assess-teams/actions/runs/46891516872) | Plan d’impact, dépôt, statiques, dix partitions et gate d’agrégation réussis. 1 858 tests backend et 97,39 % de couverture. Frontend et E2E hors sélection. |

### Traçabilité de Retry-After

Sous charge parallèle sur Windows, les quatre variantes `active`, `inactive`, `pending` et `absent`
de `test_failures_do_not_reveal_account_existence` ont observé un en-tête `Retry-After` de 58 secondes,
pour les valeurs attendues de 59 ou 60 secondes. Les quatre assertions ont réussi lors de la relance
locale en série, du pré-push et de la CI distante, avec les mêmes seuils et assertions.
[Test d’authentification](../../../../backend/tests/test_login_limits.py).

La [qualification conjointe I1 est acquise](qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). TEAM-007 reste soumis à un mandat distinct.
PLAN-003 dépend du blocage durable de TEAM-007 et reste requis au jalon de mise à disposition.
[Découpage C05](decoupage.md#dépendances-et-jalons).
