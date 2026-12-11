# MEP-033 — Protocole de recette des parcours d’administration

Préparation locale du 11 décembre 2026 sur `d1b64d2fc6e05459f44ae04bba52c091710c9f1c`,
SHA de `main` et de `origin/main` vérifié au démarrage. Le candidat MESS reste à identifier.
**Préparation approuvée sur le principe le 11 décembre 2026. Ouverture de la recette bloquée.**
MEP-033 reste **Ouvert**, date **N/A**. I01 et I03 restent ouvertes.

Sources d’autorité. [F19, MEP-033](../../backlog/source/mess/f19.md#mep-033--vérifier-les-parcours-dadministration) ·
[Contrat commun MESS](../../backlog/source/07-pre-mep.md#contrat-commun-des-pbi) ·
[Registre E04](../../backlog/tracking/mess-e04.md) · [DoD](../definition-of-done.md) ·
[Cahier MEP-030, FON-01 à FON-07](../functional-acceptance-admin.md) ·
[FON-17 — Pilotage](../functional-acceptance-results.md#fon-17--couverture-échéances-et-drill-down-pilotage) ·
[Cahier MEP-067](../ux-acceptance.md).

Utiliser la [matrice](matrice.md) avec le cahier détaillé, puis renseigner le [PV](pv.md).
Le lot couvre les accès, identités, organisations, équipes, archives et journaux du produit livré.
Les passations et résultats servent aussi de témoins d’intégrité. Les verdicts FON-08–13 relèvent de
MEP-069 et ceux de FON-14/15/16/18 de MEP-070. L’investigation approfondie de sécurité relève de MEP-034
et la qualification concurrente sur cible relève du périmètre MEP-071.
Les refus métier et contrôles de scope du cahier restent dans MEP-033. [F19](../../backlog/source/mess/f19.md) ·
[F20](../../backlog/source/mess/f20.md).

## Décisions validées le 11 décembre 2026

1. Appliquer C04 et TEAM-002/003/006 dans leur périmètre livré. Le Coach actif lit ses équipes actuellement
   affectées dans son organisation et leurs archives par le parcours dédié. Conserver la projection minimale,
   les refus hors scope et l’interdiction de mutation. Le second refus TEAM-005 reste applicable.
2. Appliquer ARB-ORG-005 option A, R01–R09, et conserver S01–S11. Rattacher les preuves historiques,
   puis identifier les observations requises sur le candidat exact selon la matrice. La décision métier A
   et les rétentions existantes demeurent applicables.
3. MEP-033 porte le verdict FON-17. MEP-070 peut citer les mêmes pièces lorsque concordent le SHA,
   le package et la configuration utiles, le jeu, les rôles, les conditions d’observation et les critères couverts.
   Reporter la référence du PV MEP-033 et les seuls critères réutilisés. Assigner chaque preuve manquante
   à son scénario consommateur.
4. Conduire la recette au MESS avec la remise hors ligne, la documentation locale et les outils
   d’exploitation et du navigateur. Les conditions à satisfaire au site avant ouverture sont détaillées ci-dessous.

## Autoriser l’ouverture

| Condition | Situation à la préparation | Pièce à fournir et responsable |
| --- | --- | --- |
| Candidat exact et installation | La base de rédaction est identifiée. Candidat installé et qualification MESS à établir. | Dépôt et exploitation. Version, SHA Git complet, manifeste/package et SHA-256, qualification exhaustive avec run et artefact du même SHA, configuration et migrations appliquées. Reprendre le PV MEP-032 et la preuve TEC-17. Identifier le clone par sa filiation, le même package et une configuration équivalente pour les entrées de recette. |
| I01 / I03 | Ouvertes selon les dossiers amont. | Autorités MESS. Admission authentifiée du CPython privé et attestation de la cible REF-WIN-01 selon MEP-032. Référencer les pièces approuvées, la provenance et les écarts éventuels. |
| MEP-068 | Ouvert / N/A. Préparation publiée. | Responsable de recette et exploitation. PV hors Internet accepté pour le même candidat, avec installation, DNS/TLS/SMTP internes utiles, cycle et conditions de reprise. Reporter les références et limites applicables au clone. |
| MEP-030 et MEP-067 | Cahiers réalisés. | Recette. Figer leurs révisions, les cas et variantes de la matrice, les combinaisons UX pertinentes, les preuves réutilisables et les observations cible restantes. |
| MEP-011 et MEP-037 | Réalisés. MEP-038 fournit aussi les acquis de FON-07. | Recette. Référencer les matrices de permissions et d’isolation, contrôler les fonctions et scopes applicables à la version retenue et intégrer les évolutions de la matrice. |
| Protection ORG-004 / ARB-ORG-005 | Option A, R01–R09 approuvées le 14 novembre 2026, sous rétentions existantes. Clôture ORG-004 approuvée le 1er décembre, verdict A. Effectivité MESS à établir. | Dépôt et exploitation. Prouver la présence du lot ORG-004 et du correctif CA09 dans le package exact, son déploiement et la migration de provenance `journals.0011`. Rapprocher les garanties du contrat, les interfaces publiées, la preuve S01–S11 et les pièces de validation exactes. Recette. Viser la protection effective avant d’autoriser le lot destructif. |
| Jeux et moyens de preuve | À fournir sur instance isolée. | Exploitation et recette. Inventaire initial signé, clones utilisables et restaurables, acteurs distincts, boîte/worker dédiés, moyens de relecture autorisée et collecte expurgée, créneau et responsables. |

Pièces amont. [MEP-032](../mep-032/protocole.md) · [MEP-068](../mep-068/protocole.md) ·
[Trame du PV MEP-068](../mep-068/pv.md) · [Preuves MEP-011/037/038](../../backlog/tracking/mess-e01.md) ·
[Décision ARB-ORG-005](../../backlog/source/00-arbitrages-organisations.md#arb-org-005--états-et-cycle-de-vie-dune-organisation) ·
[Clôture ORG-004 et CA09](../../backlog/planning/realisation-org-004/preuves.md#clôture-fonctionnelle-approuvée-le-2026-12-01).

Le responsable de recette vise l’ouverture avec l’exploitation après contrôle des pièces. Une pièce requise
manquante donne **Bloqué**, avec le détenteur et la pièce à fournir. La décision A exclut le repli D.
Si le candidat expose une suppression sans protection démontrée, suspendre l’ouverture et transmettre
l’écart au produit. Toute limitation doit être explicitement approuvée et effectivement appliquée sur ce candidat,
y compris côté API. Une exclusion du plan ou un bouton absent ne constitue pas cette protection.

## Préparer l’instance et les jeux

- Réserver une installation isolée et des clones identifiés par lot mutable. Utiliser une copie de référence
  fictive et les parcours existants. Constituer les états difficiles sur un clone de test dédié avec les
  jeux existants et une attestation de filiation si nécessaire. Relever le chemin isolé de la base,
  les dates UTC, le fuseau navigateur et `as_of_date`. Aucun jeu de développement destructif sur cible MESS.
- Reprendre G0, G1, les données G2/G3 utiles au référentiel et à l’historique, G5 pour FON-17 et G6. Identifier les comptes
  fictifs Superadmin, Admin Alpha, Admin pair, Coach Alpha affecté, Coach Alpha non affecté à l’équipe
  témoin, Viewer Alpha, et Admin/Coach/Viewer Beta. Garder un compte en attente, un inactif et un
  identifiant inconnu, ainsi que des candidats Admin/Coach non rattachés pour Gamma.
- Isoler le seuil de connexion FON-01, le dernier Admin FON-04 et chaque variante destructive FON-05/06.
  Préparer les deux sessions du Viewer et un contexte par compte. Réserver G6 avec plus de 20 entrées
  dans un même scope et des événements Beta et globaux identifiés.
- Isoler SQLite, files et boîte SMTP de recette. Faire attester par l’exploitation le routage fictif,
  les intentions enregistrées et les remises observées. Conserver les secrets hors du dossier et du PV.
- Réserver des organisations témoins pour S01–S11, dont un homonyme et un témoin étranger.
  Inventorier les IDs et états réellement préparés, les dépendances et traces, et les preuves accessibles
  de l’état initial. Garder les jeux MEP-032/068/069/070 hors des restaurations et mutations du lot.

[Jeux et méthode API MEP-030](../functional-acceptance-data.md) ·
[Jeux S01–S11](../../backlog/planning/arb-org-005/scenarios.md) · [Contrat API](../../architecture/backend-api.md).

## Remettre et vérifier le dossier hors ligne au MESS

L’exploitant et le responsable de recette peuvent préparer la session à partir des éléments ci-dessous
sur le réseau interne approuvé, sans assistance Codex, accès Internet ni environnement de développement.
Le rapprochement de préparation a vérifié les procédures publiées. Les moyens et données du site
restent à attester avec le candidat exact. Consigner pour chaque ligne une référence locale, un détenteur
et le résultat du contrôle d’ouverture.

| Étape | Procédure et pièces utilisables hors ligne | Manquant à l’ouverture |
| --- | --- | --- |
| Remise de recette | Copier avec la remise authentifiée une copie locale des trois documents, des cahiers MEP-030/067 et jeux, des contrats/décisions référencés, des procédures MEP-032/068, d’exploitation et de reprise applicables, et des rapports utiles. Conserver les chemins relatifs dans la copie ou joindre un index local des pièces. Placer accès fictifs, pièces protégées et dossier de collecte dans les espaces MESS prévus. | Équipe de remise. Inventaire et empreintes des pièces, copie locale des preuves de qualification et historiques nécessaires, plan des références hors ligne et contrôle d’accès. Un lien GitHub, une référence à un test ou le dépôt de développement ne suffit pas comme pièce locale. |
| Interface et collecte HTTP | Ouvrir l’URL interne HTTPS depuis un profil neuf avec l’autorité approuvée. Vérifier application, `/api/schema/` et chargement local de `/api/docs/`. Se connecter dans le profil du rôle, puis ouvrir Réseau, effacer les anciennes lignes et relever uniquement méthode, chemin, statut, champs utiles, UTC et corrélation. Pour les requêtes de contrôle, appliquer la méthode du cahier G0–G6 avec session et CSRF valides. Conserver une copie expurgée, jamais un export réseau brut. | Exploitation + recette. URL/CA et profils remis, scénario de collecte montré sur une lecture et sur un refus métier borné. Si le client ne peut pas rejouer une requête de refus prévue avec les conditions voulues, fournir un moyen local approuvé et son mode opératoire. |
| Jeux et lectures métier | Constituer G0/G1/G2/G3/G5/G6 via les écrans et les comptes fictifs, puis vérifier les ID et les états. Pour les états impossibles à produire via les interfaces livrées, l’exploitant fournit un clone fictif attesté et compatible avec le schéma du candidat. Dater G5 à partir de `as_of_date` réellement répondu par le backend. | Exploitation. Jeux témoins et clones préparés, dont les variantes S01–S11 et FON-17 requises sur cible, avec inventaire de leurs dépendances et vérification de filiation. Aucun outil de peuplement spécifique n’est fourni par le dossier. |
| Contrôle des états internes | Relire les états visibles avec un compte habilité. Pour les états internes, utiliser les captures cohérentes d’avant/après par O07 et une inspection autorisée en lecture seule des copies. Rapprocher IDs, rattachements, plans, échéances, attentes, runs, snapshots, intentions et activité métier. Isoler les Logs HTTP et les écritures légitimes du worker. Restaurer seulement le clone selon O08 si nécessaire. | Exploitation + recette. Procédure d’extraction en lecture seule et relevé d’exemple à viser sur ce schéma. La sauvegarde/restauration est documentée. Aucun relevé d’invariants MEP-033 prêt à exécuter n’est identifié dans la remise. Une attestation doit préciser les sources, champs, IDs et valeurs, en particulier pour S05/S09 et FON-17. |
| Messagerie, temps et UX | Boîte interne fictive et accès opérateur aux journaux du relais. Relever UTC, expiration effective et résultats de remise. Pour l’UX, utiliser clavier, tactile, zoom natif et inspecteur du navigateur, puis ranger mesures et captures localement. Importer les preuves déjà qualifiées qui couvrent les états contrôlés. | Messagerie + recette. Accès à la boîte et aux statuts SMTP/intentions à attester. Si la preuve UX-09 applicable manque, fournir une procédure locale autorisée pour observer chargement, vide et erreur, puis le retour à l’état normal. Aucun injecteur d’erreur ni campagne E2E n’est requis sur le site si la preuve recevable couvre le critère. |

Modes opératoires. [Exploitation MEP-066](../../operations/operations-guide.md) ·
[Diagnostic MEP-025](../../operations/installation-diagnostic.md) ·
[Sauvegarde O07](../../operations/sqlite-backup.md#exécuter-o07) ·
[Restauration O08](../../operations/sqlite-restore.md#restaurer-la-base) ·
[Collecte API MEP-030](../functional-acceptance-data.md#effectuer-les-vérifications-api-sans-ambiguïté).

Une pièce de remise, un état initial ou un moyen de preuve indispensable manquant donne **Bloqué**
pour le cas concerné. Le PV précise ce que l’équipe du site doit fournir. Aucun jeu n’est créé et
aucun outil n’est installé au titre de cette préparation.

## Exécuter, observer et retester après ouverture

1. Suivre FON-01 à FON-07 sur leurs clones respectifs, puis FON-17 sur le clone G5 dédié. Réserver les témoins historiques avant les mutations.
   Exécuter séparément chaque nominal et refus requis. Relever rôle, cible, réponse expurgée et état
   relu avec un acteur autorisé. Utiliser les interfaces documentées, avec session et CSRF valides
   pour un refus de rôle. Confirmer les chemins, champs et codes avec le schéma publié du candidat.
2. Pour chaque refus, comparer IDs, champs, états, rattachements, versions et provenance avant/après.
   Contrôler absence de succès dans le Journal et absence d’intention ou de remise imputable à la tentative,
   selon le scénario. Rapprocher les Logs par horodatage et `X-Correlation-ID`. Un Log technique de refus
   est attendu quand le contrat le prévoit. Le distinguer des écritures métier et des travaux autonomes du worker.
3. Pour chaque cas critique, recueillir la preuve cible demandée par la matrice. Référencer les preuves
   existantes par SHA et sélection, rapport, environnement et résultat. Vérifier l’identité des entrées
   effectives, l’équivalence d’environnement et la couverture de la variante avant toute réutilisation.
   Consigner ce que couvre la preuve et ce qui demande une observation cible. La preuve exhaustive MESS
   du candidat exact et les observations fonctionnelles cibles restent exigées chacune à leur niveau.
4. Associer les preuves UX applicables au même parcours, au même état de données et au même candidat.
   Expurger captures, réponses et exports de tout secret, cookie, en-tête sensible, lien signé ou donnée réelle.
   Garder les pièces brutes sous accès protégé hors dépôt.
5. Si perte, accès indu, protection absente ou effet inattendu, arrêter la variante et isoler le clone.
   Conserver les constatations et vérifier l’étendue de l’effet. Exploitation restaure uniquement le clone
   concerné depuis son point initial et atteste la base, les liens et l’état des files avant reprise.
6. Pour retester, consigner l’anomalie et la décision produit ou le correctif lié au suivi existant.
   Réidentifier le candidat et ses pièces d’ouverture. Reprendre le même jeu et contrôle échoué, le
   nominal associé et les refus, scopes, traces et UX exposés au changement. Comparer les deux preuves.
   Réutiliser les autres résultats si l’équivalence est démontrée et consignée.

### Verdict et examen produit

**Non exécuté** pour un cas planifié sans observation, **Bloqué** si un prérequis manque,
**Échoué** si un résultat ou un état attendu diverge, **Passé** avec preuves complètes du résultat et
de l’intégrité attendus. Une erreur technique inattendue ne vaut pas refus métier conforme.
Le responsable de recette ne conclut conforme qu’avec les cas critiques couverts, les gates applicables
réussis et les anomalies bloquantes levées et retestées. Accès indu, perte de données, suppression
non admissible ou preuve critique insuffisante interdisent la conformité.

Soumettre au produit les divergences d’oracle, de capacité ou de candidat, avec sources, risque, décision
attendue et effet sur le verdict. Les divergences historiques déjà tranchées sont inventoriées dans la
[matrice](matrice.md#écarts-avec-le-cahier-initial). C01/C02/C03 et les deltas C05 encore ouverts
conservent leur traitement canonique. La préparation et le PV restent distincts du GO MEP-035.

## Revue documentaire de cette préparation

Plan local limité aux trois documents et à leurs interfaces avec F19, les cahiers, les contrats
d’architecture/API, les décisions et preuves ORG-004, les registres et les PV amont.
Contrôler la couverture des identifiants, les liens/ancres, le diff, la limite de 200 lignes et le gate
documentaire du dépôt. Le lot de prose ne modifie aucun composant ni dépendance d’exécution.
Les tests backend, frontend, intégration et E2E, le build, la couverture et les migrations applicatives
sont sans objet pour cette préparation. La publication applique le pré-push documentaire et la CI du SHA publié.
La revue d’impact couvre aussi le README, les règles agents, la charte, la DoD, la stratégie de tests et
les fondamentaux. Aucun changement public ou contractuel à reporter. [Politique documentaire](../documentation-policy.md) ·
[Validation selon l’impact](../validation-costs.md).
