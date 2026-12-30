# Autonomie MESS — plan de réalisation et mandats d’étude

[Inventaire](inventaire.md) · [Matrice](matrice.md) · [Critères de sortie](criteres-sortie.md)

**Le produit a approuvé l’inventaire et le principe du plan initial.** Le raffinement des lots 5 à 9
publié à `1f86c26` est validé le 29 décembre 2026. La publication est documentaire.
Dans l’inventaire initial, les 74 besoins relèvent des huit PBI existants. Deux s’emploient directement, 57 demandent une procédure
ou une configuration, 10 nécessitent un apport technique et 5 relèvent du MESS. Mutualiser les procédures
et configurations par capacité. Le nombre de besoins ne mesure pas l’avancement des recettes.

**Décisions applicables.** [PASS-003](../../architecture/evaluation-taking-archive.md) prévaut en FON-15c.
Sur G4 multiversion, réviser A3/v2 admissible de 6 à 5. A devient 2→0→5, B reste 8→7.
Conserver les cinq observations, le run, son rang, sa provenance et sa date de complétion initiale.
Vérifier séparément le refus sur A2/v1 archivée selon le [protocole 070](../mep-070/protocole.md).
Maintenir un seul runtime Python privé admis. Voir l’[ordonnancement résiduel](#ordre-et-capacité).
Les mandats des lots 1 et 2 ci-dessous sont conservés pour traçabilité. Les études sont terminées.

## Études terminées

[Mandats initiaux et propositions techniques au 18 décembre](https://github.com/GaranceRichard/assess-teams/blob/7756be52cf48fd7238dfa8a3b55fc7a392797ec0/docs/quality/autonomie-mess/plan-realisation.md).

### Lot 1 — Faisabilité de la preuve de concurrence et des commits C-n

[Lot 1 approuvé](lot-1.md). Distinguer réponse, état durable, commit individuel et position
par rapport à la capture. Le [réemploi A](lot-5/README.md) et les deux compléments
B réalisés restent documentés. L’[étude de C](r3-option-c.md) est close. MESS 1.0
exige la restauration et la cohérence des effets observables, sans réaliser C.

### Lot 2 — Faisabilité de la reprise avec Python unique et écart de schéma réel

[Lot 2 approuvé](lot-2-faisabilite.md). Conserver un seul runtime, vérifier séparément la paire
nominale et la disponibilité d’un écart de schéma authentique pour TEC-16 F3.

## Suites conditionnelles par capacité commune

Les lots désignent des capacités à réunir. Les [travaux résiduels chiffrés](../../backlog/planning/mess-10-residuel.md)
remplacent les tailles initiales pour planifier la suite. Les [arbitrages](arbitrages.md) du 30 décembre 2026
prévalent sur les réserves historiques des lots. Les moyens sont regroupés dans le lot 9.

| Lot | Acquis et reste à fournir | Entrées déterminantes |
| --- | --- | --- |
| 3 · Distribution | [Paire nominale, procédures et topologie](lot-3/README.md) disponibles. Actualiser P1/P2/P5/P6, I1–3 et N1–2 au changement de remise. | R1 visé sur banc. I01 et I03 pour le site. |
| 4 · Données | [Clos sur banc Windows](lot-4/README.md#visa-produit-et-clôture-du-18-décembre-2026). Réemploi J1–4 et E1–3, dont points J2/J3 autorisés. | Recontrôler les jeux à la date et sur la version de chaque essai. |
| 5 · Recette | [A approuvée](lot-5/README.md). Réutiliser la remise définitive TEC-08 v1.0.2 et les [deux compléments B visés](lot-5/tec-09-b.md#visa-produit-du-30-décembre-2026) en v1.1.0. Trois ordres sans ajout, seize compléments exclus. | C1–4 et F6 sur jeux prêts. R3 concerne la charge de reprise. |
| 6 · Recette et Sécurité | [Moyens visés sur banc](lot-6/README.md). F1–18, U1, H1–2 et T1–6 par variante. | Profils, clients, jeux et témoins ciblés. Aucun besoin d’attendre tout le lot 5. |
| 7 · Exploitation et Données | [M1–3 et L1–3 visés sur banc](lot-7/README.md). Deux files, purge et réemploi du verrou autorisé pour 08-F. | Revalider habilitations, G-N, G-J, relais et visas sur la destination. |
| 8 · Exploitation et Distribution | [Moyens de banc visés](lot-8/README.md) pour C6, R4 et R6–9, couverture R2 arbitrée. Campagnes complètes de charge et de reprise au MESS. | G-R et paire du lot 3. Consommer les preuves de 5 et 7 par scénario. |
| 9 · Recette et Distribution | [Copie 9a/9b et feuille de passage](lot-9/README.md). | [Passage technique 9c](lot-9/resultats-9c.md) soumis au produit. Visa, gel et qualification en 9d. |

### Travaux à intégrer au Lot 3 après décision de lancement

Ce mandat initial est désormais traité. Le [nominal](lot-3/tec-16.md) est préparé à graphe
identique. Le [partage O08](mandat-o08.md#visa-produit-du-15-décembre-2026) est visé sur banc.
La [recherche F3](lot-3/f3.md) est terminée. Aucune migration artificielle.

### Ordre et capacité

**Aucun plafond de travaux en cours (WIP).** Les anciennes limites de capacité sont levées.
Les dépendances ci-dessous portent sur des livrables, jamais sur la fermeture d’un lot entier.
Conserver les visas de mandat, les permis, l’isolation des jeux, des mesures et des preuves.
Si deux essais se disputent la même ressource, séparer les clones ou les créneaux concernés.
Un seul runtime Python privé admis par hôte. Aucune deuxième chaîne supposée disponible.

**Chemin critique du projet.** Le passage assisté est documenté sur la copie de contrôle.
Le [solde du lot 9](../../backlog/planning/mess-10-residuel.md) porte sur la décision produit,
la réception indépendante, le gel, la qualification et la publication en 9d.

```mermaid
flowchart LR
  A["Lots 1–8 et arbitrages"] --> I["9a · index et procédures"]
  A --> P["9b · couple, sécurité et bordereau"]
  I --> V["9c · contrôle technique et limites d’indépendance"]
  P --> V
  V --> Q["9d · visa et qualification exhaustive du SHA"]
  Q --> R["Publication et remise logicielle"]
```

- **Projet.** Selon les [conditions de sortie](criteres-sortie.md), rapprocher les preuves
  des entrées exactes. Vérifier les procédures indispensables, les refus et la restauration
  effective sous admission de banc. Une preuve d’intégrité seule ne démontre pas la reprise.
  Garder les absences et les incertitudes visibles. R10 est reporté jusqu’à la première évolution
  réelle du schéma et devient obligatoire avant sa livraison.
- **MESS.** D1–5 peuvent être instruits en parallèle. Aucun runtime non admis ne peut être
  installé. L’admission I01 sur site, la qualification réelle I03 et les objectifs C11 restent
  ouverts. Sous les prérequis propres à chaque recette, le MESS vérifie 032 puis 068, puis les
  parcours sur clones. Réserver sur site les neuf passages CHG et les trois captures REP
  avec restauration du lot de même index, les trois couples O06/065 et les refus applicables.
  Ne pas fusionner les mesures ni accélérer les échéances. Le GO relève de MEP-035.

## Gates selon le diff réel

- Présent dossier et futurs lots de prose auditée seule, contrôle documentaire, liens, cohérence des
  scénarios, lignes et secrets. Aucun test applicatif pour ce diff.
- Pour chaque lot technique autorisé, préparer d’abord son [document propriétaire](../documentation-policy.md).
  Tests ciblés du composant, nominal, refus réel, arrêt et régression, puis intégrations identifiées.
  Les jeux et documents distribués nécessitent leur propre analyse d’impact.
- Outillage de validation ou distribution transverse, configuration ou dépendance inconnue,
  plan exhaustif. SQLite, transactions ou sécurité internes, backend renforcé si la matrice le prévoit.
  Contrats et parcours exposés, frontend et E2E concernés. Conserver les seuils, le lint, le formatage,
  les contrôles de sécurité, migrations et OpenAPI applicables. Aucun changement métier prévu.
- Suivre la [matrice de validation](../validation-costs.md) et les règles de réutilisation des preuves.
  Pour chaque publication autorisée, resynchronisation et `npm run publish` avec pré-push obligatoire
  sur diff réel, synchronisation sûre du principal et CI indépendante du SHA.
  La qualification exhaustive et la promotion du candidat exact restent distinctes de la publication.
