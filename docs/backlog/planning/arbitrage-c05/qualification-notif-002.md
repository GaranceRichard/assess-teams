# NOTIF-002 — Qualification et clôture

[Décision C05](../../source/00-arbitrage-c05-reactivation-equipes.md) · [Contrat de remise](../../../architecture/email-notifications-c05.md) · [Qualification de PLAN-002](qualification-plan-002.md)

## Préparation du changement — pérennisation des preuves I1

- Périmètre : transposer en tests pytest versionnés les six scénarios conjoints déjà éprouvés avec les deux protections d’I1.
- Objectif : rendre reproductibles les preuves CA11 à CA13 sur le schéma et les chemins réels, sans toucher à la logique applicative.
- Effets attendus : la suite backend vérifie génération, archive, reprise manuelle, non-rejeu et issue SMTP, avec une base jetable par cas.
- Risques : supprimer une synchronisation utile, masquer un verrouillage SQLite, ou utiliser une base ou un relais SMTP externes.
- Vérification : exécuter les six cas ciblés, la suite des protections et la sélection bloquante du pré-push sur le diff effectif.
- Fichier : `backend/tests/test_c05_joint.py`
- Fichier : `backend/tests/c05_joint_fixtures.py`
- Fichier : `backend/tests/c05_joint_mixed.py`
- Fichier : `backend/tests/c05_joint_races.py`

Les dépendances directes des essais sont les services de Planification et Notifications, Django/ORM, le DELETE TEAM-005,
l’API PASS-001 et le transport SMTP. Les profils SQLite et les vérifications multiprocessus existants complètent les cas conjoints.
La sélection renforcée backend couvre ces intégrations et les contrats HTTP existants. Le frontend et les parcours Playwright
restent attestés par la livraison applicative de référence. Cette clôture ajoute des tests backend et des preuves documentaires.

## Qualification applicative d’I1

PLAN-002 a été publié à `6b4bd3e11fdbedd9d120a082a7e8022ed3e2bd11` avant l’intégration de NOTIF-002.
Sa [CI de publication 46891516872](https://github.com/GaranceRichard/assess-teams/actions/runs/46891516872) a conclu au succès.
Le candidat NOTIF-002 `fc5e54a81de14a6c4055729d25f6b79532fdfa26` présentait encore trois échecs de génération sur six
témoins conjoints en l’absence de PLAN-002. Les six témoins ont réussi sur `7b405640227d8e0011cc977d1eb9dd072d45e02b`
après intégration, puis sur le SHA publié `ed41c4d3500abca4046f2acfc1b0498ebd731262`.
Le [parent `afca8fd`](https://github.com/GaranceRichard/assess-teams/commit/afca8fdbc719f2b8d3b9224a667a35fb9b5ec875)
incorpore la clôture documentaire de PLAN-002. Les deux resynchronisations ont conservé le diff approuvé.

| Critère | Témoins | Résultat |
| --- | --- | --- |
| CA11 | `mixed`, `archive_first` | L’archive effective empêche de nouvelles occurrences et intentions. Les lignes antérieures sont identiques après les passages, les reprises opérateur et la réémission d’une clé annulée. |
| CA12 | `archive_first`, `generation_first`, `rollback`, `accepted`, `uncertain` | L’archive prioritaire bloque l’échéance et la soumission. La génération prioritaire conserve une occurrence et sa nouvelle intention bloquée après l’archive. Le rollback annule les écritures du générateur. Après soumission, l’acceptation connue devient `sent`, la perte d’acquittement `unknown`. Aucun doublon n’est reçu. |
| CA13 | `mixed` | Passages successifs puis concurrents sur équipes mixtes, une occurrence par échéance active, une remise par intention admissible. La passation manuelle de l’équipe archivée reprend avec sa note et peut être complétée. |
| CA14 | Campagne exhaustive, pré-push et [CI 46948591271](https://github.com/GaranceRichard/assess-teams/actions/runs/46948591271) | Pré-push et `Required impact gate` réussis sur le SHA publié. L’audit indépendant confirme les résultats ci-dessous. |

| Contrôle de la livraison applicative | Résultat |
| --- | --- |
| `npm run quality:full` et pré-push de `npm run publish` | Documentation, Ruff, formatage et migrations conformes. 1 881 tests backend et 97,33 % de couverture. Un test POSIX exclu sous Windows. 516 tests frontend, quatre seuils de couverture, typage et build réussis. 157 parcours applicatifs et 10 parcours de démo réussis. |
| [CI 46948591271](https://github.com/GaranceRichard/assess-teams/actions/runs/46948591271) | 1 882 tests backend sur dix partitions et couverture consolidée de 97,30 %, 516 tests frontend, 157 parcours applicatifs et 10 parcours de démo. |

## Frontière de remise

Le dernier contrôle relit la provenance, l’état archivé, la réservation et l’éligibilité du destinataire après ouverture
de la connexion, juste avant `EmailMessage.send`. Une archive déjà validée à ce contrôle interdit la nouvelle soumission.
La lecture libère la base avant le réseau. Un message déjà soumis au relais ne peut être rappelé. Le système conserve
l’acceptation connue ou le statut incertain avec son `Message-ID`. La résolution opérateur de l’incertitude suit le
[contrat SMTP](../../../architecture/email-notifications-c05.md#chemins-de-remise-et-de-reprise).

## Incidents de qualification

| Incident | Résolution et preuve |
| --- | --- |
| Veille Windows | Le test `test_abrupt_process_exit_recovers_sqlite_without_partial_business_data[development]` a dépassé son délai de 60 secondes lors d’une veille d’environ 36 minutes, attestée par les événements Windows 506/507. Les deux profils puis la suite complète ont réussi sur `fc5e54a` après relance, avec une demande de maintien actif limitée au processus de qualification. |
| Encodage Windows | Une console détachée en page de codes 850 a mal décodé les accents du diff Git. Le contrôle documentaire, les fixtures et l’exhaustif ont réussi en UTF-8 sur `7b40564`. Les règles et assertions des gates ont été conservées. |
| Délai d’attente de publication | Le push et le fast-forward de `ed41c4d` ont réussi. L’attente dans `npm run publish` a expiré pendant la remontée du résultat. `node scripts/quality/wait-ci.mjs <worktree> ed41c4d3500abca4046f2acfc1b0498ebd731262` a ensuite confirmé la CI verte du même push. |


## Reproduction versionnée

Depuis la racine du dépôt, avec les dépendances du worktree préparées :

```powershell
npm run quality:targeted -- backend tests/test_c05_joint.py tests/test_email_archive.py tests/test_email_archive_concurrency.py tests/test_archived_schedule_generation.py tests/test_team_archive.py
```

Les [six cas pytest](../../../../backend/tests/test_c05_joint.py) reprennent les témoins locaux avec une date
d’échéance fixe et une base SQLite distincte par processus. Les [cas de course](../../../../backend/tests/c05_joint_races.py)
synchronisent trois connexions indépendantes et utilisent un relais de boucle locale. Le [cas mixte](../../../../backend/tests/c05_joint_mixed.py)
exerce les deux workers et les routes manuelles existantes. Chaque cas contrôle l’intégrité et les clés étrangères.
La campagne ciblée de pérennisation a réussi **61 tests**, dont les six cas conjoints, avec Python 3.12 et Django 5.2.20.
Les statiques backend et la cohérence des migrations ont aussi réussi. Les essais utilisent des données synthétiques.


## Clôture fonctionnelle approuvée le 2026-12-02

**Verdict A définitif.** Le responsable produit valide la clôture après audit indépendant de `ed41c4d3500abca4046f2acfc1b0498ebd731262`.
Les six cas conjoints qualifiés sont versionnés à partir de `ff9b6761c34902e55f14659fe54c50e6e2785d31`,
dont le parent est le SHA applicatif publié. Le registre porte **Réalisé** au **2026-12-02**.

**L’incrément I1 de C05 est qualifié.** Le prérequis PLAN-002 et NOTIF-002 de TEAM-007 est levé.
TEAM-007 reste Ouvert / N/A et requiert un mandat distinct. Le blocage durable après réactivation lui appartient.
PLAN-003 reste requis au jalon de mise à disposition complète. [Registre](../../tracking/pbis.md) · [Découpage C05](decoupage.md).

La revue documentaire confirme que cette pérennisation touche les scénarios backend et les vues de pilotage.
Les contrats produit et OpenAPI ainsi que le contenu public du README gardent leur portée. La préparation a été
inscrite avant la transposition des témoins. La charte, la DoD, la stratégie de tests et les règles de validation
s’appliquent au diff réel du lot de clôture.
