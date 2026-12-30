# MESS 1.0 · Visa terminal et réception

## Préparation de la remise du 30 décembre 2026

- Le périmètre couvre la décision produit sur 9a–9c, la copie autonome et le solde du projet.
- L’objectif est de remettre à l’architecte organique les moyens de vérifier le logiciel et d’organiser la recette.
- Le gel doit lier une édition documentaire et ses preuves aux cinq archives déjà éprouvées.
- Les risques sont la substitution d’une pièce, la diffusion du runtime ou de données privées et la confusion entre visa, qualification logicielle et réception institutionnelle.
- Vérifier la copie initiale, les écarts documentaires, les liens locaux, les inventaires et le refus d’une altération. Conserver les résultats des contrôles et des gates hors du commit qu’ils identifient.
- Le diff documentaire relève des contrôles de dépôt et de la CI sélective. La qualification GitHub exhaustive du gel couvre séparément backend, frontend et E2E. Aucun changement de pose, de scénario ou de schéma ne justifie un nouveau passage de banc.

## Décision produit

Le responsable produit accepte les trois étapes dans le périmètre démontré à
`6cfe298def263409d41fb548cc184a04fa5734bd`. Cette décision de remise prend effet le 30 décembre 2026.

| Étape | Ce que couvre le visa |
| --- | --- |
| 9a | [Guide](README.md), index local, huit dossiers avec protocoles, matrices et PV vierges, guides de pose, d’exploitation et de reprise. |
| 9b | [Sélection P0](bordereau.md), trois archives 024, deux kits 071, instruments du lot 7, rapprochements et refus de la [copie de contrôle](controle.md). |
| 9c | [Passage assisté](resultats-9c.md) sur cette copie. Pose, diagnostic, droits et refus observés, rotation, cycle adapté, capture, refus F1, restauration effective sur clone, contrôles et arrêt R0. O06/065 relu sur la paire inchangée. |

Le produit accepte pour la sortie du projet l’exécution et la relecture par le même agent,
le compte interactif unique, l’adaptation du Planificateur et du frontal, le profil Windows
du banc et sa connectivité IPv4. Il n’y a eu ni opérateur humain indépendant ni second
visa de lecture établi. La séparation effective des comptes, le filtrage intégral et les
observations réseau N1/N2 aux deux extrémités restent à vérifier sur cible.
La [fiche](passage.md) reste vierge. Ces réserves prévalent pour cette remise sur les
exigences initiales de banc et de double intervention. Elles ne dispensent d’aucun contrôle du site.

## Reconnaître le gel

Le tag `MESS-1.0` identifie le commit de remise. Exiger dans les pièces de confiance
le même SHA Git complet pour le tag, la documentation, le Quality gate, la
[qualification exhaustive et la promotion](../../ci.md). Comparer les numéros des exécutions
et le fichier `qualification.json` de ce SHA sous `attestations`. Les deux autres
attestations concernent les fabrications antérieures. Une preuve absente ou contradictoire
bloque la publication et l’utilisation de la copie.

Le [bordereau](bordereau.md) fixe les sources distinctes de la précédente, de l’arrivée,
du lanceur R1 et des deux kits. Pour les permis applicatifs, utiliser le SHA de l’arrivée.
Le SHA-256 du ZIP de remise identifie le transport. Les SHA-256 des archives internes et
de leurs manifestes restent ceux du bordereau. Aucune reconstruction ou modification des ZIP.

## Réception effective par le MESS

1. Obtenir de Distribution le ZIP de remise seul. Obtenir séparément par canal authentifié
   le dossier `confiance`, l’identité du gel et l’empreinte indépendante d’`ancres.json`.
   Ne pas utiliser les archives automatiques du dépôt pour la pose.
2. Avant toute extraction, vérifier cette empreinte puis les pièces de confiance et le ZIP
   selon `AVANT-OUVERTURE.txt`. Au moindre écart, isoler la copie et demander un transfert
   vérifié. La vérification locale du préparateur ne démontre aucune réception indépendante.
3. Après contrôle intégral du support, ouvrir `LIRE.html`, comparer les références P0,
   authentifier séparément les packages et les instruments. Consigner canal, acteurs,
   horodatage, résultats et décision de réception sous les droits du site.
4. Exiger I01 avant toute pose. I03, C11, les [dépendances du site](../../../backlog/planning/mess-dependances.md)
   et les huit recettes sur cible restent au MESS. Le visa ne signe aucun PV.
   **La remise ne vaut pas GO de production.** Seul [MEP-035](../../../backlog/tracking/mess-jalon.md)
   porte cette décision.

## Revue de la remise

Le mandat précède l’assemblage. Les 2 393 entrées de la copie 9a–9c concordent avec le
bordereau initial. L’empreinte de la preuve privée 9c concorde avec le relevé publié.
Ni cette archive, ni les points de banc, ni leurs runtimes, accès ou permis ne circulent.
Les rapprochements techniques de [9b](controle.md) restent liés aux octets inchangés.
Les contrôles de l’édition finale et les refus sur copies sont à conserver avec les preuves de gel.

Revue des règles, de la charte, de la DoD, de la stratégie de tests, de l’architecture et
du contrat API/OpenAPI. Aucun changement fonctionnel ou technique. L’accueil public renvoie
à la décision et aux instructions. Le [bilan](../../../backlog/planning/mess-10-residuel.md)
sépare la fin des travaux du projet des décisions institutionnelles.
