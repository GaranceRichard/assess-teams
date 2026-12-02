## EPIC-002 — Gestion des équipes

Cet Epic porte l’identité et le cycle de vie d’une équipe dans son organisation, selon les [concepts transverses](00-concepts-transverses.md). Le Superadmin est le superuser Django global. TEAM-001/004 et la liste Admin/Superadmin sont livrés ; le [GET minimal Admin/Superadmin](../planning/qualification-team-003/preuves.md) est publié. [C04 décidé le 2026-11-12](00-arbitrage-c04-equipes-coach.md) autorise les lectures Coach des seules équipes actuellement affectées dans son organisation, compte actif requis : TEAM-002 liste les actifs et TEAM-003 lit un détail actif ou archivé. Les clôtures distinctes [TEAM-002](../../quality/c04/cloture-team-002.md) et [TEAM-003](../../quality/c04/cloture-team-003.md) sont approuvées le 2026-11-13 ; le registre porte leur réalisation, sans la déduire de la seule décision C04. [TEAM-006 publie la consultation dédiée des archives](../../architecture/teams-api.md#liste-des-archives--team-006). La réactivation TEAM-007 est cadrée par [C05 approuvé le 2026-11-30](00-arbitrage-c05-reactivation-equipes.md) ; TEAM-005 ajoute le refus explicite 400 du second archivage selon le [contrat approuvé](../planning/qualification-team-005/rapport.md), sans changement de mutation dans C04 ; sa [clôture fonctionnelle est approuvée le 2026-11-13](../planning/qualification-team-005/cloture.md), selon le registre canonique. Le filtre Logs Admin inclut déjà les archives. Affectations courantes multiples et historique éventuel relèvent de l’Epic Accompagnement, sans historique daté déduit de l’état courant.

### FEAT-005 — Constituer une équipe

#### TEAM-001 — Créer une équipe

- **Identifiant :** `TEAM-001`.
- **Feature parente :** `FEAT-005`.
- **Titre :** Créer une équipe.
- **User story :** en tant que `Superadmin` ou `Admin`, je veux créer une équipe afin de créer le collectif qui sera suivi et évalué.
- **Intention métier :** établir une identité durable et non ambiguë pour le collectif suivi.
- **Description :** exposer la création backend d’une équipe à partir d’un nom obligatoire et d’une organisation de rattachement explicite. Le système lui attribue un identifiant stable, conserve son organisation et la rend active par défaut.
- **Critères d’acceptation :**
  - un `Superadmin` peut créer une équipe dans toute organisation admissible ;
  - un `Admin` peut créer une équipe uniquement dans son organisation ;
  - un `Coach` et un `Viewer` ne peuvent pas créer d’équipe ;
  - lorsqu’un acteur autorisé soumet un nom non vide, une organisation de rattachement valide et un nom conforme à la règle d’unicité après arbitrage, une seule équipe est créée dans cette organisation ;
  - l’équipe créée possède un identifiant généré par le système, distinct de son nom et immuable ;
  - son organisation de rattachement est obligatoire, explicite et ne peut être remplacée implicitement par celle d’un autre acteur ou d’une autre donnée ;
  - son état initial est `active`, sans choix supplémentaire demandé à l’`Admin` ;
  - la confirmation de création retourne l’identifiant de l’équipe, son nom enregistré, son état `active` et l’identifiant de son organisation, sans introduire de consultation dédiée ;
  - si la création est refusée, aucune équipe ni donnée partielle correspondant à la demande n’est conservée.
- **Principaux cas de refus :** acteur non authentifié ; `Coach` ou `Viewer` ; organisation absente, inexistante, hors du périmètre autorisé ou non admissible selon son état ; nom absent, vide après suppression des espaces périphériques ou d’un type invalide ; nom déjà porté par une équipe active ou archivée dans la portée qui sera arbitrée, selon une comparaison insensible à la casse et aux espaces périphériques.
- **Décisions produit :** `ARB-ORG-009` fixe l’unicité du nom dans l’organisation et `ARB-ORG-015` fixe les périmètres du `Superadmin` et de l’`Admin` ; le sélecteur du menu fournit le périmètre actif explicite.
- **Dépendances :** `FEAT-036`, `FEAT-037`.
- **Indépendance technique :** `TEAM-001` ne dépend pas de l’implémentation technique de l’authentification ou des permissions portée par `FEAT-004` ; l’acteur autorisé et l’organisation requise restent des préconditions métier.
- **Priorité :** P0.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** rend une équipe identifiable et disponible pour les parcours métier ultérieurs.
- **Notes d’implémentation :** pilote du premier vertical slice après consolidation et raffinement du socle Organisation. Son implémentation future doit valider le pattern complet `React → API DRF → Application → Domain → Port → Adapter de persistance → SQLite`. Le cas d’usage se limite à la création et retourne les données précisées ci-dessus ; retrouver ensuite une équipe par son identifiant appartient exclusivement à `TEAM-003`. Cette note d’architecture n’est pas un critère d’acceptation métier.

### FEAT-007 — Consulter les équipes

#### TEAM-002 — Lister les équipes

- **Identifiant :** `TEAM-002`.
- **Feature parente :** `FEAT-007`.
- **Titre :** Lister les équipes.
- **User story :** en tant que `Superadmin`, `Admin` ou `Coach`, je veux lister les équipes accessibles afin d’accéder aux informations nécessaires au suivi.
- **Intention métier :** offrir une vue courante fiable des équipes en activité.
- **Description :** exposer dans le backend la liste des équipes actives accessibles à l’acteur, avec les seules données utiles à leur identification : identifiant, nom, état et organisation.
- **Critères d’acceptation :**
  - le `Superadmin` peut lister les équipes de toutes les organisations ;
  - l’`Admin` peut lister uniquement les équipes de son organisation ;
  - le `Coach` actif peut lister uniquement les équipes actives auxquelles il est actuellement affecté dans son organisation actuelle, selon [C04](00-arbitrage-c04-equipes-coach.md) ;
  - la liste contient chaque équipe active accessible une seule fois, avec son identifiant, son nom, son état et l’identifiant de son organisation ;
  - une équipe archivée n’apparaît pas dans la liste active par défaut ;
  - lorsqu’aucune équipe active n’est accessible, le résultat est une liste vide valide et l’interface présente un état vide explicite ;
  - une équipe nouvellement créée par `TEAM-001` apparaît dans la liste active lors de la consultation suivante ;
  - aucun accès hors périmètre ne révèle l’existence ou les données d’une équipe.
- **Principaux cas de refus :** acteur non authentifié ; périmètre absent ou tentative d’accès hors du périmètre autorisé.
- **Décision produit :** [C04 adopté le 2026-11-12](00-arbitrage-c04-equipes-coach.md) ; Viewer reste limité aux consultations déjà autorisées dans Results, sans écran Équipes ni droit de mutation.
- **Dépendances :** `TEAM-001` ; `FEAT-004` pour le périmètre d’accès.
- **Priorité :** P0.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** permet de retrouver rapidement les équipes sur lesquelles une action courante est possible.
- **Notes d’implémentation :** ne prévoit ni pagination, ni recherche, ni filtrage avancé à ce stade.

#### TEAM-003 — Consulter une équipe

- **Identifiant :** `TEAM-003`.
- **Feature parente :** `FEAT-007`.
- **Titre :** Consulter une équipe.
- **User story :** en tant que `Superadmin`, `Admin` ou `Coach`, je veux consulter une équipe accessible afin d’accéder aux informations nécessaires au suivi.
- **Intention métier :** fournir une référence fiable pour toute action portant sur une équipe déterminée.
- **Description :** exposer dans le backend la consultation d’une équipe par son identifiant dans le périmètre autorisé et présenter son identifiant, son nom, son état courant et son organisation.
- **Critères d’acceptation :**
  - le `Superadmin` peut consulter une équipe de toute organisation ;
  - l’`Admin` peut consulter une équipe de son organisation uniquement ;
  - le `Coach` actif peut consulter une équipe active ou archivée actuellement affectée dans son organisation actuelle ; ancien lien ou assignation de passation sans droit supplémentaire ([C04](00-arbitrage-c04-equipes-coach.md)) ;
  - un identifiant existant et accessible restitue exclusivement `id`, `name`, `organization_id` et `is_active` ;
  - l’état présenté distingue explicitement une équipe active d’une équipe archivée ;
  - un identifiant inexistant produit une erreur explicite d’équipe introuvable sans contenu d’équipe ;
  - une équipe inaccessible et une équipe inexistante produisent le même HTTP 404 sans donnée métier ni confirmation d’existence ; organisation et affectation sont revérifiées à chaque requête.
- **Principaux cas de refus :** acteur non authentifié ; identifiant absent ou mal formé ; équipe inexistante ou hors du périmètre autorisé.
- **Décision produit :** [C04 adopté le 2026-11-12](00-arbitrage-c04-equipes-coach.md) ; Viewer reste limité aux consultations déjà autorisées dans Results, sans écran Équipes ni droit de mutation.
- **Dépendances :** `TEAM-001` ; `FEAT-004` pour le périmètre d’accès.
- **Priorité :** P0.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** donne un point d’accès stable au dossier minimal d’une équipe.
- **Notes d’implémentation :** les coachs, modèles, fréquences, évaluations et notifications enrichiront d’autres vues ou parcours ; ils ne font pas partie de ce PBI.

### FEAT-006 — Faire évoluer les informations d’une équipe

#### TEAM-004 — Modifier une équipe

- **Identifiant :** `TEAM-004`.
- **Feature parente :** `FEAT-006`.
- **Titre :** Modifier une équipe.
- **User story :** en tant que `Superadmin` ou `Admin`, je veux modifier une équipe afin de maintenir ses informations à jour.
- **Intention métier :** faire évoluer l’information courante sans rompre l’identité ni l’historique de l’équipe.
- **Description :** exposer dans le backend la modification du nom d’une équipe active. Son identifiant et son état ne sont pas modifiables par ce PBI.
- **Critères d’acceptation :**
  - un `Superadmin` peut modifier une équipe de toute organisation ;
  - un `Admin` peut modifier une équipe de son organisation uniquement ;
  - un `Coach` et un `Viewer` ne peuvent pas modifier une équipe ;
  - la modification valide du nom est visible lors de la consultation suivante ;
  - l’identifiant de l’équipe reste inchangé après la modification ;
  - une modification valide ne change ni l’organisation ni l’état de l’équipe et ne rompt aucun rattachement historique ;
  - si la modification est refusée, le nom, l’état et les rattachements existants restent inchangés.
- **Principaux cas de refus :** acteur non authentifié ; `Coach` ou `Viewer` ; équipe inexistante, archivée ou hors du périmètre autorisé ; nom absent, vide après suppression des espaces périphériques, d’un type invalide ou déjà utilisé selon la règle arbitrée de `TEAM-001` ; tentative de modifier l’identifiant, l’organisation ou l’état.
- **Dépendances :** `TEAM-003` ; `FEAT-004` pour l’autorisation.
- **Décision produit :** `ARB-ORG-009` fixe l’unicité du nom dans l’organisation ; le vertical slice Admin modifie directement l’équipe sélectionnée sans permettre son transfert.
- **Priorité :** P0.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** maintient une information exacte sans perdre la continuité de suivi.
- **Notes d’implémentation :** la mise à jour doit être atomique ; ce point soutient les critères métier d’absence de modification partielle.

### FEAT-010 — Gérer la sortie et la reprise du suivi actif

#### TEAM-005 — Archiver une équipe

- **Identifiant :** `TEAM-005`.
- **Feature parente :** `FEAT-010`.
- **Titre :** Archiver une équipe.
- **User story :** en tant que `Superadmin` ou `Admin`, je veux retirer une équipe afin de la sortir du dispositif actif lorsqu’elle ne doit plus être utilisée.
- **Intention métier :** arrêter les nouvelles activités d’une équipe tout en préservant les preuves et rattachements acquis.
- **Description :** exposer l’action backend `DELETE` qui fait passer une équipe de l’état `active` à l’état `archivée`, sans suppression physique. L’archivage est la sémantique métier canonique de ce `DELETE`.
- **Critères d’acceptation :**
  - un `Superadmin` peut supprimer, donc archiver, une équipe de toute organisation ;
  - un `Admin` peut supprimer, donc archiver, une équipe de son organisation uniquement ;
  - un `Coach` et un `Viewer` ne peuvent pas supprimer une équipe ;
  - l’archivage conserve l’identifiant, le nom, l’organisation et les rattachements historiques de l’équipe ;
  - après archivage, la consultation par identifiant restitue la même équipe avec l’état `archivée` ;
  - l’équipe archivée disparaît de la liste active de `TEAM-002` ;
  - aucune suppression physique de l’équipe ni de son historique n’est effectuée ;
  - une seconde demande d’archivage est refusée avec l’état explicite « équipe déjà archivée » et ne crée aucune transition supplémentaire ;
  - toute suppression refusée ne produit aucun effet partiel.
- **Principaux cas de refus :** acteur non authentifié ; `Coach` ou `Viewer` ; équipe inexistante, déjà archivée ou hors du périmètre autorisé. Chaque refus laisse l’état et l’historique inchangés.
- **Blocage hérité :** `TEAM-003` ; le comportement d’archivage et les périmètres d’administration sont décidés.
- **Dépendances :** `TEAM-003` ; `FEAT-004` pour l’autorisation.
- **Priorité :** P0.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** garde la liste active pertinente tout en protégeant la traçabilité du dispositif.
- **Notes d’implémentation :** le traitement des affectations, modèles, échéances ou évaluations en cours appartient à leurs Epics respectifs et dépendra de l’état archivé exposé ici.

#### TEAM-006 — Consulter les équipes archivées

- **Identifiant :** `TEAM-006`.
- **Feature parente :** `FEAT-010`.
- **Titre :** Consulter les équipes archivées.
- **User story :** en tant que `Superadmin`, `Admin` ou `Coach`, je veux consulter les équipes archivées accessibles afin de retrouver les collectifs sortis du suivi actif.
- **Intention métier :** rendre le patrimoine historique repérable sans le mélanger au portefeuille actif.
- **Description :** afficher séparément les équipes archivées de l’organisation applicable avec leur identifiant, leur nom, leur état et leur organisation.
- **Critères d’acceptation :**
  - le `Superadmin` peut consulter les équipes archivées de toutes les organisations ;
  - l’`Admin` peut consulter les équipes archivées de son organisation uniquement ;
  - le `Coach` actif consulte les seules archives actuellement affectées dans son organisation actuelle, selon [C04](00-arbitrage-c04-equipes-coach.md) ; TEAM-006 reste un PBI distinct ;
  - la liste contient chaque équipe archivée accessible une seule fois, avec son identifiant, son nom, l’état `archivée` et l’identifiant de son organisation ;
  - aucune équipe active n’apparaît dans cette liste ;
  - lorsqu’aucune équipe n’est archivée, le résultat est une liste vide valide et l’interface présente un état vide explicite ;
  - une équipe archivée par `TEAM-005` apparaît dans cette liste lors de la consultation suivante.
- **Principaux cas de refus :** Viewer ou acteur non authentifié, périmètre absent, tentative de consulter une équipe archivée hors du périmètre autorisé.
- **Décision produit :** [C04 adopté le 2026-11-12](00-arbitrage-c04-equipes-coach.md) ; Viewer reste limité aux consultations déjà autorisées dans Results, sans écran Équipes ni droit de mutation.
- **Dépendances :** `TEAM-005` ; `FEAT-004` pour l’autorisation.
- **Priorité :** P1.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** permet de retrouver une équipe inactive et d’accéder à son suivi conservé.
- **Capacité publiée :** Liste des seules archives selon C04, état vide explicite et parcours archivage → archives → détail. Le filtre Logs conserve son usage. [Contrat, tests et clôture fonctionnelle approuvée le 2026-11-30](../../architecture/teams-api.md#clôture-fonctionnelle-team-006).

#### TEAM-007 — Réactiver une équipe

- **Identifiant :** `TEAM-007`.
- **Feature parente :** `FEAT-010`.
- **Titre :** Réactiver une équipe.
- **User story :** en tant que `Superadmin` ou `Admin`, je veux réactiver une équipe archivée afin de reprendre son suivi sans créer une nouvelle identité.
- **Intention métier :** reprendre l’activité d’un collectif en conservant la continuité de son dossier.
- **Description :** faire passer la même équipe de l’état `archivée` à l’état `active` afin de permettre un nouveau suivi, avec maintien du blocage des anciens travaux concernés.
- **Critères d’acceptation :**
  - un `Superadmin` peut réactiver une équipe de toute organisation ;
  - un `Admin` peut réactiver une équipe de son organisation uniquement ;
  - un `Coach` et un `Viewer` ne peuvent pas réactiver une équipe ;
  - une équipe archivée réactivée retrouve l’état `active` avec le même identifiant, le même nom et la même organisation ;
  - tous ses rattachements et éléments historiques restent associés à cette identité ;
  - après réactivation, l’équipe apparaît dans la liste active de `TEAM-002` et disparaît de la liste de `TEAM-006` ;
  - l’interface présente les conséquences avant confirmation et restitue la fiche active. C04 s’applique à chaque contrôle, sans restauration d’anciens liens ou droits ;
  - la transition et le maintien durable des protections sont cohérents sous concurrence. Une réactivation refusée laisse l’état, les protections et l’historique inchangés.
- **Principaux cas de refus :** acteur non authentifié ; `Coach` ou `Viewer` ; équipe inexistante, déjà active ou hors du périmètre autorisé.
- **Décision :** [C05 approuvé le 2026-11-30](00-arbitrage-c05-reactivation-equipes.md). Les anciens plans, échéances, passations `NOT_STARTED` et intentions concernés restent protégés sans relance, recalcul ni remise. Les gestes manuels déjà autorisés de PASS-001 demeurent disponibles.
- **Dépendances :** `TEAM-005`, `FEAT-004`, `PLAN-002` et `NOTIF-002`.
- **Priorité :** P1. **Taille approuvée :** M.
- **Domaine métier cible :** Gestion des équipes.
- **Valeur apportée :** évite les doublons d’identité et restaure le suivi avec tout son contexte historique.
- **Prérequis et preuves :** TEAM-007 reste Ouvert / N/A. La [qualification conjointe I1](../planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02) lève le prérequis PLAN-002 et NOTIF-002. Un mandat distinct est requis pour engager TEAM-007. La mise à disposition complète requiert aussi PLAN-003, qui consomme le blocage durable de TEAM-007. [Gherkin, qualification et dépendances](../planning/arbitrage-c05/decoupage.md).

### Dépendances internes de l’Epic

```text
TEAM-001
├── TEAM-002
└── TEAM-003
    ├── TEAM-004
    └── TEAM-005
        ├── TEAM-006
        └── TEAM-007
```

L’affectation et l’historique des `Coach` relèvent de la source distincte [Accompagnement des équipes](02a-accompagnement-equipes.md).
