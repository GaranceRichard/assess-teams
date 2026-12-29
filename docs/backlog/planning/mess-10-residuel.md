# MESS 1.0 — Travaux résiduels pour la remise autonome

[Ordre de réalisation](../../quality/autonomie-mess/plan-realisation.md) ·
[Arbitrages produit](../../quality/autonomie-mess/arbitrages.md) ·
[74 besoins, variantes et responsables](../../quality/autonomie-mess/matrice.md)

## Préparation du raffinement du 18 décembre 2026

Sur la base `7756be5`, rapprocher les décisions des lots 1 à 5, les travaux en parallèle et les seize
PBI MESS ouverts pour livrer à l’architecte les moyens d’une recette autonome. Séparer les preuves
de banc, la remise et les PV du site. Éviter de financer deux fois une preuve ou de masquer un refus.
Vérifier la couverture des besoins, les coûts, le graphe des prérequis, les liens et les contrôles
documentaires. Ce mandat de planification conserve les contrats et les statuts.

**Raffinement publié à `1f86c26`, validé par le produit le 29 décembre 2026.**
Préparer les moyens indépendants des lots 5 à 9, poursuivre l’arbitrage F3 et réserver
les fenêtres des travaux autorisés. Au contrat actuel, la remise complète
est bloquée. Une revue intermédiaire du dossier local par l’architecte peut exposer les manques.
Elle ne constitue ni réception autonome, ni qualification du site, ni décision MEP-035.

## Ce qui sort du reste à faire

- [Lots 1 et 2](../../quality/autonomie-mess/plan-realisation.md) étudiés. Conserver leurs décisions
  et la recherche historique close. [Lot 3](../../quality/autonomie-mess/lot-3/README.md) validé sur banc,
  paire nominale, procédures et topologie disponibles. [O08 R1](../../quality/autonomie-mess/mandat-o08.md)
  permet le partage en lecture seule de l’unique Python privé admis sur banc.
- [Lot 4 clos](../../quality/autonomie-mess/lot-4/README.md) sur Windows. Réutiliser huit états,
  39 points O07 du socle, puis les 21 points dérivés autorisés, dont G-R et les vingt historiques
  restaurés chacun deux fois. Reprendre les lectures E1–E3, le reçu G-J en pause et les oracles G-N.
  Vérifier ancres, droits, schéma, identités et date D à chaque utilisation. Isoler les négatifs.
- [Lot 5 A approuvé](../../quality/autonomie-mess/lot-5/README.md). Les rapprochements historiques
  servent aux choix par ordre. La [remise définitive TEC-08 v1.0.2](../../quality/mep-071/validation-banc.md#autorisation-et-remise-v102)
  solde 5a. Le bordereau relie le ZIP final à la CI, au double assemblage, à la vérification hors
  checkout et aux trois témoins. Le [dossier B limité](../../quality/autonomie-mess/lot-5/tec-09-b.md) soumet au visa
  `double_finalize` et `commit_rollback`. Les 21 rapprochements restent en 5b.
- [Lot 6 visé sur les deux poses](../../quality/autonomie-mess/lot-6/README.md). Les fiches, oracles,
  appels H1, quatre interceptions H2 avec retrait et traces T2 par mode et pair sont réutilisables
  dans leur périmètre démontré. Les charges 6a–c couvrent uniquement les compléments ci-dessous.
- [R3, faisabilité de C](../../quality/autonomie-mess/r3-option-c.md) remise au produit le
  29 décembre 2026. Les 2–3 j-p estimés pour cette étude sortent du reste à faire. La
  [couverture des écrivains](../../quality/autonomie-mess/r3-couverture.md) est insuffisante.
  Le classement des C-n de chaque capture reste obligatoire.

- [Lot 8 visé sur banc](../../quality/autonomie-mess/lot-8/README.md) à partir des preuves de
  `029da5f`. Réutiliser la sonde locale, les témoins et cartes de refus et la chaîne technique
  O06/065. L’[arbitrage R2](../../quality/autonomie-mess/arbitrages.md#r2--couverture-du-lot-fermé-et-du-package)
  retient le package exact authentifié pour les deux sources de santé.

## R3 bloqué avant réalisation

L’étude recommande l’arrêt de C dans le cycle actuel. Réouverture par le produit
avec Recette et Exploitation sur preuve d’un accès exhaustif et réversible, y compris aux validations implicites,
sans modifier le package, les ACL ni SQLite. Visa distinct requis avant toute réalisation.
Les 9–15 j-p et six fenêtres de comparaison restent conditionnels. Réestimer tout autre moyen.
8a, 8b et la préparation R2 de 8d peuvent avancer. Le verdict de reprise sur chacune des trois
copies en 8f et 9c, le dossier complet 9b et la remise 9d restent bloqués. TEC-16 F3 reste bloqué
indépendamment, faute de paire authentifiée à écart réel de migrations.

## Backlog de préparation sur banc

**Lot 7 soumis au visa le 29 décembre.** [Cartes, instruments et réserves](../../quality/autonomie-mess/lot-7/README.md)
et [preuves sur G-N et G-J](../../quality/autonomie-mess/lot-7/banc.md) disponibles pour les six lignes.
Les 9–17 j-p de 7a–f restent la référence avant décision. Ne décompter que les éléments visés,
sans refacturer le verrou 08-F ou les mêmes remises aux lots 5, 6 et 8.

Les repères locaux détaillent les huit PBI de recette. La [matrice](../../quality/autonomie-mess/matrice.md)
précise chaque oracle et chaque rôle. Les tailles S du registre restent celles des PBI.
Les fourchettes proposées en **jours-personnes de 7 h** couvrent préparation, essai ciblé,
contre-épreuve et revue sur banc disponible. Les estimations nouvelles utilisent 0,5–1 j-p pour un rapprochement de pièces,
1–2 pour un montage connu et 2–4 pour des injections avec reprise. Les regroupements additionnent
les gestes indépendants et mutualisent les jeux. Décompter toute preuve acceptée à périmètre identique.
Exclure attentes, défauts applicatifs, reprise après changement de candidat et PV du site.
Les montages nouveaux sont les plus incertains. Chaque essai exige autorisation du clone, arrêt borné,
preuve expurgée, retrait des moyens temporaires et retour sûr R0 ou mise en quarantaine.

| Travail et pilote | Pourquoi et quand | Livrable vérifiable et refus | j-p |
| --- | --- | --- | ---: |
| Socle · Distribution et Exploitation | Actualiser P1/P2/P5/P6, I1–3, N1–2 du lot 3 et les fiches J/E du lot 4 sur la remise pilote | Reçus, 15 wheels, permis, installation, diagnostic, cycle et flux hors ligne reliés aux clones. Substitution, mauvais droit et défauts 21/22/30/33 distingués. N2 utilise M1. | 3–5 |
| 5b · Recette | Maintenant, rapprocher C1–4 et F6 des entrées du candidat, compléter au gel | Plans des huit variantes TEC-08, douze combinaisons E/F, 21 ordres TEC-09 et index des 22 cas S10. [Deux compléments au visa, trois sans ajout prévu et seize à arbitrer](../../quality/autonomie-mess/lot-5/ordres.md#reste-par-ordre-au-29-décembre-2026). Refuser un perdant sans preuve d’absence d’effet. | 1,5–3 |
| 6a · Recette | [H1/H2 sur deux poses](../../quality/autonomie-mess/lot-6/banc.md). Reste à vérifier le client natif en HTTPS, la latence du poste et G4 | Confirmer le trajet PowerShell sous la confiance autorisée, le retard natif et le GET 500 de G4 au changement de version 15d. | 1–2 |
| 6b · Recette UX | [F1–18](../../quality/autonomie-mess/lot-6/parcours.md) et [U1](../../quality/autonomie-mess/lot-6/ux.md) sur les jeux visés. Compléter les cellules manuelles. M1 pour remises, H2 pour cellules simulées seulement | Quatre rôles et refus, S10 indexé, G4 15c A3/v2 de 6 à 5 à rang constant et A2/v1 refusée. Mesures contraste, focus, zoom, tactile par cellule. Ne pas confondre 16b et 18b. | 1–3 |
| 6c · Sécurité | [T1–6](../../quality/autonomie-mess/lot-6/securite.md). Confirmer les frontières T2 sur les profils autorisés après témoin TLS, T3/T5/T6 avec appels H1 et états F1/F5 selon cas | Distinguer frontal, Waitress et Django, observer les deux pairs si nécessaire. Refus TLS, CSRF et hors périmètre sans fuite ni effet, rotation vérifiée et profils retirés. | 1–2 |
| 7a · Exploitation | M1 sur boîte volatile distincte. Rapprocher les remises de site pour 5, 6 et 8 | Pour chacune des deux files relier intention, passe, Message-ID, acceptation et boîte. Un 250 seul ne démontre pas la livraison. | 1–2 |
| 7b · Exploitation | M2 sur les deux files. Confirmer le profil autorisé et le réemploi F10 | Éprouver 4xx, 5xx, délai, épuisement et double passe. Une seule réservation du job, arrêt borné, archive protégée sans envoi. | 2–3 |
| 7c · Exploitation | M3 après 7a et P6. Réutiliser les témoins SMTP 071 | Rapprocher coupures et arrêts des deux files du même incident 071. PID et phase prouvés, `sending` → `unknown`, trois dispositions O04 sans doublon. | 2–4 |
| 7d · Données | L1 démontré sur G-J. Obtenir le nouveau visa de destination | Vérifier reçu, UUID, seuil exact, ID tardif, activité et périmètres. Refuser la reprise sans visa. | 1–2 |
| 7e · Exploitation | L2 après 7d pour conserver le même curseur | Simulation avec reçu sans suppression, budget, pause et reprise sans double compte. Refuser changement de politique ou d’UUID non autorisé. | 1–2 |
| 7f · Exploitation | L3 avec P6. Reprendre le verrou éprouvé sur la commande 08-F et la chaîne après L2 | Signal entre lots, concurrence et défauts initial/final distincts, dernier lot annulé si nécessaire, reçu en base, verrou libéré. Partager le seul verrou validé avec 08-F. | 2–4 |
| 8a · Exploitation | [C6 sur boucle locale](../../quality/autonomie-mess/lot-8/supervision.md) visé | Confirmer le poste distinct, la continuité pendant panne hôte, les passes et la collecte minute en charge. Conserver les trous et refaire les calculs. | 1–2 |
| 8b · Recette | C5 après J4, P6 et 7a, mesures avec 8a | Préparer neuf clones et fiches 1/2/4. Vérifier départs, issues, drainage et arrêt sur erreur sans rejeu. Réserver les passages complets à 9c. | 1–2 |
| 8c · Exploitation | C7 avec 8a, 7c pour la panne SMTP | Quatre variantes TEC-12, transaction interrompue annulée, redémarrage sans double instance ni rafale, état durable relu. | 1–2 |
| 8d · Exploitation | [Inventaire R2](../../quality/autonomie-mess/lot-8/inventaire.md) rapproché sur deux poses, couverture santé visée. Après 8b, avec 8a et M1 | Vérifier la disponibilité, l’intégrité et la concordance du package exact. Signer la liste réelle même vide, suspendre si un prérequis manque ou si un externe requis n’est pas couvert. Capture unique à +60 s, A puis B, UUID et vérifications avant et après transfert. | 1–2 |
| 8e · Exploitation | [Moyens R4/R6/R7 visés](../../quality/autonomie-mess/lot-8/refus.md) | Adapter les cartes et confirmer le quota dédié, l’interruption requise et les refus sur la remise retenue, dont le diagnostic F5 sous R1. La table indépendante vaut uniquement pour TEC-15 F3. | 0,5–1,5 |
| 8f · Exploitation | R5 avec G-R, 7a/7d, 8d et méthode R3 admise. Verdict sur chaque passage en 9c | Rattacher à chaque point restauré A présent, B absent, C-n classés, intégrité et FK, fichiers, HTTPS, files et trois tâches suspendues. Refuser toute perte inexpliquée. | 1–2 |
| 8g · Distribution | [Chaîne R8 de banc visée](../../quality/autonomie-mess/lot-8/reprise.md) | Rapprocher les remises après M1 et contrôler les entrées de la paire retenue. Les trois chaînes sont chiffrées en 9c, avec trace achevée, lot propre, A retrouvé, B/U absents du clone et conservés sur source arrêtée. | 0,5–1 |
| 8h · Exploitation | [Moyens R9 visés sur copies](../../quality/autonomie-mess/lot-8/reprise.md) | Adapter et rejouer F1/F2/F4/F5 sur la remise avec comptes de service, autorisations et injections applicables. Maintenir les barrières sur trace inachevée. F3 relève de R10. | 0,5–1,5 |
| 9a · Recette | P3/P4 dès maintenant à partir des huit trames | Index local, P0, PV vierges, incidents, exemple expurgé. Retrouver une preuve depuis la variante et inversement. Signaler tout lien indispensable absent. | 1–2 |
| 9b · Distribution | Intégrer chaque fiche au fil de l’eau, fermer après couverture des moyens requis | Bordereau scellé, ancres séparées, dossiers privés sous ACL. Après copie vérifier navigation locale, intégrité et refus de substitution. | 2–3 |
| 9c · Opérateur tiers et relecteur | Après 9b et conditions d’entrée satisfaites, exécuter la [répétition complète](../../quality/autonomie-mess/criteres-sortie.md) | 032 puis 068, six parcours sur clones, fenêtres et refus compris. Reconstituer succès, interruption et refus sans aide orale, Internet, dépôt, compilation ou second Python. Toute improvisation bloque l’autonomie. | 8–14 |
| 9d · Distribution et Produit | Après répétition concluante et revue indépendante, figer la remise | Visa, couple final authentifié, preuves rapprochées, qualification exhaustive et promotion du SHA exact, bordereau revérifié hors ligne par le destinataire. Rejouer les écarts avant acceptation. | 1–2 |

## Budget de décision

Le lot 8 passe de **9–17 à 6,5–14 j-p**. Les cartes visées réduisent la préparation de
8e et 8h à l’adaptation et à la vérification ciblée. En 8g, seul le rapprochement des pièces
et des entrées reste chiffré, les trois chaînes relevant de 9c. Les enveloppes 8a et 8d
couvrent les essais et contrôles encore dus. La couverture des fichiers de santé par le package
exact n’ajoute aucune charge O07 ou D.

| Panier | Calcul en j-p | Portée |
| --- | --- | --- |
| Préparation et répétition | 3–5 + 1,5–3 + 3–7 + 9–17 + 6,5–14 + 12–21 = **35–67** | Socle, puis lots 5 à 9. 5a soldé. Estimation résiduelle du lot 6 répartie entre profils natifs, cellules manuelles et sécurité. Tout nouvel outil est à rechiffrer. |
| Reste B conditionnel | 21–37 h individuelles + 5–8 h communes = **26–45 h**, soit **4–6,5 j-p** au demi-jour supérieur | Sous réserve du visa des deux moyens et de décisions distinctes pour les seize autres. Hors rapprochement 5b. |
| Scénario conditionnel avec reste B, suite de C et R10 | 35–67 + 4–6,5 + 9–15 + 2–4 = **50–92,5** | Inaccessible en l’état. Suppose les obstacles de C levés sans surcoût et un delta disponible. Étude déduite, socle B déjà réalisé exclu. |
| Variables hors scénario | [TEC-08, F6 et autres options](../../quality/autonomie-mess/arbitrages.md) selon décisions | Ajouter notamment 3–5 h pour 08-F si le verrou est admis. Option D seulement si un externe obligatoire non couvert est identifié, +2–4 j-p pour transmission ordonnée et refus d’une liste divergente. |

C8 (10-S) reste hors campagne sauf décision Produit/D5 fixant durée, charge et seuils.
Prévoir 0,5–1 j-p de cadrage dans ce cas puis chiffrer l’essai selon la durée retenue.
Aucune durée de calendrier ne se déduit de ces sommes. La disponibilité du delta, des personnes,
des créneaux réels et du site n’est pas estimée. Aucun budget n’est engagé.

## Suite sur site et clôtures distinctes

Les [huit PBI E03](../tracking/mess-e03.md) et [huit PBI E04](../tracking/mess-e04.md) restent
ouverts, date N/A. Estimations additionnelles de mobilisation projet sur cible prête, hors temps
des autorités MESS. Mutualiser les observations d’une même pose admise quand le protocole l’autorise.
La [source de chaque PBI](mess-dependances.md) conserve ses conditions de clôture.

| Périmètre | Entrée réelle et preuve de sortie attendue | j-p |
| --- | --- | ---: |
| D1–5 · préparation en parallèle | Instruire I01, I03, habilitations, conservation, postes, relais, PKI et objectifs C11 avec le site. Refuser runtime non admis, stockage ou droits inadéquats. Sans seuil décidé rapporter les mesures seules. | 2–4 |
| 024, 060, 061, 062, 025 | Après I01 et sur environnement I03 à qualifier, authentifier le package, vérifier chemins/ACL puis pose locale, initialisation et diagnostic. Relance stable, défauts sans réparation implicite. | 2–4 |
| 063, 026, 027 | Après 025, qualifier le cycle puis upgrade et restauration indépendants avec 064. Arrêt sans résidu, maintenance si échec, refus d’écrasement. Décision 027 avant 072. | 2–4 |
| 032 puis 068 | Pose vierge après 025/028/031, puis profil froid avec 063/030. Zéro dépendance Internet, distinguer SMTP interne et tentative externe. | 1–2 |
| 033, 069, 070 | Après 068 avec les acquis UX et métier. Trois PV distincts par rôle, intégrité, refus et régression, politique ORG-004 effective pour 033. | 1–2 chacun |
| 034, 071, 072 | Après 068, avec 063 pour 071 et 027 pour 072. Sécurité et purge, conflits et charge, reprise et retour. Répétitions propres au site, aucune transposition de verdict du banc. | 2–4 chacun |

Mobilisation indicative distincte **16–32 j-p**. Seul le [jalon MEP-035](../tracking/mess-jalon.md)
consigne le GO/NO-GO attribué sur les PV du site et les autres conditions applicables.

## Revue documentaire

Préparation consignée avant rédaction, sans modification technique. Relecture des visas, sources,
registres, README produit, règles, charte, DoD, stratégie de tests, architecture, API et OpenAPI.
La planification modifie les renvois et les travaux de préparation, sans évolution publique,
nouvel identifiant canonique ni changement de contrat. Le visa des moyens du lot 8 et l’arbitrage R2
sont consignés dans leurs documents propriétaires. Vérifier notamment
que le refus O08 ne valide pas le diagnostic de l’ancienne version et qu’un succès HTTP
ne prouve pas le rang d’un commit. Les contrôles portent
sur le diff documentaire, avec pré-push et CI du SHA publié. Aucun essai de banc ou de site
ni suite applicative ne découle de cette revue.

Le visa du lot 8 a été relu à partir des preuves de `029da5f` et rapproché de la matrice,
de l’inventaire 8d et du chemin critique. Les enveloppes des compléments sont des
estimations de planification. Les dépendances M1, M3 et L1, les réserves du banc, R3
et TEC-16 F3 restent suivis. Le périmètre du visa porte sur la remise interne MESS.
