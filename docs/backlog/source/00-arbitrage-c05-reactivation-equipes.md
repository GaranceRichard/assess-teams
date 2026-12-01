# C05 — Réactivation des équipes

**Décision fonctionnelle approuvée par le responsable produit le 30 novembre 2026 (America/Toronto).**

L’approbation couvre D1 à D9, les trois incréments et l’inscription de PLAN-002, NOTIF-002, PLAN-003, PLAN-004, PASS-002 et NOTIF-003. Le mandat autorise la formalisation, la qualification et la publication documentaires. La réalisation reste soumise à une autorisation distincte. TEAM-007 demeure Ouvert / N/A et non prêt avant I1. [Source TEAM-007](02-equipes.md#team-007--réactiver-une-équipe) · [Découpage approuvé](../planning/arbitrage-c05/decoupage.md).

## Décisions et justifications

| Décision | Règle approuvée | Justification et limite |
| --- | --- | --- |
| **D1 — Réactivation** | Remettre la même équipe à l’état actif et permettre un nouveau suivi sans relance implicite des anciens travaux. | L’identité et le patrimoine restent continus. Le passage à actif doit conserver le blocage des anciens objets concernés. |
| **D2 — Affectations** | Conserver les liens courants et appliquer C04 à chaque contrôle d’autorisation. | La lecture dépend du compte actif, du rôle Coach, de l’appartenance actuelle et du lien courant. Aucun lien retiré ni ancien droit n’est restauré automatiquement. Une assignation à une passation ne confère pas un droit de lecture de l’équipe. [C04](00-arbitrage-c04-equipes-coach.md) |
| **D3 — Plans ponctuels** | Conserver plans, dates et états. Un ancien ponctuel inachevé ne repart pas automatiquement. Un ponctuel terminé reste terminé. | Une date conservée, y compris l’absence de prochaine échéance, garde sa signification sans créer de nouveau travail. |
| **D4 — Plans récurrents** | Conserver les cadences et dates enregistrées. | Éviter un changement de calendrier ou de cadence déduit du passage à actif. La reprise éventuelle est distincte. |
| **D5 — Échéances** | Écarter le rattrapage automatique, la génération rétroactive d’occurrences et le recalcul à la réactivation. | Les occurrences déjà enregistrées restent traçables. Toute reprise d’une échéance exige une action explicite distincte. |
| **D6 — Passations** | Maintenir le blocage des anciennes `NOT_STARTED`. Conserver les possibilités de reprise et de complétion manuelles déjà autorisées pour les `IN_PROGRESS`, et les possibilités de consultation et de révision autorisées pour les `COMPLETED`. | Préserver états, brouillons, notes, snapshots, provenance et résultats. L’assignation, le périmètre et les autres garde-fous de PASS-001 continuent de s’appliquer. [PASS-001](03a-passations.md#pass-001--passer-et-réviser-les-évaluations-planifiées) |
| **D7 — Notifications** | Bloquer les traitements automatiques et le rejeu des notifications concernées. La réactivation ne déclenche aucun envoi. Conserver les issues terminales et le circuit existant des remises incertaines. | Le blocage d’éligibilité préserve les intentions existantes. Leur annulation automatique reste réservée à un arbitrage distinct. Une remise déjà soumise à un relais externe peut aboutir malgré le blocage. [Contrat de remise](../../architecture/email-notifications.md) |
| **D8 — Archives existantes et futures** | Appliquer les protections à toutes les équipes archivées. Conserver les occurrences, dates, résultats et remises déjà enregistrés. | L’état courant doit protéger aussi une équipe déjà archivée. La décision n’autorise aucune réécriture de masse de l’historique. |
| **D9 — Parcours utilisateur** | Présenter les conséquences avant confirmation, puis restituer la fiche active. Identifier et traiter explicitement le conflit du même modèle. | TEAM-007 ne comprend aucun assistant de reprise multi-objets. PLAN-003 est requis à la mise à disposition. Le nouveau plan de la même version est permis si seuls d’anciens plans durablement bloqués par C05 font obstacle et si aucune passation associée n’est encore en cours. Les données historiques et les refus de doublon actif sont préservés. [Conflit de planification](../planning/arbitrage-c05/conflit-planification.md) |

## Incréments approuvés et réserves

- **I1 — Protéger les équipes archivées.** Les domaines Planification et Notifications consomment l’état archivé pendant l’exécution. Ils préservent les données existantes et les parcours manuels autorisés. I1 peut être qualifié sans réactivation.
- **I2 — Réactiver la même équipe sans relance implicite.** TEAM-007 dépend des protections I1 et doit maintenir un blocage durable pour les anciens travaux concernés après la bascule. La transition conserve les contrats de lecture et les droits liés à C04. Le choix du support durable et les preuves sous concurrence appartiennent à la future réalisation.
- **I3 — Reprendre explicitement un ancien travail.** La reprise de planification, la reprise de passation et les notifications éventuelles sont trois responsabilités distinctes. PLAN-004, PASS-002 et NOTIF-003 sont inscrits et différables. Les modalités précises de reprise et les événements notifiables restent réservés. L’approbation du découpage n’autorise ni rejeu d’un ancien courriel ni reprise automatique.

TEAM-002, TEAM-003, TEAM-005, TEAM-006, PLAN-001, PASS-001 et NOTIF-001 demeurent acquis. Les protections I1 prolongent l’intention de TEAM-005 dans les domaines consommateurs de l’état archivé. Elles ne rouvrent ni son contrat DELETE ni sa clôture. [Clôture TEAM-005](../planning/qualification-team-005/cloture.md) · [Clôture TEAM-006](../../architecture/teams-api.md#clôture-fonctionnelle-team-006).

La décision prend appui sur le [dossier avant arbitrage](../planning/arbitrage-c05/README.md), son [approfondissement](../planning/arbitrage-c05/approfondissement.md) et les [constats](../planning/arbitrage-c05/constats.md). Ces pièces conservent les options étudiées et leurs références.
