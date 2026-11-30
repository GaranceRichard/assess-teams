# MEP-012 — Décision C06 et clôture fonctionnelle

Le **responsable produit** approuve intégralement **C06 le 2026-11-30** et applique à MEP-012
les critères révisés de protection de `main` et de publication directe adoptés le 2026-10-21.
MEP-012 est **Réalisé le 2026-11-30**, avec **G05 non vérifié et accepté comme non bloquant**.
Le responsable produit autorise la mise en cohérence, la qualification documentaire et sa publication canonique.

La [source F04](../../backlog/source/mess/f04.md) porte les critères applicables et le
[registre E01](../../backlog/tracking/mess-e01.md) porte le statut et la date.

## Fondement et portée de la décision

La [proposition C06](proposition-c06.md) et sa [matrice de réconciliation](reconciliation.md)
sont publiées dans `b5845143a1f61d70d19d8b157536330985aca1e3`. La revue CA01–CA09 du 30 novembre
sur `b099b181035c3957c32b01f4fc047ce8b44adc2e` conclut au verdict A : dossier suffisant pour l’arbitrage.

| Critère révisé | Justification et preuve |
| --- | --- |
| Intégrité de `main` | Ruleset actif `25544011` ciblant `refs/heads/main`, avec `deletion`, `non_fast_forward` et liste de bypass vide. La preuve de configuration date du 21 octobre. Les [refus historiques](../mep-043/server-refusals.md) portent sur des branches jetables. [Configuration publiée](../mep-043/delivery.md#ruleset-conservé-sur-main) |
| Publication directe | `npm run publish` depuis une branche et un worktree dédiés, pré-push proportionné bloquant, push vers `main`, synchronisation sûre du checkout principal et succès de la CI indépendante du SHA exact publié. Les preuves portent sur `7c00603ec67419f0b4aafd7142fc714e46e3b8bc`. [Livraison et refus de MEP-043](../mep-043/delivery.md) · [CI 39601964143](https://github.com/GaranceRichard/assess-teams/actions/runs/39601964143) |
| Qualification proportionnée | `Required impact gate` agrège les contrôles du plan et accepte les skips prévus. `Full quality gate` reste associé à la qualification exhaustive et MESS. Le circuit direct approuvé écarte l’exigence historique de check distant obligatoire avant intégration ainsi que l’obligation de PR ou de merge queue. [Politique CI](../ci.md) |
| Réserve G05 | Les collectes des 20 et 21 octobre ont reçu HTTP 403. L’inventaire Apps et credentials reste non vérifié. La décision MEP-043 accepte cette réserve comme non bloquante et C06 la conserve. [Collecte historique](remote-evidence.md) · [Données du 21 octobre](../mep-043/delivery.md#inventaire-g05-toujours-incomplet) · [Décision MEP-043](../mep-043/closure.md) |

Le pré-push repose sur la coopération du client. Le propriétaire conserve ses pouvoirs de
reconfiguration. Une CI rouge après intégration fait échouer la livraison et exige un nouveau
commit correctif par le circuit canonique, sans réécriture distante.

## Historique et résolution de la divergence

L’[audit du 20 octobre](README.md) et son verdict de non-conformité restent intacts.
G01–G04 restent des écarts historiques et G05 reste non vérifié. L’obligation initiale d’un
`Full quality gate` distant avant intégration était insatisfaite à l’audit et a été révisée.

La [clôture de MEP-043](../mep-043/closure.md) indiquait que MEP-012 « reste clôturée » alors
que son registre affichait Bloqué / N/A. La [contradiction C06](../../backlog/planning/audit-20261027/contradictions.md)
est résolue par la décision du 30 novembre, qui fixe le verdict fonctionnel et la date canonique.
MEP-043 conserve sa réalisation au 2026-10-21 et sa dépendance canonique à MEP-012.

## Effets et qualification documentaire

La synthèse et les vues dérivent du registre canonique. La clôture porte FEAT-052 à 2/2 et EPIC-011
à 12/12 de leurs PBI raffinés. F04 reste dans le périmètre du [jalon GO/NO-GO](../../backlog/tracking/mess-jalon.md).
I01 et I03 restent ouvertes. Le GO, la qualification exhaustive du candidat et la qualification du site
restent des décisions fondées sur leurs propres preuves.

Revue applicable : décision, source F04, registre, vues et plans comparés, avec les protections,
l’outillage et les preuves historiques préservés. La charte, la DoD et la politique documentaire
encadrent le lot. Le README produit est sans impact. Le lot ne touche ni composant, ni intégration,
ni parcours utilisateur. Les tests applicatifs, la couverture, les migrations et OpenAPI sont hors
périmètre. La livraison requiert les contrôles documentaires locaux, le pré-push bloquant, la CI
indépendante du SHA exact et la synchronisation sûre du checkout principal.
