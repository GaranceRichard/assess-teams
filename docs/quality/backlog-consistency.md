# Cohérence du backlog et revue publique

## Préparation du changement — réconciliation globale du 2026-11-19

- Périmètre : rapprocher toutes les sources actives, le registre canonique et leurs vues sans modifier les statuts ou les critères métier.
- Objectif : détecter les contradictions structurelles et documenter les écarts entre réalisation technique, qualification et décision fonctionnelle.
- Effets attendus : le gate dépôt refuse les incohérences déterministes et la revue explicite conserve les décisions réservées au responsable produit.
- Risques : préserver les archives, les Features partiellement raffinées, les réalisations historiques et les chantiers indépendants de configuration et distribution.
- Vérification : tests positifs et vrais refus sur identifiants, parents, dépendances, dates, agrégats et liens ; intégration au gate existant puis pré-push du diff réel.
- Fichier : `scripts/quality/backlog-markdown.mjs`
- Fichier : `scripts/quality/backlog-model.mjs`
- Fichier : `scripts/quality/backlog-structure.mjs`
- Fichier : `scripts/quality/backlog-views.mjs`
- Fichier : `scripts/quality/backlog-metrics.mjs`
- Fichier : `scripts/quality/backlog-status-views.mjs`
- Fichier : `scripts/quality/backlog-aggregate-views.mjs`
- Fichier : `scripts/quality/tests/backlog-structure.test.mjs`
- Fichier : `scripts/quality/check-backlog.mjs`
- Fichier : `scripts/quality/tests/backlog.test.mjs`
- Fichier : `scripts/quality/tests/backlog-views.test.mjs`
- Fichier : `scripts/quality/tests/backlog-fixtures.mjs`
- Fichier : `scripts/quality/check-repository.ps1`
- Fichier : `scripts/quality.ps1`
- Fichier : `scripts/quality/tests/scopes.tests.ps1`

Cette préparation est écrite avant les fichiers techniques. Les sources et le registre existants
restent les seules autorités ; le rapport de rapprochement est daté et ne devient pas un registre.

## Plan de validation

Le composant modifié est le contrôle documentaire du gate dépôt. Ses dépendances démontrées sont
les sources Markdown, le registre PBI, la synthèse et la vue MESS, puis l'appel par le gate PowerShell.
Les tests Node exercent parsing, données cohérentes et mutations refusées ; le gate dépôt vérifie
l'intégration sur les vrais documents. Aucun contrat HTTP, modèle Django ou parcours React ne change.
Les tests applicatifs ne sont pas un feedback pertinent pour ce composant. Les validations élargies
imposées par la matrice aux scripts qualité restent obligatoires au pré-push, puis en CI indépendante.

## Revue sémantique obligatoire

Pour une capacité nouvellement livrée, confronter critères et vrais refus aux chemins de code,
aux tests et résultats, au SHA publié et à ses qualifications ; vérifier le statut canonique, ses dates,
ses vues et les annonces publiques pertinentes. Une implémentation présente avec statut Ouvert
est recevable : proposer la qualification ou la décision, sans clôturer automatiquement.
Un changement technique sans effet public n'exige aucune édition artificielle du README.
Une annonce métier sans démonstration est signalée avec preuve et correction proposée.
Le contrôle structurel ne déduit jamais une fonctionnalité d'une recherche de mots ou d'un commit.


## Commandes et contrat du contrôle

`node scripts/quality/check-backlog.mjs` lit les déclarations actives de `docs/backlog/source/`,
les cinq sections du registre existant, la synthèse et la vue MESS. Les documents du backlog et leurs
références locales sont inspectés ; archives/alias et jalon restent séparés des unités actives.
Le gate `check-repository.ps1` appelle ce contrôle dans les scopes repository et documentation,
localement comme en CI existante. Aucun scope de sélection ni workflow parallèle ajouté.
Les tests `node --test scripts/quality/tests/backlog*.test.mjs` appartiennent à la suite repository complète.

Échecs bloquants : doublons actifs, identité/parent absent ou divergent, dépendance inconnue/inactive
ou cycle, statut/date invalide, date/statut/vue contradictoires, PBI/capacité absent d'une vue complète,
raffinement ou agrégat incohérent et fichier local référencé absent. Les colonnes sont identifiées par
leur nom, les ensembles par identifiant ; ordre de présentation et niveau de titre ne portent pas le sens.
Les tables Markdown sans barres extérieures et les compléments liés à une définition sont admis ;
les exemples de titres/tableaux dans les blocs de code ne deviennent pas des unités actives.

Les réalisations techniques ouvertes et les références historiques légitimes restent admises.
Les seules données factuelles structurées reproduites dans le README sont vérifiées lorsqu'elles
utilisent les tables PBI/indicateurs/Epic existantes ; aucune reproduction complète du backlog exigée.
La prose, les ancres et liens distants, les annonces de capacité, la suffisance des preuves et les
arbitrages ne sont pas certifiés automatiquement. Le rapport de revue reste indispensable.
Le contrôle vérifie l'existence des fichiers liés ; il ne qualifie ni leurs octets ni leurs résultats.

## Revue de contenu du chantier

La préparation ci-dessus a réellement précédé les changements techniques ; ses extensions ont été
ajoutées avant les nouveaux modules et l'adaptation du test d'intégration des scopes. Aucun écart de
chronologie ni approbation humaine inventée. Ce document porte le contrat du gate ; le
[rapport daté des 96 PBI](../backlog/planning/reconciliation-20261119/README.md) porte les constats sémantiques.
README, règles agents, charte, DoD, stratégie de tests, fondamentaux et contrat API relus : aucun
comportement métier, endpoint, migration, permission, dépendance ou capacité publique modifié.
Le README reste exact ; les corrections concernent synthèse, liens, aptitudes et preuves internes.
Les clôtures 021/058 publiées par d'autres chantiers sont conservées intégralement.

Feedback : 48 tests Node positifs/refus passent. Le refus d'une date explicite erronée a été
observé rouge avant correction puis vert ; aucun succès n'est déduit d'une date citée dans la prose.
La suite repository complète initiale passe, y compris injection d'échec du test backlog dans les scopes ;
les compléments de robustesse parsing/dates/agrégats passent ensuite leurs tests ciblés.
Le plan du diff impose repository/backend/frontend/E2E : extension justifiée par l'intégration transverse
au gate, malgré l'absence de changement produit. Le pré-push reste requis, puis CI indépendante du SHA exact.

## Reprise de livraison — 2026-11-20

La resynchronisation a intégré `0d4d3ff`, moteur de sélection livré indépendamment ; ses changements
sont préservés. Aucun code produit ni statut PBI n'a changé depuis la base analytique du rapport.
Le pré-push du candidat resynchronisé a réussi repository et backend : 1 771 tests, couverture 97,41 %.
La campagne frontend suivante est refusée : 503 tests réussis mais deux workers non démarrés
(`E2ePorts.test.ts`, `productHref.test.ts`). Ce résultat ne vaut pas une campagne frontend complète ;
aucune cause applicative ni qualification de test instable n'est déduite du seul timeout de démarrage.
Le diagnostic ciblé rejoue les deux fichiers inchangés : sept tests passent en 2,64 secondes, avec
lint, formatage et typecheck conformes. Aucun délai, seuil ou paramètre de worker n'est modifié.
La publication doit réussir le frontend complet et les E2E restants ; le gate décide seul de la
réutilisation de la preuve backend selon ses entrées exactes, sans limite d'âge ajoutée.

Le reliquat « attend MEP-058 » de la note MEP-024 est retiré : les quatre prérequis canoniques
sont réalisés, mais I01 empêche encore l’acceptation complète. Statut Ouvert et date N/A conservés.

## Préparation du renforcement des métadonnées — 2026-11-20

- Périmètre : lire les continuations Markdown et les rôles explicites des champs combinés, sans interpréter leurs critères métier.
- Objectif : éviter qu'un repli de ligne perde un prérequis ou qu'une référence de preuve devienne une dépendance fonctionnelle.
- Effets attendus : conserver les mêmes identités, parents et dépendances lors d'un changement de présentation des métadonnées.
- Risques : distinguer le parent unique des autres Features citées dans son contexte et préserver les sources complémentaires historiques.
- Vérification : reproduire perte de continuation, confusion preuve/prérequis et rôle Identifiant déplacé ; tests Node puis gate existant.
- Fichier : `scripts/quality/backlog-markdown.mjs`
- Fichier : `scripts/quality/backlog-model.mjs`
- Fichier : `scripts/quality/tests/backlog.test.mjs`
- Fichier : `scripts/quality/backlog-structure.mjs`

Préparation ajoutée avant ce renforcement ; aucun moteur de sélection ni fichier applicatif concerné.

Résultats du renforcement : les trois défauts de lecture sont reproduits avant correction puis
refusés/corrigés après ; 51 tests Node passent, dont les 48 cas antérieurs. Les 96 sources réelles
conservent leurs parents, statuts et dates ; les preuves citées ne créent aucun arc de dépendance.
Le quatrième refus est reproduit avant correction. Les 52 tests réussissent après ajout des
quatre champs Identifiant. Les validations applicatives ne sont pas un feedback pertinent pour cette lecture de métadonnées ;
les campagnes transversales éventuellement invalidées seront décidées par le pré-push existant.

Extension préparée avant correction : un PBI doit posséder son champ Identifiant explicite,
conformément à la gouvernance. DASH-001, EVAL-003, EVAL-004 et STEER-001 le portent dans le titre seulement.
Ajouter le même identifiant dans leur métadonnée et refuser toute future absence.
