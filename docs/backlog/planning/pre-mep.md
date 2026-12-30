# Backlog opérationnel — chemin vers une version installable MESS

Suivi actualisé le 2026-12-18 après la refonte du 2026-11-14 sur `c82f4e4`. Consulter les [sources](../README.md#source-fonctionnelle-détaillée), le [registre canonique](../tracking/pbis.md), les [indicateurs](../synthese.md) et les [aptitudes](mess-dependances.md).
Les huit PBI Job 1, MEP-041 archivé et le jalon MEP-035 restent hors du dénominateur actif.

## Préparation de la remise en cohérence — 2026-11-14

- Périmètre : examiner les 96 PBI et corriger leurs sources, dépendances, registres et vues de pilotage.
- Objectif : retirer les validations externes non demandées et les lancements obsolètes qui empêchent la réalisation.
- Effets attendus : profil technique de référence testable, résultats bornés et prochains PBI immédiatement exécutables.
- Risques : préserver les réalisations, décisions produit, historique, chantier ORG-004 et qualification du site réel.
- Vérification : rapprochement sources/registre, critères/refus et graphe sans cycle ; liens et gates documentaires.

Préparation consignée avant les corrections. Aucun travail applicatif ni fichier technique modifié ; les
sources et le suivi sont le livrable demandé. Le README est relu pour impact public et liens de pilotage.

## Règle de lancement

**Prêt** signifie résultat et refus assez définis, entrées réellement consommées disponibles ; commencer
la réalisation directement depuis la source, sans nouvel audit préalable. **Non prêt** nomme l’entrée
manquante ; on ne remplace pas une capacité entière par un inventaire préparatoire. Ouvert/Bloqué restent
les statuts du registre ; l’aptitude n’en crée pas de nouveaux. Une clôture reste une décision distincte.

Le [profil REF-WIN-01](../../operations/installation-prerequisites.md#profil-technique-de-référence-ref-win-01)
est une convention de réalisation, pas une homologation MESS. D01–D09 sont des axes de contrôle sans neuf
approbations externes. MEP-054 définit des paramètres, MEP-057 fige versions/ABI/empreintes ; ils n’attendent
plus la clôture de MEP-055. MEP-022 définit opérations et mesures sans SLA externe supposé.
Un banc qualifié ne qualifie que ce banc ; l’accès au site réel reste nécessaire pour le GO MESS.

<a id="actions-immédiatement-exécutables-et-porte-de-sélection"></a>

## Capacités publiées et entrées encore nécessaires

Le [cahier technique MEP-031](../../quality/technical-acceptance.md#clôture-fonctionnelle-approuvée-le-2026-11-30) et le [profil MEP-055](../../operations/installation-prerequisites-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) ont leurs décisions documentaires. L’admission I01 du runtime externe et les PV de qualification I03 restent à établir.
La [clôture de TEAM-006](../../architecture/teams-api.md#clôture-fonctionnelle-team-006) est approuvée le 2026-11-30. La [clôture d’ORG-004](realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01) est approuvée le 2026-12-01.

| PBI / capacité | Aptitude actuelle |
| --- | --- |
| [MEP-024 — Assemblage reproductible](../../operations/autonomous-package/qualification.md) | Assemblage partiel publié. I01 empêche la remise installable. I03 reste à qualifier. |
| [MEP-060 — Préflight et chemins persistants](../../operations/installation-prerequisites.md#préparation-du-changement--finalisation-indépendante-de-mep-060) | Contrôles, préparation et refus éprouvés sur banc avec le package 024 et la configuration 021. Droits et chemins à confirmer sur cible (I03). |
| [MEP-061 — Pose locale des composants](../../operations/installation-components.md#preuves-et-qualification-restante) | Pose hors ligne et reprise éprouvées sur banc. Exécution qualifiante avec le runtime admis sur cible (I01/I03). |
| [MEP-062 — SQLite et Superadmin](../../operations/installation-database.md#preuves-sur-banc-et-qualification-cible) | Migrations, bootstrap explicite, relance et refus éprouvés sur banc. Validation sous les identités et ACL cibles (I01/I03). |
| [MEP-025 — Diagnostic d’installation](../../operations/installation-diagnostic.md#preuves-sur-banc-et-qualification-cible) | Sondes et refus F13 éprouvés sur banc. Succès de l’entrée publique à vérifier avec le runtime admis et les services réels (I01/I03). |
| [MEP-028 — Guide d’installation](../../operations/installation-guide.md) | [Clôture approuvée le 2026-12-05](../../operations/installation-guide-validation.md#clôture-fonctionnelle-approuvée-le-2026-12-05). Admission du runtime et qualification cible ouvertes. |
| [MEP-066 — Guide d’exploitation](../../operations/operations-guide.md#clôture-fonctionnelle-approuvée-le-2026-12-11) | Clôture approuvée sans dérogation le 2026-12-11. I01, I03, recettes finales et décisions contractuelles C11 ouvertes. |
| [MEP-065 — Retour de version](../../operations/installation-rollback.md#clôture-fonctionnelle-approuvée-le-2026-12-11) | Clôture approuvée sans dérogation. Réalisation le 2026-12-10. I01, I03 et MEP-072 ouvertes. |
| [MEP-029 — Reprise et reconstruction applicative](../source/mess/f16.md#mep-029--documenter-le-transfert-le-fork-et-la-licence-apache-20) | Licence et notices MEP-006 et reconstruction du package MEP-024 acquises. [Clôture approuvée le 2026-12-04](../../operations/autonomous-package/fork-reconstruction.md#clôture-fonctionnelle-approuvée-le-2026-12-04). |
| [MEP-023 — Actualiser le README et l’architecture](../source/mess/f11.md) | [Clôture approuvée le 2026-11-30](#clôtures-fonctionnelles-approuvées-le-2026-11-30). |
| [MEP-056 — Actualiser le backlog](../source/mess/f11.md) | [Clôture approuvée le 2026-11-30](#clôtures-fonctionnelles-approuvées-le-2026-11-30). |

L’assemblage applicatif, le préflight, la pose, l’initialisation et le diagnostic sont publiés dans
leur périmètre indépendant, tel qu’éprouvé sur banc. I01 porte l’admission du runtime externe.
I03 porte la qualification du candidat avec ce runtime sur l’hôte MESS et sous ses conditions
d’exploitation. La clôture fonctionnelle relève d’une décision distincte, consignée au registre.

## Chemin technique et travaux parallèles

Pour MESS 1.0, utiliser le [backlog résiduel et les estimations](mess-10-residuel.md),
le [schéma de réalisation](../../quality/autonomie-mess/plan-realisation.md#ordre-et-capacité)
et les [arbitrages R3, TEC-16 F3 et lot 5](../../quality/autonomie-mess/arbitrages.md).
Le [passage technique 9c](../../quality/autonomie-mess/lot-9/resultats-9c.md) est soumis au visa produit. L’indépendance humaine et les réserves de banc restent à arbitrer avant le gel en 9d.
Le MESS porte les qualifications propres au site. La remise ne vaut pas GO.
La séquence ci-dessous décrit les dépendances de qualification des PBI.

1. **Distribution**. Traiter I01 pour l’admission du runtime de MEP-024. I02 reste traitée sur le sous-artefact C2 qualifié. I03 demeure à vérifier sur l’environnement cible.
2. **Installation**. Les étapes publiées suivent 058 + 059 + 021 + 022 → 024, puis 060 (avec
   021) → 061 → 062 → 025. Le diagnostic 025 fournit à 063 les vérifications des commandes workers.
   L’automatisation et la supervision relèvent de 063. Le candidat final intégrera ces capacités à leur livraison.
3. **Exploitation**. La sauvegarde 064 et le retour de version 065 sont acquis. Les preuves sur banc
   de 063, 026 et 027 sont disponibles. Le guide d’exploitation 066 est réalisé et la recette 072
   reste ouverte. Les clôtures de 028 et 029 couvrent le guide d’installation et la reconstruction.
4. **Candidat final** : réassembler 024 avec le build courant, services et outils de reprise désormais
   livrés. Identifier SHA/version/manifeste/empreintes, profil mesuré et configuration expurgée. Aucun outil futur déclaré présent.
5. **Recettes** : 025 + 028 + 031 → 032 (vierge), puis 032 + 063 + 030 → 068 (usage sans Internet).
   033/069/070 et 034/071/072 peuvent ensuite avancer en parallèle sur clones identifiés du même candidat,
   chacun avec ses propres prérequis et vrais refus. C’est une qualification, pas du développement caché.
6. **MEP-035** : PV du candidat et site réellement disponibles, guides, F01–F20, arbitrages applicables
   et qualification exhaustive du SHA exact satisfaits ; décision GO/NO-GO attribuée et explicite.

Le chemin 054→021 et 057→058/059 converge au package ; sa durée dépend des capacités disponibles,
pas de neuf signatures. Les dépendances techniques de livraison figurent dans les sources ; un ordre
recommandé ou la préparation d’un guide ne crée aucune attente supplémentaire.

## Décisions qui restent réellement nécessaires

| Sujet | Point précis / options à approuver | Effet limité |
| --- | --- | --- |
| ARB-ORG-005 / ORG-004 — décision rendue | Responsable produit le 2026-11-14 : A/R01–R09 approuvées, R03 sous rétentions existantes ; aucune validation externe MESS ni repli D | [ORG-004 réalisé le 2026-12-01](realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01) ; 033/GO vérifient la protection du candidat |
| C01/C02 | Collecte/reprise nom/prénom et lien mail/login ; conserver ou réviser explicitement champs mutables et droits actuels FEAT-004 | USER-002/003 complets non prêts ; USER-001 historique conservé |
| C03 | Projection Coach minimale dédiée ou contexte existant seulement ; données et accès précis à choisir | ORG-002 complet non prêt ; Viewer conserve Results selon concepts |
| C05 — décidé | [Décision et fiches approuvées le 2026-11-30](../source/00-arbitrage-c05-reactivation-equipes.md). [I1 qualifié le 2026-12-02 et PLAN-002/NOTIF-002 clôturés](arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). Annulation des intentions et modalités d’I3 réservées | Le prérequis I1 est levé. Mandat distinct pour TEAM-007, puis TEAM-007 et PLAN-003 qualifiés avant mise à disposition complète |
| C21 | Acceptation visuelle et inclusion au candidat du correctif déjà publié `eede631` | Aucun nouveau PBI ou développement présumé ; CI ne décide pas l’esthétique |

C11 : objectifs contractuels éventuels et titulaires du **site réel** à établir avant promesse de service
ou exploitation de ce site ; protocoles techniques de référence et outils ne les attendent pas.
C12 : absorption de MEP-056 demeure une option facultative ; conserver le contrôle existant ne demande
aucune décision nouvelle. Les 18 Features sans PBI restent non raffinées ; aucun ajout au périmètre de MEP.

## Clôtures fonctionnelles approuvées le 2026-11-30

Le responsable produit approuve les clôtures de MEP-023, MEP-056 et MEP-064 le 2026-11-30. Le [registre E03](../tracking/mess-e03.md) consigne ces décisions.

- **MEP-012.** [C06 approuvé et clôture fonctionnelle](../../quality/mep-012/cloture.md) selon les critères Git/CI révisés, avec G05 non vérifié et accepté comme non bloquant. F04 reste requise au GO.
- **MEP-023.** Alignement du README et de l’architecture publié dans `560eae2`, puis ajusté dans `e00f25df58812a1fb692a91e0a5f07fdf620ffcd`. [Qualification documentaire](../../quality/mep-023-validation.md) · [Quality Gate 46433338146](https://github.com/GaranceRichard/assess-teams/actions/runs/46433338146).
- **MEP-056.** Rapprochement du suivi publié dans `df076b1f03ff837352eb50b91d32e277cc4584cc`. [Quality Gate 46433114748](https://github.com/GaranceRichard/assess-teams/actions/runs/46433114748).

- **MEP-064.** [Clôture de la sauvegarde cohérente SQLite](../../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) sur la réalisation `8b822087`, le correctif `507c7e0` et la [CI 46517408789](https://github.com/GaranceRichard/assess-teams/actions/runs/46517408789). La restauration, le rollback et la recette de reprise restent à qualifier.

La [qualification exhaustive 46505253366](https://github.com/GaranceRichard/assess-teams/actions/runs/46505253366) a réussi sur `e00f25df58812a1fb692a91e0a5f07fdf620ffcd`, qui contient les deux réalisations. I01 et I03 restent ouvertes.

## Proposition de clôture MEP-056

Cette proposition retrace le suivi avant l’approbation du 2026-11-30.

MEP-021 et MEP-022 fournissent le contrat publié. Le lot du 30 novembre rapproche les capacités et preuves
avec le registre et ses vues, conserve les identifiants, les décisions et les dépendances, et maintient les limites
d’installation et de recette. Le contrôle structurel vérifie la cohérence des vues et du registre.
La clôture MEP-056 est proposée après le pré-push et la CI du SHA documentaire, pour décision distincte
du responsable produit. Son statut et sa date relèvent du [registre E03](../tracking/mess-e03.md).

## Revue documentaire et livraison — refonte du 2026-11-14

Les 58 réalisations et leurs dates restent acquises ; EPIC-012 est complet pour ses 17 PBI raffinés.
Les audits datés restent historiques ; ce plan et les sources corrigées remplacent leurs conseils de lancement.
ORG-004/ARB-ORG-005 et le worktree parallèle ne sont pas modifiés. README, règles agents, charte, DoD,
stratégie, architecture et contrat API sont relus ; aucune évolution applicative, migration ou règle de gate.
Le README public garde ses entrées valides et ses capacités exactes : aucune modification artificielle.
Préparation réellement effectuée avant corrections ; aucun écart de procédure ni approbation humaine supposée.
Vérification : 96 sources/96 lignes de registre, 38 résultats/refus/prérequis/preuves couverts ; graphe sans
cycle, 58 contrats réalisés et ORG-004 conservés littéralement, seul statut modifié MEP-055 sur accord.
quality:targeted final réussi en documentation seule, zéro échec ; 905 liens locaux vérifiés, maximum
199 lignes ; diff --check conforme, aucun secret ni artefact ajouté. Aucun résultat de recette MESS déduit.
Tests backend/frontend/E2E, couverture et génération OpenAPI non applicables au seul diff documentaire.
Publication : quality:targeted, commit, npm run publish, pré-push bloquant, CI du SHA exact et fast-forward
sûr du main principal ; nettoyage du seul worktree et de la seule branche terminés, aucune PR.

Suite ORG-004 du 2026-11-14 : la décision produit ci-dessus complète ce plan après sa refonte. Les
mentions de conservation littérale d’ORG-004 dans la revue du mandat précédent restent historiques ;
les conventions et autres dépendances de ce mandat sont conservées. Aucun PBI n’est clôturé ici.

## Clôtures approuvées — 2026-11-16

Clôtures 054/057/022 approuvées, critères/refus/DoD et CI des réalisations
vérifiés sur leurs preuves existantes, après correction MEP-022 publiée et CI verte. Seuls ces trois
statuts/dates changent ; 61/96 réalisés, 35 non réalisés, MESS 33/62. Aptitudes recalculées sans nouvel arc.
Revue README, règles, charte, DoD, tests, architecture/API : aucun impact public ou technique ; gates
strictement documentaires. Les décisions, historiques et réserves I01–I03 restent conservés.

Contrôles de clôture : PASS, seules les trois transitions/dates autorisées parmi 96 entrées ;
62 statuts/dates MESS alignés avec la vue dérivée, 35 aptitudes non réalisées et 404 liens locaux vérifiés.
Critères F10/F11/F12 et texte I01–I03 identiques ; quality:targeted documentaire réussi, zéro échec.


## Clôture MEP-059 approuvée — 2026-11-17

La décision fonctionnelle valide les wheels et les refus sur `695f2be` et sa CI exacte réussie.
Le registre porte la date effective d’approbation du 2026-11-17. Les indicateurs courants atteignent
62/96 réalisés, 34 non réalisés, MESS 34/62, E03 4/19 et F12 2/4.
I01 et I03 sont intégralement conservées dans les [preuves de clôture](../../operations/python-wheelhouse/qualification.md#clôture-fonctionnelle-approuvée--2026-11-17).
À la date de cette décision, MEP-024 attendait encore 058 et 021 et les réserves du candidat de distribution restaient à traiter. L’état courant figure dans le tableau des capacités publiées.

## Clôture MEP-021 approuvée — 2026-11-19

Le responsable produit approuve la [qualification finale](../../operations/configuration/unique-closure.md).
Seul MEP-021 passe à Réalisé, au 2026-11-19 ; 63/96 réalisés, MESS 35/62, E03 5/19, F10 2/2.
023/056/064 deviennent prêts sans changement de statut, de périmètre ou de dépendance.

## Rapprochement global — 2026-11-19

[96 PBI examinés, divergences et arbitrages](reconciliation-20261119/README.md).
MEP-058 est Réalisé sur décision publiée dans f9cf91f ; ses preuves C2 et limites sont conservées.
I02 est traitée pour ces octets, sans package complet ni cible MESS qualifiée. MEP-031 a un cahier
préparatoire publié ; sa finalisation/qualification ne se déduit pas de la seule rédaction.
Les anciens constats et décomptes datés de ce plan restent historiques.
