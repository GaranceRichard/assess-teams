# F14–F18 et U1 — Feuille de comparaison

[Départ et décision](README.md) · [Matrice 070](../../mep-070/matrice.md) ·
[Cahier UX](../../ux-acceptance.md) · [Dictionnaire G4/G5](../lot-4/bordereau.md)

## F14 · 14a/b, 15a/b/d et 16a

Sur G4 15b fermé, inscrire d’abord une ligne par run et axe avec ID d’équipe, famille, version,
run, auteur, date UTC, lignée, texte et note. Trier par date de complétion initiale dans l’équipe,
jamais par ID. Pour le radar, entourer le dernier run admissible de chaque équipe dans la version.
Ajouter à droite les colonnes API puis Graphique puis Données détaillées. Vérifier chaque cellule
en consultant successivement ces trois sources. Laisser une absence vide et écrire explicitement 0.

| Version choisie | Équipe A | Équipe B | Exclusions |
| --- | --- | --- | --- |
| v1 archivée | A2, run 1, [0,10,7] | B1, run 2, [8,3,5] | A1, run 3 du 1er septembre, reste historique |
| v2 par défaut | A3, run 4, [6,9,8] | B2, run 5, [7,4,6] | Brouillon v3, non complétés et autres familles |

1. Sur variante simple v1 seule, Admin puis global choisissant Alpha, sélectionner A puis B,
   retirer A puis B. Axes 0–10 même sans équipe, style B stable et aucun nouvel appel de projection.
   Pour la variante dense, indexer les 12 libellés longs, répéter quatre fois chaque triplet v1,
   rapprocher les 24 valeurs de la clé et du tableau. Réserver ces variantes spécifiques avant P0.
2. Sur multiversion, Admin, Viewer et global lisent A/B. Coach A lit A seul. Coach sans affectation
   ne découvre pas la famille. Basculer v2 → v1 → v2, remettre à zéro sélections et vues.
   En v2 sélectionner A/B et ouvrir Dans le temps. Pas de GET historique avant le choix du critère.
   Collaboration donne A 2→0→6 et B 8→7, dernière cellule B vide. Vérifier espacement temporel,
   ordre, dates et textes historiques. Ne fabriquer ni moyenne ni point de continuité.
3. Pour Graphique puis Données, faire Analyse → Radar → Dans le temps. Retrouver restitution,
   équipes et critère sans recharger le radar. Repartir du radar et ouvrir directement par repère,
   clé puis bouton du tableau au clavier. Chaque ouverture force Graphique et garde les équipes.
4. 15d et 14b. Version ou équipe mal formée 400. Autre famille, Beta, sélection mixte, lignée
   étrangère ou version sans résultat 404 intégral. Changer de version pendant une lecture lente
   [H2](simulation.md). Aucune ancienne série réaffichée. Sur points homonymes, comparer les UUID.
   Exclure la série si le dernier snapshot est inéligible. Utiliser la preuve négative isolée du
   [lot 4](../lot-4/historique.md), jamais une restauration de la copie incompatible.

## Autres cartes Results

| Besoin / ligne | Acteur, action, oracle et refus |
| --- | --- |
| F15 · 15c | Admin sur `history-g4-revise-g4-15c-initial`, réviser A3 intégralement vers [5,9,8]. A 2→0→5, B 8→7. Cinq observations, mêmes ID, rang, texte, auteur et date initiale, activité de révision distincte. Sur `history-g4-reject-g4-15c-initial`, réviser A2 v1 archivée avec CSRF valide. Exiger 400 `evaluation_archived`, [0,10,7] et métadonnées intactes, zéro activité de révision. Comparer séparément aux deux points outcome. |
| F16 · 16b, 18a | Viewer, menus et routes directes puis GET Utilisateurs, Organisations, Évaluations et Pilotage, POST finalize avec CSRF valide, 403 sans effet. Coach Alpha sur famille Beta 404. Dans une autre session Viewer conserver le lien radar et le critère autorisés, faire retirer le rattachement par le global. Mêmes lectures et URL rechargée, 404 comme ID absent, `detail` seul, aucune série exploitable. |
| F17 · 17a–c | Admin puis global sur G5 à D, appliquer le calcul ci-dessous. Suivre le lien A, recharger et rouvrir en contexte autorisé. Si A existe seulement en v1 et B en v2, conserver Alpha/famille, signaler A absente sans remplacer ni forcer v1. Coach/Viewer 403 Pilotage, Admin sur Beta 404, global sans organisation 400. |
| F18 · 18b et UX-09 | Admin Gamma sans complétion, texte de vide sans chiffre fictif. Sur Alpha avec résultats, [lecture lente et 500](simulation.md) puis retrait et rechargement 200. Quatre pièces séparées. Appliquer aussi la carte Utilisateurs de 033 sur recherche sans correspondance, chargement, panne et retour. |

**F17.** Inscrire D du serveur avant lecture. Exclure archives et Beta. Compter les équipes
actives, marquer chacune avec ou sans complétion et prendre l’échéance ouverte minimale.
Sur le calendrier de référence, A à D−1, C à D, B future. Seule A est en retard.
Attendre trois actives, deux avec résultat, une sans, un retard. Vérifier les dates initiales,
`as_of_date`, `summary` et `teams`. Deux GET ne créent ni attente ni avance. Si D a changé,
reconstituer G5 selon J4. Le PV 033 porte FON-17. Rapprocher SHA, configuration, rôles, ID,
D, état et pièce avant toute reprise dans 070. Refaire les cellules non concordantes.

## U1 · Grille à dupliquer par écran

| Bloc | Sélection et action | Mesure et refus |
| --- | --- | --- |
| UX-01/05 | Vert clair puis sombre, Dashboard (trois événements, Apparence fermée), profil, Utilisateurs et ajout, Organisation, Équipes, Modèles/questions, Planning, Passation, Results, Pilotage, Journal/Logs selon droits. | Dans Styles calculés relever famille, taille, graisse, interligne, écarts titre/contenu/action par rôle typographique. Expliquer tout écart. Raccourcis dans 720 px. Action masquée, recouvrement ou texte inaccessible échouent. |
| UX-02/03 | Dashboard, dialogue, passation, Results. Deux thèmes × Bleu, Indigo, Violet, Rose, Rouge, Orange, Ambre, Vert, Émeraude, Turquoise. Pour chaque paire relever normal, survol, sélection, erreur et focus. | Carte claire blanche, surfaces sombres conformes, statut lisible sans couleur. Texte principal, secondaire, accent, lien et bouton ≥4,5:1. En clair sélection/bandeau ≥3:1, bandeau/fond ≥1,15:1. Focus visible non masqué. |
| UX-04 | Dix choix successifs, bascule du thème, navigation, recharge et reconnexion. Autre profil, puis H2 palette. | Thème local indépendant, palette personnelle retrouvée. Sur erreur, alerte et retour à la couleur enregistrée. |
| UX-06 | Clavier seul, Tab et Maj+Tab, Entrée, Échap, rouvrir les dialogues, Apparence et les onglets, menus Admin/Coach/Viewer et barre repliée. Refaire au doigt. | Nom accessible, focus contenu puis rendu au déclencheur, aide et légende accessibles sans survol, pas de perte de saisie. Vidéo courte expurgée. |
| UX-07/08 | F12 et révision F13, avec et sans repères, deux thèmes, flèches, Début/Fin, souris et tactile émulé à 390×844. H2 note. | Onze valeurs alignées, Suivant bloqué sans réponse. Capturer vierge, 0/5/7/10, envoi, refus, reprise. Comparer rectangles des actions aux mêmes dimensions. |
| UX-09 | F14–18 et Utilisateurs, mêmes données entre vues. | Mesurer cadre en chargement/vide/erreur, absence distincte de zéro, légende avant clé sur mobile, accès clavier au tableau, dates et sélections cohérentes. |

**Dimensions CSS.** 1280×720, 1920×1080, 1280×480 et 390×844, plus 320×568 et 568×320
en passation. À 1280×720 refaire Dashboard, Utilisateurs/dialogue, Passation et Results au zoom
natif 100 → 200 → 100. Dans les propriétés DOM de `documentElement`, exiger `scrollWidth ≤ clientWidth`.
Vérifier scroll interne du tableau, corps seul en passation, navigation et pagination atteignables.
Distinguer émulation de notation et toucher réel des menus, formulaires, scrolls et résultats.

**Mesure.** Relever RGB et alpha en sRGB, du fond opaque vers le texte. Par canal appliquer
`a × avant + (1 − a) × arrière` à chaque couche. Diviser chaque canal final par 255.
Si `c ≤ 0,04045` prendre `c / 12,92`, sinon `((c + 0,055) / 1,055)^2,4`.
Calculer `L = 0,2126 R + 0,7152 V + 0,0722 B` sur les canaux linéarisés puis
`(L claire + 0,05) / (L sombre + 0,05)`. Comparer avant arrondi. Témoins sur blanc,
#767676 donne 4,54 (texte conforme), #777777 donne 4,48 (échec). Si le fond varie,
retenir le minimum mesuré, bloquer si la composition est inconnue.

`UX | rôle | écran/élément | état | taille/zoom | entrée | thème/palette | RGB/alpha/couches | ratio/seuil | focus | largeur/cadre | pièce avant/après | verdict`
