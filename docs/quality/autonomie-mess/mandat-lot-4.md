# Mandat proposé — Lot 4, jeux fictifs et fiches de preuve

**À autoriser séparément.** Le produit approuve le principe du démarrage sur poses neuves,
O07 et copies fermées. Le mandat soumis couvre le socle indépendant disponible sur banc.
Les variantes qui exigent O08 restent suspendues. [Décision du Lot 3](lot-3/README.md#décision-produit-du-14-décembre-2026) ·
[Préconditions techniques](lot-3/lot-4.md).

## Objectif et entrées

Préparer les jeux fictifs, fiches de constitution et pièces de contrôle J1–J4 et E1–E3
dans la portée du socle indépendant. Avant la première écriture, choisir une référence de
travail du couple approuvé pour le banc et lier le SHA, le manifeste, le graphe post-0011,
la pose et la configuration v1 au bordereau. Réserver un banc isolé autorisé, un seul
runtime de banc compatible, des racines distinctes, les identités et ACL, la capacité par
volume, les permis d’inspection, la rétention et le relais fictif quand le scénario l’exige.
La référence de travail ne fixe aucun candidat MESS. [Matrice J1–J4 et E1–E3](matrice.md#jeux-inspections-et-preuves-transversales) ·
[Jeux MEP-030](../functional-acceptance-data.md) · [Topologie et capacité](lot-3/topologie.md).

## Périmètre proposé au lancement

| Besoin | Travail et preuve attendue |
| --- | --- |
| J1 · socle et jeux par rôle | Initialiser deux poses vierges indépendantes. Construire G0–3, G6 et les jeux courants G-A/S/N/J selon les sections applicables de MEP-030. Lier les préconditions, rôles, états, actions et attendus de chaque fiche. Rapprocher alias/ID, périmètres Alpha/Beta, notes et activités après les deux constitutions. |
| J2 · isolement et point de gel | Attribuer une pose ou un témoin jetable indépendant par état, variante mutante ou refus. Figer version et externes, produire O07, conserver UUID et ancre séparée, vérifier à la capture et après transfert. Documenter la reconstitution par pose neuve et la preuve de non-modification de la source. |
| J3 · états hors écran | Préparer les témoins fictifs requis par les matrices avec provenance, conditions de reproduction et contrôles sains. Documenter le moyen existant retenu ou le blocage. Garder chaque état invalide séparé d’un lot sain. La double restauration des lots qui l’exigent demeure suspendue. |
| J4 · jours et échéances | Fixer D, fuseau, D−1/D/futur et états non matérialisés. Réserver des fenêtres et des clones indépendants. Relever les passes réelles et rapprocher acceptations et livraisons avec des adresses fictives, sans modifier l’horloge. |
| E1–E3 · lecture indépendante | Reprendre O07 et `inspect --full` avec le permis prévu sur copies fermées. Comparer intégrité, FK, états, auteurs et liaisons hors de la réponse testée, puis contrôler l’empreinte avant/après. Relier par ID les identités sorties, les activités et les Logs. Limiter les extraits fixes aux champs requis et enregistrer les limites de projection. |

Privilégier les interfaces et commandes publiées, les fiches rejouables et les moyens
de lecture 071 disponibles avec leurs permis. Employer exclusivement des données fictives.
Les travaux de correction O08, les preuves F3/R3, les scénarios dépendant d’un O08
autonome, le changement de contrat métier et la recette MESS sont hors de ce lancement.
Maintenir la liste des variantes suspendues avec motif, précondition et preuve attendue.

## Sortie à soumettre au produit

- Bordereau des jeux et témoins relié aux identifiants de recette, origine des versions et
  du schéma, séquence de constitution, dictionnaire d’ID et fiches avant/après.
- Deux constitutions indépendantes des états rejouables, comparaison normalisée et
  invariants constatés. Pour chaque refus retenu, retrouver le témoin, le code ou état,
  l’absence d’effet interdit et le retour à un état sûr.
- Lots O07 fermés, vérifiés à l’origine et sur copie, avec inventaire, ancres et droits.
  Pour E1–E3, fournir la provenance des lectures et la preuve d’empreinte inchangée.
- Écarts par variante, avec les restaurations J2/J3 suspendues identifiées. Maintenir
  les réserves qui relèvent d’I01/I03, de C11 et de l’admission du candidat.
- Plan de validation proportionné avant les essais, contrôles de banc ciblés sur le
  socle, pré-push et CI selon le diff réel. Restituer séparément la preuve de banc et
  les pièces requises pour une future qualification cible.

Le Lot 4 et la correction O08 peuvent être instruits indépendamment, avec deux chantiers
actifs au maximum. Un feu vert de lancement est requis pour chaque mandat.
