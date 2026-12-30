# Autonomie MESS — plan de réalisation et mandats d’étude

[Inventaire](inventaire.md) · [Matrice](matrice.md) · [Critères de sortie](criteres-sortie.md)

**Le produit a approuvé l’inventaire et le principe du plan initial.** Le raffinement des lots 5 à 9
publié à `1f86c26` est validé le 29 décembre 2026. La publication est documentaire.
Les 74 besoins relèvent des huit PBI existants. Deux s’emploient directement, 57 demandent une procédure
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
par rapport à la capture. Seul le [réemploi A](lot-5/README.md) est acquis parmi les options A à D.
La [faisabilité de C](r3-option-c.md) a été étudiée sur mandat distinct. R3 reste bloqué
faute de couverture des transactions du cycle. Aucun visa de réalisation.

### Lot 2 — Faisabilité de la reprise avec Python unique et écart de schéma réel

[Lot 2 approuvé](lot-2-faisabilite.md). Conserver un seul runtime, vérifier séparément la paire
nominale et la disponibilité d’un écart de schéma authentique pour TEC-16 F3.

## Suites conditionnelles par capacité commune

Les lots désignent des capacités à réunir. Les [travaux résiduels chiffrés](../../backlog/planning/mess-10-residuel.md)
remplacent les tailles initiales pour planifier la suite. Les [arbitrages](arbitrages.md) restent
à rendre. Lancer chaque travail autorisé dès que ses entrées propres sont disponibles.

| Lot | Acquis et reste à fournir | Entrées déterminantes |
| --- | --- | --- |
| 3 · Distribution | [Paire nominale, procédures et topologie](lot-3/README.md) disponibles. Actualiser P1/P2/P5/P6, I1–3 et N1–2 au changement de remise. | R1 visé sur banc. I01 et I03 pour le site. |
| 4 · Données | [Clos sur banc Windows](lot-4/README.md#visa-produit-et-clôture-du-18-décembre-2026). Réemploi J1–4 et E1–3, dont points J2/J3 autorisés. | Recontrôler les jeux à la date et sur la version de chaque essai. |
| 5 · Recette | [A approuvée](lot-5/README.md). Réutiliser la remise définitive TEC-08 v1.0.2, [Deux ordres B au visa](lot-5/tec-09-b.md), seize à décider, trois sans ajout prévu. Arrêt de C recommandé après étude. | C1–4 et F6 sur jeux prêts. R3 concerne la charge de reprise. |
| 6 · Recette et Sécurité | [Moyens visés sur banc](lot-6/README.md). F1–18, U1, H1–2 et T1–6 par variante. | Profils, clients, jeux et témoins ciblés. Aucun besoin d’attendre tout le lot 5. |
| 7 · Exploitation et Données | [M1–3 et L1–3 visés sur banc](lot-7/README.md). Deux files, purge et réemploi du verrou autorisé pour 08-F. | Revalider habilitations, G-N, G-J, relais et visas sur la destination. |
| 8 · Exploitation et Distribution | [Moyens de banc visés](lot-8/README.md) pour C6, R4 et R6–9, couverture R2 arbitrée. Charge, incidents, captures et retours complets à exercer. | G-R et paire du lot 3. Consommer les preuves de 5 et 7 par scénario. |
| 9 · Recette et Distribution | P3/P4, répétition et remise à l’architecte. | Index et PV en parallèle. Couverture complète avant répétition générale. |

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

**À préparer en parallèle dès maintenant**, sous les autorisations propres à chaque chantier

- Produit et Recette peuvent examiner l’avis R3, F3 et les faits manquants de TEC-08/09 simultanément.
  Réutiliser la remise 071 v1.0.2 (5a soldé), dresser les plans C1–4 (5b) et intégrer
  les [preuves du lot 6](lot-6/banc.md) dans le périmètre visé par variante. G4, G5 et les contrôles de rôle sont disponibles.
- Exploitation peut rapprocher les [preuves du lot 7](lot-7/banc.md) des entrées de 5b et 8,
  réserver le relais de site et confirmer C6 (8a) depuis un poste indépendant. Aucun de ces gestes ne consomme R3.
- Distribution et Exploitation appliquent l’[arbitrage R2](arbitrages.md#r2--couverture-du-lot-fermé-et-du-package),
  visent l’inventaire par instance et préparent les compléments 8e et R8/R9 sur la remise retenue.
  Réserver les fenêtres de charge et les clones à date réelle selon les [réserves du lot 8](lot-8/README.md).
- Recette peut constituer l’index, les trames et les exemples (9a) et tester leur lecture locale.
  En parallèle, instruire D1–5 avec le MESS sans attendre la répétition du banc.

**Schéma de convergence**. Les flèches indiquent une entrée nécessaire au résultat de droite.
Les repères renvoient aux [fiches du backlog](../../backlog/planning/mess-10-residuel.md).

```mermaid
flowchart LR
  J["Jeux et lectures du lot 4"] --> M["M1 · acquis sur banc"]
  J --> N["6 · parcours et sécurité"]
  M -->|remises| N
  N --> I
  J --> L["L1 · acquis sur banc"]
  L --> P["L2 puis L3 · acquis sur banc"]
  M --> S["M2 et M3 · acquis sur banc"]
  M --> C["8b · charge avec 8a"]
  S -->|M3| H["8c · incidents avec 8a"]
  H --> I
  C --> R["8d · capture R2"]
  B["R3 bloqué · accès exhaustif et visa requis"] --> T["Méthode R3 éprouvée sur banc"]
  R --> V["8f · restauration R5"]
  T --> V
  M --> V
  L --> V
  A["Paire nominale du banc"] --> U["8g · R8 puis refus 8h"]
  M --> U
  D["Paire avec écart réel"] --> F["R10 · diagnostic F3"]
  F --> I["9b · dossier complet"]
  V --> I
  U --> I
  P --> I
  S --> I
  X["Socle, 5, 8e et 9a"] --> I
  I --> Q["9c · répétition"] --> G["9d · gel et remise"]
```

- **Fiches et incidents.** M1 permet d’attribuer les remises. Seules les variantes concernées
  de 5/6, M2 et M3 en dépendent. F10 apporte à M2 son témoin d’archive. M3 rend observable
  la phase SMTP de C7 et de 08-G. H2 conditionne les seules cellules simulées.
  Les moyens M1–M3 et L1–L3 sont visés et disponibles pour leurs consommateurs. Les flèches
  conservent les entrées à rattacher sur chaque candidat. L1 fournit à L2 le reçu et le seuil,
  L2 à L3 l’état de reprise. Seul le verrou visé de L3 est requis pour la commande 08-F. Aucun arc entre la purge et l’ensemble de TEC-09.
- **Reprise.** C5 fournit la charge à R2 et C6 les mesures. Confirmer le package exact authentifié et
  l’inventaire signé avant capture. Un externe obligatoire non transmis bloque la capture.
  Pour chaque répétition, R5 consomme la copie de même index, le classement R3,
  les états de files M1 et de journaux L1. Les refus de copie sur témoins isolés restent possibles.
  R9 utilise les pièces de R8 selon la phase, sans attendre les trois retours. R10 consomme
  les deux schémas propres au couple, indépendamment de la réussite du nominal.
- **Convergence.** Une répétition partielle peut révéler des lacunes. Seule la fermeture des
  moyens obligatoires et du dossier local rend l’[essai complet](criteres-sortie.md) interprétable.
  Après pose 032, 068 vérifie le fonctionnement hors ligne. Les six autres parcours peuvent
  alors progresser sur clones indépendants. Le gel exige relecture, visa et qualification exacte.

**Chemin critique résiduel au contrat actuel.** Le plus tardif des deux blocages pilote la date
si les autres moyens sont prêts. La branche à délai non borné est l’obtention du couple à delta
réel → R10 (2–4 j-p) → 9b → 9c → 9d. L’autre branche est également sans délai connu.
Il manque une preuve d’accès à tous les écrivains du cycle et un visa distinct avant
C (9–15 j-p sous les hypothèses initiales) → R5 après R2/M1/L1 → même convergence.
Si le couple devient disponible tôt, la preuve transactionnelle ou les fenêtres peuvent dominer.
Comparer aussi la fin des autres branches obligatoires, dont les moyens du lot 6 et la purge.
Le délai jusqu’à la remise reste indéterminé tant que ces entrées ne sont pas datées.

En 8f, qualifier le moyen de comparaison avant 9b. En 9c, produire la preuve R3 propre à
chaque capture avec ce moyen. Le classement obtenu pendant la préparation ne se transpose pas.

**Calendrier de banc.** Pendant 9c, une chaîne avec un départ quotidien réel exige au moins
douze créneaux, neuf CHG (trois séries ordonnées 1 → 2 → 4) et trois REP à deux clients suivies
chacune de leur restauration. Si C est retenue, réserver en amont six créneaux comparatifs distincts,
soit au moins **18 créneaux** sur la même chaîne. Ajouter les trois chaînes O06/065, les refus,
les reprises et les attentes d’accès. Aucune fusion des mesures, concurrence sur le même banc,
avance d’horloge ou accélération d’expiration. Le gel ne vaut ni PV cible ni GO.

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
