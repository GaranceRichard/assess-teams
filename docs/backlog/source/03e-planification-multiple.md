# PLAN-005 — Planifier simultanément les évaluations de plusieurs équipes

- **Identifiant :** `PLAN-005`.
- **Feature parente :** [FEAT-017 — Configurer la fréquence et la première échéance](03-evaluations.md#feat-017--configurer-la-fréquence-et-la-première-échéance).
- **Priorité :** P1.
- **Dépendance :** PLAN-001, dont les règles de création et d’admissibilité s’appliquent à chaque planification.
- **User story :** en tant qu’Admin chargé de la planification des évaluations, je veux sélectionner une ou plusieurs équipes lors de la création afin de planifier leurs évaluations sur une même période en une seule opération et d’éviter les saisies répétées.
- **Valeur :** saisir une fois le modèle, la première échéance et la fréquence tout en conservant un responsable et une planification individuels par équipe.

## Règles de gestion

L’Admin sélectionne des équipes admissibles de son périmètre. Le modèle, la première échéance et la fréquence sont communs. Pour plusieurs équipes, le dernier responsable pressenti d’une équipe déjà évaluée est proposé s’il reste admissible, quel que soit le modèle historique. Le responsable pressenti provient de la planification de la passation historique. L’auteur effectif de la passation est distinct.

Une modale permet d’affecter les équipes sans proposition admissible et de modifier tout responsable proposé. Une seule confirmation déclenche les créations unitaires avec échéances, notifications, journaux et protections existants. Chaque refus est indépendant. L’Admin voit le résultat et le motif par équipe et peut corriger puis relancer les seuls refus en conservant les paramètres saisis. La saisie multiple ne crée aucun objet métier collectif.

## Critères d’acceptation

| CA | Étant donné | Quand | Alors |
| --- | --- | --- | --- |
| CA01 — Sélection | Un Admin autorisé | Il choisit les équipes | Une ou plusieurs équipes admissibles de son périmètre sont sélectionnables. |
| CA02 — Saisie commune | Plusieurs équipes sélectionnées | L’Admin renseigne modèle et paramètres temporels | Ces paramètres s’appliquent à toutes les équipes. |
| CA03 — Présélection | Une équipe déjà évaluée avec historique | Elle est sélectionnée avec d’autres équipes | Le dernier responsable pressenti est proposé s’il reste admissible, quels que soient le modèle et l’auteur effectif de la passation. |
| CA04 — Affectation rapide | Une ou plusieurs équipes sans proposition admissible | L’Admin poursuit | Une modale permet d’affecter chaque équipe concernée sans perdre la saisie commune. |
| CA05 — Modification | Des responsables proposés ou déjà renseignés | L’Admin vérifie les affectations | Tout responsable est modifiable individuellement avant confirmation. |
| CA06 — Création individuelle | Plusieurs équipes avec des responsables renseignés | L’Admin confirme | Chaque planification est contrôlée et créée individuellement selon les règles existantes. |
| CA07 — Succès partiels | Plusieurs planifications soumises | L’une est refusée | Les admissibles sont créées, les succès et refus motivés sont identifiés par équipe. |
| CA08 — Reprise des refus | Des succès et des refus | L’Admin corrige puis confirme la reprise | Les seuls refus sont resoumis, sans dupliquer les succès ni perdre la saisie commune. |
| CA09 — Protections | Équipe, modèle ou responsable inadmissible, acteur hors périmètre ou doublon concurrent | Une planification est soumise | Elle est refusée selon les règles de PLAN-001. |
| CA10 — Parcours individuel | Un Admin veut planifier une seule équipe | Il utilise la planification | Le parcours individuel s’exécute directement. |
| CA11 — Vingt équipes | Vingt équipes sélectionnées avec un modèle, une période et les responsables requis | L’Admin confirme | Vingt planifications peuvent être soumises en une seule opération utilisateur. |

La fréquence, l’échéance, les droits et les arbitrages C05 suivent leurs contrats existants. La qualification couvre les deux thèmes et les tailles d’écran applicables. [Préparation et qualification](../../architecture/planning-multiple.md).
