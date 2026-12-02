# C05 — Découpage du backlog approuvé

**Décision du 30 novembre 2026 · Six nouveaux PBI Ouverts / N/A · Publication documentaire autorisée**

Base de revue `3b9e1eee2e9d027d6211bc9e01c750cd9366749d`. L’audit C05 s’appuie sur `031a734fa271d2f782131b01b8ab953b01d1d8de`. Le changement entrant concerne l’interface ORG-004 et ses preuves. Le code et les critères livrés fondent le découpage. Les identifiants, rattachements et tailles figurent dans les fiches et le registre. TEAM-007 demeure **Ouvert / N/A, non prêt** tant que les protections I1 ne sont pas acquises. [Décision C05](../../source/00-arbitrage-c05-reactivation-equipes.md) · [User Stories et Gherkin des fiches](fiches.md).

## Fiches et priorités approuvées

| Livraison | PBI | Feature parente | Priorité / taille | Qualification indépendante |
| --- | --- | --- | --- | --- |
| I1 | **PLAN-002 — Protéger les échéances des équipes archivées** | FEAT-018 — Calculer la prochaine échéance | P0 / S | Archives anciennes et nouvelles, traitements d’échéances et courses avec le DELETE. Contrôle actif témoin. |
| I1 | **NOTIF-002 — Protéger la remise liée aux équipes archivées** | FEAT-030 — Remettre une notification sans coupler le métier au canal | P0 / M | Intentions déjà persistées sur archives, workers et remise post-commit, provenance, rejets, reprise et trace. Contrôle des autres intentions admissibles. |
| I2 | **TEAM-007 — Réactiver une équipe** | FEAT-010 — Gérer la sortie et la reprise du suivi actif | P1 / M | Transition avec I1 acquise, blocage durable, historique et accès, refus, concurrence, parcours de confirmation et fiche active. |
| Jalon de mise à disposition | **PLAN-003 — Ouvrir un nouveau plan du même modèle** | FEAT-017 — Configurer la fréquence et la première échéance | P1 / S | Exception ciblée à la règle de doublon, ancien plan protégé, concurrence et maintien du refus avec passation en cours. |
| I3 | **PLAN-004 — Reprendre une planification protégée** | FEAT-017 — Configurer la fréquence et la première échéance | P1 / M | Un plan confirmé par action. Dates, cadences, assigné et modèle revérifiés. Rejeu sans doublon. |
| I3 | **PASS-002 — Autoriser une ancienne passation à démarrer** | FEAT-023 — Finaliser et tracer une évaluation | P1 / M | Une ancienne attente autorisée à la fois. Périmètre, données historiques et autres passations préservés. |
| I3 | **NOTIF-003 — Notifier une reprise explicitement confirmée** | FEAT-030 — Remettre une notification sans coupler le métier au canal | P1 / S | Une intention neuve par événement approuvé, après confirmation réussie. Anciennes intentions et issues préservées. |

**I1 est le premier incrément à engager après autorisation distincte de réaliser.** P0 est justifiée par la protection de données et de traitements d’archives existantes, indépendamment de la disponibilité de TEAM-007. Un incrément **M** est plausible pour deux gardes bornées sur les chemins existants. PLAN-002 est estimé S si l’éligibilité se détermine par l’état courant et la transaction d’échéance. NOTIF-002 est M en raison de la provenance, du passage jusqu’à SMTP et du rejeu. L’estimation I1 doit être revue si la provenance des anciennes intentions ne permet pas d’isoler les cas concernés. Toute campagne ou migration reste hors de la décision actuelle. Commencer par la garde de génération de PLAN-002 et qualifier NOTIF-002 sur des intentions préexistantes, indépendamment de PLAN-002. La qualification de l’ensemble précède I2.

I2 conserve M sous l’hypothèse d’un blocage durable circonscrit, vérifiable sans refonte. Une difficulté de représentation ou de coexistence peut conduire à L après étude. Les estimations I3 portent sur des actions unitaires. Un assistant multi-objets ne fait partie d’aucune fiche. [Fiches](fiches.md) · [Politique de validation](../../../quality/validation-costs.md).

## Dépendances et jalons

Les flèches indiquent l’ordre des prérequis vers leurs consommateurs. TEAM-007 dépend de TEAM-005, FEAT-004, PLAN-002 et NOTIF-002. PLAN-003 dépend de TEAM-007 et de PLAN-001. Le jalon de mise à disposition exige la qualification des deux PBI. TEAM-002, TEAM-003, TEAM-006 et C04 sont des acquis à protéger dans la qualification, avec PASS-001 pour la poursuite manuelle.

```mermaid
flowchart LR
    T5["TEAM-005 · état archivé"] --> P2["I1 · PLAN-002"]
    T5 --> N2["I1 · NOTIF-002"]
    P1["PLAN-001"] --> P2
    N1["NOTIF-001 / MEP-004"] --> N2
    P2 --> Q1["Qualification conjointe I1"]
    N2 --> Q1
    Q1 --> T7["I2 · TEAM-007"]
    T5 --> T7
    F4["FEAT-004"] --> T7
    T7 --> Q2["Qualification TEAM-007"]
    Q2 --> J["Mise à disposition"]
    T7 --> P3["PLAN-003 · même modèle"]
    P1 --> P3
    P3 --> J
    T7 --> P4["I3 · PLAN-004"]
    P1 --> P4
    T7 --> A2["I3 · PASS-002"]
    A1["PASS-001"] --> A2
    P4 --> N3["I3 · NOTIF-003"]
    N2 --> N3
    N1 --> N3
```

**Chemin critique de mise à disposition** Autorisation de réalisation → qualifications indépendantes de PLAN-002 et NOTIF-002 puis preuve conjointe I1 → TEAM-007 et qualification du blocage durable → qualification de PLAN-003 → mise à disposition complète. PLAN-003 consomme le blocage durable de TEAM-007. Le jalon commun dépend des deux preuves. I3 reste différable. [Décision sur le même modèle](conflit-planification.md).

## Répartition des quatorze scénarios C05

Les scénarios d’origine restent disponibles dans leur intégralité. La matrice indique leur destination et les précisions résultant de la décision du 30 novembre. Pour I1, qualifier les portions avant réactivation avec le DELETE canonique et une archive déjà présente. [Matrice historique](scenarios.md#matrice-given--when--then) · [Gherkin canonique](fiches.md).

| Scénario initial | Fiche ou qualification | Couverture retenue |
| --- | --- | --- |
| S01 · Identité | TEAM-007 | Même identité, organisation, historique, listes cohérentes et une trace de transition. |
| S02 · Rôles et session | TEAM-007 | Coach, Viewer, anonymat, session inactive, CSRF et refus sans divulgation ni écriture. |
| S03 · Cible | TEAM-007 | Déjà active, absente, étrangère, ID invalide ou hors plage et refus sans effet. |
| S04 · C04 | TEAM-007 | Affectation actuelle, retirée, inactive, hors organisation ou changement de rôle. Assignation de passation seule sans droit d’équipe. |
| S05 · Ponctuels | PLAN-002, TEAM-007 | Avant et après activation. Immédiat/fixe, dates nulles, échues, du jour et futures. Ponctuel complété historique. |
| S06 · Récurrents | PLAN-002, TEAM-007 | Mensuel/trimestriel et ancre au 31. Pas de recalcul, génération, avancement ni notification avant ou après activation. |
| S07 · Trois états de passation | TEAM-007 ; PASS-002 pour la future autorisation ciblée | `NOT_STARTED` bloquée. Reprise et complétion manuelles admissibles de `IN_PROGRESS`, y compris refus `requires_reassignment`. Historique et révision autorisée de `COMPLETED`. |
| S08 · File et D8 | NOTIF-002, TEAM-007 ; NOTIF-003 pour une intention neuve | Tous états, deux côtés de l’activation, retries et réémission. Préserver la file et les autres familles. `cancelled` antérieur sans réouverture implicite. L’annulation automatique prévue dans une option antérieure ne fait pas partie des critères approuvés. |
| S09 · Suivi neuf | TEAM-007 et PLAN-003 | Autre modèle conforme possible. Même version admise dans l’exception bornée, avec refus explicite hors de ce périmètre. Ancien dossier inchangé. |
| S10 · Reprise automatique, ancienne option A | TEAM-007, PLAN-002, NOTIF-002 | L’ancien succès conditionnel est archivé. Avec les mêmes objets mixtes et deux passages workers, prouver l’absence de toute reprise automatique, de droits anciens restaurés, de duplication et de modification d’une passation commencée ou complétée. |
| S11 · Reprise explicite, ancienne option B | PLAN-004, PASS-002, NOTIF-003 | Porter la sélection partielle sur des actions unitaires. Revalider le responsable au commit, refuser l’objet périmé, préserver les objets ignorés. Une action répétée n’ajoute ni effet ni intention. |
| S12 · Concurrence des transitions | TEAM-007 | Deux activations, archivage, renommage ou révocation. Une trace par transition et aucun effet du refus. |
| S13 · Concurrence des consommateurs | PLAN-002, NOTIF-002, TEAM-007 ; PLAN-003 et I3 sur leurs chemins | Course worker, démarrage, édition, remise et transition. Rollback, frontière SMTP, isolation et unicité d’effet dans les périmètres applicables. |
| S14 · UX et lectures dérivées | TEAM-007 et PLAN-003 | Annulation, confirmation, fiche active, état vide, erreur périmée, compteurs, C04 et traitement du conflit. |

## Indicateurs canoniques

L’inscription du 30 novembre a porté le backlog de 96 à 102 PBI, dont 71 réalisés (29 fonctionnels et 42 MESS).
TEAM-007 était déjà compté. Les indicateurs ci-dessous intègrent les clôtures de PLAN-002 et NOTIF-002 au 2026-12-02.
[Synthèse et dénominateurs](../../synthese.md).

| Périmètre | Réalisés / actifs | Avancement |
| --- | ---: | ---: |
| Global | 74 / 102 | 73 % |
| Fonctionnel | 32 / 40 | 80 % |
| MESS | 42 / 62 | 68 % |

L’inscription de PLAN-002 a porté le nombre de Features raffinées à 43 sur 61. FEAT-018 reste partielle.

## PBI engageables et réserves

[PLAN-002 et NOTIF-002 sont réalisés et I1 est qualifié](qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). Le prérequis I1 de TEAM-007 est levé. Sa réalisation requiert un mandat distinct. PLAN-003 dépend du blocage durable de TEAM-007. PLAN-004, PASS-002 et NOTIF-003 sont différables. L’annulation automatique des intentions reste hors de C05. [Registre](../../tracking/pbis.md) · [Matrice de qualification documentaire](qualification-publication.md).
