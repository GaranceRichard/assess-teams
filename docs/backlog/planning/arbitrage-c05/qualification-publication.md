# C05 — Qualification de la formalisation et de la publication

Décision du responsable produit du 2026-11-30. La base du dossier préparé est `3b9e1eee2e9d027d6211bc9e01c750cd9366749d`. Le candidat est le commit unique de formalisation. Lors de la publication, sa base effective est son parent après resynchronisation. Les références du commit et de la CI sont établies sur le SHA réellement poussé. [Décision](../../source/00-arbitrage-c05-reactivation-equipes.md) · [Découpage](decoupage.md).

## Matrice CA01–CA10

| Critère | Preuve dans le dossier et contrôle de livraison |
| --- | --- |
| CA01 · Décision | D1 à D9 datées, justifiées et bornées. L’annulation automatique et les modalités précises d’I3 restent réservées. [Décision](../../source/00-arbitrage-c05-reactivation-equipes.md) |
| CA02 · Registre | Six fiches canoniques avec rôle, Feature, priorité, taille, refus, Gherkin et dépendances. Les six lignes du registre portent Ouvert / N/A. [Index des fiches](fiches.md) · [Registre](../../tracking/pbis.md) |
| CA03 · Protection | PLAN-002 contrôle la génération, le calendrier et les courses avec le DELETE. NOTIF-002 qualifie la remise et le rejeu séparément sur une file déjà persistée. Les deux couvrent les archives existantes et futures et la conservation des historiques. [Planification](../../source/03d-planification-c05.md) · [Notifications](../../source/04c-notifications-c05.md) |
| CA04 · TEAM-007 | Identité, périmètre, listes, historique et refus acquis de la source. Le périmètre ajoute la confirmation, la fiche active et la persistance des protections sous concurrence. Le PBI demeure non prêt avant I1. [Critères TEAM-007](../../source/02-equipes.md#team-007--réactiver-une-équipe) · [Gherkin retenus](#gherkin-de-qualification-team-007) |
| CA05 · Même modèle | PLAN-003 ouvre le nouveau suivi dans la seule exception approuvée. Le contrôle couvre une passation en cours, un doublon actif, une concurrence et la conservation de chaque ancien objet. [Analyse et solution](conflit-planification.md) |
| CA06 · Ordre | PLAN-002 et NOTIF-002 précèdent la qualification finale de TEAM-007. PLAN-003 consomme son blocage durable. Les deux qualifient le jalon commun, I3 reste différable. Le contrôle du graphe vérifie l’absence de cycle. [Graphe](decoupage.md#dépendances-et-jalons) |
| CA07 · Acquis et scénarios | Comparer les statuts et dates existants au parent du candidat, ainsi que C04 et les preuves antérieures. Les 14 scénarios originaux et leur répartition restent consultables. [Matrice d’origine](scenarios.md#matrice-given--when--then) · [Répartition](decoupage.md#répartition-des-quatorze-scénarios-c05) |
| CA08 · Indicateurs | Recalculer les dénominateurs et numérateurs depuis les sources et le registre. Le périmètre fonctionnel reçoit les six ajouts, et MESS conserve ses 62 PBI. [Indicateurs](decoupage.md#indicateurs-canoniques) · [Synthèse](../../synthese.md) |
| CA09 · Diff | Vérifier le delta parent → candidat et sa portée documentaire. Contrôler que les changements entrants, dont ORG-004, font partie de la base. Comparer les fichiers, le registre, les liens et les vues, puis exécuter les contrôles documentaires du candidat. |
| CA10 · Publication | Vérifier le pré-push bloquant, la CI indépendante du SHA poussé et le fast-forward du checkout principal avec la procédure canonique. Conserver le SHA, le lien CI et le diff. Fermer uniquement le worktree et la branche C05 après réussite. [Contrôles de livraison](../../../quality/validation-costs.md) |

## Gherkin de qualification TEAM-007

| Given | When | Then |
| --- | --- | --- |
| Une archive avec historique et un Superadmin actif ou l’Admin de son organisation. | L’acteur voit les conséquences puis confirme. | Même ID, nom, organisation, rattachements et historique. Une seule trace métier. Fiche active, liste active et archives cohérentes. C04 est revérifié à chaque lecture. |
| Un Coach, Viewer, anonyme, compte inactif, Admin étranger, CSRF invalide ou une cible active ou inexistante. | L’acteur demande la réactivation. | Refus sans divulgation ni effet partiel. Les cibles étrangères et absentes restent indiscernables. L’active accessible produit un refus d’état explicite. |
| Des plans ponctuels et récurrents, des échéances passées, du jour et futures, et des intentions protégées. | Après réactivation, les workers, l’édition ordinaire ou une reprise de file tentent leur traitement. | Le blocage durable persiste sans échéance consommée, attente créée, relance, modification d’état historique ou remise. |
| Une ancienne `NOT_STARTED`, une `IN_PROGRESS` admissible ou à réaffecter et une `COMPLETED`. | Les acteurs relisent et tentent des actions après activation. | L’attente ancienne ne démarre pas. La complétion ou reprise manuelle déjà autorisée reste possible. La réaffectation requise reste bloquante. Les résultats, snapshots et révisions autorisées sont préservés. |
| Une double demande, un archivage, une modification, une révocation de périmètre ou un worker concurrent. | Les opérations se rencontrent ou une erreur survient avant commit. | La transition conditionnelle et le maintien du blocage sont atomiques. Les opérations restent cohérentes avec un ordre valide. Refus sans mutation, rollback intégral et aucune activité en double. |
| Un Admin annule ou confirme depuis une vue périmée et un ancien plan protège la même version. | Il quitte la confirmation ou soumet la demande, puis consulte le planning. | Aucun faux succès. Le nouveau suivi du même modèle suit exactement l’exception et les vrais refus de PLAN-003. |

## Qualification documentaire et preuve de publication

Le plan est limité à la prose auditée. Les contrôles portent sur les lignes, secrets, cohérence du backlog, prérequis, références, preuves et règles de contribution. Les suites backend, frontend et E2E ne sont pas des preuves requises pour cette formalisation. Les Gherkin décrivent des qualifications à exécuter lors de la future réalisation.

La vérification finale compare le parent et le SHA publié, son résultat CI exact et la liste de worktrees. Le checkout principal doit être propre et au niveau de `origin/main`. [Circuit de publication](../../../quality/ci.md) · [Plan selon le diff](../../../quality/validation-costs.md).
