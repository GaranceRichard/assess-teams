# CI sélective, nightly et qualification MESS

## Publication directe sans PR

La décision définitive du 2026-10-21 retire la migration PR de MEP-043.
Aucune PR sans demande explicite de l’utilisateur ; aucune création automatique,
approbation obligatoire ou fusion GitHub n’est autorisée.
Les [preuves et limites MEP-043](mep-043/README.md) documentent le nettoyage et le ruleset effectif.
L’audit MEP-012 et son statut restent inchangés ; ses preuves constituent un acquis historique.

`npm run publish` conserve le verrou local, les worktrees/branches dédiés, fetch/rebase,
le pré-push bloquant proportionné, le push direct branche→main, le fast-forward sûr du principal
et l’attente de la CI du SHA exact publié. Aucun force-push ou contournement de hook.
Avant publication, une lecture seule refuse des règles incompatibles avec le push direct.
Le ruleset main actif interdit uniquement suppression et réécriture, avec bypass vide.
Il n’exige ni PR ni check préalable ; aucune protection n’est désactivée temporairement.

**La CI distante intervient après intégration.** Le pré-push protège seulement le client coopératif ;
un autre client disposant du droit de push peut intégrer sans exécuter ces hooks.
`Required impact gate` agrège les contrôles CI proportionnés mais n’est pas un statut obligatoire
avant push. `Full quality gate` garde son rôle exhaustif/MESS et n’est pas un check universel.
Un échec CI rend la livraison non terminée ; main contient déjà le candidat et reste synchronisé.
Corriger par un nouveau commit publié selon le même circuit, sans réécriture distante.

La barrière CI serveur avant intégration reste absente : limite explicitement acceptée dans
les critères MEP-043 révisés le 2026-10-21. G05 reste une réserve documentée non bloquante
(inventaire non vérifié, 403), sans nouvel audit. [Clôture et traçabilité](mep-043/closure.md).
MEP-043 ne bloque plus les autres publications ; aucune nouvelle architecture n’est introduite.

Le [protocole de publication optimiste](publication.md) décrit le verrou, les mesures et la reprise.

## CI ordinaire

Chaque push main utilise un groupe de concurrence propre au run ; un nouveau push ne peut ni
annuler sa validation active ni remplacer sa validation en attente. Le remplacement des validations
obsolètes reste limité à une même PR. [Incident, tests et qualification npm](ci-npm-20261106/README.md).

[`quality.yml`](../../.github/workflows/quality.yml) calcule son plan à partir du SHA de base PR ou du
`before` du push et du candidat réellement exécuté (`github.sha`, merge synthétique pour les PR).
Pas de filtre de chemins GitHub susceptible de laisser un required check indéfiniment absent.
Le plan JSON est archivé. Base introuvable : échec bloquant, jamais sélection documentaire implicite.

La même fonction `planImpact` pilote développement, pré-push et CI. Son [analyse des dépendances](dependency-validation.md) recalcule imports, fixtures, routes et parcours, avec refus des réductions non prouvées. Les jobs hors plan sont explicitement skipped.
Le gate final `Required impact gate` utilise `always()` et exige succès de chaque job requis,
refuse échec/annulation/absence et n'accepte que les skips justifiés par ce plan.
La CI ne fait confiance à aucune empreinte locale : elle exécute ses contrôles avec `CI` actif.
Elle constitue une vérification indépendante, même lorsque les preuves locales sont réutilisées.

Un changement documentaire n'installe ni Django, ni le frontend, ni Chromium et ne lance aucun test applicatif.
Un changement local exécute ses contrôles de domaine et ses parcours requis.
Les changements sensibles internes utilisent le backend complet ; les contrats produit ajoutent frontend/E2E.
Les changements réellement transversaux et inconnus appellent le workflow exhaustif réutilisable.
Les configurations frontend/navigateur auditées conservent repository et frontend/E2E requis sans pytest
automatique ; les cinq preuves visuelles inventoriées restent documentaires. La [matrice](validation-costs.md)
et son [audit avant/après](validation-rationalisation/README.md) définissent ces frontières, sans modifier les workflows.
Métriques JSONL, rapports frontend et traces E2E sélectionnées sont archivés même en cas d'échec.
La publication Pages reste conditionnée au workflow Quality gate réussi pour son SHA exact.

## Préparation du changement — qualification exhaustive #40

- Périmètre : résoudre la plage documentaire de publication pour le SHA testé et fiabiliser la sonde de concurrence SQLite sur fichiers jetables.
- Objectif : reconnaître la préparation du même lot et reproduire un transfert de verrou sans course avec le timeout natif de la sonde.
- Effets attendus : refaire le contrôle documentaire sur les mêmes commits que la CI de publication et obtenir deux écritures atomiques après un conflit constaté.
- Risques : refuser une plage absente, incohérente ou vide, conserver le refus SQLite quand le verrou persiste et protéger l’indépendance de la qualification exhaustive.
- Vérification : comparer les verdicts réels sur une préparation antérieure et un refus, éprouver les échanges entre écrivains en WAL et DELETE, puis publier et qualifier le SHA exact.
- Fichier : `.github/workflows/exhaustive.yml`
- Fichier : `.github/workflows/quality.yml`
- Fichier : `scripts/quality/tests/ci-diff-base.test.mjs`
- Fichier : `backend/tests/test_impact_workflow.py`
- Fichier : `backend/tools/sqlite_probe.py`
- Fichier : `backend/tests/sqlite_probe_helpers.py`
- Fichier : `backend/tests/test_sqlite_contention.py`

Le feedback couvre le résolveur et le vrai gate PowerShell sur un historique Git jetable, les contrats YAML,
puis les sondes SQLite et leurs intégrations ORM, API et processus. Aucun parcours produit ni contrat HTTP
n’est modifié. Le pré-push et la CI restent exhaustifs, car le correctif touche l’infrastructure de qualification.

### Revue et preuves du correctif #40

La préparation ci-dessus a précédé les modifications. La CI et la sonde SQLite sont les contrats
touchés. La revue du README, de la charte, de la DoD, de la stratégie de tests et des documents
d’architecture/API confirme l’absence d’impact sur le produit, l’installation exposée et OpenAPI.
La méthode de la sonde et la portée des mesures historiques sont consignées dans
[les mesures SQLite](../operations/sqlite/measurements.md).

Sur le SHA historique `53a967252b68452ff538cd7c985ffa27e139c582`, le gate documentaire échoue
avec `ad700871c37d911bcdc2c0bbd50d29fa78b3592f`, son premier parent, et passe avec
`0d4d3ff0baf1af20cef4c310956b2f5267ed8797`, base effectivement archivée par la
[CI de publication](https://github.com/GaranceRichard/assess-teams/actions/runs/44745173165).
La [qualification #40](https://github.com/GaranceRichard/assess-teams/actions/runs/44771267961)
a également échoué sur `writer_waits-WAL` dans la partition backend 8/10. Le scénario de régression
avec détenteur suspendu reproduit sur l’ancienne sonde la fin prématurée de la tentative.
La couverture backend globale de ce run n’a pas été produite. Ces preuves ne qualifient ni le
candidat historique ni l’installation MESS.

Les validations ciblées passent sur Windows : 29 tests Node du périmètre Git et de
l’agrégation, ainsi que 31 tests pytest SQLite et des contrats des workflows. En WAL et DELETE,
la tentative normale et celle avec détenteur suspendu réussissent et persistent les deux écritures.
Les refus testés couvrent la préparation absente, insuffisante ou mal rattachée, le périmètre
invalide, un gate requis omis ou échoué et le verrou SQLite conservé jusqu’au timeout.

## Exhaustif indépendant

[`exhaustive.yml`](../../.github/workflows/exhaustive.yml) se déclenche chaque jour à **07:23 UTC** sur main,
ou manuellement, avec un SHA complet facultatif (par défaut le SHA de main au déclenchement).
Le workflow sélectif peut également l'appeler pour un changement large.
Il ne réutilise pas les preuves locales et n'est pas annulé par une nouvelle publication.
Le job identity vérifie le SHA immuable et le publie dans son résumé ; tous les checkouts utilisent ce SHA.
Le job établit `QUALITY_DIFF_BASE` à partir de la base du push ou de la PR appelante. En déclenchement
manuel ou quotidien, il retrouve le run `Quality gate` du push sur main pour le SHA exact et lit la plage
dans son artefact `impact-plan`. Cela conserve les préparations ajoutées plus tôt dans le même lot.
Les verdicts de publication sont indépendants : le contrôle documentaire est exécuté à nouveau en exhaustif.
Un run absent ou ambigu, un plan indisponible ou rattaché à un autre SHA, et une base invalide, divergente
ou identique au candidat bloquent les domaines. Une qualification historique exige un plan encore disponible.

| Contrôle | Exécution exhaustive |
| --- | --- |
| Dépôt | Lignes, secrets, préparation documentaire pertinente, cohérence, règles, tests qualité/bootstrap/licences/validation |
| Statiques backend | Ruff lint/format et migrations manquantes |
| Backend | Dix partitions pytest, tous les tests, contrats/OpenAPI/sécurité/transactions/SQLite/exploitation existants |
| Couverture backend | Fusion des données et collections disjointes/exhaustives ; branch coverage global >= 90 % |
| Frontend | Lint, format, typecheck/build, tous les Vitest, quatre seuils >= 90 % |
| E2E | Cinq shards isolés ; tous les parcours réels et démo, build de démo inclus |
| Rapport final | Fusion HTML et inventaires E2E exhaustifs, tous les jobs requis réussis |

Le moteur partagé `backend.yml` sert aussi le backend complet sélectif ; voir le [diagnostic MEP-037](backend-ci-performance.md). Le partitionnement conserve ses garanties : fichiers pytest entiers sauf les cas autonomes de conflits SQLite, poids conservateurs pour les nouveaux,
`fail-fast: false`, union sans omissions/doublons et mêmes seuils. Les fusions ne relancent pas les suites.
SQLite, ports, installations et temporaires restent propres à chaque runner ; un worker E2E par shard.
Les caches pip/npm accélèrent les téléchargements, sans partager les runtimes ni les verdicts.
Les artefacts backend (JUnit/manifests/couverture), frontend et Playwright permettent d'analyser les échecs.
La preuve `qualification/qualification.json` n'est produite qu'après succès des contrôles ET des fusions.
Elle contient SHA, run ID, provenance GitHub, portée exhaustive et horodatage ; rétention 30 jours.
Un run rouge reste rouge et ne produit pas de preuve de promotion exploitable.
Un déclenchement quotidien retardé ou manqué ne crée aucune attestation : seul un run réussi fait preuve.
Le [diagnostic CI-OPT 10/5](ci-opt-10-5.md) distingue mesures et contrats simulés.

## Candidat MESS et promotion

```powershell
$env:QUALITY_DIFF_BASE = '<SHA_BASE_DU_PUSH>'
npm run quality:qualify -- <SHA_COMPLET>
gh workflow run exhaustive.yml -f candidate=<SHA_COMPLET>
npm run quality:promote -- <SHA_COMPLET> <RUN_ID_REUSSI>
```

Le contrôle local exige le checkout propre exact et exécute toute la campagne fraîche.
Renseigner la base du push pour comparer son verdict documentaire sur la même plage.
Sa preuve locale sert au diagnostic ; le gate de promotion exige une preuve GitHub indépendante.
`MESS promotion gate` fournit la même vérification par déclenchement manuel (`promotion.yml`).
Il interroge le résultat réel du run, exige le workflow exhaustif déclenché manuellement ou par schedule,
télécharge son artefact et refuse tout SHA, run ID, provenance ou statut incohérent.
Une nightly antérieure n'est utilisable que pour **le même SHA exact**, jamais pour un candidat différent.
Un artefact expiré ou absent refuse la promotion. Relancer alors la qualification exhaustive.

Il n'existe pas encore de déploiement production automatisé dans ce dépôt : ce gate autorise la remise,
il ne distribue pas un paquet MESS. Tout futur export/déploiement doit dépendre de ce gate avant transfert.
Un transfert manuel hors dépôt reste une responsabilité opérationnelle explicite, pas une protection GitHub inventée.
Django/DRF, React/TypeScript, SQLite permanent et distribution autonome hors ligne restent inchangés.
Aucune dépendance d'exploitation supplémentaire n'est imposée au MESS.

## Mesures et références

Les hooks `.githooks/*` sont versionnés exécutables (`100755`). Sous Linux, leur installation
par `setup-hooks.ps1` conserve ainsi les modes du candidat ; le garde de propreté après E2E reste
bloquant. Le test `scripts/bootstrap/tests/worktree.tests.ps1` vérifie modes Git et installation
sans modification du checkout de fixture. Voir le [défaut bloquant révélé par MEP-011](../architecture/organization-isolation-validation.md#défaut-ci-bloquant-révélé-après-publication).

L'audit et les comparaisons de cette refonte sont dans [les mesures](validation-measurements.md).
Les anciennes mesures des shards restent dans [le bilan CI](ci-performance.md).
Pour inspection : `gh run list --workflow quality.yml`, `gh run view RUN_ID --json jobs`.
