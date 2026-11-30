# MEP-023 — Qualification documentaire du candidat

[Source canonique](../backlog/source/mess/f11.md#mep-023--actualiser-le-readme-et-larchitecture) ·
[Registre E03](../backlog/tracking/mess-e03.md).

## Préparation et plan de validation

Périmètre documentaire sur la base `a0fbc308e053c5654b2e6b97d5596aba8e5c8de7` de `origin/main`.
Le README doit permettre de lancer le développement local et de retrouver les contrats MESS.
Les fondamentaux doivent décrire les flux implémentés et les responsabilités de l’hébergeur.
L’index et le contrat d’exploitation sont concernés par la découverte des références et la mise à jour
des indications historiques de configuration. Le risque principal est d’annoncer comme opérationnel
un package, un service ou une procédure encore en cours de qualification.

Les dépendances directes consommées sont le chargeur MEP-021 et le contrat MEP-022. Le schéma MEP-054,
les gardes de démarrage MEP-009 et la rétention MEP-042 sont leurs dépendances transitives pertinentes.
Les sources React/Django, SQLite, les workers et les preuves d’intégration du profil sont des références
à confronter à la prose. Le plan prévoit la vérification des commandes et des liens, les vrais refus
documentaires et le gate du diff exact. Les niveaux unitaires, intégration et E2E sont sans objet pour
ce diff de prose audité, qui ne modifie aucun composant, contrat applicatif ni parcours utilisateur.

### Revue après arbitrage fonctionnel

Vérifier dans l’arbre Git distant la présence de l’outil, puis rapprocher les trois qualifications de F15
et du registre E03. Examiner les recommandations du README, de l’architecture, de l’index et des guides
liés, en particulier purge, maintenance, sauvegarde, restauration et retour de version. Refuser toute
instruction d’emploi en exploitation qui s’appuierait sur l’outil non qualifié. Vérifier les liens,
les points d’entrée et le diff commité par le gate documentaire frais. Les dépendances et le plan de
tests applicatifs restent ceux décrits ci-dessus.

## Aptitude et décisions de périmètre

| Prérequis | Disponibilité constatée sur la base distante |
| --- | --- |
| MEP-021 | Réalisé le 19 novembre. Chargeur et schéma dans `backend/config/`, correctif `fa58224` ancêtre de la base. La [clôture MEP-021](../operations/configuration/unique-closure.md) consigne les 150 cas et leurs limites. |
| MEP-022 | Réalisé le 16 novembre. Contrat O01–O08, rôles et protocoles CHG-REF-01 et REP-REF-01 présents. Le correctif `493246e` et la [clôture MEP-022](../operations/operations-validation.md#clôture-fonctionnelle-approuvée--2026-11-16) confirment la portée approuvée. |
| Dépendances transitives | MEP-054 réalisé pour le schéma. MEP-009 et MEP-042 réalisés pour le démarrage sûr et la rétention. Leurs statuts et preuves figurent aux [registres E03](../backlog/tracking/mess-e03.md) et [E01](../backlog/tracking/mess-e01.md). |

Le registre E03 donne MEP-023 prêt et ouvert. La [fiche d’audit d’octobre](../backlog/planning/audit-20261027/fiches/MEP-023.md)
décrit l’attente historique des deux prérequis. Les décisions et les preuves ultérieures lèvent cette attente.
I01 et I03 restent des réserves sur la distribution et la cible, extérieures à l’aptitude à documenter.

**Arbitrage fonctionnel reçu.** La mention de l’outil est autorisée si elle reflète `origin/main`.
La référence distante et l’arbre Git confirment `backend/tools/sqlite_backup.py` à la base ci-dessus.
`8b82208` (outil O07) et `670158f` (correctif du banc de tests) sont des ancêtres de cette base.
À la date de cette preuve MEP-023, la qualification de sauvegarde MEP-064 était en cours. La restauration
MEP-027 et le rollback MEP-065 gardent des qualifications distinctes et la chaîne attend sa recette MEP-072.
Cette décision porte sur la rédaction de MEP-023. [Critères F15](../backlog/source/mess/f15.md) ·
[Registre E03](../backlog/tracking/mess-e03.md).

La [clôture MEP-064 du 2026-11-30](../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30)
porte sur la sauvegarde cohérente et vérifiable sur banc.

## Traçabilité des critères

| Critère | Vérification et preuve | Résultat |
| --- | --- | --- |
| CA01 — Aptitude | Confronter F11 et le registre E03 aux deux clôtures, vérifier l’ascendance Git des correctifs et la présence du chargeur et du contrat. | Prérequis documentaires disponibles. |
| CA02 — README | Comparer [lancement local](../../README.md#lancer-le-produit-en-développement) à `package.json`, aux scripts `dev-backend.ps1` et `dev-frontend.ps1`, à `frontend/vite.config.ts` et au guide de développement. Les capacités et rôles s’appuient sur les contrats API et permissions, y compris les archives d’équipes. | Commande, ports par défaut, base locale et aiguillage vers les guides vérifiés. Quatre états de continuité explicités. |
| CA03 — Architecture | Confronter les [flux](../architecture/fundamentals.md#composants-et-flux-implémentés) à `settings_base.py`, `urls.py`, aux apps Django et à Vite. Confronter l’hébergement à REF-WIN-01, au point d’entrée WSGI et aux sources de configuration et SMTP. | Flux et responsabilités vérifiés. Les limites SQLite renvoient aux observations sur fichier réel. La [chaîne de reprise](../architecture/fundamentals.md#état-de-la-sauvegarde-et-de-la-reprise) est présentée avec ses qualifications séparées. |
| CA04 — Contrats | Vérifier `ASSESS_CONFIG_FILE`, `sqlite.file`, chemins, refus et redémarrage dans `installation.py`, `installation_settings.py` et MEP-021. Comparer opérations et cadences à MEP-022. Le contrat d’exploitation renvoie désormais au chemin effectif de production. | Cohérence vérifiée entre les points d’entrée et les contrats applicables. O07/O08 restent des protocoles de recette. |
| CA05 — Périmètre | Examiner le diff Git et comparer les annonces avec I01/I03, le candidat partiel MEP-024 et le suivi MEP-064/027/065/072. | Diff documentaire. Les procédures d’intervention exigent des preuves applicables à l’instance. Un lot vérifié par MEP-064 ne vaut pas une preuve de restauration ou de rollback. |
| CA06 — Qualification | Résoudre les chemins et ancres Markdown, vérifier la démo et les points d’entrée des commandes. Revoir les vrais refus ci-dessous et recouper avec le plan qualité. | Vérification des liens, commandes et refus réactualisée. Gate documentaire du diff commité. |
| CA07 — Isolation | Comparer `git worktree list --porcelain`, `git status --short --branch` et les références Git avant et après. | Branche et worktree propres à MEP-023, checkout principal et worktree concurrent préservés. |

## Vrais refus examinés

- **Node requis sur la cible.** La section locale porte `npm run dev:all`. Les instructions REF-WIN-01
  placent la préparation des dépendances et du frontend en amont, conformément à MEP-055 et MEP-022.
- **Configuration de production contredite.** L’ancienne phrase « la base est fixée sous `backend` »
  contredit `installation_settings.py` en production. Le contrat renvoie désormais à `sqlite.file` et
  au fichier unique. Le chemin local `backend/db.sqlite3` reste propre au lancement de développement.
- **Capacité future annoncée disponible.** Le candidat MEP-024 est partiel tant que I01 est ouverte.
  Le profil d’hébergement conserve I03. La présence de l’outil ne vaut ni qualification de sauvegarde,
  ni restauration, ni rollback. Les protocoles de banc ne fixent aucun engagement MESS.
- **Vérification de lot utilisée comme preuve de restauration.** Un lot MEP-064 vérifié ne suffit
  pas à autoriser une purge destructive. Les instructions exigent une restauration éprouvée pour
  l’instance. Un retour de version réel exige une procédure validée pour le couple concerné.

## Revue des recommandations d’exploitation

| Recommandation examinée | Conclusion |
| --- | --- |
| Sauvegarder et vérifier un lot | [Commandes MEP-064](../operations/sqlite-backup.md#exécuter-o07) et [O07/O08](../operations/operations-continuity.md) bornés aux essais sur banc isolé. Les contrôles de cohérence et d’intégrité couvrent le lot. Une restauration et un rollback exigent leurs propres preuves. |
| Purger des logs techniques | [O05](../operations/operations-lifecycle.md#o05--purge-technique) et la [procédure MEP-020](../operations/journal-purge.md#préparer-une-intervention) exigent, pour la destruction, une sauvegarde cohérente et une procédure de restauration éprouvée pour l’instance. |
| Maintenir le service ou revenir à la version précédente | [O06](../operations/operations-lifecycle.md#o06--maintenance) exige une procédure éprouvée lorsque le changement requiert un retour et renvoie O08 à la recette. |
| Préparer la cible et exploiter SQLite | Les [prérequis REF-WIN-01](../operations/installation-prerequisites.md) demandent stockage protégé et preuves lors de la recette. La [référence SQLite](../operations/sqlite/README.md) précise l’état de qualification de l’outil. Les autres recommandations relèvent des acquis de configuration, de rétention, de purge et de notification. |

## Revue documentaire et résultats

La préparation ci-dessus précède la rédaction des documents. La revue a couvert le README, les
règles des agents, la charte, la DoD, la stratégie de tests, les fondamentaux et l’API/OpenAPI.
La rectification des références d’exploitation et de l’arbitrage de suppression des organisations
renvoie aux contrats adoptés. Le statut et les dates du registre font toujours autorité.

- Contrôle de 201 liens internes et ancres dans les dix documents du diff final. Le lien public de la démo
  a répondu HTTP 200 lors de la revue initiale. Les commandes npm sont déclarées dans `package.json`.
- `manage.py help --commands --settings=config.settings_development` confirme les entrées
  `check`, `seed_development_users`, `purge_journals` et les trois commandes de notification. Les
  chemins de lancement et les settings de production sont vérifiés en lecture dans les sources et
  confrontés aux preuves acquises. L’aide de `tools.sqlite_backup` confirme les entrées `create` et
  `verify`. Ces contrôles d’entrée ne démarrent ni serveur ni service et n’exécutent aucune sauvegarde.
- `npm run quality:targeted -- --fresh` a sélectionné la documentation. Limite de 200 lignes,
  secrets, cohérence du dépôt et du backlog, intégrité des preuves visuelles et workflow documentaire
  conformes, zéro échec. Préparation technique sans objet. L’index et les sources ont aussi été relus
  en contexte, avec `git diff --check`.
- Pour reproduire la validation du candidat commité, exécuter
  `npm run quality:check -- --base origin/main --head HEAD` depuis le worktree dédié
  `codex/mep-023-readme-architecture` sur la base indiquée en tête de document.
- Suites backend, frontend et E2E, couvertures, statiques applicatives, builds, migrations et
  génération OpenAPI sans objet au vu du diff. Pré-push et CI du SHA publié restent liés à la publication.

**Verdict.** Candidat documentaire conforme à l’arbitrage et soumis à validation fonctionnelle MEP-023.
L’aptitude de la chaîne de continuité à l’exploitation reste à démontrer. La publication et la
clôture MEP-023 attendent la validation fonctionnelle de ce candidat.

## Clôture fonctionnelle approuvée le 2026-11-30

Ce verdict retrace la soumission du candidat. Le responsable produit a depuis approuvé la clôture
sur les deux commits publiés et leurs preuves. [Décision et runs audités](../backlog/planning/pre-mep.md#clôtures-fonctionnelles-approuvées-le-2026-11-30) · [Statut et date au registre E03](../backlog/tracking/mess-e03.md).
