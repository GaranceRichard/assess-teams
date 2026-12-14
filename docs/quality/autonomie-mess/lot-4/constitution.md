# J1–J2 — Constituer et geler les jeux courants

[Dossier du lot](README.md) · [MEP-030](../../functional-acceptance-data.md) ·
[Fiches G de MEP-031](../../technical-acceptance-protocol.md#g--jeux-fictifs-reproductibles) ·
[Résultats et identifiants du banc](banc.md)

## Réserver et préparer les deux poses

1. Sur l’hôte autorisé, reprendre la [topologie](../lot-3/topologie.md) et l’[admission des pièces](../lot-3/tec-16.md).
   Ouvrir un bordereau par pose, avec SHA de la remise et du manifeste, identité des comptes, runtime, volumes,
   configuration v1, ports, état des tâches, permis de lecture, capacité et inventaire ordonné des externes.
   Réserver des racines locales privées et distinctes pour données, contrôles, secrets, statiques et journaux.
2. Suivre [MEP-028](../../../operations/installation-guide.md) puis [MEP-062](../../../operations/installation-database.md#exécution).
   Partir d’un `sqlite.file` absent, auxiliaires compris. Renseigner et retirer le bootstrap privé
   `rec-sa` après initialisation. Contrôler le diagnostic et le plan sans migration pendante.
   Autoriser API et frontal selon la fiche. Garder la purge et les producteurs non requis suspendus.
3. Constituer indépendamment les deux poses en suivant le même ordre de gestes. Garder une console et une
   session distinctes par rôle. Utiliser uniquement le relais privé approuvé et des adresses `@example.test`.
   Émettre et consommer l’invitation par les interfaces en vigueur. Enregistrer l’état initial avant tout
   geste mutateur de recette. Réserver une nouvelle pose par refus ou variante et appliquer R0 à la fin.
4. Pour chaque geste signalé ci-dessous, enregistrer ID réel et alias. Faire figurer la portée, la route,
   l’acteur, l’heure UTC, le code, la corrélation et les éventuels états avant/après. Les témoins de
   test partiellement constitués restent réservés à la preuve du geste atteint.

## Points de gel et oracles

| Point et acteurs | Constitution | Oracle à comparer hors de la réponse testée |
| --- | --- | --- |
| G0 et G-A, Superadmin | Inviter puis activer Admin A, Admin pair, Coach A, Coach autre et Viewer A. Refaire dans Beta avec un Admin, un Coach et un Viewer. Créer Gamma avec son Admin seul et conserver un Coach actif détaché. Inviter Viewer attente et laisser son lien inutilisé. Former Alpha, Beta et Gamma dans Utilisateurs / Organisations. | Superadmin hors organisation. Les deux Admins Alpha et l’Admin Beta restent actifs. Coach autre et Coach détaché diffèrent par appartenance. Le Viewer en attente est présent sans mot de passe utilisable. Admin Alpha ne lit pas le détail Beta (404). Viewer ne consulte pas la liste d’identités (403). |
| G1, Admins | Créer A et B dans Alpha avec Coach A, Beta dans Beta avec son Coach et C dans Alpha comme témoin vierge. Aucun objet métier dans Gamma. | Quatre équipes actives, relations de Coach bornées par l’organisation. Coach autre est membre Alpha et sans affectation aux équipes ni aux runs. |
| G2, Admins | Créer Modèle Recette v1 avec Collaboration et Livraison. Saisir les repères de Collaboration 0 Absent, 5 Partagé et 10 Maîtrisé. Refuser la validation de Modèle vide. Valider v1, créer v2 brouillon par copie, puis valider Modèle suppléance et le modèle Beta dans leurs familles. | Modèle vide DRAFT après 400. v1 VALIDATED, v2 DRAFT dans la même famille. ID de question différent et lignée conservée après copie. Les repères sont en ordre croissant. Les références Beta appartiennent à une famille distincte. |
| G3 et G-S vierge, Admins | Planifier A, B, C avec mêmes v1 et Coach A, plus un plan de suppléance sur A et un plan Beta. Ajouter sur B un plan de suppléance fixe à D+7. | Les passations immédiates sont NOT_STARTED au gel, sans snapshot. Le plan fixe futur crée aussi son attente, qui reste à D+7. Relever planning et run séparément. |
| G3 et G-S commencé, Coach A | Démarrer A et saisir seulement 5 en Collaboration. Sur une pose dédiée pour le refus, ouvrir ce run sous Coach autre. | IN_PROGRESS, [5, null], même assigné et aucun auteur de complétion. Coach autre obtient 404 avec session valide. |
| G3 et G-S complété, Coach A et Coach Beta | Démarrer B et Beta. Saisir [0, 10] puis terminer. Garder le point fermé avant révision. | Deux COMPLETED distincts avec notes complètes, zéro mesuré et auteur Coach de chaque organisation. Horodater la complétion initiale. Conserver C vierge et A partiel. |
| G6 et G-J courant, Admins | Se connecter Admin Alpha et réviser B vers [1, 9]. Faire un essai Coach sur pose dédiée. Demander un doublon de nom d’équipe. Générer au moins 21 lectures Alpha visibles, un Log Beta et une lecture globale Superadmin. | Révision Admin 200. Refus Coach 403. Même auteur et date de complétion initiale, avec réviseur distinct. Doublon 400, équipe et Journal métier stables, Log HTTP de refus retrouvé par corrélation. |
| G-N courant, exploitant | Conserver un invité non activé, une récupération de Coach A et les intentions liées aux plannings. Figer avant et après les passes de remise réelles. Pour faire arriver une occurrence, suivre le rétroplanning J4. | La récupération en attente et l’acceptation par le relais se rapprochent par ID de job, fenêtre et file. La ligne de récupération réussie est retirée. Aucun lien, corps de message, cookie ou jeton ne figure dans les pièces. |
| G-R, exploitation | Assembler le jeu courant voulu par MEP-072. Créer un jalon d’équipe nommé sans ambiguïté avant O07 et un jalon distinct après fermeture de la capture. Réserver un troisième jalon pour après O06. | Le premier jalon est présent dans la copie et le deuxième est absent. Horodatages, ID et portée rattachés à la capture. Le jalon après O06 et les trois chaînes complètes relèvent des gestes de reprise applicables. |

La variante « dernier Admin » incompatible part de deux Admins actifs, la compatible de trois.
Passer par les gestes de [MEP-034](../../mep-034/acces.md). Déplacer/détacher les comptes sur une pose propre
puis réutiliser leur session initiale. Relire sous un acteur autorisé et distinguer une affectation d’équipe
de l’identité inscrite dans les snapshots historiques. Copier les fiches MEP-033/034/069/070 applicables avec le dossier.

## O07 et retour à l’état initial par pose neuve

Depuis le Python privé et les dépendances de la remise, suivre les commandes
[O07 create et verify](../../../operations/sqlite-backup.md#exécuter-o07). Fermer les écrivains
pour le relevé du lot, vérifier l’absence d’auxiliaire et relever l’empreinte de la source. Reporter
l’UUID et SHA-256 du manifeste rendu par `create` dans un bordereau distinct et le faire viser
par l’autorité d’exploitation. Vérifier avec cette ancre au départ et après copie de tout le
répertoire UUID vers le stockage privé du destinataire. Comparer aussi SHA-256 de la source
avant/après en l’absence d’écriture. Séparer la copie de l’ancre et conserver les droits de lecture
nécessaires pour l’inspection et le seul droit d’écriture dans le dossier de preuve.

Si le scénario est rejouable, repartir d’une autre pose neuve et reprendre les gestes jusqu’au
point initial. Comparer par alias, appartenance, ordre des questions et état. Conserver les ID
bruts, dates, UUID, lignées et corrélations avant de les rapprocher. Une copie de lecture reste
fermée. Les rétablissements qui exigent O08 autonome attendent la levée de R1 et doivent encore
prouver destination vierge, empreinte admise, source intacte et services seuls avant passes.
