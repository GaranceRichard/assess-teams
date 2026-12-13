# MEP-070 — Protocole de préparation de la recette

Préparation documentaire du 11 décembre 2026, sur `d1b64d2fc6e05459f44ae04bba52c091710c9f1c` (main et origin/main vérifiés au démarrage). **Préparation approuvée sur le principe et publication autorisée le 11 décembre 2026. Recette non exécutée, ouverture bloquée. MEP-070 reste Ouvert, date N/A.**

Sources d’autorité [F19](../../backlog/source/mess/f19.md#mep-070--vérifier-les-parcours-de-consultation-des-résultats), [MEP-030 / FON-14 à FON-18](../functional-acceptance-results.md), [MEP-067 / UX](../ux-acceptance.md), [DoD](../definition-of-done.md) et [registre canonique](../../backlog/tracking/mess-e04.md).
Exécution future selon la [matrice](matrice.md) et la [trame de PV](pv.md).

## Conditions d’ouverture

| Condition | Pièce attendue et responsable |
| --- | --- |
| Candidat exact installé | Recette et exploitation rapprochent version, SHA Git complet, manifeste et empreintes, qualification exhaustive du SHA et artefact associé, installation MEP-032, version du schéma/migrations et configuration effective. Pour les variantes sur clone, tracer sa filiation et les entrées équivalentes au candidat. |
| MEP-068 et admission de la cible | Recette obtient le PV conforme de MEP-068 sur l’installation identifiée. Exploitation joint les références de pose MEP-032 et les pièces d’admission I01 (runtime privé) et I03 (environnement MESS). Les éléments publiés sont des préparations et I01/I03 restent ouvertes. [MEP-068](../mep-068/protocole.md) · [MEP-032](../mep-032/protocole.md) |
| Cahiers et sorties UX de F19 | Le registre porte MEP-030/067, 014/046/015/047/016/048 et 017/019/052/053 comme Réalisés. Recette vérifie leur présence et leur périmètre sur le candidat. Les preuves antérieures identifient les régressions à vérifier. [Registre UX](../../backlog/tracking/mess-e02.md) · [Matrice](matrice.md#preuves-ux-à-relever) |
| Jeux et accès | Exploitation valide les jeux fictifs, les comptes et rôles, la restauration des clones et l’accès en lecture aux faits persistés. Recette relève navigateur, fuseaux, quantités, IDs et la date backend D de Pilotage avant les parcours. |
| Moyens de recette hors ligne | Exploitation vérifie la remise documentaire, les accès, les jeux, les outils de collecte et les pièces manquantes ci-dessous. Les arbitrages du 11 décembre 2026 s’appliquent. |

## Préparer et figer les données

Reprendre [G0, G4 et G5](../functional-acceptance-data.md) sur des instances ou clones réservés à MEP-070. Séparer G4 simple, G4 multiversion, G5, les tests de révision/retrait de droits et la simulation de service. Aucun jeu ne dépend d’un état créé par MEP-033, MEP-069, MEP-032 ou MEP-068. Reprendre les références publiées et utiliser les fonctions existantes pour préparer les données.

L’exploitant fournit avant consultation un inventaire figé en lecture seule, avec une référence et une empreinte, puis une correspondance entre alias et IDs fictifs. Les jeux déterministes du cahier donnent les dates de référence. Sur la cible, utiliser les écrans ou un clone fictif préparé par l’exploitant, relever les dates initiales réelles et préserver scores, ordre et compatibilités de la matrice. Les fixtures existantes servent de spécification sur des clones de développement, où elles peuvent réinitialiser les données. N’utiliser aucune fixture sur une base à conserver. Si un état requis ne peut être constitué sur un clone admissible, consigner le blocage.

## Préparer la recette hors ligne au MESS

1. Remettre les trois documents et une copie locale des références nécessaires (F19, cahiers et jeux MEP-030/067, DoD, contrats et guides cités) sur un support interne autorisé. Identifier leur version et les pièces historiques effectivement utilisées. Les liens vers GitHub, les sources de tests et les rapports historiques servent à la traçabilité. Le poste de recette utilise la remise locale sans Internet, Codex, Git, Node, Playwright ni checkout de développement.
2. Sur l’installation identifiée par le PV MEP-068, utiliser l’URL HTTPS interne, un navigateur approuvé muni de ses outils Réseau/Inspection et des profils séparés par rôle. Garder la même session uniquement pour 18a. Capturer la restitution et le focus. Pour les appels hors navigation, utiliser la même origine, le [schéma et Swagger locaux](../../architecture/backend-api.md#contrat-permanent) et le mode opératoire MEP-030. Avant la campagne, vérifier que l’opérateur peut envoyer les méthodes et paramètres requis avec sa session et, pour 16b, un CSRF valide. Reporter les réponses nécessaires dans le PV et conserver les extraits expurgés au stockage interne autorisé.
3. Constituer G0/G4/G5 via Modèles, Planification, Passation et Utilisateurs, avec le relais interne si des invitations sont requises. Copier v1 en v2 pour conserver la lignée, créer un critère homonyme pour la lignée indépendante. Planifier les échéances de G5 au calendrier réel et relever D après matérialisation des attentes. Commander à l’exploitant un clone fictif pour les états historiques ou incompatibles que les écrans ne permettent pas de produire. Consigner les dates et IDs du jeu manuel. Suivre les notes, les relations et l’ordre de la matrice.
4. Pour la provenance, figer les actions sur le clone au moment de la capture. L’exploitant peut utiliser la [copie cohérente O07](../../operations/sqlite-backup.md#exécuter-o07) si l’outil est livré et admis sur le clone. Conserver la copie, le lot et la configuration en stockage privé. Sur la copie vérifiée, effectuer une consultation SQLite en lecture seule via un moyen approuvé et remettre uniquement les faits de l’étape 1 ci-dessous et leur empreinte. Utiliser l’outil SHA-256 local autorisé, par exemple Get-FileHash de PowerShell. Pour révision et refus, distinguer les extraits avant/après. La réponse Results ne peut servir de source indépendante de ses propres valeurs.
5. Utiliser les fonctions locales du navigateur pour les tailles, l’inspection, le zoom natif et le ralentissement de la lecture Results. Distinguer captures redimensionnées, mesures de zoom et preuves tactiles. Relever les styles calculés et calculer le contraste localement. Pour l’incident simulé, limiter l’instrument au clone et à l’origine autorisés. Consigner la règle, le code HTTP observé, la suppression de la règle et le réessai. Une déconnexion ou un blocage navigateur ne produit pas un 500.

### À fournir avant exécution

| Moyen indispensable | État documentaire et action d’exploitation |
| --- | --- |
| Remise et postes MESS | Attester le candidat, la remise documentaire locale, le navigateur et ses outils, les comptes et le stockage de preuve, ainsi que l’équipement pour les gestes tactiles. Faire une prise en main et une collecte témoin hors Internet avant recette. |
| Clones fictifs et restauration | Aucun G4/G5 scellé ni fiche de restauration propre à l’installation retenue n’a été identifié. Fournir les états que les écrans ne permettent pas de construire, leur concordance avec le schéma exact et la procédure de restauration. Bloquer les variantes correspondantes si ces états manquent. |
| Extrait métier indépendant | O07 documente la copie et son intégrité. Aucun export opérationnel MEP-070 des runs, snapshots, lignées, rattachements et échéances n’a été identifié. Fournir et faire vérifier par un second opérateur la procédure autorisée de lecture sur copie et son mappage sur le schéma du candidat, avec un exemple expurgé. Sans ce moyen, le rapprochement base/API/UI reste incomplet. |
| Refus HTTP et incidents simulés | Confirmer le client local et le mode opératoire session/CSRF pour 16b. Fournir un moyen approuvé de produire un véritable 500 contrôlé puis de restaurer la réponse nominale. Confirmer aussi le moyen local de simuler le refus de sauvegarde de palette UX-04 selon MEP-067. Ces dispositifs d’injection restent à attester sur la remise. Les variantes sans preuve restent bloquées. |

La revue est documentaire. Les parcours nominaux sont décrits avec des moyens locaux. L’exécution de la matrice complète reste conditionnée à la remise et aux moyens ci-dessus.


## Exécuter et rapprocher les preuves

1. Figer les faits par scénario et acteur. Relever organisation, famille, version exacte, équipe, affectation et rattachement, état du run, date de complétion initiale, date de révision, notes et textes/index/lignées snapshotés. Pour Pilotage relever aussi équipes actives, due_date, next_due_date et D.
2. Ouvrir des sessions séparées par rôle. Pour la perte de droits, garder la même session Viewer et le lien autorisé d’origine. Observer les requêtes réellement émises par les écrans, puis consigner les variantes API documentées. Pour l’écriture refusée avec Viewer, utiliser une session et un CSRF valides et comparer état, provenance et journal avant/après via un acteur autorisé. [Mode opératoire MEP-030](../functional-acceptance-data.md#effectuer-les-vérifications-api-sans-ambiguïté)
3. Pour chaque axe radar, reprendre l’ordre des snapshots et la dernière COMPLETED éligible de l’équipe sur la version sélectionnée (date initiale puis ID décroissants). Comparer ces valeurs à la projection API, puis aux points du graphique, à la légende et au tableau. Pour chaque observation temporelle, rapprocher run, lignée, texte historique exact, score, version et date. Contrôler le fuseau navigateur sur les valeurs visibles, l’ordre date/ID et l’absence de point pour une mesure absente. Employer les champs effectivement affichés par rôle.
4. Pour Dashboard, rapprocher événements et rattachements des runs. Pour Pilotage, rapprocher les cinq cartes et les lignes des faits du jeu à D, puis suivre le lien profond et contrôler ce que Results est autorisé à sélectionner. Une lecture conserve les faits métier.
5. Enregistrer les extraits expurgés, captures, mesures et verdicts par variante. Conserver méthode, URL expurgée, code, contexte et champs nécessaires. Écarter comptes réels, mots de passe, cookies, jetons, CSRF et exports bruts. Distinguer refus métier, incident simulé et anomalie du candidat. Restaurer les clones mutés et tracer les retests dans le PV.

## Frontières et points soumis à décision

- Radar sur une version exacte, archive autorisée comprise. Le longitudinal traverse les versions uniquement via une lignée explicite. C08 réserve à Produit toute règle de compatibilité sémantique plus stricte. Préserver l’aide sur les limites de continuité. [C08](../../backlog/planning/audit-20261027/contradictions.md)
- Dashboard présente activité et assignations personnelles selon le rôle. Pilotage mesure la couverture et les échéances d’une organisation. Un statut « À jour » décrit une échéance. Le lien Results contextualise organisation, famille et équipe éligible. C09 réserve à Produit toute évolution de sens des libellés. [Qualification MEP-016](../mep-016/README.md) · [Pilotage](../../architecture/steering-api.md)
- Le produit reste limité aux notes par critère et aux projections livrées. Les scores globaux, classements, agrégations incompatibles, comparaisons globales entre versions, tendances calculées et mesures individuelles sont hors contrat. C21 conserve sa décision visuelle et son inclusion au candidat propres. [Passages MESS](../../backlog/planning/mess-dependances.md)
### Décisions produit validées le 11 décembre 2026

- **FON-17.** MEP-033 porte le verdict FON-17 conformément à MEP-030. MEP-070 tient son propre verdict et trace les critères Pilotage → Results qu’il couvre. Il peut reprendre les pièces FON-17 du même SHA si installation ou clone équivalent, rôles, jeux, états et date D applicable concordent. Vérifier cette concordance et référencer le PV source, les variantes et chaque preuve. Aucun rejeu destiné à dupliquer une preuve identique. Si une pièce manque ou diverge, traiter uniquement l’écart affectant le critère MEP-070. La matrice conserve FON-17 complet comme référence de couverture. [Cahier MEP-030](../functional-acceptance-results.md#fon-17--couverture-échéances-et-drill-down-pilotage)
- **FON-15.** Tester séparément la bascule via Analyse, qui conserve la restitution sélectionnée (Graphique ou Données détaillées), et l’ouverture directe depuis le radar, sa clé ou le tableau, qui force Dans le temps / Graphique. Les filtres et les équipes restent préservés conformément au contrat. Le critère reste mémorisé lors de l’aller-retour via Analyse. Un changement volontaire d’organisation, de famille ou de version réinitialise équipes, critère et vues. [Contrat Results](../../architecture/results-api.md#react-et-graphiques)

### Arbitrage produit de consolidation MESS — FON-15c

[PASS-003](../../architecture/evaluation-taking-archive.md) prévaut. Sur un clone G4 multiversion, relever
l’état avant et après révision de A3 sur v2 admissible, de 6 à 5 pour Collaboration v2. Contrôler A=2→0→5,
B=8→7, les mêmes cinq observations et la stabilité des identités, rangs et provenances de complétion.
Sur un second clone initial, exercer le refus sur A2 de v1 archivée par `PUT /api/evaluations/{run}/revision/`
avec les trois réponses valides de cette passation, en proposant [5, 10, 7]. Appliquer la
[matrice](matrice.md) et renseigner deux verdicts distincts dans le [PV](pv.md).

Tout autre écart doit identifier l’occurrence, les sources en conflit, le scénario affecté, l’impact et la décision attendue. Une contradiction non résolue qui empêche de déterminer l’attendu bloque le verdict du scénario.

## Revue documentaire locale

Périmètre du diff limité à ces trois Markdown. Revue des références F19, MEP-030/067, MEP-032/068, acquis UX, contrats Results/Dashboard/Pilotage, README, règles, charte, DoD, stratégie et coûts de validation, fondamentaux et API. Aucun changement de capacité publique ou de contrat à reporter dans le README ou les sources canoniques.

Plan de contrôle local documentaire : cohérence scénario/rôle/oracle/preuve, liens, limite de 200 lignes, secrets, conflits et intégrité du diff. Aucune entrée applicative modifiée ni dépendance d’exécution à revalider pour cette prose. Tests de composant, intégrations API/ORM, suites E2E, couverture, build, migrations et OpenAPI relèvent de leurs gates ou de la recette future selon l’impact. La publication documentaire suit les règles du dépôt et ne constitue aucun verdict de recette.
