# Autonomie MESS — plan de réalisation et mandats d’étude

[Inventaire](inventaire.md) · [Matrice](matrice.md) · [Critères de sortie](criteres-sortie.md)

**Le produit approuve l’inventaire et le principe du plan.** La publication est documentaire.
Les 74 besoins relèvent des huit PBI existants. Deux s’emploient directement, 57 demandent une procédure
ou une configuration, 10 nécessitent un apport technique et 5 relèvent du MESS. Mutualiser les procédures
et configurations par capacité. Le nombre de besoins ne mesure pas l’avancement des recettes.

**Décisions applicables.** [PASS-003](../../architecture/evaluation-taking-archive.md) prévaut en FON-15c.
Sur G4 multiversion, réviser A3/v2 admissible de 6 à 5. A devient 2→0→5, B reste 8→7.
Conserver les cinq observations, le run, son rang, sa provenance et sa date de complétion initiale.
Vérifier séparément le refus sur A2/v1 archivée selon le [protocole 070](../mep-070/protocole.md).
Maintenir un seul runtime Python privé admis et **deux lots actifs au maximum**.

## Deux premiers lots à soumettre pour lancement

Les deux études peuvent avancer en parallèle après clôture du chantier documentaire. Le lot 1 est prioritaire
si une même personne ou ressource est requise. Le produit autorise le principe de l’étude de faisabilité.
La publication de ce plan ne lance aucun mandat. Aucun développement, prototype, modification d’application,
migration, changement de paramétrage ou campagne de recette dans ces deux périmètres.

### Lot 1 — Faisabilité de la preuve de concurrence et des commits C-n

[Conclusions approuvées et arbitrages du lot 1](lot-1.md). Publication documentaire autorisée.
R3 demeure bloqué. Aucun travail technique engagé. Attendre les conclusions du lot 2 avant de
soumettre le prochain plan de lancement.

**Pilote** — Recette avec expertise SQLite. **Effort d’étude** — L. **Consommateurs** — 071 TEC-08/09/10
et 072 TEC-14/15, avec vérification de la limite de réemploi pour 033 S10. Besoins C1–5, R2–3 et F6.

**Entrées** — [catalogue et preuves 071](inventaire.md), ZIP v1.0.1 et reçus de banc, appels et traces O07,
[ordres MEP-040](../../operations/sqlite/critical-conflicts-matrix.md), [PV 071](../mep-071/pv.md)
et [PV 072](../mep-072/pv.md). Commencer sur ces sources sans attendre le choix de la paire du lot 2.

**Livrable** — rapport de faisabilité avec tableau par ordre, chronologie des exemples disponibles,
limites intrinsèques, moyens à réutiliser et options chiffrées à soumettre au produit.

| Fait à établir | Question de preuve à trancher |
| --- | --- |
| Réponse HTTP | Quel départ, client, statut, délai et identifiant de corrélation sont effectivement observés, y compris après arrêt ou timeout ? |
| État durable final | Quelles valeurs et relations persistent après fermeture, et quels états intermédiaires ont pu être écrasés ? |
| Commit individuel | Quelle pièce relie la mutation et ses effets à une transaction effectivement validée ou annulée, dans quel ordre et avec quelle incertitude ? |
| Position par rapport à la capture | Quels faits établissent la présence ou l’absence au point SQLite, malgré la fenêtre de copie et les réécritures ? |

**Critères d’acceptation proposés**

1. Couvrir les 21 ordres, en isolant les trois témoins exercés. Pour chacun, rattacher marqueurs de lecture,
   écriture, verrou, commit ou rollback, effets durables, preuve manquante et limite des assertions.
   Examiner les deux lectures de `double_finalize` et les cas de relecture sous verrou.
2. Confronter les quatre niveaux ci-dessus aux pièces v1.0.1. Examiner BUSY et succès simultanés,
   réponse tardive ou absente, notes réécrites et copie 5 → 9 → 0. Identifier explicitement les exemples
   seulement théoriques, les ordres non prouvés et les effets indécidables. Aucun instant déduit de +60 s.
3. Classer chaque exigence en démontrable avec l’existant, démonstration manquante, ou limite intrinsèque
   argumentée. Pour les écarts, comparer réemploi, observation temporaire éventuelle et maintien du blocage.
   Estimer effort, dépendances, risques de perturbation, protocole de comparaison et coût de validation.
4. Soumettre les choix au produit. Aucune journalisation transactionnelle permanente, modification des
   paramètres SQLite, optimisation ni réduction des protections. Un ordre impossible à prouver reste bloquant.

### Lot 2 — Faisabilité de la reprise avec Python unique et écart de schéma réel

**Pilote** — Distribution avec Exploitation projet. **Effort d’étude** — M.
**Consommateurs** — 032 et 072 TEC-14 à 16, plus les clones O08. Besoins P1–2, J2, R1–2, R7–10.

**Entrées** — [inventaire des remises](../mep-032/protocole.md), [contrat 024](../../operations/autonomous-package/protocol.md),
archives, reçus, ancres et historique de migrations disponibles en préparation, [sélection 072](../mep-072/protocole.md),
[O08](../../operations/sqlite-restore.md), [O06](../../operations/installation-upgrade.md) et
[065](../../operations/installation-rollback.md). L’étude de disponibilité est indépendante du lot 1.
La preuve de l’ordre C-n reste de sa responsabilité.

**Livrable** — tableau des couples examinés et motifs d’acceptation ou d’exclusion, schéma des chemins
et des droits, conclusion distincte pour O08, O06/065 et TEC-16 F3, options et coûts résiduels.

**Critères d’acceptation proposés**

1. Identifier les versions, SHA, filiation, archives, manifestes, reçus, ancres indépendantes et outils
   réellement présents. Distinguer sources reconstructibles, octets disponibles, packages authentifiés
   et qualification exacte. Une pièce absente reste une réserve.
2. Confronter les migrations historiques, les nouvelles feuilles, le schéma appliqué et les preuves disponibles.
   Rechercher un écart réel compatible avec la marche avant. Ne créer aucune migration artificielle.
   Distinguer le témoin O08 à table indépendante, le diagnostic 025 code 21 et le retour 065 sur trace O06.
3. Examiner la protection des chemins O08, le partage en lecture seule propre à 065, les externes requis
   et les conditions d’admission. Démontrer sur pièces la compatibilité avec **un seul runtime Python privé
   admis**, ou expliciter la condition qui l’empêche. Refuser tout recours à un second Python.
4. Conclure par couple et scénario. Sans paire admissible, bloquer le nominal TEC-16. Sans écart authentique,
   maintenir F3 bloqué même si le nominal est envisageable. Chiffrer les options compatibles, dont la recherche
   d’une version antérieure ou l’attente d’une évolution réelle. Garder le choix final pour la remise.

## Décisions à reprendre après les études

- F6, réemployer les 22 cas multiprocessus S10 dans leur portée démontrée. Le kit 071 ne les exécute pas.
- C2, examiner les gardes 08-H disponibles. L’[anomalie potentielle de TEC-08](lot-1-reemploi.md#anomalie-dinstrumentation-tec-08)
  reste à confirmer et à traiter sous mandat ciblé.
- H2/T2/M3/L3, soumettre les moyens éphémères manquants avec leur preuve de phase et leur retrait.
  Affecter le 500 Results à 18b et les refus Viewer/Coach à 16b selon le cahier et la matrice 070.
- R2, fixer l’inventaire réel des externes. Bloquer toute capture incomplète et tout inventaire vide de convenance.
- D1–D4, recenser les pièces et autorisations attendues du MESS. I01 et I03 restent ouvertes.
  D5 conserve les objectifs éventuels de [C11](../../operations/installation-prerequisites.md).
  Les observations de référence n’engagent aucune garantie de site.

## Suites conditionnelles par capacité commune

Les suites de réalisation requièrent chacune une décision de lancement distincte. Les estimations de la [matrice](matrice.md)
incluent la preuve et la notice de chaque moyen. Les tailles des études ne couvrent aucun développement.

| Lot, responsable et nature | Entrées | Périmètre et livrable de sortie | Contrôle et effort |
| --- | --- | --- | --- |
| 3 · Distribution, configuration et procédures | [Conclusions et arbitrages du Lot 2](lot-2-faisabilite.md#décision-produit-du-13-décembre-2026), matériel de banc autorisé | P1–2/P5–6, I1–3, N1–2, R1 et sélection R8/R10. Nomenclature, chemins, compatibilité, capacité disque, règles réseau et variantes de refus. | Documentation et banc de pose, cycle et transfert · L |
| 4 · Données, préparation technique et fiches · [Clos sur banc Windows](lot-4/README.md#visa-produit-et-clôture-du-18-décembre-2026) | Dépendances Lot 3 et O08 R1 satisfaites sur banc | J1–4, E1–3. États initiaux, copies et témoins négatifs, dictionnaire des ID, relevés avant/après et restaurations vérifiées. | Réemploi des jeux autorisé pour les lots 5 à 8. I01, I03, C11 et R3 ouverts. · L |
| 5 · Recette, instrumentation de concurrence · [Option A approuvée](lot-5/README.md) | Décision après 1, moyens 3 et jeux 4 disponibles | C1–4 et R3 selon faisabilité, seuls points manquants, preuve des ordres et contre-exemple. | Instrument et banc multiprocessus · XL |
| 6 · Recette et Sécurité, procédures et simulation | Jeux et oracles du lot 4 disponibles, profils réseau et client | F1–18, U1, H1–2, T1–6. Cartes de rôle, oracles, mesures UX, refus HTTP, simulation isolée et retrait. F6 consomme le résultat de 1. | Client, transport et banc fonctionnel · L |
| 7 · Exploitation projet, incidents et rétention | Jeu G-J du lot 4 disponible, barrières de 5, relais et visas | M1–3, L1–3. Cartes par file, profils de panne, historique G-J, reçu suspendu, copies négatives et reprise. | Instrument, SMTP, purge et intégrité · L |
| 8 · Exploitation projet et Distribution, reprise et charge | Moyens 3–5 dont G-R du lot 4 disponible, témoins M1/M3/L1 de 7 | C5–8, R2–10. Supervision, deux chaînes G-R, lots de schéma, arrêts par phase, rapprochement et décisions de reprise. | Banc Windows, charge et continuité · XL |
| 9 · Recette, consolidation documentaire | 3–8 | P3/P4, index local et bordereau scellé, PV vierges, exemples, décisions, incidents, renvois et essai par un opérateur tiers. | Documentation puis répétition selon les critères de sortie · M |

[Décision du Lot 3 et mandats soumis pour O08 et le Lot 4](lot-3/README.md#décision-produit-du-14-décembre-2026)

### Travaux à intégrer au Lot 3 après décision de lancement

- **TEC-16 nominal.** Préparer une paire authentifiée à graphe de migrations identique.
  Réserver la désignation du candidat final à la remise. Aucune campagne de qualification engagée.
- **O08 autonome.** Avec un seul Python privé admis, comparer le réemploi du partage sécurisé
  en lecture seule de MEP-065 au transfert séquentiel avec nouvelle admission et indisponibilité
  temporaire de la source. Chiffrer réalisation, qualification, exploitation et maintenance.
  Préserver toutes les protections des chemins modifiables, données, secrets et lots de sauvegarde.
- **TEC-16 F3.** Limiter la recherche historique à un jour-personne. Garder F3 bloqué faute de
  paire authentifiable, compatible et à écart réel de schéma. Aucune migration artificielle.

### Ordre et capacité

- Chemin critique probable **2 → 3 → socle de 4 → 5 → 7 → 8 → 9**. Le lot 1 conditionne le lot 5.
  Une paire inapte ou un ordre non observable impose un arbitrage avant d’engager les travaux dépendants.
- Après les études, répartir les deux places entre la fin de 4 et le démarrage de 5, puis 6 et 7 sur
  des ressources distinctes. Un seul lot à la fois modifie l’instrumentation partagée. Constituer les fiches
  et le bordereau au fil des lots afin de préparer 9 sans ouvrir de troisième chantier.
- Réserver séparément les neuf fenêtres CHG-REF-01 et les trois captures REP-REF-01 à deux clients,
  chacune avec départ quotidien dû au début de la mesure. Sur une seule chaîne à une fenêtre par jour,
  ces douze passages exigent au moins douze créneaux. Prévoir en plus trois chaînes O06/065 et les refus.
  Ne pas avancer l’horloge, cumuler deux charges, assimiler le palier 2 à la sauvegarde ni accélérer une expiration.
- Le travail sur des versions de banc ne fixe pas le candidat final. Au gel, comparer les entrées effectives,
  reconstituer les pièces qui en dépendent et exiger les qualifications exactes. Aucun résultat de banc
  ne remplit une cellule de recette MESS.

## Contenu technique minimal proposé

**Données et lecture.** Partir des écrans et de l’inventaire 034. Employer la commande Django existante
`createsuperuser` via le chargement isolé pour le second Superadmin de R7 sur clone autorisé.
Conserver les états que les interfaces produisent. Pour J3, L1 et R7, remettre les seuls jeux manquants
préparés hors cible avec journal de constitution, contrôles d’intégrité et restauration témoin.
Les données historiquement incompatibles avec les contrôles O07 suivent un transport négatif séparé.
Pour E3, comparer d’abord les valeurs connues par empreinte. Préparer les seules lectures fixes restantes
en lecture seule sur copie autorisée, avec contrôle d’identité, de schéma et de sélection. Aucune requête
à concevoir sur site, aucun nouvel éditeur de base.

**HTTP et UX.** Utiliser le client 034 pour les vrais refus. Vérifier sa capacité à transmettre chaque
variation, en particulier Origin et Referer. Si une valeur est filtrée avant la frontière, sélectionner
et éprouver un client déjà autorisé avant remise. Pour H2, privilégier une configuration temporaire du
frontal isolé si les modules livrés le permettent. Restreindre la simulation à l’origine, la méthode,
la route et la fenêtre prévues. Vérifier le statut réel dans le navigateur, la non-transmission de la
mutation et la suppression du profil. Distinguer PATCH palette 500 du [témoin UX](../../../frontend/e2e/palettes.spec.ts),
PUT note 400, et lectures retardées puis 500. Laisser intacts package, TLS, ACL, CSRF et application.
Pour T2, prouver d’abord les frontières visibles avec les deux modes existants. Limiter le montage
complémentaire aux observations réellement manquantes sur deux pairs autorisés.

**SMTP et purge.** Pour M2/M3, cartographier les capacités du relais par étape et par file.
Réutiliser `smtp_busy` et `stop_smtp` pour la notification générale éligible sur le périmètre autorisé.
Si une phase manque au relais, le projet prépare et valide son dispositif isolé avant transfert.
N’ajouter que les synchronisations absentes, dont celle de récupération après acceptation.
L3 réemploie les verrous bornés de 071 sur clones de purge. Distinguer signal entre lots, limite
de budget, verrou et défaut au contrôle final. Réutiliser ce moyen pour C2 si nécessaire afin
d’observer le code de la [commande due](../../../backend/assessments/management/commands/send_due_evaluation_notifications.py)
en plus de la fonction appelée par 071.

**Concurrence et capture.** Confronter chaque événement aux [ordres 040](../../operations/sqlite/critical-conflicts-matrix.md)
et aux [appels 071](../../../scripts/recette_mep071/scenarios.py). Une barrière fixe un ordre sur pair
d’essai. Elle n’atteste pas le même ordre dans la charge HTTPS. Pour R3, partir du registre v1.0.1,
des bornes de copie, des logs persistés et des trois états. Sur clone jetable, confronter un cas
sans recouvrement, deux notes réécrites et une réponse perdue. Évaluer si une observation temporaire
autorisée permet de relier transaction, ordre effectif de validation, corrélation et effets durables.
Mesurer avec et sans observation, à paramètres identiques, les différences de latence, d’erreurs
et de contention. Rejeter toute méthode déduisant le commit du seul retour HTTP, du dernier score,
de l’ordre des Logs ou de l’instant +60 s. En l’absence de solution probante, documenter l’impossibilité.
Si R2 exige des externes, examiner la transmission contrôlée de la liste ordonnée à O07 par le
déclencheur existant avec preuve d’identité. Soumettre cette extension avant tout travail.

## Gates selon le diff réel

- Présent dossier et futurs lots de prose auditée seule, contrôle documentaire, liens, cohérence des
  scénarios, lignes et secrets. Aucun test applicatif pour ce diff.
- Pour chaque lot technique autorisé, préparer d’abord son [document propriétaire](../documentation-policy.md).
  Tests ciblés du composant, nominal, refus réel, arrêt et régression, puis intégrations identifiées.
  Les jeux et documents distribués nécessitent leur propre analyse d’impact.
- Outillage de validation ou distribution transverse, configuration ou dépendance inconnue,
  plan exhaustif. SQLite, transactions ou sécurité internes, backend renforcé si la matrice le prévoit.
  Contrats et parcours exposés, frontend et E2E concernés. Conserver les seuils, le lint, le formatage,
  les contrôles de sécurité, migrations et OpenAPI applicables. Aucun changement métier prévu.
- Suivre la [matrice de validation](../validation-costs.md) et les règles de réutilisation des preuves.
  Pour chaque publication autorisée, resynchronisation et `npm run publish` avec pré-push obligatoire
  sur diff réel, synchronisation sûre du principal et CI indépendante du SHA.
  La qualification exhaustive et la promotion du candidat exact restent distinctes de la publication.
