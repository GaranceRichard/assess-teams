# Fondamentaux architecturaux

Ce document présente le fonctionnement d’**Assess Teams**, ses frontières d’hébergement et ses
règles de conception. Les [règles qualité](../quality/agent-rules.md) encadrent les évolutions.

## Navigation par responsabilité

- [Architecture hexagonale](hexagonal-architecture.md) : Domain, Application, Ports, Adapters, dépendances et organisation métier.
- [Clean Code](clean-code.md) : lisibilité, simplicité, responsabilités, taille des fichiers et pragmatisme.
- [Transactions SQLite](sqlite-transactions.md) : atomicité métier, rollback, provenance et frontières réseau.
- [API backend et OpenAPI](backend-api.md) : exposition HTTP avec Django REST Framework, contrat OpenAPI et Swagger UI.
- [Environnements et identités locales](../development-environments.md) : réglages explicites et données locales isolées.

- [Gestion du mot de passe](password-management.md) : services Django, tokens dédiés, limites atomiques et worker.
- [Sécurisation des connexions](login-security.md) : compteurs par identifiant et origine, concurrence SQLite et proxies fiables.

- [Dates et heures](date-time-presentation.md) : formats de présentation uniformes et fuseaux conservés.
- [Dashboard personnel](dashboard-api.md) : profil, apparence, activité prouvée et raccourcis par rôle.

## Composants et flux implémentés

| Composant | Responsabilité et dépendances |
| --- | --- |
| Navigateur et interface React/TypeScript | Présente les parcours métier, appelle l’API par HTTP et conserve l’état d’interface. En développement, Vite transmet `/api` à Django. En production, le navigateur charge une build statique et accède à l’API sur la même origine HTTPS. |
| Django et Django REST Framework | Les vues et serializers exposent l’API. Django applique sessions, CSRF, autorisations et périmètres d’organisation. `identities` porte identités et organisations, `teams` les équipes, `assessments` les modèles, la planification, les passations et leurs projections. `journals` conserve l’activité métier et les logs techniques. |
| ORM Django et SQLite | L’ORM persiste les données sur un fichier SQLite local. Les mutations et leurs écritures métier associées respectent les [frontières transactionnelles](sqlite-transactions.md). Les processus API et workers utilisent chacun leurs connexions au même fichier. |
| Notifications et commandes Django | Les transactions métier persistent les intentions d’envoi. La commande d’échéances alimente la file de notifications et les deux workers de remise traitent les demandes conservées par `notifications` et `identities`. La remise utilise le relais SMTP hors transaction métier. La commande de purge traite les logs techniques selon le contrat MEP-020. |

Le [contrat HTTP et OpenAPI](backend-api.md) décrit l’interface consommée par React.
Le [contrat de notifications](email-notifications.md) décrit la séparation entre mise en file,
traitement différé et remise. Le découpage hexagonal s’applique progressivement dans les domaines
Django ; les adapters API et l’ORM portent encore des validations et des transactions.

## Complémentarité

L'architecture hexagonale organise les dépendances et les responsabilités à grande échelle. Clean Code organise la qualité et la lisibilité à petite échelle. Le contrat OpenAPI rend explicite la frontière HTTP exposée par les adapters backend.

Une architecture hexagonale avec des classes massives, des services génériques ou une forte complexité reste une mauvaise architecture. Du Clean Code fortement couplé à Django ou à l'infrastructure ne respecte pas non plus l'architecture attendue. Une API non documentée ou incohérente avec son schéma ne fournit pas un contrat exploitable. Ces principes doivent être respectés simultanément.

L'interface React expose la gestion des identités Superadmin sur la route `/users`, jamais sur le tableau de
bord. Son toggle illustré soleil/lune applique le thème au document complet et mémorise le choix dans le
navigateur.

Les [palettes personnelles](interface-palettes.md) reposent sur `identities.User.interface_palette`,
les réponses de session et `PATCH /api/session/`. Le sélecteur de Mon profil → Apparence applique des tokens CSS
sémantiques pour dix accents ; `theme.css` conserve les cartes claires blanches, dérive le fond central
et les bandeaux clairs de chaque accent via `light-appearance.css` et conserve
exactement les surfaces sombres validées, avec des textes/bordures lisibles. Changer le mode ne change jamais la couleur choisie, et inversement. Le backend reste autoritaire ; les séries du radar sont indépendantes.

La route `/organization`, visible pour les Superadmins et Admins, matérialise le vertical slice
React → API DRF → ORM pour créer ou renommer une organisation, puis ajouter ou retirer ses membres depuis sa fiche.

La route `/teams` confie au domaine Django `teams` le cycle de vie des équipes. Son sélecteur fixe explicitement
l’organisation administrée avant toute lecture ou écriture et l’API revalide systématiquement ce périmètre.

La route `/templates` confie au domaine Django `assessments` le référentiel administratif des modèles
d’évaluation et de leurs questions ordonnées. Le cycle `DRAFT → VALIDATED → ARCHIVED` est irréversible :
seuls les brouillons sont modifiables ou supprimables ; validation et archivage sont des actions auditées.
`EvaluationFamily` rassemble les versions `Evaluation` ; leur [versionnement](evaluation-versioning.md)
conserve les FK historiques et remplace transactionnellement la version active.

La route `/planning` associe une équipe active à un modèle validé de sa propre organisation et fixe une première
échéance immédiate, ponctuelle, mensuelle ou trimestrielle. Le backend demeure l’autorité du périmètre : le
Superadmin agit globalement et l’Admin uniquement dans son organisation. Un Coach ou Admin actif avec e-mail
est désigné comme responsable ; seul le Superadmin peut désigner un Superadmin. Un Coach peut être rattaché
pendant la planification, tandis qu’un Admin reste distinct des Coachs de l’équipe. Les notifications différées
utilisent une commande Django quotidienne et conservent la première échéance comme ancre des récurrences.
Une planification ponctuelle complétée permet de replanifier le même modèle pour la même équipe avec
une nouvelle passation indépendante et un historique conservé ; les planifications encore actives bloquent les doublons.

La route `/evaluations` utilise le domaine `assessments` pour les passations planifiées : brouillon persistant,
questions figées, finalisation et révision Admin avec provenance initiale conservée. Le [contrat de passation](evaluation-taking.md)
décrit les données, contraintes et scopes. Le démarrage exige un modèle validé ; une passation déjà commencée
reste consultable en lecture seule après archivage du modèle. Le référentiel est versionné.

La route `/results` compare sur un radar les dernières passations complétées des équipes pour une
version exacte sélectionnable par famille dans l’organisation, archives comprises (dernière avec résultats par défaut). Le [contrat Results](results-api.md)
décrit les snapshots, le scope des passations et l’historique à la demande d’un critère, avec continuité
inter-version uniquement par lignée UUID explicite, sans agrégation. Viewer lit uniquement les
COMPLETED de son organisation, sans accéder aux utilisateurs, aux équipes administratives ni aux mutations.

La route `/steering` expose le [Pilotage P0](steering-api.md), projection read-only de couverture et
échéances des équipes actives pour Admin/Superadmin. Elle réutilise les scopes et snapshots, sans scores
ni calcul Results ; son drill-down présélectionne les identifiants accessibles sur le radar courant.

Les routes `/activity-journal` et `/logs` restent deux verticales de lecture distinctes. Le Journal d’activité
répond à « qui a fait quoi ? » après un succès métier. Les Logs répondent à « que s’est-il passé ? » avec des
événements applicatifs INFO, WARNING et ERROR nettoyés ; React ne déclare jamais le résultat d’une mutation.
Les deux modèles conservent leurs snapshots historiques sans former un framework d’audit, d’Event Sourcing ou
une plateforme d’observabilité.

Une passation commencée protège ses références de la suppression physique. La suppression d’une
organisation est réservée au Superadmin et refusée en présence de données protégées, selon le
[contrat API](backend-api.md) et l’[arbitrage ARB-ORG-005](../backlog/source/00-arbitrages-organisations.md#arb-org-005--états-et-cycle-de-vie-dune-organisation).

La [traçabilité HTTP](journals-api.md) est un adapter transverse Django : elle centralise la réponse HTTP
et reçoit uniquement le contexte autorisé des vues, indépendamment des activités métier transactionnelles.

Le [lifecycle des identités](user-lifecycle.md) utilise `is_active` : désactivation/réactivation explicites,
identité et provenance conservées, invariant transactionnel du dernier Admin actif et planifications suspendues
jusqu’à réaffectation explicite. Le Superadmin Django reste distinct des fonctions métier.

Le [shell produit](product-layout.md) borne le desktop à 100dvh, avec header/sidebar immobiles, zones internes scrollables et pagination serveur commune.

La [démo publique](public-demo.md) compose le shell et ses composants avec des adaptateurs locaux sélectionnés uniquement par son build statique.

Les [repères d’appréciation](appreciation-markers.md) restent dans les questions de version exacte,
avec copie JSON au démarrage des passations. Ils guident la notation sans intervenir dans les calculs.

Les [dialogues accessibles](dialog-accessibility.md) partagent la modalité native, le cycle du focus,
les annonces internes et les gardes de fermeture, dans le produit et la démo.

Les [notifications fiables — MEP-004](email-notifications.md) séparent succès métier et remise SMTP,
avec intentions persistées, deux workers locaux, reprises bornées et suivi Superadmin.

La [frontière HTTP de production](http-security.md) impose HTTPS, valide les hôtes et origines,
accepte le protocole forwarded uniquement des pairs proxy explicitement autorisés et protège les cookies.

<a id="préparation-de-lexploitation-mess"></a>

## Frontière d’hébergement REF-WIN-01

Le [profil de référence MEP-055](../operations/installation-prerequisites.md) place le frontal et
l’application sur un hôte Windows Server 2022 AMD64. Les flux ci-dessous décrivent ce profil,
dont l’intégration sur cible reste à qualifier.

| Fourni par le produit | À fournir et à configurer sur l’hôte ou le réseau du site |
| --- | --- |
| Build React normal préparé en amont. Django fournit les statiques admin/DRF et les ressources locales de Swagger UI. | Caddy termine TLS, sert les assets statiques et transmet API et admin à Waitress en loopback. L’hébergement fournit la PKI, la résolution interne et la configuration des flux. |
| Point d’entrée Django `config.wsgi:application` et commandes de maintenance et de traitement différé. | Runtime privé CPython 3.13 Windows AMD64 et serveur WSGI Waitress. Comptes de service non administrateurs, ACL, services et tâches planifiées du site. |
| Chargeur JSON v1 et validation des paramètres effectifs au démarrage de l’API et des commandes. | Même chemin absolu `ASSESS_CONFIG_FILE` pour tous les consommateurs, secrets dans des fichiers privés, répertoires et relais SMTP interne disponibles selon le profil. |
| SQLite permanente, avec journal rollback DELETE, mode FULL, attente de 5 s et transactions DEFERRED. | Disque local et droits sur la base, son répertoire et son journal. API et workers partagent un hôte, sans fichier réseau SMB/NFS ni dossier synchronisé. |

Le [chargeur MEP-021](../operations/configuration/unique-loading.md#utilisation-et-frontière-de-responsabilité)
applique notamment `sqlite.file`, `STATIC_ROOT`, l’origine HTTPS, les pairs de proxy, SMTP et la
rétention. Il résout les chemins relatifs depuis le dossier du JSON et refuse la configuration invalide
ou les variables historiques concurrentes. Le lancement coordonné fournit le même sélecteur à tous
les consommateurs. Un changement de configuration demande leur redémarrage coordonné.

Le [contrat MEP-022](../operations/operations.md) décrit les opérations et les contrôles. Les commandes
de remise et d’échéances sont disponibles. Le profil prévoit une passe par worker de remise chaque
minute, sans chevauchement pour un même worker et sans `--watch`, et un déclenchement quotidien des échéances.
La [purge technique](../operations/journal-purge.md) est simulée par défaut et son exécution exige
une autorisation. Toute intervention qui exige une sauvegarde restaurable ou un retour de version
reste conditionnée aux preuves applicables à l’instance. MEP-064 qualifie la sauvegarde sur banc.
Les préconditions de restauration ou de retour de version exigent leurs propres preuves. [Purge et maintenance](../operations/operations-lifecycle.md#o05--purge-technique).

### Limites mesurées et qualifications restantes

SQLite autorise un seul écrivain à la fois et `select_for_update()` ne verrouille pas les lignes sur
ce moteur. Les [mesures MEP-039 sur fichiers locaux](../operations/sqlite/measurements.md) documentent
l’attente et les refus observés sur le banc. Les [reprises MEP-010](../operations/sqlite/contention.md)
sont bornées. La capacité du site dépend de sa charge et de son stockage et reste à mesurer.

Le profil prévoit un fonctionnement sans Internet, Docker, Node.js, npm ou Vite sur la cible.
Le [candidat de distribution](../operations/autonomous-package/qualification.md) reste partiel.
L’[admission du runtime I01](../operations/distribution-inventory/runtime-i01-20261130.md) reste
ouverte, ainsi que l’[intégration du profil sur site I03](../operations/installation-prerequisites.md#compatibilité-réelle-et-qualification).
Les mesures de charge et de reprise définies par MEP-022 sont des mesures de banc. Les éventuels
engagements MESS de disponibilité, de capacité, de RPO et de RTO restent à établir sur le site réel.

### État de la sauvegarde et de la reprise

| Étape | État |
| --- | --- |
| Présence technique | L’outil SQLite de création et de vérification d’un lot est présent dans `origin/main` depuis `8b82208`. [Preuves publiées](../operations/sqlite-backup-validation.md). |
| Qualification de la sauvegarde (MEP-064) | [Clôture approuvée le 2026-11-30](../operations/sqlite-backup-validation.md#clôture-fonctionnelle-approuvée-le-2026-11-30). La cohérence et l’intégrité du lot sont qualifiées sur banc de référence. |
| Restauration (MEP-027) | [Commande O08](../operations/sqlite-restore.md) sur une base neuve, avec contrôle de l’intégrité, de la provenance et du couple version/schéma. MEP-022 fixe les mesures après démarrage et diagnostic. |
| Rollback après mise à jour (MEP-065) | [Procédure et preuves](../operations/installation-rollback.md) du retour au couple compatible application, configuration, schéma et données, avec reprise des services sur clone. |

L’aptitude à exploiter la chaîne complète reste à démontrer par la recette MEP-072.
Les [protocoles O07 et O08](../operations/operations-continuity.md) décrivent des essais de référence.
[Critères F15](../backlog/source/mess/f15.md) · [Registre E03](../backlog/tracking/mess-e03.md).

La [matrice MEP-011](organization-isolation.md) décrit rôle, scope courant et contexte historique,
avec les refus des références croisées et les exceptions Superadmin bornées.

[MEP-036 — Inventaire des paramètres](../operations/configuration/README.md) recense sources, défauts,
obligations et risques de production pour MEP-009, sans modifier les réglages existants.
Le [contrôle MEP-009](../operations/configuration/startup-security.md) valide ensuite secrets,
SMTP et protections HTTP effectives au démarrage Django, sans accès réseau ni migration.
La [configuration MEP-042](../operations/configuration/journal-retention.md) valide aussi la
conservation des deux types de journaux, sans durée métier implicitement autorisée.
La [purge MEP-020](../operations/journal-purge.md) réutilise ces paramètres avec simulation,
lots transactionnels bornés et reçus persistants ; elle préserve toutes les preuves métier.
