# Planification et échéances des équipes sous C05

Découpage approuvé le 2026-11-30. Les statuts et dates figurent au [registre canonique](../tracking/pbis.md). [Décision C05](00-arbitrage-c05-reactivation-equipes.md).

#### PLAN-002 — Protéger les échéances des équipes archivées

- **Identifiant :** `PLAN-002`.
- **Feature parente :** FEAT-018 — Calculer la prochaine échéance.
- **User story :** En tant qu’Admin, je veux que les échéances des équipes archivées cessent de déclencher de nouveaux travaux, afin de préserver le calendrier et les attentes déjà enregistrés.
- **Priorité :** P0. **Taille approuvée :** S.
- **Dépendances :** PLAN-001, TEAM-005.
- **Principaux cas de refus :** Plan d’équipe archivée, nouvelle ou existante, ou archivage devenu effectif avant l’écriture de l’échéance. Aucun effet partiel.
- **Périmètre et qualification :** La qualification utilise des plans existants sans nécessité de réactivation ni de NOTIF-002. Elle porte sur la génération des échéances du planning courant et ne couvre pas le calcul piloté par finalisation.
- **Réalisation :** [Clôture fonctionnelle approuvée le 2026-12-02](../planning/arbitrage-c05/qualification-plan-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02), verdict A.

| Given | When | Then |
| --- | --- | --- |
| Une équipe déjà archivée ou archivée par le DELETE canonique, avec des plans immédiat, fixe, mensuel ou trimestriel et des échéances échues, du jour, futures ou nulles. | Le traitement périodique ou l’appel d’échéance à la suite d’une écriture examine le plan. | Aucune nouvelle attente, intention ou avance calendaire pour l’équipe archivée. Les dates, états et occurrences existants restent conservés. |
| Un plan actif admissible et un plan archivé dans le même passage. | L’échéance devient due et le traitement s’exécute deux fois. | Le traitement actif conserve ses règles d’occurrence, de notification et de cadence. Le plan archivé reste hors exécution lors des deux passages. |
| Le traitement a présélectionné un plan actif et l’archivage est concurrent. | Le traitement tente de créer l’attente, mettre en file et avancer la date. | L’éligibilité est revérifiée à la frontière transactionnelle. Si l’archive est effective avant l’écriture, aucun effet. Si la transaction d’échéance gagne, ses effets déjà validés restent tracés et la remise relève de la protection Notifications. Sur échec avant commit, aucune écriture métier partielle. |

#### PLAN-003 — Ouvrir un nouveau plan du même modèle

- **Identifiant :** `PLAN-003`.
- **Feature parente :** FEAT-017 — Configurer la fréquence et la première échéance.
- **User story :** En tant qu’Admin, je veux créer un nouveau plan du même modèle lorsque l’ancien plan ne peut plus exécuter de suivi, afin de reprendre un suivi neuf en conservant l’ancien dossier.
- **Priorité :** P1. **Taille approuvée :** S.
- **Dépendances :** PLAN-001, TEAM-007.
- **Principaux cas de refus :** Plan exécutable de la même paire équipe/version, passation encore en cours, blocage indépendant de C05, double création concurrente, modèle ou responsable inadmissible, acteur hors périmètre.
- **Périmètre et qualification :** Ce PBI consomme le blocage durable de TEAM-007 et participe au jalon commun de mise à disposition. Il ne déverrouille aucune attente, ne modifie aucune date et ne remet aucune ancienne intention en file. Le contrôle d’admissibilité s’applique également aux éditions changeant de cible et aux reprises ultérieures pour prévenir un doublon. [Conflit et solution](../planning/arbitrage-c05/conflit-planification.md).

| Given | When | Then |
| --- | --- | --- |
| Une équipe réactivée, un ancien plan bloqué par C05 sans passation associée `IN_PROGRESS`, et un modèle de même version exacte encore admissible. | L’Admin crée explicitement un nouveau plan conforme. | Un nouveau plan indépendant peut être créé. L’ancien plan, ses dates, attentes et intentions restent conservés et bloqués. Seul le plan neuf suit le traitement normal. |
| Un autre plan exécutable du même couple, un ancien plan encore associé à une passation `IN_PROGRESS`, un ancien plan suspendu pour un motif étranger à C05 ou deux créations concurrentes pour la même paire équipe/version. | Une nouvelle création est demandée. | Le contrôle de doublon demeure applicable. Au plus une création réussit lorsque la paire est libre. Les refus expliquent le conflit sans modifier l’ancien dossier ni déclencher sa reprise. |

#### PLAN-004 — Reprendre une planification protégée

- **Identifiant :** `PLAN-004`.
- **Feature parente :** FEAT-017 — Configurer la fréquence et la première échéance.
- **User story :** En tant qu’Admin autorisé, je veux confirmer la reprise d’un plan ponctuel ou récurrent avec des paramètres admissibles, afin de décider du prochain suivi en préservant le calendrier et les occurrences antérieures.
- **Priorité :** P1. **Taille approuvée :** M.
- **Dépendances :** PLAN-001, TEAM-007.
- **Principaux cas de refus :** Compte ou modèle devenu inadmissible, date non admissible, conflit avec un plan exécutable, choix périmé ou acteur hors périmètre. Refus sans effet partiel.
- **Périmètre et qualification :** Incrément différable. Les modalités précises du calendrier et de la reprise restent à valider avant réalisation. Une reprise de plan n’autorise ni le démarrage de toutes ses attentes ni le rejeu d’une intention ancienne.

| Given | When | Then |
| --- | --- | --- |
| Un ancien plan bloqué sur une équipe redevenue active, avec responsable actif, modèle admissible et date du jour ou future. | L’Admin confirme le plan, la date, la cadence applicable et le responsable. | La reprise vaut pour le seul plan et la date confirmés. Aucune génération des cycles manqués, aucun déblocage de toutes les attentes et aucune intention antérieure rejouée. |
| Un responsable devenu inadmissible, une version archivée, une date interdite ou une autre planification exécutable du même modèle. | L’Admin confirme une proposition périmée ou répète une demande déjà traitée. | Refus explicite si l’admissibilité a changé. Une confirmation répétée ne duplique ni plan, ni occurrence, ni intention. L’historique reste intact. |
