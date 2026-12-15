# Lot 5 — Réemploi des preuves de concurrence

**Option A soumise au visa produit avant publication. R3 reste bloqué.**

[Plan canonique](../plan-realisation.md) · [Arbitrages du Lot 1](../lot-1.md) ·
[Les 21 ordres et leurs arbitrages](ordres.md) · [TEC-08 et les 22 cas S10](tec-08-s10.md)

## Mandat et méthode

Le lancement du 14 décembre 2026 couvre la revue sur pièces de C1 à C4 et le réemploi S10 pour F6.
Les points de départ du Lot 4 sont exploités via leurs fiches, leurs dictionnaires et leurs oracles.
Les restaurations J2/J3 dépendantes d’O08 relèvent des [suites R1](../mandat-o08.md#suites-de-r1-pour-le-lot-4).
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

## Décisions à rendre

1. Viser ce dossier documentaire et autoriser sa publication par le circuit du dépôt.
2. Pour chaque ligne TEC-09, accepter la correspondance historique dans sa portée, puis décider si
   le fait résiduel est obligatoire sur cible. Trois lignes ont un chemin documenté avec l’existant.
   Pour les 18 autres, accepter, différer ou refuser individuellement la proposition B chiffrée.
   Un fait requis sans preuve maintient la ligne bloquée. Le total conditionnel des 18 compléments est
   de **49 à 77 h (7 à 11 j-p)** avec la préparation commune, avant les arbitrages TEC-08.
3. Arbitrer distinctement les compléments TEC-08, dont la correction du kit pour
   `password_reader_recheck` et `password_writer_recheck`. Le désaccord d’attendu est confirmé sur
   le chemin du code, pour une demande admissible qui subsiste après désactivation du compte.
4. Viser le bordereau de réemploi S10 et ses conditions de rapprochement sur le candidat. Toute
   nouvelle course cible exige une obligation nommée et un mandat individuel.

Chaque décision B devra identifier l’ordre, le fait requis, les preuves déjà acceptées, le coût
retenu et l’autorisation sur clone. Les propositions sont en attente. Les options B et C sont hors
mandat et aucun développement d’instrumentation n’a été réalisé. Les marqueurs entre deux pairs,
les états fermés du Lot 4 et le témoin G-R ne permettent pas de classer les commits pendant O07.
Le [constat du Lot 1](../lot-1-capture.md) et le blocage R3 s’appliquent.

## Revue documentaire

La lecture préalable a couvert le mandat, le dossier canonique, les sources du kit et les
pièces historiques. Le seul changement porte sur le dossier autonomie MESS et son renvoi
dans le plan. La revue du README produit, des règles, de la charte, de la DoD, de la stratégie
de tests et de l’architecture/API/OpenAPI ne relève aucun impact dans ces documents.
Le diff ne touche aucun exécutable, contrat, schéma, droit ou parcours. Les dépendances de
ce dossier sont ses sources documentaires et le catalogue des scénarios.
Le [plan documentaire](../../validation-costs.md) contrôle ces liens, la cohérence des références,
la limite des lignes, les conflits et les secrets. Les suites backend, frontend, E2E, leurs
couvertures et une campagne de banc sont hors plan. Le pré-push et la CI du SHA exact sont dus
après visa et publication.
