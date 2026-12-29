# TEC-09 — Les 21 ordres et les faits strictement manquants

[Dossier Lot 5](README.md) · [Matrice TEC-09](../../mep-071/matrice.md#tec-09--conflits-et-provenance) ·
[Preuves MEP-040](../../../operations/sqlite/critical-conflicts-validation.md#matrice-des-observations-exigées-par-les-tests) ·
[Première lecture Lot 1](../lot-1-ordres.md)

Le réemploi porte sur les **effets vérifiés**, les **signaux réellement capturés** et l’oracle de
chaque cas. Les 21 dossiers cibles restent à produire. Pour les trois lignes à 0 h, commencer par
le kit existant et les contrôles indépendants. Dans les autres, ne soumettre B que pour le fait
précis qui resterait à prouver sur le candidat. Une conclusion instrumentale sur banc exige son
propre rapprochement avant tout usage en qualification.

Les montants des trois tableaux ci-dessous sont les **estimations initiales** de l’option A.
Consulter le [reste par ordre](#reste-par-ordre-au-29-décembre-2026) après les deux
[qualifications instrumentales soumises au visa](tec-09-b.md).

## Jeux et conditions communes

| Jeu réutilisé | Point de départ et adaptation du plan de recette |
| --- | --- |
| G3 passation | `pose-c-g3-started` ou `pose-d-g3-started`, run 1, assigné Coach A et notes [5, null]. Pour les quatre ordres de passation, compléter les deux notes en laissant le run en cours, avec note initiale distincte du PUT 9, puis vérifier deux acteurs autorisés sur ce même ID. Le run 3 complété sert d’oracle de provenance et de snapshots, pas d’entrée d’une finalisation. |
| G2 versions | `pose-c-g2` ou `pose-d-g2`, modèle Recette v1 ID 1 et v2 brouillon ID 5, repères témoins. Choisir v2 pour validation, édition ou suppression. Pour obtenir exactement le compteur de MEP-040 dans les cas à v1 seule, reprendre la constitution juste avant la création de v2. Sinon relever le compteur initial et comparer ses écarts sans réécrire les numéros. Pour distinguer copie v1/v2, noter un contenu discriminant sur le brouillon admissible avant gel. |
| G2 + G3 mixte | Pour `copy_finalize` et le contrôle de `commit_rollback`, conserver la FK du run vers v1 et ses snapshots. Compléter les notes avant `copy_finalize`. Pour le rollback, garder la note et l’état du run avant le conflit. G4 15b/15c corrobore provenance et immutabilité historique avec un scénario distinct. |
| G0 Admins | Alpha ID 1, cibles Admin A et Admin pair ID 2/3, Beta exclue. Le second Superadmin se constitue selon R7 sur pose autorisée. Pour `compatible_admins`, constituer et vérifier un troisième Admin actif **d’Alpha**. Pour le signal de réaffectation, vérifier la responsabilité initiale du gagnant, puis l’affecter légitimement avant gel si le point sélectionné ne la porte pas. |
| E1–E3 | Permis de lecture et ancre du point fermé, dictionnaire propre à la pose, état avant/après et contrôle autorisé d’une identité détachée ou d’une intention par ID. Une copie négative, altérée ou lue en mode `closed-copy` ne sert pas de clone d’injection. |

Les [UUID et ID](../lot-4/bordereau.md), la [constitution](../lot-4/constitution.md), les
[témoins J3/R7](../lot-4/historique.md) et les [lectures E1–E3](../lot-4/lectures.md) font foi pour la
sélection. Préparer le clone par une pose neuve sur le runtime unique admis, sans restauration O08
comme prérequis. Vérifier 08-A avant TEC-09, droits des deux acteurs, empreintes, réglages et fichier
commun. Suspendre les autres écrivains. Pour chaque ordre conserver scénario, plan, PID, ID, causes,
corrélations et pièces avant/après. Contrôler la fermeture, la libération, puis intégrité et FK sur
nouvelle connexion. Rapprocher les effets du gagnant et l’état du perdant, y compris provenance,
responsabilités, Journal et intentions. Les Logs HTTP de refus sont permis selon le contrat, avec
comparaison distincte. Un HTTP 400 générique ne distingue pas la règle réellement exercée.

## Passations

| Ordre | Réemploi MEP-040 et kit | Démonstration restante avec l’existant | Fait à arbitrer en B et coût marginal |
| --- | --- | --- | --- |
| `double_finalize` | 040 et 071 observent une complétion 200, BUSY 500 et répétitions 200 à provenance stable, une activité. Les deux lancent le second après une écriture du premier. | G3 complet en cours, contrôler statuts, notes, auteur/date et Journal lors des répétitions des deux acteurs. | Acquitter les deux lectures métier du même run en cours et complet avant le moindre UPDATE. Puis confirmer réussite de la première écriture, BUSY et annulation du second avant le commit du premier. Refuser un départ après l’écriture, même avant commit. **4–6 h**. |
| `finalize_score` | 040 suspend après l’activité écrite, puis obtient 200/500 BUSY et notes 4/4. | Sur G3, reprendre le contrôle du Journal unique et l’absence de mutation de la note après fermeture. | Rattacher la lecture du second au run encore vu en cours sous son snapshot et le BUSY à l’UPDATE de cette note. Confirmer le point d’écriture atteint par la complétion avant le refus. **2–3 h**. |
| `score_finalize` | 040 suspend après UPDATE de note réussi. 204/500 BUSY, puis 200 explicite et notes 9/4. | Ordonner le commit du pair 204 avant la finalisation explicite et retrouver la note 9, la provenance et l’activité unique à la fin. Le pilote ne capture pas d’état intermédiaire. | Confirmer la réussite de l’UPDATE 9, la lecture de complétude du second sous l’ancien snapshot et son rollback avant le commit de note. Constater alors le run encore en cours avec 9 durable avant la finalisation explicite. **2–3 h**. |
| `stale_score` | 040 atteste l’ordre sériel, le motif « en cours », les notes et la provenance stables. | G3 avant, finalisation avec commit du premier, départ ultérieur de la note. Au besoin, exercer le même ordre sériel avec le [client HTTPS 034](../../mep-034/transport.md#tec-04--client-https-natif-et-refus-csrf) pour relever le motif du 400. Comparer notes et Journal de ce passage. | **0 h**. L’ordre exige une soumission après commit. La séquence série et le refus corrélé couvrent le besoin si l’état initial et l’absence d’effet sont établis. |

## Versions et verrou technique

| Ordre | Réemploi MEP-040 et kit | Démonstration restante avec l’existant | Fait à arbitrer en B et coût marginal |
| --- | --- | --- | --- |
| `copy_finalize` | 040 tient la complétion par le Journal, puis 200/201, FK v1 et snapshots conservés. | Appliquer G2 + G3, attribuer activités de complétion et copie, vérifier compteur et FK. | Établir le retour de l’UPDATE de verrou du copieur après la complétion et sa lecture effective de v1, reliée au numéro créé. **2–3 h**. |
| `double_copy` | 040 prouve deux 201, deux copies exactes et activités, v2/v3 et compteur 4 dans sa fixture. 071 a un témoin durable de copie. | Sur G2, distinguer chaque auteur et numéro, comparer index, questions, repères et seule active au compteur initial. | Relier à chacun l’UPDATE de verrou réussi et la relecture source/compteur avant les deux commits. `write_attempt` précède l’exécution. **2–3 h**. |
| `copy_validate` | 040 tient l’activité de validation et vérifie 200/201, v1 archivée, v2 active et v3 brouillon. | G2 v2, vérifier archivage, validation, copie et conservation des repères. | Après le verrou du copieur, observer la relecture de **v2 validée**, distincte de sa lecture HTTP. **2–3 h**. |
| `validate_copy_archived` | 040 vérifie 200/201 sur v1 après validation de v2, compteur global et historique conservé. | G2 v1/v2 discriminables, comparer v3 à v1 et contrôler que v2 reste seule active. | Prouver que la relecture sous verrou vise **v1 archivée**, avec ID et état effectivement lus. **2–3 h**. |
| `double_validate` | 040 vérifie 200/400, un archivage et une validation. | G2 même v2, recouper motif de refus et absence de transition/activité du second. | Rattacher le refus du second à sa relecture de v2 devenue non brouillon après acquisition du verrou. **1–2 h**. |
| `validate_edit` | 040 vérifie 200/400 et aucun renommage, avec active et Journal cohérents. | G2 v2, conserver nom initial, motif et Journal. | Observer la relecture de v2 devenue immuable sous verrou avant le refus de l’éditeur. **1–2 h**. |
| `copy_edit` | 040 vérifie 200/201, nouveau nom copié et questions, repères et lignées cohérents. | G2 v2, vérifier la différence avec le nom initial et les deux activités avec acteurs. | Rattacher le nouveau nom à la relecture effective de la bonne source sous le verrou du copieur. L’égalité des deux noms finaux ne suffit pas. **2–3 h**. |
| `stale_copy` | 040 suspend après lecture HTTP, supprime le brouillon puis obtient 204/404, sans numéro consommé ni activité du copieur. | G2 v2 supprimable. Exploiter `source_read`, le commit/204 de suppression, reprise du copieur, `write_attempt`, 404, compteur et Journal. Sur le code exact, après le retour de la lecture HTTP, la recherche du service est le point où cette disparition donne 404. | **0 h** sur ce chemin. Une relecture vide ne prouve aucun verrou acquis sur une ligne. Si le code exact ou les résultats ne permettent plus d’isoler cette cause, garder la ligne ouverte et réarbitrer ce seul fait. |
| `writer_timeout` | 040 vérifie 201/500 BUSY non rejoué, une copie, un numéro et une activité, avec timeout de test de 100 ms. MEP-010 couvre les gardes. | Sur G2 intact, relever tenue jusqu’à l’issue BUSY du second, avec corrélation, tentative 1, code natif, absence de rejeu, retour et libération du premier. Vérifier l’effet unique au timeout du candidat. | **0 h** pour ce conflit. Le pilote peut maintenir le premier à `before_commit` jusqu’au résultat du second. Le temps exact passé dans SQLite ne se déduit pas de ces repères. |
| `commit_rollback` | 040 atteste le lecteur tenu et le Journal de copie déjà écrit avant 500, puis rollback intégral au timeout réduit. 071 atteste lecteur, `before_commit`, `rolled_back` et égalité des projections. | G2 + G3, rapprocher tentative native au commit, lecteur libéré après le refus, compteurs, questions, Journal, notes et files inchangés. | Identifier les écritures de la copie, des questions, du compteur et du Journal déjà réussies dans la transaction du candidat qui échoue au commit. Distinguer une annulation après écritures d’un refus avant écriture, sans transposer les 100 ms historiques. **2–3 h**. |

## Dernier Admin

Utiliser G0 et le second Superadmin R7. 040 tient le premier pair après écriture du Journal et
vérifie les causes des 400 et l’état durable sur nouvelle connexion. 071 contrôle le nombre d’Admins
actifs dans la projection. E2/E3 complète les relevés par identité, liens, signal et intention.
Le complément commun est la relecture après retour du verrou d’identité sous le même fichier.
Chaque coût ci-dessous couvre la variante propre, avec le socle commun mutualisé.

| Ordre | Réemploi MEP-040 | Démonstration restante avec l’existant | Fait à arbitrer en B et coût marginal |
| --- | --- | --- | --- |
| `double_deactivate` | 200/400, un actif, une désactivation et une intention. | Relire les cibles, l’état du perdant et le signal sur les responsabilités du gagnant. | Rattacher le refus à l’Admin restant vu à la relecture après la première désactivation. **1–2 h**. |
| `double_demote` | 200/400, un Admin restant, activité de rôle et une intention, sans signal de désactivation. | Prouver gagnant encore actif devenu Coach, et perdant sans changement de rôle ni d’appartenance. | Rattacher le refus à la relecture sous verrou du seul Admin après passage du gagnant à Coach. **1–2 h**. |
| `deactivate_demote` | 200/400, une désactivation, même invariant et aucune activité métier du refus. | Comparer signal, rôle, lien et responsabilités des deux cibles. | Prouver que le rétrogradant relit la désactivation commise avant d’évaluer le dernier Admin. **1–2 h**. |
| `detach_deactivate` | 200/400, retrait unique, un Admin actif membre, aucun mail. | Contrôler via E2 l’identité détachée hors projection Alpha, puis lien et activité de retrait. | Attester la liste de membres prise en compte après retrait, avant le refus de désactiver le membre restant. **2–3 h**. |
| `delete_demote` | 204/400, désactivation logique avec une activité, compte conservé. | Vérifier le même ID, état inactif et liens du gagnant, absence de changement du perdant, intention et signal éventuel. | Rattacher le refus à l’Admin actif relu après le DELETE logique. **1–2 h**. |
| `put_deactivate_demote` | 200/400, désactivation PUT, activité et invariant identiques à POST. | Vérifier identité/adresse conservées par lecture protégée, intention et signal du gagnant, état du perdant. | Rattacher la relecture du dernier Admin au commit de désactivation via PUT. **1–2 h**. |
| `compatible_admins` | 200/200 avec trois Admins initiaux, un restant, deux activités et deux intentions. | Vérifier les trois actifs initiaux d’Alpha, puis identifier les deux activités, signaux et intentions de chaque cible. | Attester que le second voit précisément les deux Admins restants après le premier commit, puis rattacher son succès et ses effets à son propre commit. **2–3 h**. |

## Budget initial et règle de décision

| Périmètre TEC-09 | Charge soumise à arbitrage |
| --- | ---: |
| Socle B si au moins un ordre est retenu, dimensionné pour les familles du tableau | 10–15 h de préparation et 8–12 h de validation, soit **18–27 h**, à recalculer selon les familles retenues |
| 18 compléments unitaires du tableau, configuration des cas et vérification incluses | **31–50 h** |
| Ensemble des 18 avec socle commun | **49–77 h**, soit **7–11 j-p** à 7 h/j-p |

Le socle couvre les repères temporaires corrélés, les preuves expurgées et la validation sur
clones. L’estimation conserve le cadre Lot 1, avec un seul runtime admis, des poses neuves,
une revue courte et aucune qualification MESS incluse. Toute pause de pair peut changer la
contention. Avant d’accepter un complément, comparer aux oracles sans ajout et vérifier au moins
un contre-exemple dans sa famille, ordre inversé, lecture manquante, mauvaise cible ou rollback après
écriture. Un même socle n’est payé qu’une fois. Une décision sur un ordre n’emporte aucun autre
ordre ni la correction TEC-08.


## Reste par ordre au 29 décembre 2026

Hypothèse de chiffrage pour Recette, sous réserve du visa des deux moyens sur le même périmètre.
Heures marginales de réalisation et contre-épreuve sur banc. Zéro signifie aucun développement
supplémentaire identifié. Les 21 rapprochements et les passages sur cible restent nécessaires.
Les lignes « à décider » sont des hypothèses de réemploi, sans code ni essai B pour ces ordres.

| Ordre | Reste (h) | Pièce réutilisable et limite |
| --- | ---: | --- |
| `double_finalize` | 0 | Deux acquittements, BUSY avant commit et deux répétitions vérifiés. Visa attendu. |
| `finalize_score` | 1–2 | Réutiliser la barrière de complétion. À décider, identifier la note et le snapshot du PUT perdant. |
| `score_finalize` | 1,5–2,5 | Réutiliser la lecture de complétude. À décider, observer l’UPDATE 9 et l’état durable intermédiaire. |
| `stale_score` | 0 | Séquence série 040 et refus motivé à recouper, aucun besoin nouveau. |
| `copy_finalize` | 1,5–2,5 | À décider, réunir les deux chemins observés et rattacher la lecture de v1 au verrou après complétion. |
| `double_copy` | 1,5–2,5 | À décider, ordonner deux acquisitions et deux relectures du compteur, avec deux effets attribués. |
| `copy_validate` | 1,5–2,5 | À décider, recouper la copie avec v2 relue validée, après verrou. |
| `validate_copy_archived` | 1,5–2,5 | À décider, distinguer v1 archivée de v2 active à la relecture du copieur. |
| `double_validate` | 1–2 | À décider, prouver le motif de refus après relecture du statut. Aucun gain propre à la copie. |
| `validate_edit` | 1–2 | À décider, identifier la relecture de l’éditeur et le motif d’immutabilité. |
| `copy_edit` | 1,5–2,5 | À décider, lier le contenu renommé à la relecture puis à la copie observée. |
| `stale_copy` | 0 | Garder la séquence 040 sous réserve d’isoler la cause du 404. |
| `writer_timeout` | 0 | Garder la tenue et le BUSY du kit, sans déduire le temps interne SQLite. |
| `commit_rollback` | 0 | État transitoire, refus natif au commit et annulation vérifiés. Visa attendu. |
| `double_deactivate` | 1–2 | À décider, dernier actif après désactivation et signal du gagnant. |
| `double_demote` | 1–2 | À décider, rôle Coach du gagnant et relecture du dernier Admin. |
| `deactivate_demote` | 1–2 | À décider, désactivation vue par le rétrogradant. |
| `detach_deactivate` | 2–3 | À décider, relecture des membres et identité détachée via E2. |
| `delete_demote` | 1–2 | À décider, relecture après DELETE logique et conservation des liens. |
| `put_deactivate_demote` | 1–2 | À décider, relecture après PUT et contrôle de l’identité. |
| `compatible_admins` | 2–3 | À décider, deux actifs relus, deux commits et deux intentions à attribuer. |

Les deux priorités retirent 6–9 h des 31–50 h unitaires. Estimation de gain supplémentaire
de 1 h sur la barrière gagnante de `finalize_score` et 0,5 h sur la lecture de
`score_finalize` et chacune des cinq copies restantes. Ce sont des économies de montage
estimées, sans mesure de productivité. Les refus de validation et les sept cas Admin gardent
leurs coûts individuels. Total des seize compléments **21–37 h** (2,5–4,5 + 9,5–16,5 + 9–16).

Le pilote borné, les retours SQL, la confrontation avant commit, le diagnostic et la
relecture indépendante sont disponibles. Prévoir une seule fois par famille retenue
**2–3 h** pour observer la relecture de version sous verrou et la contredire,
**3–5 h** pour le verrou d’identité, les membres et le contrôle E2/E3 avec contre-épreuve.
Ces extensions communes restent à autoriser. Le reste B complet serait **26–45 h**
(4–6,5 j-p arrondis au demi-jour supérieur). Aucun ajout du socle historique de 18–27 h.
Rechiffrer si le candidat, les preuves admises ou les conditions du banc changent.
