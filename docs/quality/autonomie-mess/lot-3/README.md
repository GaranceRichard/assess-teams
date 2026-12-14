# Lot 3 — Distribution, configuration et procédures

## Préparation et plan de vérification

Le mandat porte sur P1–P2, P5–P6, I1–I3, N1–N2, R1 et les sélections R8/R10.
La base de travail est `a533da06c0303bf6e84ba51242547564dc291cec`.
Les dépendances examinées sont la fabrication et l’intégrité MEP-024, les guides 028 et 060–066,
O07/O08, le lot 071, la promotion TEC-17 et les décisions des Lots 1 et 2.

- Contrôler Git, les manifestes, les ZIP, les reçus de remise et les ancres indépendantes.
- Sur des copies fictives en espace isolé, vérifier le transfert et, si les préconditions sont
  réunies, exercer les commandes existantes de pose et de cycle. Réutiliser une preuve publiée
  lorsque ses entrées, ses conditions et sa sélection concordent avec le geste documenté.
- Borner l’étude F3 à un jour-personne. Documenter les contrôles analogues et leurs limites.
- Appliquer les contrôles documentaires au diff. Les tests de code, d’intégration applicative,
  E2E, couverture et build sont hors du plan car le mandat modifie uniquement la prose.

Les changements d’application ou d’outillage, la qualification MESS et les campagnes TEC-16
sont hors mandat. La soumission à validation produit précède la publication.

## Résultat soumis à validation produit

La paire `1cd9e46 → a18a011` à graphe identique est authentifiable sur banc, avec les
outils O06/O07/065 dans les deux remises et des attestations exactes préexistantes. Elle
sert de référence de préparation. La désignation du candidat et la qualification cible
restent des décisions ultérieures.

| Pièce | Objet |
| --- | --- |
| [Distribution](distribution.md) | Composants, versions, propriétaires, empreintes et remise hors ligne |
| [Topologie et configuration](topologie.md) | Volumes, isolation, identités Windows, ACL et flux |
| [Procédures et preuves antérieures](procedures.md) | Transfert, pose, état partiel, cycle, sauvegarde et reprise |
| [Contrôles du Lot 3](banc.md) | Résultats après transfert, précontrôles et limites de banc |
| [Paire TEC-16](tec-16.md) | Filiation, manifestes et archives ancrés, compatibilité et pièces TEC-17 |
| [Comparatif O08](o08.md) | Partage du runtime recommandé sous conditions, transfert séquentiel en variante |
| [Recherche historique F3](f3.md) | Absence de paire admissible à vrai delta dans le budget autorisé |
| [Entrée du Lot 4](lot-4.md) | Socle des jeux fictifs, séquences et réserves des restaurations |
| [Matrice consolidée](../matrice.md) | Écarts résiduels du projet et dépendances MESS |

Le produit peut valider le dossier de préparation et la publication documentaire, décider
séparément du lancement du Lot 4 et arbitrer une éventuelle réalisation de l’option A pour
O08. Le partage actuel reste limité au chemin interne MEP-065. F3 reste bloqué. Les options
A+B du Lot 1 restent non engagées, son option C non autorisée et R3 bloqué. Les huit recettes
restent **Ouvertes, date N/A**. I01, I03 et C11 restent ouverts.

[Mandat](../plan-realisation.md#travaux-à-intégrer-au-lot-3-après-décision-de-lancement) ·
[Sortie](../criteres-sortie.md) · [Lot 1](../lot-1.md) · [Lot 2](../lot-2-faisabilite.md)

## Revue du diff

Le dossier de préparation précède les vérifications et l’assemblage. Revue des règles agents,
de la charte, de la DoD, de la stratégie, du README produit, des fondamentaux, du contrat API,
des guides et des PV propriétaires. Le diff est de prose interne, sans effet sur le produit,
ses entrées publiques ni les outils. Les contrôles de documentation et de dépôt sont applicables.
Les suites applicatives backend, frontend et E2E, la couverture et les campagnes manuelles
exhaustives sont hors du plan du diff. Les deux builds frontend appartiennent exclusivement à
la fabrication des remises historiques exactes. Le pré-push et la CI du commit du Lot 3
sont exécutés dans le circuit de publication après validation produit.
