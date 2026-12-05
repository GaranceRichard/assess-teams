# MEP-031 — Installation, autonomie et gates

Pour les essais sur REF-WIN-01, les axes D et paramètres C11 sont des entrées techniques définies par
le projet, sans signatures externes. Les opérations sur le site réel gardent leurs habilitations et les
politiques de données réellement nécessaires ; [cadre courant](../operations/installation-prerequisites.md).


[Index](technical-acceptance.md) · [P0, jeux G, R0 et PV](technical-acceptance-protocol.md).

## TEC-01

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-01 — Poser un candidat exact sans dépendance Internet ni effet destructif sur environnement hors contrat. |
| Références | [MEP-032](../backlog/source/mess/f18.md), [prérequis et refus C01–C10](../operations/installation-prerequisites-validation.md), MEP-024/060/061/062/025/028. |
| Préconditions | P0 ; exploitant installation habilité D06, responsable recette ; cible vierge attestée, profil de référence identifié, package/manifeste et guide définitifs. Runtime admis, préflight, pose, initialisation et diagnostic disponibles sur la cible. Les preuves sur banc préparent la recette MEP-032. |
| Données | Répertoire vierge inventorié ; configuration fictive privée ; compte initial explicite, puis G-A. Clone distinct pour chaque défaut. |
| Procédure | 1. Comparer OS/ABI/Python/SQLite et empreintes au manifeste approuvé. 2. Bloquer Internet, vérifier les flux internes D05. 3. Exécuter le préflight et la pose selon le [guide MEP-028](../operations/installation-guide.md). 4. Exécuter l’[initialisation MEP-062](../operations/installation-database.md), puis inspecter `showmigrations --plan`. 5. Contrôler statiques, lien profond React, `/admin/`, `/api/health/`, `/api/schema/`, `/api/docs/`, API et workers avec le [diagnostic MEP-025](../operations/installation-diagnostic.md), une fois les processus lancés explicitement. 6. Relancer selon le contrat d'idempotence définitif et comparer données/configuration. |
| Injection | Rejouer séparément avec package altéré, ABI incompatible, prérequis absent et répertoire SQLite non inscriptible ; sélectionner les mécanismes OS approuvés D01/D06, sans modifier le package nominal. |
| Attendu | Pose locale complète sur profil conforme ; même SQLite persistante API/workers ; initialisation explicite, pas de seed/démo ni serveur de développement. Diagnostic par composant, aucune réussite globale sur succès partiel. |
| Seuil | Manifeste et profil conformes ; zéro accès Internet, Node/npm, Docker ou compilation frontend requis. Relever espace libre et espace requis indiqués par le profil et le préflight ; capacité insuffisante = refus avant pose. Mesurer la durée de la pose sans plafond contractuel. |
| Refus | Préflight refuse le défaut nommé avant écrasement/migration/bootstrap ; comparer fichiers, schéma, comptes et configuration avant/après. Téléchargement nécessaire, intervention ad hoc ou faux succès partiel = échec de recette. Consigner le code de préflight ou le [code de diagnostic MEP-025](../operations/installation-diagnostic.md#exécution), avec le rapport expurgé. |
| Preuves | Manifeste/empreintes, inventaire vierge, profil/décisions, commandes/sorties/codes, migrations, contrôles par composant, trace des flux et comparaison avant/après des refus. Aucun secret. |
| Remise en état | R0 ; conserver la cible en échec isolée ; repartir d'un clone vierge pour chaque variante, sans toucher à l'installation nominale. |
| Consommateur / verdict | MEP-032 — **Non exécuté**. |

## TEC-02

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-02 — Détecter toute ressource externe nécessaire au runtime, documentation ou exploitation. |
| Références | [MEP-068](../backlog/source/mess/f18.md), [MEP-055 C02/C03/C05](../operations/installation-prerequisites-validation.md), [FON](functional-acceptance.md), [services MEP-063](../backlog/source/mess/f14.md). |
| Préconditions | P0 ; TEC-01 et prérequis canoniques MEP-068 satisfaits ; exploitants réseau/service, recette et acteurs G-A ; D05/D08/D09 approuvées, instrumentation réseau choisie. |
| Données | G-A/G-S/G-N ; navigateur à cache froid et profil neuf pour éviter une dépendance CDN masquée par le cache. État initial services nominaux, queues relevées. |
| Procédure | 1. Appliquer le blocage Internet sur clone et client ; attester que les services internes autorisés restent distincts. 2. Charger connexion et liens profonds, assets/polices/notices, admin et Swagger. 3. Exercer les parcours FON par rôle puis les commandes workers/échéance du protocole. 4. Redémarrer les services par la procédure MEP-063 livrée. 5. Corréler requêtes navigateur, résolution et flux serveur pendant la fenêtre approuvée. |
| Injection | Internet effectivement indisponible, caches navigateur vidés ; garder SMTP/DNS/temps internes selon D05. Tester SMTP séparément dans TEC-11, sans interpréter « hors Internet » comme « sans réseau interne ». |
| Attendu | Parcours, assets, contrats/docs, workers et opérations locales fonctionnels ; aucune requête externe nécessaire ni tentative de sortie Internet. Les ressources Swagger locales sont livrées par [MEP-058](../operations/frontend-distribution/qualification.md). Vérifier leur chargement et l'absence de requêtes externes sur le candidat complet. [MEP-024 reste partiel, avec I01 ouverte](../operations/autonomous-package/qualification.md). |
| Seuil | Zéro requête Internet du candidat et zéro ressource externe requise. Observer client et serveur depuis le premier chargement à cache froid jusqu'au redémarrage, à la relecture et au contrôle des trois passes attendues ; consigner début/fin, parcours G-A/G-S/G-N et flux internes D05. Une trace incomplète empêche le verdict. |
| Refus | Asset CDN, installation pip, service externe ou téléchargement requis : refuser la conformité et identifier le parcours incomplet ; aucun succès déclaré sur écran vide/cache chaud ni remplacement manuel d'asset. Absence d'effets interdits : aucun contournement réseau, aucune mutation du package pour finir l'essai. |
| Preuves | Règles/référence réseau expurgées, test de blocage, cache initial, observations des parcours, flux client/serveur et erreurs d'assets, PID et états des queues avant/après. |
| Remise en état | R0 ; retirer seulement les règles de test autorisées, fermer le profil jetable, vérifier flux internes et files sans renvoi incertain. |
| Consommateur / verdict | MEP-068 — **Non exécuté**. |

## TEC-17

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-17 — Empêcher la promotion d'un candidat sans qualification exhaustive distante exacte, sans confondre publication et recette. |
| Références | [CI et limites du push direct](ci.md), [validation/qualification](validation-costs.md), [vérificateur](../../scripts/quality/qualification.mjs), [jalon MEP-035](../backlog/tracking/mess-jalon.md). |
| Préconditions | P0 ; responsable dépôt/recette sur poste de contribution authentifié, checkout isolé propre ; run exhaustif existant et artefact accessibles. Ce scénario n'exige ni modification de test/workflow ni push d'un candidat volontairement rouge. |
| Données | SHA complet candidat ; un run exhaustif réussi correspondant ; variantes avec run rouge existant, run sélectif et preuve d'un autre SHA. Si ces témoins n'existent pas, préparer le protocole avec le responsable dépôt, variante Bloquée ; ne pas créer un échec sur main. |
| Procédure | 1. Relever SHA, plan et conclusion CI indépendante de la publication réelle. 2. Lire workflow/run/artefact exhaustifs ; confronter provenance, runId et SHA de `qualification.json`. 3. Exécuter sur poste `npm run quality:promote -- SHA_COMPLET RUN_ID` avec le nominal puis chacun des témoins de refus. 4. Consigner l'autorisation de qualification seulement ; vérifier séparément les PV et décisions GO. |
| Injection | Désigner un run rouge, un run sélectif ou une preuve d'un autre SHA ; ne pas altérer le dépôt ni les artefacts distants. |
| Attendu | Promotion autorisée seulement pour qualification GitHub exhaustive réussie du SHA exact et artefact correspondant. CI sélective indépendante, nightly d'un autre SHA et succès local insuffisants. |
| Seuil | Identité exacte SHA/run/provenance, conclusion `success`, preuve `exhaustive=true` ; aucun SLA CI inventé. Un gate requis rouge interdit validation et promotion. |
| Refus | Code non nul, diagnostic explicite et absence de `[PASS] Promotion autorisee` pour chaque témoin invalide ; aucun déploiement ou GO déclenché. `publish` ayant déjà poussé si la CI échoue, livraison non terminée : aucun force-push ni gate affaibli. |
| Preuves | SHA, commandes/codes, URL du run exact, conclusions/jobs requis, artefact/empreinte et rapprochement avec le package ; aucune conversion en PV MESS. |
| Remise en état | R0 ; aucune promotion effective ni publication rouge provoquée. Retirer seulement les téléchargements locaux du clone selon la politique de preuve. |
| Consommateur / verdict | MEP-032 (candidat qualifié), contrôle avant MEP-035 (GO) — **Non exécuté**. |
