## EPIC-006 — Suivi longitudinal

Cet Epic applique les [concepts métier transverses](00-concepts-transverses.md). L’organisation de toute vue, comparaison, évolution ou tendance est celle de l’équipe source ; aucune donnée d’une autre organisation n’est consultée ou agrégée implicitement. Tous les acteurs sont authentifiés et le `Viewer` relève de son périmètre accordé.

Le premier comparatif interéquipes `FEAT-041` / `RESULT-001` est détaillé dans
[Résultats](04a-results.md), sous ce même Epic. `RESULT-002`, déclinaison limitée de `FEAT-025`,
y ajoute les observations d’un critère par lignée explicite ; historique général et calculs restent distincts.

### FEAT-024 — Parcourir l’historique des évaluations

- **Intention métier :** restituer la trajectoire d’une équipe dans le temps.
- **Acteurs concernés :** `Coach` autorisé par son affectation et `Admin`, dans leur périmètre applicable ; accès du `Viewer` authentifié soumis à `ARB-ORG-012`.
- **Description :** lister et consulter les évaluations finalisées d’une équipe avec leur date, cycle, modèle, version et responsable.
- **Critères d’acceptation principaux :**
  - les évaluations sont ordonnées et filtrables sans mélanger brouillons et résultats officiels ;
  - le détail restitue les réponses et résultats selon la version historique du modèle ;
  - un acteur sans accès à l’équipe ne peut consulter ni liste ni détail.
- **Dépendances éventuelles :** `FEAT-004`, `FEAT-023`.
- **Priorité :** P0.
- **Domaine métier cible :** Analyse longitudinale.

### FEAT-025 — Comparer des évaluations compatibles

- **Intention métier :** rendre les changements observables entre deux moments.
- **Acteurs concernés :** `Coach` autorisé par son affectation et `Admin`, dans leur périmètre applicable ; accès du `Viewer` authentifié soumis à `ARB-ORG-012`.
- **Description :** comparer deux évaluations d’une équipe en explicitant les critères comparables et les écarts de modèle ou de version.
- **Critères d’acceptation principaux :**
  - les valeurs comparables sont alignées par identité de critère, pas seulement par libellé ou position ;
  - les critères ajoutés, retirés ou dont la modalité a changé sont signalés et non comparés abusivement ;
  - deux évaluations d’équipes différentes, d’organisations différentes ou non accessibles ne peuvent être comparées.
- **Dépendances éventuelles :** `FEAT-014`, `FEAT-024`.
- **Priorité :** P1.
- **Domaine métier cible :** Analyse longitudinale.

### FEAT-026 — Mesurer l’évolution par critère et globale

- **Intention métier :** aider le coach à repérer progrès, stabilité et recul.
- **Acteurs concernés :** `Coach` autorisé par son affectation et `Admin`, dans leur périmètre applicable ; accès du `Viewer` authentifié soumis à `ARB-ORG-012`.
- **Description :** calculer les évolutions sur une période choisie aux niveaux des critères et du résultat global.
- **Critères d’acceptation principaux :**
  - l’évolution indique période, évaluations sources et unité de mesure ;
  - les ruptures de comparabilité sont visibles et exclues des calculs trompeurs ;
  - l’absence de données suffisantes produit un état explicite plutôt qu’une tendance inventée.
- **Dépendances éventuelles :** `FEAT-025`.
- **Priorité :** P1.
- **Domaine métier cible :** Analyse longitudinale.

### FEAT-027 — Visualiser les tendances

- **Intention métier :** rendre l’évolution rapidement interprétable sans masquer les données sources.
- **Acteurs concernés :** `Coach` autorisé par son affectation et `Admin`, dans leur périmètre applicable ; accès du `Viewer` authentifié soumis à `ARB-ORG-012`.
- **Description :** proposer des rendus graphiques de l’évolution globale et par critère, avec accès aux valeurs détaillées.
- **Critères d’acceptation principaux :**
  - le graphique représente fidèlement dates, valeurs, unités et ruptures de comparabilité ;
  - les mêmes informations restent accessibles sous une forme non graphique et compréhensible ;
  - peu de données, données manquantes ou série incompatible ne produisent pas de représentation trompeuse.
- **Dépendances éventuelles :** `FEAT-026`.
- **Priorité :** P1.
- **Domaine métier cible :** Analyse longitudinale.

## EPIC-007 — Notifications du dispositif

Cet Epic rattache chaque intention et remise de notification à l’organisation de l’équipe et vérifie que le destinataire appartient au périmètre applicable. Aucune notification ne révèle implicitement une donnée d’une autre organisation.

### FEAT-028 — Préparer les rappels d’évaluations à venir

- **Intention métier :** donner au coach le temps d’agir avant l’échéance.
- **Acteurs concernés :** `Coach` affecté, `Admin` paramétrant les rappels dans son organisation.
- **Description :** repérer les échéances entrant dans la fenêtre de rappel et produire une intention de notification contextualisée.
- **Critères d’acceptation principaux :**
  - un rappel identifie organisation, équipe, modèle, échéance et `Coach` responsable à la date considérée ;
  - une échéance déjà finalisée, annulée ou portée par une équipe inactive ne génère pas de rappel indu ;
  - l’exécution répétée d’un même contrôle ne multiplie pas les rappels identiques.
- **Dépendances éventuelles :** `FEAT-008`, `FEAT-018`, `FEAT-023`, `FEAT-031`.
- **Priorité :** P1.
- **Domaine métier cible :** Notifications.

### FEAT-029 — Alerter sur les évaluations en retard

- **Intention métier :** mobiliser les responsables lorsqu’un engagement n’est pas tenu.
- **Acteurs concernés :** `Coach` affecté, `Admin` superviseur dans son organisation.
- **Description :** produire des alertes de retard, avec relance ou escalade selon les règles du dispositif.
- **Critères d’acceptation principaux :**
  - seul un retard actif donne lieu à une alerte adressée au responsable courant ;
  - fréquence de relance, déduplication et éventuelle escalade sont respectées ;
  - la résolution du retard stoppe les nouvelles alertes sans effacer celles déjà tracées.
- **Dépendances éventuelles :** `FEAT-019`, `FEAT-031`.
- **Priorité :** P1.
- **Domaine métier cible :** Notifications.

### FEAT-030 — Remettre une notification sans coupler le métier au canal

- **Intention métier :** informer les coachs de façon fiable tout en permettant aux canaux d’évoluer.
- **Acteurs concernés :** `Coach` destinataire, `Admin`, dans l’organisation concernée.
- **Description :** acheminer une intention de notification par un canal disponible selon les préférences et conserver son état de remise.
- **Critères d’acceptation principaux :**
  - le contenu métier d’un rappel ou d’une alerte est produit sans présumer d’un canal concret ;
  - ajouter ou remplacer un canal ne modifie pas les règles d’échéance, de retard ou de destinataire ;
  - un échec de remise est traçable et peut être repris sans dupliquer la notification métier.
- **Dépendances éventuelles :** `FEAT-028`, `FEAT-029`.
- **Priorité :** P1.
- **Domaine métier cible :** Notifications.

#### NOTIF-001 — Remettre les notifications de planification par courriel

- **Identifiant / Feature parente :** `NOTIF-001` / `FEAT-030`.
- **Nature :** régularisation documentaire du comportement livré le 2026-09-28.
- **User story :** en tant que responsable désigné, je veux recevoir la confirmation puis l’échéance d’une planification afin de savoir quand agir.
- **Périmètre livré :** confirmation d’une échéance future, notification immédiate ou arrivée à échéance, lien `/evaluations`, destinataire explicite, commande Django quotidienne et avancement calendaire mensuel/trimestriel après remise.
- **Critères d’acceptation :** aucun envoi sans responsable actif et joignable ; le destinataire appartient à l’organisation ou est le Superadmin explicitement assigné ; une remise réussie clôt le ponctuel ou avance la récurrence sans dérive.
- **Limites initiales au 2026-09-28 :** courriel directement couplé, sans état durable de remise ; préférences de canal et fenêtres de rappel absentes.
- **Évolution — 2026-10-12 :** [MEP-004](../../architecture/email-notifications.md) persiste les intentions, avance le calendrier dès la mise en file et reprend la remise séparément. La passation liée est livrée par PASS-001 ; les autres canaux et rappels restent hors périmètre.
- **Dépendances / priorité :** `PLAN-001` / P1.
- **Valeur apportée :** informe le responsable des échéances réellement planifiées sans supposer une passation livrée.
- **Preuves :** service de notification, commande `send_due_evaluation_notifications` et tests de remise/récurrence.

Les protections de remise et le traitement d’une éventuelle reprise explicite relèvent de [NOTIF-002 et NOTIF-003](04c-notifications-c05.md).

## EPIC-008 — Pilotage du dispositif

[STEER-001 — Premier incrément P0](04b-steering.md) décline partiellement FEAT-035, sans clore les Features.

Cet Epic applique les [concepts métier transverses](00-concepts-transverses.md). Chaque paramètre, vue et indicateur expose son organisation et n’agrège jamais plusieurs organisations sans règle explicitement arbitrée. Les paramètres partageables et l’éventuelle vue multi-organisation relèvent de la décision produit bloquante `ARB-ORG-013`.

### FEAT-031 — Gérer les paramètres métier du dispositif

- **Intention métier :** adapter les règles transverses sans rendre le comportement historique inexplicable.
- **Acteur concerné :** `Admin` dans son organisation.
- **Description :** gérer les paramètres autorisés, notamment fenêtres de rappel, règles de relance et valeurs de cadence proposées, avec date d’effet.
- **Critères d’acceptation principaux :**
  - toute valeur est rattachée à une organisation ou à une règle de partage arbitrée, puis validée selon son sens métier et sa période d’application ;
  - un changement affecte les calculs futurs selon une date d’effet explicite, sans réécrire les résultats passés ;
  - une configuration incohérente est refusée et la précédente reste applicable.
- **Dépendances éventuelles :** `FEAT-004`.
- **Priorité :** P1.
- **Domaine métier cible :** Pilotage du dispositif.
### FEAT-032 — Superviser la charge et la situation des coachs

- **Intention métier :** répartir l’accompagnement et détecter les situations nécessitant une intervention.
- **Acteur concerné :** `Admin` dans son organisation.
- **Description :** présenter pour chaque coach son statut, ses équipes actives et leurs échéances ou retards.
- **Critères d’acceptation principaux :**
  - la vue distingue coachs actifs et inactifs et compte uniquement les affectations applicables ;
  - l’`Admin` peut atteindre les équipes et échéances de son organisation à l’origine des indicateurs ;
  - une donnée inaccessible ou incomplète est signalée sans produire un total trompeur.
- **Dépendances éventuelles :** `FEAT-003`, `FEAT-008`, `FEAT-018`, `FEAT-019`.
- **Priorité :** P1.
- **Domaine métier cible :** Pilotage du dispositif.
### FEAT-033 — Superviser le portefeuille d’équipes

- **Intention métier :** connaître la couverture effective du dispositif d’évaluation.
- **Acteur concerné :** `Admin` dans son organisation.
- **Description :** segmenter les équipes selon leur état, la présence d’un coach, leurs modèles associés et leur planification.
- **Critères d’acceptation principaux :**
  - les équipes sans coach, sans modèle ou sans prochaine échéance sont identifiables ;
  - filtres et totaux reposent sur les états métier courants et donnent accès au dossier source ;
  - les équipes archivées sont exclues des actifs mais restent consultables séparément.
- **Dépendances éventuelles :** `TEAM-002`, `TEAM-003`, `TEAM-005`, `FEAT-008`, `FEAT-015`, `FEAT-018`.
- **Priorité :** P1.
- **Domaine métier cible :** Pilotage du dispositif.
### FEAT-034 — Superviser les échéances

- **Intention métier :** prioriser les actions sur les évaluations à venir et en retard.
- **Acteur concerné :** `Admin` dans son organisation.
- **Description :** fournir une vue consolidée et filtrable des échéances, de leur statut et de leur responsable.
- **Critères d’acceptation principaux :**
  - chaque ligne expose organisation, équipe, modèle, `Coach`, date et statut calculé ;
  - les vues à venir, dues, en retard et résolues suivent les mêmes règles que la planification ;
  - aucune échéance hors périmètre ou déjà satisfaite n’apparaît comme action active.
- **Dépendances éventuelles :** `FEAT-018`, `FEAT-019`, `FEAT-023`.
- **Priorité :** P1.
- **Domaine métier cible :** Pilotage du dispositif.
### FEAT-035 — Obtenir une vue globale du dispositif

- **Intention métier :** donner une lecture synthétique de l’adoption et de la santé du programme.
- **Acteur concerné :** `Admin` dans son organisation.
- **Description :** agréger des indicateurs explicables sur équipes, coachs, évaluations finalisées, échéances et retards sur une période.
- **Critères d’acceptation principaux :**
  - chaque indicateur définit son organisation, son périmètre, sa période et sa règle de calcul ;
  - un indicateur permet de revenir aux données métier qui le composent ;
  - données manquantes et absence de données sont distinguées d’une valeur nulle.
- **Dépendances éventuelles :** `FEAT-024`, `FEAT-032`, `FEAT-033`, `FEAT-034`.
- **Priorité :** P2.
- **Domaine métier cible :** Pilotage du dispositif.
