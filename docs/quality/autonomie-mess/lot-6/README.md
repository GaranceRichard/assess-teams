# Lot 6 — Dossier de qualification fonctionnelle, UX et sécurité

[Plan](../plan-realisation.md) · [27 besoins](../matrice.md) · [Visa des jeux](../lot-4/README.md) ·
[Conditions de sortie](../criteres-sortie.md)

**Visa produit du 29 décembre 2026 sur le dossier publié à `b4ea7e6`.** Le produit approuve
les fiches et oracles F1–F18, U1, H1–H2 et T1–T6 pour préparer la recette. Sur les poses C et D,
il accepte H1 pour les appels authentifiés et refus réels avec relecture, H2 pour les quatre profils
interceptés et leur retrait avec retour nominal, et T2 pour les deux pairs en modes pose et cycle
avec localisation du premier refus. Les vérifications restantes sont attribuées ci-dessous.
Les PV MESS demeurent vierges. [Résultats des deux répétitions sur banc](banc.md).

## Choisir la fiche

| Volet du [backlog](../../../backlog/planning/mess-10-residuel.md) | Moyens à utiliser | Destination de la preuve |
| --- | --- | --- |
| 6a · Recette | [H1, appels réels](securite.md), [H2, profils temporaires](simulation.md) | Témoin avant refus et retour nominal dans le PV du parcours, frontière dans 034 |
| 6b · Administration | [F1–F7](parcours.md), [F17 et U1](ux.md) | [033](../../mep-033/pv.md), y compris S01–11 et Pilotage |
| 6b · Évaluations | [F8–F13](parcours.md), [U1 dont UX-07/08](ux.md) | [069](../../mep-069/pv.md) |
| 6b · Consultation | [F14–F18 et U1](ux.md) | [070](../../mep-070/pv.md), concordance 033 pour 17a–c |
| 6c · Sécurité | [T1–T6](securite.md), [T2 à deux pairs](deux-pairs.md) | [034](../../mep-034/pv.md), dont renvois F5/F10 |

## Déroulement hors ligne

1. Distinguer répétition du projet et campagne cible. Avant celle-ci exiger candidat exact
   qualifié, installation 032, contrôle hors ligne 068, P0 et autorisations applicables.
   Remettre localement ces fiches et leurs matrices, protocoles, PV, notices, oracles et
   pièces citées en conservant les chemins. Consigner version et empreinte de chaque pièce,
   vérifier les ancres reçues à part. Aucun checkout, outil de développement, accès Internet
   ou second Python sur cible. Les références de code du projet servent à la traçabilité.
2. L’exploitant prépare sous ACL une copie dédiée par variante selon
   [J1–2](../lot-4/constitution.md), [J3–4](../lot-4/historique.md) et
   [restauration](../lot-4/restaurations.md). Confirmer date D, horloges, responsables,
   fenêtre autorisée, ports, droits, point initial et capacité de retour. Garder les négatifs
   en quarantaine. Suspendre les producteurs non requis. Jamais de décalage d’horloge.
3. Reporter les ID réels du [bordereau](../lot-4/bordereau.md) et les valeurs attendues issues
   de [E1–3](../lot-4/lectures.md) avant d’ouvrir le produit. Réserver une session par acteur.
   Établir T1, H1 et T3 avant les tests de droits. Garder H2 pour les seules simulations.
   Fixer dans P0 la borne d’arrêt par geste et durée de fenêtre. Respecter les bornes plus
   courtes des fiches. Séparer les attentes réelles d’expiration, échéance et remise.
4. Pour chaque ligne de matrice, décliner rôles, états et refus, changer une seule cause,
   relever l’effet par l’acteur habilité puis conclure à deux. Démonstration minimale à refaire
   sur deux poses indépendantes, lecture G3 [5,null], vrai refus de 11, simulation du refus
   de 0, retrait, seul réessai autorisé 204, relecture [5,0]. Rapprocher par alias puis ID.
   Un succès HTTP sans effet durable concordant échoue.

## Relevé à recopier et R0

`campagne | SHA/version | besoin/MEP/variante | copie/UUID | UTC/durée/borne | opérateur OS/rôle | prérequis et état initial`

`geste/profil | oracle | observé par frontière | corrélation | avant/après E1–3 | pièce privée/détenteur | R0 | verdict | écart/relecteur`

- Exemple de refus de banc H1 sur C, Coach A, PUT note 11 sur G3 partiel, 400 réel,
  notes [5,null] inchangées avant H2. La ligne 400 simulée sur 0 porte la marque du frontal
  et aucune transmission. Si la seconde seule existe, le refus métier reste à établir.
- À la première fuite, divergence, expiration de fenêtre ou réponse incertaine, fermer les
  entrées et les départs, garder le filtrage, isoler la copie, préserver les pièces autorisées
  et ne rien rejouer automatiquement. Relever la dernière phase sûre. Aucune preuve brute,
  donnée réelle, clé, cookie, jeton, lien d’accès ou corps SMTP dans les pièces partagées.
- R0. Arrêter uniquement les moyens temporaires identifiés, retirer leurs règles et profils,
  fermer les sessions, vérifier ports, tâches, confiance, ACL, santé, intégrité, métier et files.
  Conserver les rotations approuvées. Repartir d’un point sain sur pose neuve si nécessaire.
  Sans retour sûr constaté par l’exploitant, maintenir l’isolement et interdire tout verdict Passé.
- **Non exécuté** sans observation. **Bloqué** si prérequis ou observation indispensable
  indisponible. **Échoué** si mauvais code ou frontière, fuite, effet interdit, seuil manqué
  ou preuve exigée défaillante. **Passé** uniquement sur concordance complète et R0,
  y compris pour un refus attendu. Une réserve n’est jamais un succès par défaut.

## Suivi des réserves après visa

- **Recette.** Réutiliser les cartes et les démonstrations visées à entrées identiques.
  Conserver la portée historique [F6](../lot-5/tec-08-s10.md), sans déduire de course cible.
  Les oracles G4, G5, S07, R7 et les autres gestes non rejoués ici restent liés aux preuves
  du lot 4 et aux matrices. Toute différence d’entrée exige une nouvelle vérification.
- **Recette et sécurité.** Refaire sur profils approuvés la chaîne PowerShell HTTPS complète,
  le retard navigateur natif, le changement de version 15d et la variante 500 G4, les mesures U1
  restantes dont contrastes, zoom natif et tactile réel. Vérifier ACL multi-identités,
  certificats négatifs, rotation, seuils réels et les neuf familles de T6 sur le candidat.
- **Exploitation et MESS.** D1–5, I01, I03 et C11 restent sous leurs autorités. Réserver M1
  du lot 7 pour les cellules de remise F1, F3, F9 et F10. Le lot 9 doit contrôler l’index,
  les ancres et la répétition par un opérateur tiers. R3 et F3 de TEC-16 restent suivis
  [séparément](../arbitrages.md). Aucun visa de site ou GO déduit de ce dossier.

## Préparation et plan de validation du 18 décembre 2026

- Périmètre. Fournir les gestes, profils temporaires, contrôles et feuilles de preuve de F1–F18,
  U1, H1–H2 et T1–T6 à partir des cahiers 033, 069, 070 et 034. Le visa porte sur les moyens.
- Objectif. Permettre à deux opérateurs de refaire un nominal, un refus et un retour à l’état sûr
  hors ligne et de conclure à partir des mêmes faits sans concevoir de requête sur place.
- Effets attendus. Relier chaque geste à une version, un rôle, un point du lot 4, un oracle
  indépendant et une décision. Préserver les contrats, les contrôles de sécurité et les PV cible.
- Risques. Confondre une interception avec un refus applicatif, une action masquée avec un droit,
  une absence avec zéro, un refus amont avec celui de Django ou un contrôle de banc avec un visa.
- Vérification. Contrôler les ancres et copies fictives, puis les frontières du client 034,
  les deux modes Waitress, la simulation sur frontal isolé et son retrait. Vérifier la répétabilité
  et la non-transmission par témoins encadrants et relecture indépendante. Croiser avec les preuves
  de parcours du cahier UX, dont palette, notation et Results. Arrêter sur divergence de copie,
  effet inattendu, perte de confinement ou protection absente. Aucun travailleur ou envoi réel.
- Diff prévu. Fiches opératoires et backlog uniquement. Vérifier couverture, liens, cohérence,
  secrets et lignes, puis plan documentaire du pré-push et CI exacte. Aucun changement de code,
  schéma, contrat ou parcours ne justifie les suites applicatives du dépôt ou leurs couvertures.
  Les manipulations isolées qualifient les moyens eux-mêmes. Réviser ce plan si le diff s’étend.

## Revue documentaire du 19 décembre

La préparation ci-dessus a précédé les essais. Les quatre commits intégrés jusqu’à `1f86c26`
concernent le kit 071 et le raffinement MESS. Aucun changement des entrées applicatives du banc.
Le rapprochement reprend les repères 6a–c et conserve les statuts et estimations à arbitrer.
Revue du README produit, des règles, de la charte, de la DoD, de la stratégie de tests,
de l’architecture, du contrat HTTP et API/OpenAPI. Aucune modification du produit public,
des droits, des exécutables, du schéma ou des gates. Les preuves et limites figurent dans
le [relevé de banc](banc.md). Le visa produit et la revue humaine du préalable restent distincts.
