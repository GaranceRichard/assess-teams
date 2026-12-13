# Lot 1 — Peut-on prouver les ordres concurrents et les commits individuels ?

**Conclusions approuvées et publication documentaire autorisée.** Base du [mandat](plan-realisation.md)
`b37b5b316d58e37453edabaf9c9f2a58579b7074`. Étude sur pièces du 13 décembre 2026.
Aucun changement de statut, essai de recette, prototype, modification de configuration ou du produit.

**Conclusion.** Le kit 071 v1.0.1 permet de compter les réponses et de comparer des états durables.
Il ne démontre pas les 21 ordres complets ni le rang de chaque commit pendant O07. Les preuves
perdues lors d’une réécriture ne sont pas reconstituables en général. Une nouvelle observation
sur clone pourrait lever certaines ambiguïtés. Elle ne réparera pas les pièces historiques.

## Décision produit du 13 décembre 2026

**R3 demeure bloqué.** Le produit approuve les conclusions de l’étude et autorise sa publication
documentaire. Les **10 à 16 jours-personnes** proposés pour A + B, validation comprise, restent une
estimation. Aucun engagement de cette charge sans arbitrage complémentaire sur la nécessité des travaux.

| Option | Arbitrage |
| --- | --- |
| A — Réemploi | Avis favorable sur le principe. La réalisation exige un mandat distinct. |
| B — Observation des pairs | Décider séparément pour chaque ordre au vu des preuves historiques disponibles et des obligations effectives de qualification sur cible. Identifier le fait manquant avant d’envisager une observation supplémentaire. |
| C — Observation de la charge | Non autorisée à ce stade, y compris la préparation technique. |
| D — Fichiers externes | Conditionnée à la démonstration d’un besoin réel par l’inventaire de l’instance. |

Le produit retient le réemploi des **22 cas multiprocessus S10** dans leur portée démontrée.
L’écart potentiel `skipped`/`discarded` de TEC-08 est consigné comme
[anomalie d’instrumentation à confirmer et à traiter sous mandat ciblé](lot-1-reemploi.md#anomalie-dinstrumentation-tec-08).
Aucun nouveau PBI ni changement de statut canonique. Attendre les conclusions du lot 2 avant
de soumettre le prochain plan de lancement.

## Dossier de décision

- [Tableau des 21 ordres](lot-1-ordres.md) — trois témoins partiels, dix-huit autres ordres à
  démontrer avec le kit, séquences attendues, assertions et contre-épreuves.
- [Chronologie, quatre niveaux de preuve et réécritures](lot-1-capture.md) — pièces du ZIP et du
  banc, arrêts, limites d’attribution, contre-exemples et critère de classement des C-n.
- [Réemploi S10, TEC-08 et inventaire O07](lot-1-reemploi.md) — portée des preuves historiques,
  écarts de procédure et conditions à conserver pour la remise.

### Classement par exigence de la [matrice](matrice.md)

**Démontrable** indique un fait accessible avec l’existant dans la portée indiquée.
**Manquant** indique une exécution ou une pièce restant à fournir. **Limite** signale des observations
compatibles avec plusieurs explications ou une séquence incapable d’établir l’ordre requis.
Ces conclusions ne renseignent aucune cellule de recette cible.

| Besoin | Démontrable | Manquant | Limite et suite éventuelle |
| --- | --- | --- | --- |
| C1 · 08-A à D | Réglages sur deux ouvertures, issues nominales et de contention sur banc, projections après rollback. | Fichier commun, archivage, corrélations, libération, effets par action. | Une tentative ne date pas la prise du verrou. Examiner la preuve de l’attente avant tout arbitrage sur B. |
| C2 · 08-E/F/H | Gardes 010 et une récupération sous écrivain libéré. | Onze combinaisons, pauses, compteur et code réel de commande. | La fonction seule ne prouve pas la commande. Deux cas de relecture présentent une anomalie potentielle de l’attendu, à confirmer sous mandat ciblé. |
| C3 · 09 | Catalogue complet, trois témoins de banc et oracles historiques. | 21 dossiers de preuve avec acteurs, perdant, Journal, intentions et intégrité. | Le seul résultat HTTP admet plusieurs ordres. Examiner les oracles disponibles avant de statuer sur B par ordre. |
| C4 · 09 | Lecture de source HTTP suspendue, tentatives et certains retours de transaction. | Relectures après verrou, états exacts et validation des séquences. | `double_finalize` lance le second après écriture du premier. Les deux lectures préalables restent à prouver. B à arbitrer pour cet ordre. |
| C5 · 10-N et 14 | Départs et issues, drainage borné, latences disponibles et dernière note. | Neuf fenêtres complètes avec supervision, effets rapprochés et trois captures distinctes. | La fin du client ne clôt pas la transaction serveur. Aucun débit utile certifié pour un effet indécidable. A et dépendance R3. |
| R2 · 14 | O07 sans externe additionnel sur banc, bornes, inspection de copie et empreintes. | Inventaire réel, A/B, deux vérifications par lot, transfert, trois restaurations liées à 15. | Aucun externe additionnel transmis par le déclencheur. Option D seulement si requis. |
| R3 · 14/15 | État copié, exclusions temporelles certaines et corroboration conditionnelle par Log. | Corrélation complète, rang et effets pour chaque transaction. | Histoires indistinguables après écrasement. R3 bloqué, C non autorisée. |
| F6 · 033 S10 | Deux ordres équipe et intention, limites plan/run, trace détachée et double suppression. | Concordance du candidat, protection CA09, origine et droits sur cible via 034, contrôles 071. | Aucun scénario S10 dans le kit 071. Réutiliser les 22 cas internes dans leur portée, arbitrer tout supplément cible. |

## Estimations de l’étude sans engagement de travaux

Estimations de planification, sans mesure nouvelle ni devis. Un jour-personne (j-p) représente
7 h de travail. Fourchettes fondées sur un banc disponible, des jeux et accès fournis par les lots
3–4, un runtime privé admis et un cycle de correction court. Elles incluent rédaction, revue et
validation du moyen proposé. Elles excluent attente des fenêtres, qualification du candidat MESS,
préparation des lots amont et correction applicative. Les lignes sont incrémentales sauf le gel.

| Choix et responsable | Préparation | Validation | Total | Résultat, dépendances et coût sur la mesure |
| --- | ---: | ---: | ---: | --- |
| Gel des écarts · Produit | 0 | 0 | 0 j-p | Conserver ce constat et les blocages. Aucune perturbation, aucune preuve nouvelle. |
| A · Recette, réemploi | 2–3 | 1–2 | 3–5 j-p | Indexer 21 fiches, S10 et 08-H, préparer comparaison E2/E3 et fiches HTTP/O07. Double lecture sur pièces fermées. Aucun coût dans la fenêtre. |
| B · Recette, pairs temporaires | 4–6 | 3–5 | +7–11 j-p | Après A, lots 3–4 et visa de clone. Synchroniser les deux lectures, constater l’UPDATE réussi, la relecture métier, les effets et l’issue de la transaction externe. Les pauses changent la contention. Usage limité aux conflits contrôlés. |
| C · Recette et Exploitation, observation temporaire de la charge | 6–10 | 5–8 | +11–18 j-p | Après A et disponibilité des frontières de B. Étudier tous les écrivains, corrélation et comparaison des préfixes. Risque élevé de prolonger le verrou ou de perdre une observation. Arrêter au premier obstacle irréductible. |
| D · Exploitation, externes requis | 1–2 | 1–2 | +2–4 j-p | Après inventaire R2. Même déclencheur, liste ordonnée prouvée. Mesurer lecture, volume, durée totale et décalage de copie. Refus sur entrée manquante ou divergente. |

**Cumul théorique A + B + C** de 21 à 34 j-p, ou 23 à 38 avec D. L’estimation de C inclut 2–3 j-p
pour vérifier la couverture et les autorisations. Si le cycle authentifié
ne permet pas cette observation éphémère, arrêter avant toute réalisation. Ne pas modifier les
packages authentifiés ou leurs protections pour rendre l’essai possible.

Les estimations complémentaires suivantes dépendent des exigences retenues et ne figurent pas dans le cumul.

- **C2** — 1–2 j-p de préparation et 1–2 de validation pour aligner le témoin de récupération,
  joindre le verrou L3 à la commande due et vérifier les 12 variantes sur jeux prêts. Le verrou
  artificiel et la pause de reprise excluent toute comparaison directe au débit nominal.
- **F6** — si deux courses supplémentaires sur cible sont imposées pour équipe/DELETE, 2–3 j-p
  de préparation et 1–2 de validation sur les pairs de B, avec autorisation destructive sur clones.
  Un vrai worker additionnel exige de définir sa phase et son oracle avant estimation.

## Protocole proposé pour vérifier l’incidence, sans exécution dans ce lot

1. **Séparer les preuves.** B ne traverse pas le frontal. Sur pairs jetables, contrôler chaque ordre retenu,
   sa variante de refus et au moins un contre-exemple par famille de marqueurs, dont ordre inversé,
   lecture manquante, mauvaise cible et rollback après écriture. Comparer avec 040 et 010.
   Une barrière qui force un ordre ne démontre pas sa survenue pendant la charge.
2. **Limiter C.** Seulement après autorisation distincte, observation temporaire hors base, bornée,
   expurgée et retirée après contrôle. Aucun SQL de marquage, changement de SQLite, blocage volontaire
   de la charge ou journal permanent. Vérifier ouverture et fermeture de toutes les connexions utiles,
   identité des écrivains, horloges, événements perdus et état du banc après retrait. Une observation
   limitée au client ou à un seul processus ne suffit pas.
3. **Éprouver le raisonnement.** Sur clones distincts, comparer cas sans recouvrement, deux écritures
   écrasées par une troisième, valeur répétée, réponse perdue avant ou après commit, rollback,
   retour de commit manquant et copie indisponible. Exiger un résultat unique quand il est vérifiable
   indépendamment et une indécision explicite dans les cas ambigus. Aucun rejeu automatique.
4. **Comparer par paires.** Proposition de trois paires de fenêtres à deux clients avec O07,
   alternant sans/avec, avec/sans, sans/avec. Six clones équivalents, même hôte et versions,
   configuration, TLS, ACL, volumes, inventaire, profils, workers et pas de sondes. Une échéance
   réellement due au début de chaque mesure, une passe par minute sans chevauchement, mêmes témoins
   et charge [CHG-REF-01](../../operations/operations-load-protocol.md), sans autre charge simultanée.
   Quatre lectures et un PUT par cycle, au plus un cycle/s/client, 60 s puis 300 s, délai d’appel
   30 s et drainage jusqu’à 60 s. Conserver le décalage réel d’O07 lancé à +60 s de mesure.
5. **Chiffrer les écarts.** Pour chaque paire et type/issue, publier n, P50, P95 au rang supérieur,
   maximum, débit de départs, mutations démontrées/s, erreurs, BUSY, reprises, attentes observables,
   drainage, durée SQLite et totale, CPU, mémoire, disque et trous de collecte. Montrer écarts
   absolus et relatifs quand la référence est non nulle, puis dispersion entre répétitions.
   Indiquer « non mesuré » si une valeur manque, notamment si le témoin sans observation ne permet
   pas de compter les commits. Conserver les interruptions. Ne pas convertir une absence de BUSY
   sur trois paires en garantie de neutralité.
6. **Décider.** Arrêter selon P0 et R0, refuser toute perte de protection ou erreur nominale.
   Figer les tolérances de comparaison avant départ avec le produit, sans créer de SLA C11.
   Si l’observation change l’ordre ou la contention, ou si l’incidence reste indécidable, isoler
   les résultats instrumentés et maintenir le blocage. Aucun transfert de rang entre deux passages.

Six fenêtres représentent 30 minutes mesurées, 36 minutes avec échauffement et jusqu’à 42 minutes
avec drainage, hors préparation, vérification et reprise. Prévoir six créneaux de comparaison distincts
si C est retenue, en plus des neuf CHG et trois REP du plan. Sur une chaîne à une échéance quotidienne,
cela donne au moins 18 créneaux au total. Aucun décalage d’horloge ni fusion des campagnes.

## Revue documentaire et conditions de clôture

Le mandat publié précède cette étude. La revue a confronté le ZIP, les reçus, les sources et les
PV sans travail technique. Les refus décrits proviennent des pièces citées ou sont explicitement
proposés. Le rapport et son renvoi dans le plan relèvent du dossier autonomie MESS. Les statuts,
la vitrine README, les règles, la charte, la DoD, la stratégie de tests, l’architecture et les
contrats API/OpenAPI restent inchangés. Aucun parcours, schéma, migration ou exécutable touché.
Contrôle documentaire seul selon la [matrice qualité](../validation-costs.md). Une future évolution
de l’outillage suivrait le plan du diff réel, exhaustif pour l’outillage transverse.

La clôture du lot 1 exige la publication, le succès de la CI du SHA exact et la synchronisation sûre
de `main`. Chaque travail technique exige son propre lancement. Le réemploi des gardes 08-H reste proposé.
I01, I03 et C11 restent ouverts. Aucun verdict MESS ne découle de cette revue.
