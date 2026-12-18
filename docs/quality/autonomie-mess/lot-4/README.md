# Lot 4 — Jeux fictifs et fiches de preuve

[Mandat](../mandat-lot-4.md) · [Matrice](../matrice.md#jeux-inspections-et-preuves-transversales) ·
[Entrées de distribution](../lot-3/lot-4.md) · [Jeux fonctionnels MEP-030](../../functional-acceptance-data.md)

## Préparation et validation prévue

- Périmètre du banc. Constituer les états fictifs J1–J4 sur bases vierges, arrêter les écrivains
  aux points de gel et confronter les captures O07 aux observations indépendantes E1–E3.
- Référence. Employer l’arrivée Lot 3 `a18a011ea5e3a68544e2f950ec882d57c1e337e8`,
  manifeste `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`,
  et les quinze wheels de cette remise. Vérifier l’archive, son reçu, le manifeste,
  le graphe post-0011 et l’empreinte du kit 071 v1.0.1 avant l’initialisation.
- Usage du banc. Réutiliser le runtime privé de banc CPython 3.13.17, sur espace local NTFS
  jetable. Comparer la capacité réelle et les ACL avant création. Deux configurations v1,
  sources et sauvegardes distinctes. Relais de test uniquement sur boucle locale. Aucun
  déclenchement système ni accès à des données existantes. Admission I01 et pose I03 à part.
- Validation progressive. Vérifier la préparation et l’initialisation SQLite isolées avec
  les outils de pose, puis les gestes applicatifs, identités et scopes Alpha/Beta, le Journal et
  les échéances. Vérifier O07 sur les points fermés, puis MEP-071 sur des copies séparées.
  Comparer les deux constitutions par alias en conservant les ID réels. Constater les refus
  et l’état durable indépendant. Pour les jeux hors écran, utiliser une fixture productrice
  identifiée et un témoin sain, garder les incompatibles en quarantaine.
- Validation du diff. Si le diff contient uniquement les fiches et preuves documentaires,
  exécuter le plan documentaire. Les suites backend, frontend, E2E et leurs couvertures sont
  alors hors du plan. Les gestes du banc vérifient spécialement les contrats réutilisés.
  Tout apport technique élargit le contrôle selon la matrice d’impact du diff réel.
- Critères d’arrêt. Divergence d’empreinte, périmètre de données incertain, manque de droits ou
  d’espace, migration inattendue, état différent de l’oracle ou effet interdit. Tracer l’écart
  avant de reprendre sur une pose jetable distincte. Conserver les preuves privées hors Git.


## Pièces approuvées

- [Constitution et retour au point initial](constitution.md) pour J1/J2.
- [Témoins historiques et calendrier](historique.md) pour J3/J4.
- [Lectures et oracles indépendants](lectures.md) pour E1–E3.
- [Résultats, DoD et écarts du socle](banc.md) et [bordereau avec dictionnaires](bordereau.md).
- [Qualification résiduelle J2/J3 après O08 R1](restaurations.md).

## Décision produit du 14 décembre 2026

Le produit approuve le socle indépendant du Lot 4 et autorise sa publication documentaire.
Conserver les huit états initiaux reproduits, les 39 points O07, leurs ancres, les procédures
de rejeu et les preuves associées. L’archive de revue approuvée porte le SHA-256
`cf320e29359e3d69c37955246902828a22ce8f8adc6e2ccaa5b859a883c84935`.
Les lots privés et les témoins négatifs sont conservés hors Git sous ACL, dans des espaces séparés.
Le destinataire reçoit les ancres par le canal de confiance et les fichiers protégés par le canal habilité.

Le chantier du socle est clos après le pré-push obligatoire, la réussite de la CI sur le SHA publié
et la resynchronisation de `main`. J2 et J3 restent partiellement satisfaits. Leurs restaurations
suspendues sont reportées dans les [suites de R1](../mandat-o08.md#suites-de-r1-pour-le-lot-4).
La décision porte sur le banc projet. L’admission et la qualification MESS relèvent du candidat exact.
I01, I03, C11 et R3 restent ouverts.

## Soumission des restaurations résiduelles

Le [dossier du 18 décembre 2026](restaurations.md#dossier-soumis-au-visa-produit) établit
le retour J2 sur G-R et les deux restaurations J3 de chacun des vingt points historiques.
Le socle visé ci-dessus et ces résultats constituent le dossier soumis au produit.

## Visa produit et clôture du 18 décembre 2026

Le responsable produit accorde le visa de J2 et J3 et clôt le lot 4 dans le périmètre
qualifié sur banc Windows. La décision s’appuie sur le dossier publié au commit
`0a0e1db1bd6cb473dace9c75b558e55454e5860e` et sa [CI exacte réussie](https://github.com/GaranceRichard/assess-teams/actions/runs/50298057403).

Le visa couvre le retour J2 au point G-R, l’intégrité et l’isolation des poses, ainsi que
les 40 restaurations J3 des 20 points historiques sains et leur concordance avec les oracles.
Le réemploi du socle visé et des 21 points O07 dérivés est autorisé dans les travaux
résiduels de MESS 1.0, avec leurs ancres, les fiches et les règles de remise sous ACL.
Les témoins incompatibles restent en quarantaine. [Dossier et procédure de réemploi](restaurations.md#réemploi-sur-banc).

La disponibilité de jeux isolés et restaurables lève la dépendance J2/J3 pour les lots 5 à 8
et leurs consommateurs, notamment les cartes G-J et G-R. Chaque campagne conserve ses
autorisations et ses critères de recette. **I01, I03, C11 et R3 restent ouverts.**
Le site et le candidat exact suivent leur propre qualification. [Plan de réalisation](../plan-realisation.md#suites-conditionnelles-par-capacité-commune).

Revue du README produit, des règles qualité, de la DoD, de la stratégie de tests,
de l’architecture et des contrats API. La décision et les renvois du backlog constituent
un diff documentaire. Les preuves O07, O08, 071 et du cycle Windows restent rattachées
au dossier qualifié. Les validations de ce changement portent sur les documents.
