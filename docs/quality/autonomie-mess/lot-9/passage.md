# 9c · Feuille vierge de vérification hors ligne

[Accueil](README.md) · [Authentifier le support](bordereau.md) · [Résultats de préparation](controle.md)

Ouvrir une copie de cette fiche par passage. La remplir depuis les seules pièces remises, hors
dépôt et hors Internet, sans concepteur, IA, compilation ni téléchargement. L’opérateur tiers
exécute. Un relecteur distinct retrouve les observations sans explication de l’auteur.
Leurs identités et décisions restent vides ici. Un visa de lot ne vaut pas permis.

## Avant tout démarrage

| Entrée P0 à obtenir | Valeur ou référence privée |
| --- | --- |
| Identifiant, opérateur, relecteur, autorité d’incident, autorisation de banc, fenêtre UTC et écarts d’horloges | |
| Bordereau, SHA documentaire, empreintes de la paire et de R1, reçus, canal indépendant et contrôle de transfert | |
| Hôte isolé, version Windows, disque NTFS local, espace et marge, pare-feu et collecte aux deux extrémités, PKI, DNS interne, relais fictif | |
| Admission locale, chemin et ancre de l’unique CPython privé, SID, droits effectifs, gel des interventions privilégiées | |
| Source et clones vierges distincts, configurations, contrôles et ports, identités API et frontal, comptes fictifs, autorisations des gestes | |
| A, B et absences permises, état du Journal et des deux files, inventaire ordonné des externes visé même vide, borne d’arrêt et retour | |
| Stockage protégé des preuves, responsable et durée de conservation, règle de retrait | |

Sans chaque pièce applicable, arrêter à la phase concernée. Aucune exécution du Python cible
avant contrôles statiques et sonde autorisée. Les essais négatifs sont sur copies dédiées.
Ne pas consigner valeurs ou empreintes de secrets, corps SMTP, cookies, jetons ou traces brutes.

## Déroulé minimal

1. **Réception.** Partir de [P0](bordereau.md). Retrouver TEC-15 F1 depuis 072 puis la fiche
   [R6/R7](../lot-8/refus.md) et remonter de `MANIFEST_ALTERED` au PV. Refaire le contrôle
   024 sur une extraction sacrifiée avec un octet supplémentaire dans `PREREQUISITES.txt`.
   Attendre 1 et `Missing or altered package file` avant exécution. Isoler. Reprendre le nominal
   sur une autre extraction vérifiée. Relever accès et flux depuis la copie jusqu’à R0.
2. **Pose vierge.** Installateur, [028 §§ 2–5](../../../operations/installation-guide.md).
   Renseigner `$package`, `$source`, `$manifestSha256` pour l’arrivée, `$configuration`
   (JSON v1 de la source), `$runtime`, `$admission`, `$admissionSha256` et `$verifier`.
   Contrôler refus d’accès du frontal aux données et secrets, admission et droits API.
   Suivre plan, préparation, installation puis initialisation de la source uniquement.
   Attendre 15 wheels, reçu et journal terminé, migrations conformes et retrait du bootstrap.
   Vérifier rotation/révocation selon le [contrat](../../../operations/configuration/startup-security.md)
   et conserver les preuves de protection et de reprise après changement approuvé.
3. **Service.** Sous les deux identités du [cycle 063](../../../operations/installation-cycle.md),
   renseigner `$control` (état privé) et `$ca` (chaîne approuvée). Préparer, démarrer, vérifier
   statut et [diagnostic](../../../operations/installation-diagnostic.md), neuf sondes, HTTPS,
   React à froid, statiques et Swagger. Exiger un seul frontal et une seule API, trois tâches
   métier selon le mode, compteurs et deux files rapprochés, aucun départ non permis.
   Appliquer [N1/N2](../lot-3/procedures.md) pour le contrôle des flux.
4. **Accès.** Constituer Alpha et Beta sur [G0/G1](../lot-4/constitution.md). Ouvrir les sessions
   selon [034](../../mep-034/transport.md). Contrôler l’équipe Beta sous son Admin (200).
   Sous Admin Alpha vérifier l’équipe Alpha (200), puis demander Beta et un ID absent
   par la même route (404/404). Relever rôle, portée, corrélation et état métier avant/après
   par [E2](../lot-4/lectures.md). Aucune fuite ni mutation métier. Distinguer Log et activité.
   Fermer les sessions. Arrêter O02, vérifier drainage, ports et processus, redémarrer et
   contrôler statut, unicité, files et relecture avant de poursuivre.
5. **O07.** Créer et relire une équipe fictive A. Utiliser la [console 072 et les blocs
   create/verify de TEC-14](../../mep-072/protocole.md) sans le palier de charge du site.
   Renseigner `$release` (répertoire du reçu), `$requiredPaths` selon [R2](../lot-8/inventaire.md),
   `$bundle` (lot fermé), `$point` (UUID), `$pointSha` (ancre de capture) et `$transferRoot`
   (parent privé neuf). Exiger code 0, VERIFIED, même UUID et vérification avant/après copie.
   Créer B après fermeture, relire A+B, suspendre les producteurs, arrêter et préserver la source.
6. **Refus et reprise.** Préparer deux destinations sans SQLite ni auxiliaires, statiques
   collectées, sans bootstrap. Obtenir pour chacune la [décision R1](../../../operations/sqlite-restore-shared-runtime.md)
   liant le transfert, le clone, l’arrivée et l’outillage séparé. Sur copie sacrifiée seulement,
   ajouter un espace au manifeste sans changer son ancre. Au lanceur R1 attendre 1,
   `MANIFEST_ALTERED`, destination vide, source et original inchangés. Isoler le témoin.
   Avec le lot intact et le visa nominal, exécuter le bloc R1 dans sa fenêtre, attendre 0,
   `restored` et l’identité du point. Une autre phase de refus ne démontre pas F1.
7. **Constat.** Avant ouverture, comparer base au point, schéma, migrations, intégrité complète,
   FK, A présent, B absent, provenance, Journal, fichiers et deux files. Vérifier les deux
   empreintes santé du [contrôle R2](controle.md). Démarrer avec `--services-only`, neuf
   sondes réussies, API et frontal uniques, trois tâches inactives et désactivées.
   Rapprocher SMTP par [M1/O04](../lot-7/smtp.md). Aucune réactivation ni bascule.
   Relire la [chaîne O06/065](../lot-8/reprise.md), les refus F1/F2/F4/F5, l’absence autorisée
   de B/U et le point antérieur propre à O06. Rejouer si le couple ou les entrées changent.
8. **R0.** Relever durées monotones et UTC, bornes de perte et incertitudes. Arrêter le clone,
   vérifier absence de processus, de port et de départ, retrait des profils temporaires et
   révocation des sessions. Contrôler source, lots, intégrité et ACL, maintenir les suspensions.
   En cas d’écart appliquer la [fiche d’incident](../criteres-sortie.md), préserver les témoins,
   faire viser la reprise et répéter les étapes affectées. Aucun rejeu de message incertain.

## Compte rendu à joindre sous ACL

Dupliquer la ligne pour chaque observation, y compris les échecs. Verdict selon les
[conditions de sortie](../criteres-sortie.md). Un contrôle passé exige R0 documenté.

| Étape, rôle, variante, clone, instrument | Entrée et attendu | UTC, durée, code, observé avant/après | Pièce, écart, reprise, verdict |
| --- | --- | --- | --- |
| | | | |

Le relecteur repart d’une pièce de refus choisie indépendamment. Il reconstitue l’entrée,
la phase exacte, l’effet empêché, la marche de reprise et R0, puis retrouve la preuve depuis
la procédure. Joindre ses références et toute aide nécessaire. Une dépendance à l’auteur
ou une observation absente bloque la sortie. Ne jamais reporter ce constat dans les PV du site.

| Décision | Identité, date, réserve, signature ou référence du constat |
| --- | --- |
| Opérateur tiers, bilan et état laissé | |
| Relecteur indépendant, incident expliqué et contrôles recoupés | |
| Autorité de retour R0 | |
| Produit, décision de visa | |
