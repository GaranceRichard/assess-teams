# J3–J4 — Témoins hors écran et calendrier réel

[Dossier du lot](README.md) · [MEP-033 S04–S09](../../mep-033/matrice.md#org-004-dans-fon-05-et-fon-07) ·
[MEP-070 G4/G5](../../mep-070/matrice.md) · [MEP-034 G-J](../../mep-034/journaux.md) ·
[MEP-072 G-R](../../mep-072/pv.md#relevé-g-r-et-témoins)

## Témoins à préparer côté projet

| Variante | Production et point initial | Oracle et conditions de remise |
| --- | --- | --- |
| G4 multiversion 14–15c | Sur trois poses isolées, reprendre `seedResultsContext(true)` de MEP-030 pour ses deux versions, cinq complétions datées, trois axes et v3 brouillon. Les mutations de dates appartiennent uniquement à la fixture hors cible. Capturer G4 15b, puis préparer sur deux autres poses les états initiaux et les issues de 15c. | A1/A2/A3 = 2→0→6 et B1/B2 = 8→7 au gel. A3 révisé vers [5, 9, 8] conserve l’ID, le rang, l’auteur et la date de complétion. A2 archivé refuse `evaluation_archived` et conserve 0. |
| G4 15d historique incompatible | Sur une copie fermée dédiée du point G4 15b, retirer via la fixture le score 0 du premier critère de A2 en gardant le statut COMPLETED. Placer la copie dans le transport négatif. | Intégrité SQLite et FK passent, invariant métier O07 `BUSINESS_INTEGRITY` refuse le lot. Figer SHA positif et négatif, run et question modifiés. Sur un autre témoin, la dernière complétion A est incomplète et aucun run A antérieur ne la remplace au radar. Une souche A1 homonyme de lignée indépendante perd son point dans l’historique courant. Le mélange Alpha/Beta et la lignée hors périmètre donnent 404. |
| G-J historique sain et reçu suspendu | Reprendre la construction datée des tests de purge. Préparer des Logs global, Alpha, Beta et détaché, une activité ancienne. Lancer la vraie purge sur le seul clone autorisé avec durée 7 jours, taille 1 et budget 1. Sur ce banc, utiliser ensuite le `cutoff` figé du reçu pour aligner les trois lignes restantes à la microseconde. Maintenir la première ligne réellement supprimée et le reçu de pause. | Inclure un Log ancien dont l’ID dépasse `upper_pk`. À la reprise réelle du même reçu, seuls les ID dans la fenêtre et avec date strictement antérieure disparaissent. L’égalité, l’après, l’ID supérieur et l’activité subsistent. Garder O07 de l’état avant, à la pause et après, avec l’autorisation de banc. |
| G-N NOTIF-002 | Reprendre la construction d’échéance et d’intention protégée des fixtures C05. Garder une intention persistée sur équipe archivée et une échéance active due sur clone hors cible. Préparer confirmation et avis pour équipe ou version changée, ancienne clé, équipe ou organisation omise, à partir de la fixture de provenance existante. Les avis correspondants sont en retry, à deux tentatives. | L’intention archivée garde état, tentative et reprise. Le cas actif matérialise et remet sous le vrai jour D. Rapprocher l’intention de son `Message-ID`. Relier intention, planning, équipe, organisation et version. Sur le banc, les dix lignes historiques restent invariantes. Seuls les deux messages du témoin admissible sont acceptés. |
| R7, second Superadmin | Sur clone autorisé, utiliser `createsuperuser` du chargement Django isolé de MEP-062 avec valeurs privées, puis P0. Tester d’abord l’affectation de l’autre Superadmin et ensuite l’auto-affectation avec le même couple disponible. | Autre Superadmin 404 avec zéro plan. Acteur Superadmin lui-même 201 et assignation prouvée. Aucun mot de passe exporté dans les preuves. |
| S04–S09 et G-R spécialisé | Partir des gestes normaux et du G-J historique. Pour famille seule, mix d’états et cas de provenance, reprendre les fixtures de [suppression](../../../../backend/tests/test_organization_delete_policy.py) et [provenance](../../../../backend/tests/test_organization_delete_provenance.py) sur poses hors site. Pour retour au snapshot ou chaîne de reprise, appliquer les cartes MEP-072. | Sceller l’ID de dépendance isolée, avant/après dans l’état durable et les motifs de refus. Pour S07, le témoin sain conserve une activité détachée à origine inconnue. Dans la pièce négative indépendante, une activité encore rattachée perd son origine et déclenche les refus de suppression (400 provenance) et d’O07. Un fichier G-J tronqué distinct sert au défaut d’entrée. |

Le stockage négatif est privé et séparé, identifié par l’UUID du point sain, le SHA
de la copie négative, la version, la variante et la transformation bornée. Faire
viser son bordereau de façon indépendante avant toute circulation. Refuser son
emploi avec O08 et ne pas appeler de service normal dessus. Les preuves de refus
O07, le témoin altéré de transfert et le SQLite historiquement incompatible
restent trois pièces distinctes.

La [qualification J3](restaurations.md#résultat-j3--doubles-restaurations) relie les points
sains et les relevés approuvés aux deux destinations indépendantes.

## D, échéances et passes

- Fixer D à la date locale du backend `America/Toronto`. Noter l’ancrage UTC et la fenêtre
  de 02:00 selon le scénario. Si le créneau est passé, réserver le prochain. Figer les dates et
  recalculer avant verdict si D change. Ne pas avancer l’horloge. Au banc, les commandes manuelles
  exercent les vrais workers et le vrai D avec les tâches suspendues.
- G5. A a un résultat et une attente D−1. B a un résultat, une première attente future et
  une autre occurrence future non matérialisée. C a une attente à D sans résultat.
  Ajouter archive avec résultat, et Beta comme contrôle d’exclusion. Attendre
  `active_teams=3`, `teams_with_results=2`, `teams_without_results=1`,
  `overdue_evaluations=1`. A est en retard, B à jour et C jamais évaluée.
  L’archive et Beta ne participent pas aux compteurs Alpha.
- G-N. Distinguer l’intention persistée, la matérialisation du run, l’acceptation SMTP et
  l’arrivée en boîte. Prévoir un clone et un relais autorisé par variante.
  Garder un message accepté au plus par intention admissible lors de la répétition.
  Relever les dates des deux passes, le code, les états et tentatives avant/après et la preuve
  du relais. Le récepteur de banc confirme le « 250 accepté ». La recette en boîte exige
  son propre témoin.
- Pour une reproduction sur site, suivre [la fiche SMTP](../../mep-034/smtp.md) avec les
  adresses de test et les autorisations de bonnes files. Les montages historiques,
  preuves dégradées et commandes de fabrication restent côté projet.
