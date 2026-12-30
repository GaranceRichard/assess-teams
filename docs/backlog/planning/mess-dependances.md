# Dépendances et disponibilité du backlog

État courant du 2026-12-18 ; [ordre par valeur](pre-mep.md), [sources](../README.md#source-fonctionnelle-détaillée)
et [registre canonique](../tracking/pbis.md). Cette vue couvre les **24 PBI non réalisés**. Les 80 PBI réalisés
restent acquis, avec leurs critères, preuves et dates. Les attentes documentaires des anciens audits ne
s’ajoutent pas aux champs Dépendances des sources. « Prêt » est une aptitude de planification.

Le [raffinement MESS 1.0](mess-10-residuel.md) distingue les entrées de préparation des lots 5 à 9
et les prérequis de recette ci-dessous. [Arbitrages et charges](../../quality/autonomie-mess/arbitrages.md)
et [convergence vers la remise](../../quality/autonomie-mess/plan-realisation.md#ordre-et-capacité).

## Relations corrigées et contraintes conservées

| Relation / sujet | Nature | Effet courant |
| --- | --- | --- |
| D01–D09 → développement MESS | Approbations externes artificielles supprimées | Axes d’analyse conservés ; [REF-WIN-01](../../operations/installation-prerequisites.md) fournit la convention de référence ; site réel non qualifié |
| MEP-054 → MEP-055 | Dépendance de clôture supprimée | Schéma paramétrable après inventaire 036 ; pas besoin des valeurs réelles d’un site |
| MEP-057 → MEP-055/054 | Dépendances supprimées | Inventorier/figer runtime, ABI, serveur et droits après 006 ; aucune dépendance à la forme du futur chargeur |
| MEP-022 → MEP-055/054 | Dépendances supprimées | Définir opérations, rôles et mesures sur référence après 042 ; pas de SLA externe imposé |
| MEP-064 → MEP-025 | Attente d’installateur supprimée ; entrée remplacée par 021 | Sauvegarde sur vraie SQLite de référence après configuration 021 et opérations 022 ; PV cible en 072 |
| MEP-028/066 → MEP-023 | Attente entre documents supprimée | Guides consomment les commandes livrées ; alignement README dans la DoD, pas un verrou technique |
| MEP-024 → services futurs | Cycle logique évité dans les critères | Assemble les outils livrés au SHA ; réassemblage final avec 063/065, aucun outil absent présumé présent |
| MEP-028 → MEP-025 | Guide fondé sur les capacités publiées et les preuves de banc | [MEP-028 clôturé le 2026-12-05](../../operations/installation-guide-validation.md#clôture-fonctionnelle-approuvée-le-2026-12-05). I01 et I03 restent ouvertes. |
| MEP-029 → MEP-024 | Dépendance bornée à la reconstruction du package applicatif | [MEP-029 clôturé le 2026-12-04](../../operations/autonomous-package/fork-reconstruction.md#clôture-fonctionnelle-approuvée-le-2026-12-04) ; admission du runtime et qualification de l’installation traitées dans leurs propres critères |
| MEP-031 → tous les outils futurs | Aucun arc ajouté | Cahier après 022/039 ; procédures exactes finalisées avant essai par leur consommateur |
| MEP-034 → MEP-043 | Retrait antérieur conservé | Qualification applicative indépendante de la gouvernance Git ; F04 au GO selon décision acquise |
| MEP-012 / C06 | [Décision du responsable produit le 2026-11-30](../../quality/mep-012/cloture.md) | MEP-012 réalisé selon les critères révisés, G05 non vérifié accepté ; F04 reste exigée au GO |
| C12 / MEP-056 | Option de restructuration, aucun blocage | Conserver son contrôle de cohérence après 021/022 ; absorption seulement sur décision explicite |
| UX → installation entière | Ordre recommandé, pas dépendance | Les 17 PBI UX réalisés ne sont pas relancés ; CI sélective et qualification exhaustive restent distinctes |

Les sources F10–F17 et les vues dérivées portent les mêmes prérequis. Les versions/ABI, l’intégrité SQLite,
la sécurité, la distribution hors Internet, les commandes réellement livrées et les PV restent obligatoires.
Un site absent est un obstacle réel pour sa recette et son GO, pas pour développer le profil de référence.

## Aptitude des 24 PBI ouverts

Chaque lien renvoie à la fiche qui porte résultat observable, périmètre, critères et vrais refus. La preuve
attendue permet une **proposition** de clôture ; aucun document seul ni code présent ne vaut acceptation.
Les dépendances canoniques restent dans les sources. La vue distingue les entrées techniques disponibles et les preuves encore attendues pour la qualification ou la clôture.

| PBI / capacité | Aptitude actuelle / entrée manquante réelle | Preuve de sortie attendue |
| --- | --- | --- |
| [USER-002 — Consultation](../source/01-identites.md) | Non prêt : C01/C02 sur identité et droits ; liste livrée conservée | Détail/champs et refus par rôle, API/UI/OpenAPI après décision |
| [USER-003 — Modification](../source/01-identites.md) | Non prêt : C02 et delta USER-002 ; critères divergents explicitement proposés | Champs approuvés, atomiques, absence d’élévation et régression API/UI |
| [ORG-002 — Consultation](../source/05-organisations.md) | Non prêt : projection Coach C03 ; Admin/Superadmin livrés | Projection décidée et refus, sans serializer administratif divulgué |
| [TEAM-007 — Réactivation](../source/02-equipes.md) | [Prérequis I1 levé](arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02). Réalisation sur mandat distinct | Même identité, listes et protections durables. PLAN-003 requis à la mise à disposition |
| [PLAN-003 — Nouveau plan du même modèle](../source/03d-planification-c05.md) | Non prêt avant TEAM-007. PLAN-001 acquis | Nouveau plan dans la seule exception C05, sans ancienne passation en cours ni modification de l’historique |
| [PLAN-004 — Reprise de planification](../source/03d-planification-c05.md) | Différable. TEAM-007 requis et modalités réservées | Confirmation ciblée, calendrier et responsable revérifiés, aucun rattrapage automatique |
| [PASS-002 — Reprise de passation](../source/03a-passations.md) | Différable. TEAM-007 requis et modalités réservées | Une seule attente déverrouillée, périmètre et données conservés |
| [NOTIF-003 — Notification de reprise](../source/04c-notifications-c05.md) | Différable. PLAN-004 requis, NOTIF-002 acquis. Événement et destinataire réservés | Intention neuve après confirmation, autres remises intactes |
| [MEP-024 — Package](../source/mess/f12.md) | [Assemblage applicatif indépendant publié](../../operations/autonomous-package/qualification.md#capacités-publiées-et-conditions-restantes) | [Consolidation et lot d’outillage approuvés](../../operations/autonomous-package/tooling.md). Admission I01 et qualification I03 requises. |
| [MEP-060 — Préflight](../source/mess/f13.md) | [Préflight et chemins éprouvés sur banc](../../operations/installation-prerequisites.md#préparation-du-changement--finalisation-indépendante-de-mep-060) avec le package 024 et la configuration 021 | Qualification avec runtime admis, droits, chemins, empreintes et relance vérifiés |
| [MEP-061 — Pose composants](../source/mess/f13.md) | [Pose hors ligne et reprise éprouvées sur banc](../../operations/installation-components.md#preuves-et-qualification-restante) en réutilisant MEP-060 | Pose locale qualifiante avec runtime admis et relance sans réseau |
| [MEP-062 — SQLite/bootstrap](../source/mess/f13.md) | [Initialisation et refus démontrés sur banc](../../operations/installation-database.md#preuves-sur-banc-et-qualification-cible) | Rejouer sur la cible avec le runtime admis et les droits MESS (I01/I03) |
| [MEP-025 — Diagnostic installation](../source/mess/f13.md) | [Diagnostic et refus F13 éprouvés sur banc](../../operations/installation-diagnostic.md#preuves-sur-banc-et-qualification-cible) après initialisation MEP-062 | Vérifier le diagnostic sur cible avec le runtime admis (I01/I03) |
| [MEP-063 — Services](../source/mess/f14.md) | [Cycle REF-WIN-01](../../operations/installation-cycle.md) et contrôles sur banc disponibles. I01/I03 et décision produit ouvertes | Start/stop/restart surveillés, absence de worker doublé et transaction abandonnée |
| [MEP-026 — Upgrade](../source/mess/f14.md) | [Commande et preuves indépendantes](../../operations/installation-upgrade.md) | Recette du couple exact sur cible avec I01/I03 |
| [MEP-027 — Restauration](../source/mess/f15.md) | [O08 disponible pour les essais indépendants](../../operations/sqlite-restore.md) sur clone distinct, avec lot MEP-064 et cycle MEP-063 | Qualification sur le candidat de MEP-072 et décision fonctionnelle |
| [MEP-032 — Installation vierge](../source/mess/f18.md) | Diagnostic 025 et cahier 031 disponibles. Guide 028 clôturé. Recette en attente du runtime admis, du candidat exact et de la cible vierge | PV du package exact sur profil/hôte identifiés, pas d’adaptation improvisée |
| [MEP-068 — Usage hors Internet](../source/mess/f18.md) | Cycle MEP-063 utilisable sur banc et 030 acquis. Recette hors Internet liée à 032, au candidat exact et à l’environnement | Parcours/assets/commandes sans sortie Internet, SMTP interne distingué |
| [MEP-033 — Recette administration](../source/mess/f19.md) | Non prêt : 068/environnement et politique destructive ARB-ORG-005 réellement appliquée | PV par rôle, intégrité et refus ; aucun contournement par masquage de scénario |
| [MEP-069 — Recette notation](../source/mess/f19.md) | Non prêt : 068/environnement ; autres prérequis acquis | Planification→passation→révision, saisie, versions/provenance et UX sur candidat |
| [MEP-070 — Recette résultats](../source/mess/f19.md) | Non prêt : 068/environnement ; autres prérequis acquis | PV Results/Pilotage par rôle, compatible et contextualisé sans fuite |
| [MEP-034 — Recette sécurité](../source/mess/f20.md) | Non prêt : 068 et environnement ; 031 et acquis sécurité conservés | TLS/CSRF/secrets/scopes/SMTP/purge et refus sans effet sur candidat |
| [MEP-071 — Recette SQLite](../source/mess/f20.md) | Cycle 063 utilisable sur banc. Recette en attente de 068 et de l’environnement. 031/010/040 acquis. [Cinq ordres TEC-09 sur site, seize compléments exclus](../../quality/mep-071/matrice.md) | Protocole de référence, invariants sous charge et limites mesurées, aucune capacité MESS présumée |
| [MEP-072 — Exercice reprise](../source/mess/f20.md) | 031, 064 et 065 acquis. Dépendance aux jeux J2/J3 levée sur banc et [réemploi autorisé](../../quality/autonomie-mess/lot-4/README.md#visa-produit-et-clôture-du-18-décembre-2026). Attente de 068, de la clôture 027, du candidat et du clone de recette. I01, I03 et C11 ouverts. [R3 sur intégrité, cohérence et restauration effective. TEC-16 F3 reporté avant livraison de la première évolution réelle du schéma](../../quality/autonomie-mess/arbitrages.md) | Incident/upgrade/reprise exacts, intégrité/provenance et mesures selon C11 |

## Gouvernance et décisions réservées

Les décisions produit précises et options restent dans le [plan](pre-mep.md#décisions-qui-restent-réellement-nécessaires).
C01/C02/C03 restent des décisions produit distinctes. C05 et son découpage sont approuvés, avec PLAN-003 sur le chemin critique. L’annulation automatique des intentions et les modalités d’I3 restent réservées. ARB-ORG-005 a été décidé
séparément par le responsable produit le 2026-11-14, sans validation externe MESS, sous rétentions existantes.
Les [moyens du lot 6](../../quality/autonomie-mess/lot-6/README.md) sont visés dans le périmètre démontré sur banc pour 033, 069, 070 et 034.
Les deux poses de banc étayent les profils H2, les contrôles HTTP et les deux pairs T2.
Le MESS confirme les profils réels et les cellules UX manuelles sur site.
[Lot 7 visé sur banc](../../quality/autonomie-mess/lot-7/README.md) sur les preuves de `d718ef4`.
L’attente des moyens M1 (remises de 5/6 et 8b/8d/8f/8g), M3 (08-G et 8c) et L1 (8f) est levée
pour la préparation. M2/M3 alimentent les incidents 034/071 et L1–3 la rétention 034/072.
Le réemploi du verrou L3 pour 08-F est autorisé. Les essais sur le candidat, les profils, les copies
et les visas de destination restent à confirmer.
La recette 033/034 et le GO vérifient la politique réellement protégée sur leur candidat ; aucune clôture implicite.
C04 est décidé, TEAM-002/003/005 réalisés ; aucune qualification supplémentaire de ces PBI n’est relancée.
C21 reste une acceptation visuelle distincte ; aucune inclusion ou exclusion au candidat déduite de CI.

MEP-043 conserve sa clôture du 2026-10-21 et la réserve G05 acceptée. La publication directe, les gates
locaux, CI indépendante après intégration et qualification exhaustive du SHA exact restent acquis.
Une migration Azure DevOps Server n’est pas une dépendance de construction/installation ; le transfert
réel, s’il est demandé, exigera destination et droits propres sans nouveau circuit PR/CI implicite.
GO MESS attend les preuves du site réellement destiné à l’exploitation et ses responsabilités ; aucune
approbation externe supplémentaire n’est créée. Le jalon MEP-035 reste Ouvert, sans décision rendue.

Les clôtures approuvées du 2026-11-16 (054/057/022) et leurs preuves figurent au [registre E03](../tracking/mess-e03.md).
MEP-059 est clôturé le 2026-11-17 sur les wheels qualifiées au banc, avec I01 et I03 conservées.
I01 reste à traiter avant installation du package 024 avec le runtime externe, et I02 est traitée sur le sous-artefact qualifié 058 à préserver en 024 ;
les vérifications d'hôte et d'intégration restent à l'installation et aux recettes, sans nouvel arc ajouté.

MEP-021 est clôturé sur approbation le 2026-11-19 : [décision et preuves](../../operations/configuration/unique-closure.md).
Ses sorties alimentent [MEP-023 et MEP-056, clôturés le 2026-11-30](pre-mep.md#clôtures-fonctionnelles-approuvées-le-2026-11-30),
et la [sauvegarde MEP-064, clôturée le 2026-11-30](../../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30).
