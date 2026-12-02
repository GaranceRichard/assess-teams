# Périmètres livrés, écarts et qualifications

Complément des sources d’Epics, actualisé au 2026-12-02. Les [96 diagnostics historiques](../planning/audit-20261027/matrice.md)
restent analytiques ; les [registres](../tracking/pbis.md) portent statuts et dates. Le [plan courant](../planning/pre-mep.md)
et les [aptitudes](../planning/mess-dependances.md) remplacent leurs conseils de lancement obsolètes.
Les [indicateurs courants](../synthese.md) sont calculés depuis le registre.

## Produit : acquis et deltas bornés

| PBI / capacité | Acquis conservé | Delta ou décision réellement nécessaire |
| --- | --- | --- |
| USER-001 — Création | Réalisation historique du contrat livré | Collecte/reprise nom/prénom/mail et lien mail/login C01 ; aucune réouverture de USER-001 |
| USER-002 — Consultation | Liste et scopes livrés | Détail/identité complète après C01/C02 ; choix produit explicites, pas nouvel audit |
| USER-003 — Modification | Édition et autorisations FEAT-004 livrées | C02 réconcilie les critères de delta proposés avec la matrice ; aucune capacité supprimée par inférence |
| ORG-002 — Consultation | Admin/Superadmin livrés, Viewer via Results | Projection minimale Coach C03 à décider ; aucun serializer administratif ouvert implicitement |
| ORG-004 — Suppression | A/R01–R09 approuvées par le responsable produit le 2026-11-14 ; [registre](00-arbitrages-organisations.md#arb-org-005--états-et-cycle-de-vie-dune-organisation) | [Clôture fonctionnelle approuvée le 2026-12-01](../planning/realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01) ; qualification S01–S11 et correctif CA09 publiés |
| TEAM-002/003 — Liste et détail | C04 décidé ; clôtures distinctes approuvées le 2026-11-13 | Aucun travail supplémentaire déduit de ce mandat |
| TEAM-005 — Archivage | Clôture approuvée le 2026-11-13, refus du second archivage et historique prouvés | Aucun changement, acquis utilisable par TEAM-006 |
| TEAM-006 — Archives | [Liste dédiée publiée et qualifiée](../../architecture/teams-api.md#clôture-fonctionnelle-team-006) selon C04, avec vide, détail et vrais refus | Clôture approuvée le 2026-11-30, filtre Logs conservé |
| TEAM-007 — Réactivation | Identité, archivage et [protection des échéances PLAN-002](../planning/arbitrage-c05/qualification-plan-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02) acquis | [C05 approuvé le 2026-11-30](00-arbitrage-c05-reactivation-equipes.md). Qualification conjointe de PLAN-002 et NOTIF-002 avant engagement. Blocage durable après activation et PLAN-003 avant mise à disposition complète |

Les critères de delta USER-003 contradictoires avec FEAT-004 sont marqués **proposés, non approuvés**
dans leur source. Les décisions préciseront champs/cibles/droits avant réalisation ; les capacités livrées
restent conservées. Les Features sans PBI ne deviennent pas réalisées par proximité avec ces acquis.

<a id="ux--qualifier-lexistant-avant-toute-correction"></a>

## UX réalisée et preuve cible distincte

EPIC-012 compte **17/17 PBI raffinés réalisés** : notation F05, résultats F06, dashboard/pilotage F07,
responsive/états F08 et thèmes F09. Le [registre E02](../tracking/mess-e02.md) conserve critères, preuves,
clôtures et dates ; aucun ancien titre « améliorer » ne justifie de les relancer.
MEP-015 est réalisé le 2026-11-02 ; MEP-047 et MEP-048 ont leurs clôtures approuvées.
La dérogation D01 de MEP-018 est conservée et ne concerne pas les axes D01–D09 du profil d’installation.
Les mesures et tests locaux ne remplacent pas les recettes MEP-069/070 ni les essais complémentaires du site.

C21 reste un suivi visuel distinct, sans PBI nouveau : correctif technique publié dans main `eede631`,
acceptation utilisateur et inclusion au candidat à décider. CI et mesures ne valent pas acceptation esthétique.

## MESS : acquis, limites et résultats attendus

| PBI / groupe | Sortie opérationnelle et limite |
| --- | --- |
| MEP-012 / MEP-043 | [C06 résolu le 2026-11-30](../../quality/mep-012/cloture.md) : MEP-012 réalisé selon les critères révisés ; push direct, CI après intégration et G05 non vérifié accepté comme non bloquant |
| MEP-055 | [Contrat REF-WIN-01, contrôle et refus publiés](../../operations/installation-prerequisites-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30) ; I01/I03 bornent l’admission et la qualification de site |
| MEP-054 / MEP-022 | **Réalisés le 2026-11-16** : [preuves et décision](../tracking/mess-e03.md), contrat et définition seulement ; aucun SLA ni outil futur acquis |
| MEP-021 | **Réalisé le 2026-11-19** : [qualification et clôture approuvée](../../operations/configuration/unique-closure.md), source commune et refus avant effet ; aucune recette de site MESS déduite |
| MEP-057/058/059/024 | 057 **Réalisé le 2026-11-16** : inventaire et refus, I01–I03 conservées ; 059 **Réalisé le 2026-11-17** sur `695f2be`, I01/I03 conservées ; 058 **Réalisé le 2026-11-19** : [clôture approuvée et preuves C2](../../operations/frontend-distribution/qualification.md#clôture-fonctionnelle-approuvée--2026-11-19), 024 partiel publié ; I01 empêche la remise installable |
| MEP-060/061/062/025 | Préflight, pose hors ligne, migrations/bootstrap et diagnostic ; bootstrap développeur ne prouve aucune installation cible |
| MEP-063/064/026/027/065 | [Sauvegarde MEP-064 clôturée le 2026-11-30](../../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30). Restauration MEP-027, exercice MEP-072, services, upgrade et rollback gardent leurs propres preuves et prérequis |
| MEP-023/028/066/029 | Documents des commandes réelles et reconstruction du package ; guides indépendants de MEP-023 |
| MEP-031 | [Cahier publié et accepté](../../quality/technical-acceptance.md#clôture-fonctionnelle-approuvée-le-2026-11-30). Les 17 verdicts TEC restent `Non exécuté`. |
| MEP-056 | Contrôle sources/registre/synthèse après 021/022 dans les documents existants ; C12 facultatif, aucun rapport ni PBI supplémentaire |
| MEP-032/068 | PV d’installation vierge puis autonomie hors Internet sur profil/hôte/candidat identifiés ; site MESS absent jamais qualifié |
| MEP-033/069/070 | Recettes métier/UX par rôle et vrais refus ; 033 vérifie la politique destructive effectivement décidée et appliquée |
| MEP-034/071/072 | Sécurité/isolation, charge SQLite et reprise sur clones ; intégrité obligatoire, mesures et limites sans promesse de capacité MESS |

Le [profil technique de référence](../../operations/installation-prerequisites.md) est une convention de
réalisation. Les analyses D01–D09 sont utiles, leurs approbations externes ne sont pas des prérequis.
L’absence d’un environnement réel empêche sa qualification, pas le développement de l’outillage.
Versions exactes, ABI et droits sont figés par 057 ; protocole de mesure par 022 ; les PV restent distincts.

## Décisions ouvertes et frontières à préserver

| Question | Autorité et consommateurs réels |
| --- | --- |
| ARB-ORG-005 — décidé | Responsable produit le 2026-11-14 : A/R01–R09 sous rétentions existantes, sans validation externe MESS ni repli D ; ORG-004 autorisé puis 033/034 et GO vérifient la politique effective sur candidat |
| C01/C02 | Produit : collecte/reprise identité, lien mail/login, champs/cibles/droits ; USER-002/003 complets non prêts |
| C03 | Produit : projection Organisation Coach pour ORG-002. C04 déjà décidé |
| C05 — décidé | [Décision du 2026-11-30](00-arbitrage-c05-reactivation-equipes.md). Six fiches inscrites. TEAM-007 non prêt avant I1 et mise à disposition avec PLAN-003. Annulation des intentions et modalités de reprise explicite réservées |
| C06 — décidé | Responsable produit le 2026-11-30 : [critères et clôture de MEP-012 approuvés](../../quality/mep-012/cloture.md) ; F04 reste requise au GO |
| C11 | Le projet définit les opérations et mesures de référence ; seuls engagements éventuels et titulaires du site réel restent à décider avant promesse/exploitation réelle |
| C12 | Absorption éventuelle de 056 non approuvée ; conserver le contrôle existant ne bloque aucun développement |
| C21 | Produit/UX avec utilisateur : acceptation visuelle et inclusion du correctif déjà publié ; aucun rattachement PBI inventé |

Les **18 Features sans PBI propre restent non raffinées**. Affectations courantes ≠ historiques datés ;
planning courant ≠ calendrier général ; snapshots/longitudinal par lignée ≠ tendance ou évolution calculée.
Partage, agrégation et politiques de destruction ne sont pas décidés par le présent mandat.
Aucune extension implicite de la première MEP ni suppression d’exigence de sécurité/intégrité/hors ligne.

[Rapprochement global du 19 novembre](../planning/reconciliation-20261119/README.md) : les constats
code/tests/preuves et les décisions attendues sont explicités pour les 96 PBI, sans clôture supplémentaire.
