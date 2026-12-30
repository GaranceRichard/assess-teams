# Lot 5 — Réemploi des preuves de concurrence

**Option A approuvée. Deux compléments B visés sur banc. R3 révisé.**

Le mandat du 29 décembre 2026 limite B à [deux ordres et leur socle](tec-09-b.md).
Le [visa produit](tec-09-b.md#visa-produit-du-30-décembre-2026) autorise leur réemploi.
La [remise 1.1.0](../../mep-071/validation-banc.md#remise-définitive-v110) porte ces deux compléments.
La remise TEC-08 v1.0.2 reste la référence des témoins historiques.
Les [estimations résiduelles](ordres.md#reste-par-ordre-au-29-décembre-2026)
distinguent les trois passages sans ajout et les seize compléments [exclus de MESS 1.0](../arbitrages.md).
Les décisions datées ci-dessous décrivent leurs périmètres historiques.

[Plan canonique](../plan-realisation.md) · [Arbitrages du Lot 1](../lot-1.md) ·
[Les 21 ordres et leurs arbitrages](ordres.md) · [TEC-08 et les 22 cas S10](tec-08-s10.md)

## Mandat et méthode

Le lancement du 14 décembre 2026 couvre la revue sur pièces de C1 à C4 et le réemploi S10 pour F6.
Les points de départ du Lot 4 sont exploités via leurs fiches, leurs dictionnaires et leurs oracles.
Les jeux restaurés J2/J3 sont [autorisés au réemploi](../lot-4/README.md#visa-produit-et-clôture-du-18-décembre-2026) dans leur périmètre de banc.
La comparaison porte sur les sources et preuves versionnées. La base documentaire
`e20fe5d0e1d44328474ea72c782d4d49d0437cc5` inclut le visa du socle Lot 4. Les octets des lots
privés et les extraits détaillés restent sous la garde du banc.

| Pièce réutilisée | Portée de la preuve |
| --- | --- |
| [MEP-010](../../../operations/sqlite/contention-validation.md) à `6ed187e5fc3978431e9926d8a4851f65519f556b` | 11 cas multiprocessus par environnement, gardes, reprises autorisées, refus, rollback et absence de rejeu SMTP. Pour TEC-09, corroboration des mécanismes BUSY et rollback. |
| [MEP-040](../../../operations/sqlite/critical-conflicts-validation.md) à `b7e3242de674d31a752d703c79a203a7e7c9b2b2` | 21 ordres × 2 environnements. Réemployer les faits effectivement observés et les assertions de chaque cas comme oracles. Les deux tests d’archivage ajoutés depuis sont hors des 21. |
| [S10 / ORG-004](../../../backlog/planning/realisation-org-004/preuves.md) à `9d8cc6f45a709422a2206fd5322ff320c9a8dbd3` | 11 variantes × 2 environnements. Preuves d’organisation pour F6 et oracles de provenance, d’intégrité et de refus distingués des ordres TEC-09. |
| [Kit 071 v1.0.1 et reçus](../inventaire.md#vérification-du-lot-mep-071-v101) | Trois témoins partiels TEC-09 et preuves TEC-08 déjà produites. Le catalogue permet de préparer les autres passages. |
| [Lot 4 approuvé](../lot-4/README.md#décision-produit-du-14-décembre-2026) | 39 points O07 indexés et vérifiés sur banc. Réutiliser les points fermés comme références, ou reconstituer les états voulus sur poses neuves. Les gestes de constitution et E1–E3 apportent des oracles indépendants. |

Diff ciblé des sources entre les SHA historiques et la base Lot 5. Les gardes MEP-010, le service de
récupération et le test de sécurité du rejeu concordent. Le fichier des cas worker a évolué. Les trois
fichiers du banc S10 cités par le Lot 1 et l’auxiliaire d’inspection concordent. Les cas, le processus
et le test MEP-040 ont reçu les deux variantes d’archivage et le code correspondant. Des entrées
applicatives, dont les vues de passation, le Journal et les notifications, ont évolué depuis MEP-040.
À la remise, rapprocher chaque preuve du candidat exact, des entrées du cas et de son environnement,
selon la [politique de réemploi](../../validation-costs.md). Les campagnes historiques attestent leurs
propres SHA. Le bilan ne valide aucune cellule du [PV cible 071](../../mep-071/pv.md).

## Décision produit du 14 décembre 2026

Le produit approuve l’option A et autorise la publication de ce dossier documentaire.
Le réemploi des preuves historiques garde la portée et les conditions de rapprochement
documentées. Le [tableau des 21 ordres](ordres.md) conserve les estimations individuelles des
18 compléments pour arbitrage ultérieur, **49 à 77 h (7 à 11 j-p)** avec la préparation commune.
Chaque décision devra identifier l’ordre, le fait requis, les preuves acceptées et le coût.

Le [mandat ciblé TEC-08](mandat-tec-08.md) est soumis pour confirmation expérimentale puis,
si elle conclut, correction de l’anomalie `skipped`/`discarded` sur les deux variantes de
récupération. Son lancement requiert un visa distinct. Les options B et C restent non
autorisées et **R3 demeure bloqué**. Les marqueurs entre deux pairs, les états fermés du Lot 4
et le témoin G-R ne permettent pas de classer les commits pendant O07. Le
[constat du Lot 1](../lot-1-capture.md) s’applique. Aucun statut canonique ne change.

## Suite du raffinement du 18 décembre 2026

Le [backlog de remise](../../../backlog/planning/mess-10-residuel.md) distingue les preuves du chantier
TEC-08 et leur intégration dans la remise. Les [décisions actualisées](../arbitrages.md) s’appuient
sur les coûts par ordre et les gardes ci-dessus. Aucun visa supplémentaire par cette mise à jour.

## Revue documentaire

La lecture préalable a couvert le mandat, le dossier canonique, les sources du kit et les
pièces historiques. Le seul changement porte sur le dossier autonomie MESS et son renvoi
dans le plan. La revue du README produit, des règles, de la charte, de la DoD, de la stratégie
de tests et de l’architecture/API/OpenAPI ne relève aucun impact dans ces documents.
Le diff ne touche aucun exécutable, contrat, schéma, droit ou parcours. Les dépendances de
ce dossier sont ses sources documentaires et le catalogue des scénarios.
Le [plan documentaire](../../validation-costs.md) contrôle ces liens, la cohérence des références,
la limite des lignes, les conflits et les secrets. Les suites backend, frontend, E2E, leurs
couvertures et une campagne de banc sont hors plan. La clôture suit le pré-push, la réussite
de la CI du SHA publié et la synchronisation sûre de main.
