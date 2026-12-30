# Autonomie de recette MESS — inventaire au SHA de référence

[Inventaire des besoins et responsables](matrice.md) · [Lots et décisions](plan-realisation.md) · [Conditions de sortie](criteres-sortie.md)

**Inventaire initial approuvé par le produit.** À la date de référence, la pose, le cycle, la capture et une partie
des observations sont réutilisables. Il manque des états initiaux reproductibles, des moyens de provoquer
et de constater certains incidents, et une preuve de l’ordre des écritures pendant O07. La [matrice](matrice.md) distingue ces écarts.
**Actualisation du 30 décembre 2026.** Les écarts ci-dessous décrivent le SHA initial.
Les [arbitrages](arbitrages.md) retirent l’ordre exhaustif pendant O07, reportent TEC-16 F3
et excluent seize compléments TEC-09. Les deux études sont terminées. Le [plan courant](plan-realisation.md#ordre-et-capacité) s’applique
sans quota de lots. Les [travaux résiduels](../../backlog/planning/mess-10-residuel.md) déduisent
les acquis intervenus depuis cet inventaire. Chaque lancement reste soumis à décision.

Base vérifiée de `main` et `origin/main`, également source de l’instrument v1.0.1,
`e012f5535e26a0f6e9bc87e3d941ceeb2facbe7e`. Le candidat applicatif et sa précédente restent à désigner.
Les huit PBI restent **Ouverts, date N/A** au [registre E04](../../backlog/tracking/mess-e04.md).
I01, I03 et C11 restent ouverts. Cet audit documentaire ne lance ni chantier technique ni recette.
Les identifiants de besoins et de lots sont locaux à ce dossier.

## Portée et méthode

Pour chaque variante, rapprocher exigence, prérequis, données, acteur, commande ou geste, observation
indépendante, refus, pièce attendue, arrêt et retour sûr. Lire le protocole avec sa matrice et son PV.
Un moyen présent sans preuve sur la variante conserve un écart de démonstration. Les contrôles ci-dessous
portent sur les documents, les sources et les fichiers remis, sans exécution d’un scénario.

| Consommateur et contrat | Entrée et enchaînement | Sources à joindre à sa fiche |
| --- | --- | --- |
| [F18](../../backlog/source/mess/f18.md) MEP-032 | TEC-17 en amont, puis TEC-01 sur cible vierge. Distinguer pose au premier plan et cycle autorisé. | [Protocole](../mep-032/protocole.md) · [N, R, A](../mep-032/matrice.md) · [PV](../mep-032/pv.md) |
| F18 MEP-068 | Après PV 032 et cycle 063. TEC-02 couvre la fenêtre d’usage, avec témoins internes TEC-11 et démarrage/supervision TEC-12. | [Protocole](../mep-068/protocole.md) · [A, I, R](../mep-068/matrice.md) · [PV](../mep-068/pv.md) |
| [F19](../../backlog/source/mess/f19.md) MEP-033 | Après 068, permissions et ORG-004. Administration, S01–S11, Journal, verdict FON-17. | [Protocole](../mep-033/protocole.md) · [Matrice](../mep-033/matrice.md) · [PV](../mep-033/pv.md) |
| F19 MEP-069 | Après 068. Préparer les états avant archivage. Ordre 08 → 10 → 11 → 12 → 13 → 09 sur jeux réservés. | [Protocole](../mep-069/protocole.md) · [Matrice](../mep-069/matrice.md) · [PV](../mep-069/pv.md) |
| F19 MEP-070 | Après 068. G4/G5 propres. Reprendre de 033 uniquement les pièces concordantes de FON-17. | [Protocole](../mep-070/protocole.md) · [Matrice](../mep-070/matrice.md) · [PV](../mep-070/pv.md) |
| [F20](../../backlog/source/mess/f20.md) MEP-034 | Après 068. Témoins nominaux avant refus, clones séparés pour les incidents et la purge. | [Protocole](../mep-034/protocole.md) · [Matrice](../mep-034/matrice.md) · [PV](../mep-034/pv.md) |
| F20 MEP-071 | Après 068 et cycle 063. Réglages et nominal avant conflits. Séparer charge, injections et reprise. | [Protocole](../mep-071/protocole.md) · [Matrice](../mep-071/matrice.md) · [PV](../mep-071/pv.md) |
| F20 MEP-072 | Après 068 et aptitude 027, avec 026/063/064/065 et moyens 071. Deux chaînes indépendantes. | [Protocole](../mep-072/protocole.md) · [Matrice](../mep-072/matrice.md) · [PV et réserves](../mep-072/pv.md) |

Les six derniers dossiers exigent leurs entrées propres, dont les prérequis des registres
[accès](../../backlog/tracking/mess-e01.md), [expérience](../../backlog/tracking/mess-e02.md)
et [exploitation](../../backlog/tracking/mess-e03.md). Un moyen publié peut appartenir à un PBI ouvert,
en particulier MEP-024/026/027/063. Ne pas déduire leur clôture de cet inventaire.

## Ce qui est réellement disponible

### Application et exploitation

- [MEP-024 format 2](../../operations/autonomous-package/tooling.md) sélectionne le backend de production,
  les migrations, commandes, outils, assets, Caddy, pip local et wheels. Les [sources](../../../scripts/distribution/package_sources.py)
  excluent les tests et `development_data`. Les fixtures de développement documentent les jeux.
  Les trois archives de banc inventoriées par [032](../mep-032/protocole.md) ont des reçus
  `APPLICATION_PACKAGE_PREPARED` avec `installable: false`. Leurs octets ne constituent aucune admission.
- [MEP-028](../../operations/installation-guide.md) couvre vérificateur indépendant, contrôle I01,
  préflight, pose, SQLite, premier compte, collecte et diagnostic. [MEP-066](../../operations/operations-guide.md)
  couvre cycle, O03/O04, purge, continuité et incidents. Employer le chargement isolé de la release et ses
  wheels pour les commandes Django, y compris celles encore illustrées par `manage.py` dans les cahiers.
- La [liste de distribution](../../../scripts/distribution/package_assemble.py) comporte 24 documents
  d’exploitation, dont MEP-028 et les pages O01–O08. Elle omet notamment `operations-guide.md`,
  le protocole de charge et les cahiers de recette. L’archive 071 place ses neuf Markdown à plat.
  Par exemple le lien d’`interfaces-mess.md` vers `../mep-072/pv.md` ne trouve aucune cible dans le ZIP.
  Prévoir un dossier documentaire voisin, sans ajout dans les arbres authentifiés.

### Vérification du lot MEP-071 v1.0.1

Lecture du répertoire de livraison externe `MEP-071/v1.0.1/<SHA de référence>`. Les SHA-256 recalculés
sur le ZIP et le manifeste interne concordent avec `preuve-remise.json` et `publication.json`.
Les 31 chemins du manifeste ont chacun la taille et l’empreinte attendues dans les 32 entrées du ZIP,
manifeste inclus. Les empreintes des 31 fichiers dans le worktree de référence concordent aussi.
Le [constructeur](../../../scripts/recette_mep071/bundle.py) liste 20 modules, neuf
documents, LICENSE et NOTICE. Cette comparaison locale laisse à P0 l’authentification par canal indépendant.

| Objet | SHA-256 constaté |
| --- | --- |
| `mep-071-instruments-1.0.1.zip` | `732579d6b8c90a520bacc82f29440fcb1a7491f5e1db81f53f8343b74b3f669a` |
| `manifest.json` | `195db2f8cc779777ce7fa050e629e5d372b516f9c3b4a382cc87ac81284a249b` |

Le reçu de publication rapporte une CI push réussie, run 49149747070. Le reçu de remise rapporte deux
assemblages identiques, un essai hors checkout sur Python 3.12.10 / SQLite 3.49.1, deux départs et deux
issues BUSY/succès, O07 avec notes 5 → 9 → 0 et position individuelle indéterminée. Embarquer les reçus,
`empreintes.json`, `appels-regression.json` et `rapprochement-o07.json` avec leurs références.
La [validation sur banc](../mep-071/validation-banc.md) conserve le premier palier à deux Coachs interrompu.
Sa cause précise et le comportement du candidat restent à établir. Aucun palier cible acquis.

| Interface du [lanceur](../../../scripts/recette_mep071/run.py) | Portée vérifiée par lecture et pièces à exploiter | Limite à lever |
| --- | --- | --- |
| `verify`, `cases` | Liste positive, manifeste, catalogue de 20 paires et 21 variantes techniques dont 12 combinaisons workers. | Les 41 noms incluent les 21 MEP-040. Leur présence ne démontre aucun ordre. |
| `inspect --full` | [Inspection](../../../scripts/recette_mep071/inspect_db.py) en transaction de lecture, fichier existant, intégrité, FK, invariants 064, `inspection.json`. | [Projections](../../../scripts/recette_mep071/snapshot.py) par organisation. Identité détachée absente, textes et repères hachés, files globales agrégées. Aucun argument CLI pour les corrélations HTTP. |
| `settings` | Deux ouvertures Django et réglages du fichier identifié dans `settings.json`. | Ne prouve pas à lui seul le chemin des services actifs. Rapprocher plan, identités et tâches. |
| `inject` | [Appels](../../../scripts/recette_mep071/actions.py) Django authentifiés dans des pairs temporaires ou fonctions de remise. `before.json`, `after.json`, événements et résultats. | Ni traversée Caddy ni exécution systématique de la commande worker. Les [assertions](../../../scripts/recette_mep071/checks.py) ne couvrent pas tous les invariants du PV. |
| `load` | HTTPS avec CSRF, `window.json`, `events.jsonl`, `calls.json` et `summary.json`. [Plan](../../../scripts/recette_mep071/workload.py) de quatre Coachs requis même à un ou deux actifs. | Le niveau sélectionne les premiers clients. Lier chaque version Results à une complétion visible, chaque question à sa source. |
| `load --rep-ref` | Deux actifs, confirmation O07, sorties et décalage réel, `o07-copy.jsonl` et `o07-reconciliation.json`. | Le [déclencheur](../../../scripts/recette_mep071/backup_handoff.py) appelle déjà `create` et ne passe aucun `--required-file`. Ne pas déclencher une deuxième capture ni omettre un externe requis. |
| `observe` | [Sondes](../../../scripts/recette_mep071/observe.py) minute, Health, volumes, files, PID et Planificateur. | Processus local interrompu par un redémarrage hôte. Un trou de collecte ne borne pas seul l’indisponibilité. |
| `stop` | Signal `STOP-MEP071` du clone. Conserver preuves et signal. | Vérifier fin des pairs, verrous et tâches. O02 reste nécessaire pour les services. |

Appliquer le [guide livré](../mep-071/guide-remise.md) et les [interfaces](../mep-071/interfaces-mess.md)
aux mentions prospectives du [mode opératoire](../mep-071/mode-operatoire.md). Pour chaque campagne,
préparer le permis ancré, le plan et les accès privés selon les [gardes](../../../scripts/recette_mep071/inputs.py).
Permis absolu, chemins internes relatifs sous sa racine locale, `sqlite.file` absolu concordant sur clone,
`closed-copy` pour inspection du lot vérifié. Garder les preuves hors du répertoire fermé O07.
Ne déduire ni la provenance ni les droits effectifs du seul champ `candidate` du permis.

## Décisions et points à vérifier avant la remise

1. **Variables et tâches.** `$runtimeArgs` désigne l’admission dans MEP-028/072 et le backend et les
   dépendances dans le guide 071. Séparer les consoles. Remplacer les exemples de tâches par les noms
   `AssessTeams-<clé>-<composant>` de [cycle.json](../../../scripts/distribution/cycle_plan.py),
   dont `password-resets`. Renouveler les PID après redémarrage.
2. **FON-15c.** [PASS-003](../../architecture/evaluation-taking-archive.md) prévaut. La
   [matrice Results](../mep-070/matrice.md) retient A3 sur v2 admissible, de 6 à 5, soit A=2→0→5.
   Même run, date initiale, provenance, rang et nombre d’observations. Le [PV](../mep-070/pv.md)
   sépare le refus de révision sur A2/v1 archivée.
3. **FON-16b et 18b.** L’interface commune 071 attribue le 500 à 16b. Le [cahier Results](../functional-acceptance-results.md)
   et la matrice 070 placent le retard et le 500 en 18b. Conserver en 16b les vrais refus de droits avec CSRF valide.
4. **Barrières.** Le [pilote](../../../scripts/recette_mep071/scenarios.py) lance le second pair après
   `before_commit` dans les cas BUSY. Pour `double_finalize`, cela ne garantit pas deux lectures
   avant la première écriture. Les [marqueurs](../../../scripts/recette_mep071/boundaries.py) distinguent
   tentative d’écriture, lecture du run et commit. Revoir également l’état initial observé pour `stale_score`
   et la relecture sous verrou des copies. Le lot 1 distingue réponse HTTP, état durable final, preuve
   individuelle du commit et position par rapport à la capture. Chaque fait indécidable reste explicite.
5. **Reprise.** [O08](../../../backend/tools/sqlite_restore_destination.py) protège les chemins source,
   runtime inclus. Seul le [rollback](../../operations/installation-rollback.md) prévoit le partage exact
   du runtime en lecture seule. Le lot 2 doit établir si une destination O08 isolée est compatible
   avec un seul runtime Python privé admis. Signaler toute incompatibilité sans déroger à cette contrainte.
6. **Versions.** La dernière modification des migrations à cette base reste `757c129`.
   Les [paires de banc](../mep-072/pv.md) ne démontrent aucun écart réel de graphe admissible.
   Le lot 2 recherche une paire authentifiée à écart de schéma réel, sans migration artificielle.
   Le témoin à table indépendante O08 ne couvre pas la confrontation de versions TEC-16.

## Lecture des 21 conflits TEC-09

Le repère C3 de la [matrice](matrice.md) couvre chaque cas ci-dessous. C4 traite les ordres non prouvés.
Les [tests du lot](../mep-071/revue-v1.0.0.md) démontrent seulement trois témoins, marqués **banc**.
Les dix-huit autres ont une entrée instrumentée. Pour tous, comparer les [actions réelles](../../../scripts/recette_mep071/cases.py)
aux [ordres exigés](../mep-071/matrice.md) et aux preuves de développement MEP-040.

| Variantes | Besoin observé lors de l’inventaire initial |
| --- | --- |
| `double_finalize` **banc**, `finalize_score`, `score_finalize`, `stale_score` | Observer les lectures et la première écriture des concurrents. Distinguer BUSY du refus après commit. Vérifier la note 9 si gagnante, l’auteur, la date et l’unique activité après répétition. |
| `copy_finalize`, `double_copy` **banc**, `copy_validate`, `validate_copy_archived` | Établir version effectivement relue, FK du run, état archivé, numéros successifs, unique active, compteurs et lignées. |
| `double_validate`, `validate_edit`, `copy_edit`, `stale_copy` | Identifier renommage, validation ou suppression avant la relecture. Prouver le contenu copié et l’absence d’activité ou de numéro imputable au perdant. |
| `double_deactivate`, `double_demote`, `deactivate_demote`, `detach_deactivate` | Prouver le verrou commun et la relecture du dernier Admin, y compris l’identité sortie, ses rôles et responsabilités. |
| `delete_demote`, `put_deactivate_demote`, `compatible_admins` | Distinguer les alias de désactivation, les intentions et activités du seul gagnant ou des deux succès permis sur trois Admins. |
| `writer_timeout`, `commit_rollback` **banc** | Distinguer attente d’écriture et refus au commit après écriture. Prouver le compteur, les questions, la forme des versions et le Journal après fermeture. |

Pour les reprises 08-E/F, [le pair](../../../scripts/recette_mep071/actions.py) appelle les fonctions métier
et [le lanceur de pairs](../../../scripts/recette_mep071/peers.py) écarte leurs sorties standard.
Une issue numérique du pair ne démontre donc pas la sortie de la commande Django du Planificateur.
Joindre les traces du processus réel quand le cahier les exige.

## Revue documentaire

La préparation se limite à l’autonomie de ces recettes. Confrontation des trois cahiers, des guides,
des huit dossiers et des preuves disponibles aux [fondamentaux](../../architecture/fundamentals.md),
au [contrat API](../../architecture/backend-api.md), à la [charte](../quality-charter.md), à la
[DoD](../definition-of-done.md), aux [règles](../agent-rules.md), à la [stratégie](../test-strategy.md)
et à la [politique documentaire](../documentation-policy.md). Aucun impact sur le [README](../../../README.md),
les contrats, les dates ou les statuts. Les limites résiduelles restent soumises au produit.
