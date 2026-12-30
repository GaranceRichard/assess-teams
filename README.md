# Assess Teams

**Comprendre la progression des équipes pour mieux les accompagner.**

Assess Teams est une application open source pour évaluer les équipes, suivre leur évolution
et éclairer les décisions d’accompagnement. Elle s’adresse aux organisations, aux Coachs et aux
personnes autorisées à organiser ou consulter les évaluations. L’évaluation est un moyen
d’observation collective, sans mesure de performance individuelle.

**[Essayer la démo interactive](https://GaranceRichard.github.io/assess-teams/)** — données fictives,
sans compte ni serveur applicatif. Explorez une passation, ses résultats et le pilotage du dispositif.

<a id="vision-produit"></a>

## Pourquoi Assess Teams ?

Une évaluation ponctuelle décrit une situation ; elle explique moins bien comment une équipe évolue.
Assess Teams cherche à donner de la continuité à ces observations : identifier le référentiel utilisé,
conserver le contexte des passations et relire les résultats dans le temps pour orienter l’accompagnement.

La [vision produit](docs/product/vision.md) précise cette ambition et la distingue du socle livré.
Les résultats soutiennent le jugement des acteurs ; une note isolée ne suffit pas à caractériser une équipe.

<a id="socle-technique"></a>
<a id="périmètres-livrés--identités-et-accès"></a>
<a id="périmètre-livré--gestion-des-organisations-et-équipes"></a>
<a id="périmètre-livré--modèle-dévaluation"></a>
<a id="périmètre-livré--passation-des-évaluations-planifiées"></a>

## Ce que permet Assess Teams

Les capacités ci-dessous sont livrées dans l’application, sous réserve des droits et limites indiqués.
La démo en représente une partie dans un scénario local décrit plus bas.

| Usage | Capacités disponibles |
| --- | --- |
| **Évaluer** | Créer des modèles et leurs questions avec repères d’appréciation, valider et versionner les modèles, planifier une évaluation immédiate, ponctuelle ou récurrente. Répondre explicitement de 0 à 10, reprendre une passation sauvegardée et la finaliser. Consulter les notes des versions archivées en lecture seule. |
| **Comprendre** | Lire les résultats par version exacte, y compris archivée, sur un radar ou dans les données détaillées. Explorer les observations d’un critère dans le temps ; la continuité entre versions exige une lignée explicite. |
| **Accompagner** | Donner aux Coachs des résultats contextualisés sur les passations auxquelles ils ont accès pour préparer la discussion et comprendre la progression collective. Aucun parcours dédié de plan d’accompagnement n’est livré. |
| **Piloter** | Pour Admin et Superadmin, consulter les équipes actives, la couverture, les complétions et les retards, puis ouvrir les résultats accessibles. Aucun score global ni classement individuel. |
| **Administrer** | Gérer organisations, équipes, utilisateurs, invitations et désactivation/réactivation des identités selon le périmètre autorisé. Consulter les archives d’équipes dans une liste dédiée, selon les droits de chaque profil. Consulter séparément le Journal d’activité métier et les Logs techniques. |

Les [contrats fonctionnels et techniques](docs/README.md#architecture) décrivent les règles détaillées.

## À qui s’adresse le produit ?

Les **organisations** structurent l’évaluation de leurs équipes, qui bénéficient des constats collectifs.
Les responsabilités sont réparties entre trois rôles métier et une fonction technique :

| Profil | Périmètre actuel |
| --- | --- |
| **Admin** | Organise et administre son organisation : membres Coach/Viewer, équipes, modèles, planification et Pilotage. Ne gère pas les Admins pairs. |
| **Coach** | Réalise les passations qui lui sont assignées et consulte les résultats autorisés pour éclairer l’accompagnement. Son tableau de bord donne accès à ses équipes archivées actuellement affectées dans son organisation. Peut gérer les Viewers de son organisation sans changer leur fonction ; ne crée pas de compte et n’administre pas les équipes ni Pilotage. |
| **Viewer** | Consulte les résultats des évaluations complétées de son organisation et son tableau de bord personnel ; aucun droit de passation ou d’administration. |
| **Superadmin** | Assure l’administration technique globale explicitement prévue, sans appartenance organisationnelle. Gère notamment les Admins ; ce n’est pas un quatrième rôle métier. |

Les accès restent soumis au rattachement, à l’activation du compte et aux
[permissions effectives](docs/architecture/role-permissions.md).

## Explorer la démonstration

**[Essayer la démo interactive](https://GaranceRichard.github.io/assess-teams/)**

Le scénario propose le profil Admin fictif de Camille, dans l’Atelier Horizon, avec trois équipes :

1. Découvrir le tableau de bord, les équipes et les préférences d’apparence.
2. Modifier les questions et repères d’un brouillon de modèle.
3. Effectuer une passation préparée, puis retrouver ses notes dans les résultats.
4. Explorer radar, données détaillées et observations dans le temps, puis couverture et échéances dans Pilotage.

La démo utilise les composants du produit avec des **données fictives en mémoire**, sans compte,
sans serveur applicatif et sans appel à l’API Django. Les observations préchargées sont des simulations ;
les nouvelles notes sont celles de votre passation. Actualiser la page recharge les données initiales ;
« Réinitialiser la démo » restaure aussi le thème et le tableau de bord.

**Limites :** Utilisateurs, Organisation, Planification, Journal et Logs sont des aperçus sans opérations.
Validation/versionnement, révision des scores, invitations, notifications et administration ne sont pas simulés.
Le réordonnancement des questions y est une commande locale de démonstration, sans capacité de production annoncée.
Cette démo statique n’est pas une installation complète de production.
[Architecture, commandes et limites de la démo](docs/architecture/public-demo.md).

<a id="cadre-actuel"></a>
<a id="état-actuel"></a>

## État actuel du projet

Le socle disponible couvre modèles versionnés, planification d’évaluations pour une ou plusieurs équipes,
passations persistantes, restitutions, pilotage initial et administration cloisonnée par organisation.

Des limites demeurent : la révision Admin remplace les notes et conserve seulement le dernier réviseur,
en plus de l’auteur et de la date initiaux ; l’historique complet des révisions et affectations n’est pas livré.
La réactivation des équipes n’est pas disponible. Certains droits Coach restent à arbitrer ; aucun
partage interorganisation ne découle des résultats. La suppression d’une organisation est réservée
au Superadmin et refusée si des données métier protégées existent. Les identités et les traces sont
conservées selon les règles applicables.

La [synthèse du backlog](docs/backlog/synthese.md) et le
[registre canonique](docs/backlog/tracking/pbis.md) donnent l’état des travaux et des décisions.

<a id="lancement-en-développement"></a>
<a id="installation-en-développement"></a>
<a id="installation-et-contribution"></a>

## Lancer le produit en développement

Utiliser **Python 3.12 ou 3.13, Node.js 22 ou 24, npm et PowerShell**
(PowerShell 7 sous macOS et Linux). La première préparation télécharge les dépendances manquantes.
Depuis la racine du clone, lancer la commande suivante.

```powershell
npm run dev:all
```

Sous Windows, utiliser `npm.cmd` si la politique PowerShell l’exige.
Le lancement prépare les dépendances et l’environnement Python, applique les migrations locales
et charge les identités fictives de développement. Ouvrir <http://127.0.0.1:5173> pour l’interface
React/Vite. Le backend Django écoute sur `http://127.0.0.1:8000` et utilise la base locale
`backend/db.sqlite3`. Le [guide de développement](docs/development-environments.md) indique
les identifiants fictifs, les commandes séparées et la configuration locale.

## Préparer une installation MESS hors ligne

**REF-WIN-01** est le profil de référence sur un hôte Windows Server. Les assets compilés et les
dépendances Python sont préparés en amont. L’installation et l’exploitation visées se font sur site
sans Internet, Docker, Node.js, npm ni serveur Vite. SQLite est la base permanente, sur disque local,
partagée par l’API et les workers de cet hôte. Les [limites SQLite mesurées](docs/operations/sqlite/README.md)
décrivent le banc et les conditions d’exploitation.

- [Dossier autonome MESS 1.0](docs/quality/autonomie-mess/lot-9/README.md) et [visa de remise](docs/quality/autonomie-mess/lot-9/visa-9d.md) pour authentifier le support hors runtime et retrouver les huit dossiers de recette.
- [Guide d’installation hors ligne MEP-028](docs/operations/installation-guide.md), du préflight au diagnostic.
- [Guide d’exploitation MEP-066](docs/operations/operations-guide.md) pour le cycle, le diagnostic et la reprise.
- [Prérequis REF-WIN-01](docs/operations/installation-prerequisites.md) pour l’hôte, le réseau, TLS,
  les comptes, les chemins et les adaptations de site.
- [Configuration de production MEP-021](docs/operations/configuration/unique-loading.md#utilisation-et-frontière-de-responsabilité)
  pour le fichier JSON v1 désigné par `ASSESS_CONFIG_FILE`, utilisé par Django et ses commandes.
- [Initialisation SQLite et bootstrap Superadmin MEP-062](docs/operations/installation-database.md)
  pour la commande d’exploitation et sa qualification sur banc.
- [Cycle d’exploitation MEP-063](docs/operations/installation-cycle.md) pour démarrer, observer et arrêter les services et les tâches.
- [Mise à jour MEP-026](docs/operations/installation-upgrade.md) pour préparer la nouvelle version, sauvegarder la base et contrôler la reprise.
- [Diagnostic d’installation MEP-025](docs/operations/installation-diagnostic.md)
- [Contrat d’exploitation MEP-022](docs/operations/operations.md) pour le démarrage, la surveillance,
  SMTP, la purge et les protocoles de charge et de reprise.
- [Architecture et hébergement](docs/architecture/fundamentals.md#frontière-dhébergement-ref-win-01)
  pour les responsabilités respectives du produit et du site.

L’[assemblage MEP-024](docs/operations/autonomous-package/qualification.md) reste un candidat partiel.
L’[admission du runtime I01](docs/operations/distribution-inventory/runtime-i01-20261130.md)
et la qualification du site I03 restent ouvertes. L’installation et les services restent à qualifier.

La [sauvegarde cohérente SQLite (MEP-064)](docs/operations/sqlite-backup.md) est qualifiée sur banc de
référence depuis le 30 novembre 2026. La [restauration isolée MEP-027](docs/operations/sqlite-restore.md)
restitue une base neuve au point choisi et permet de diagnostiquer le service en gardant les tâches
suspendues. Le [retour à la version précédente MEP-065](docs/operations/installation-rollback.md)
réutilise ce parcours après une mise à jour tracée. La recette de reprise MEP-072 conserve sa qualification propre.
[État de la sauvegarde et de la reprise](docs/architecture/fundamentals.md#état-de-la-sauvegarde-et-de-la-reprise).

Le GO MESS et les éventuels engagements de disponibilité et de reprise relèvent du site réel.

## Contribuer

Chaque contribution part d’`origin/main` dans une branche et un worktree dédiés. Consigner la préparation
dans le document propriétaire et appliquer les contrôles selon l’impact avant la publication directe vers
`main` avec `npm run publish`. [AGENTS.md](AGENTS.md) · [Règles détaillées](docs/quality/agent-rules.md).

<a id="approche-quality-first"></a>
<a id="commandes-qualité"></a>
<a id="tests-et-coverages"></a>
<a id="validations-proportionnées"></a>

La [qualité et ses commandes](docs/quality/validation-costs.md), la
[DoD](docs/quality/definition-of-done.md) et les [tests](docs/quality/test-commands.md) restent bloquants :
fichiers maintenus de 200 lignes maximum, couverture backend/frontend d’au moins 90 % pour les campagnes
complètes, sécurité et documentation cohérentes. `npm run quality:targeted` calcule le plan local.

<a id="documentation"></a>
<a id="licence-et-réutilisation"></a>

## Documentation et licence

- [Index documentaire](docs/README.md) : produit, architecture, exploitation, qualité et backlog.
- [Vision produit](docs/product/vision.md) et [fondamentaux architecturaux](docs/architecture/fundamentals.md).
- [Stratégie de tests](docs/quality/test-strategy.md) et [CI](docs/quality/ci.md).
- **[Apache License 2.0](LICENSE)**, [NOTICE](NOTICE) et [licences tierces](docs/legal/third-party.md).
- [Conditions de réutilisation, fork et redistribution, notamment au MESS](docs/legal/redistribution.md).
