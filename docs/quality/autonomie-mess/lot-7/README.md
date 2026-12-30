# Lot 7 — Qualification des remises et de la rétention

[Plan](../plan-realisation.md) · [Matrice](../matrice.md) · [Backlog 7a–f](../../../backlog/planning/mess-10-residuel.md) · [Sortie](../criteres-sortie.md)

**Visa produit du 29 décembre 2026.** Les moyens et preuves M1–M3 et L1–L3 publiés à
`d718ef4` sont approuvés dans le [périmètre démontré sur banc Windows](banc.md), sur copies
fictives G-N et G-J. Le réemploi du [verrou L3 pour TEC-08 F](purge.md#verrou-commun-à-l3-et-tec-08-f)
est autorisé sur la vraie commande due, à entrées identiques et avec libération contrôlée.

| Besoin | Moyen visé | Résultat couvert par le visa |
| --- | --- | --- |
| [7a · M1](smtp.md) | Pilote, relais TLS et boîte éphémère distincte | Une intention par effet, un PID de passe, DATA identifié, acceptation puis réception |
| [7b · M2](smtp.md#cartes-par-file) | Port fermé, refus, retard, plafond, concurrence, F10 | Reprise à l’éligibilité, compteur borné, une seule réservation, aucun effet interdit |
| [7c · M3](smtp.md#décision-o04-et-clôture) | Coupure DATA, arrêt du worker et actions O04 | Une confirmation, une reprise dédiée ou un suivi sans renvoi selon la preuve |
| [7d · L1](purge.md) | G-J ante et pause, lectures E1–3 et 034 | Date à la microseconde, ID tardif, exclusions, autorisation et intégrité |
| [7e · L2](purge.md#l2--budget-refus-et-reprise) | Commande 020 et reçus | Refus sans effet, simulation, plafond, budget, reprise du même UUID |
| [7f · L3](purge.md#l3--interrompre-bloquer-libérer) | Signal, verrou partagé avec 08-F, deux copies négatives | État durable, sérialisation, refus, rollback du dernier lot et libération |

## Remise autonome et P0

1. Le projet remet localement ces fiches, [les relevés et les ancres](banc.md), les
   procédures et PV cités, en conservant leurs chemins. Fournir séparément les cinq instruments
   opérateur [pilote](../../../../scripts/recette_lot7/pilote.py), [relais](../../../../scripts/recette_lot7/relais.py),
   [boîte](../../../../scripts/recette_lot7/boite.py), [interruption](../../../../scripts/recette_lot7/interruption.py)
   et [verrou](../../../../scripts/recette_lot7/verrou.py) dans un même répertoire en lecture seule.
   [Générateur](../../../../scripts/recette_lot7/negatifs.py) et [tests](../../../../scripts/recette_lot7/test_instruments.py)
   restent au projet. Ne modifier ni package ni ZIP 071 ni sauvegarde. Aucun checkout, second
   Python, téléchargement, dépendance ajoutée ou intervention d’un développeur sur cible.
2. Distribution remet version, SHA Git, noms, tailles et SHA-256 des pièces par canal de
   confiance. Comparer chaque `Get-FileHash -LiteralPath $piece -Algorithm SHA256` au bordereau
   authentifié. Refuser pièce manquante, substituée ou inconnue. Valider [P0](../../mep-034/protocole.md),
   autorisations, créneau et bornes, horloges, droits, stockage, filtrage et capacité de restauration.
   Le candidat, les paramètres et le périmètre de conservation sont propres à la destination.
3. Exploitation restaure une copie jetable par variante depuis les [jeux visés](../lot-4/README.md).
   Confirmer identité du clone et de la base, ACL, contrôles de schéma et d’intégrité, état des
   files, date D et autorisation nominative avant toute action. Séparer négatifs et sains.
   Trois tâches métier suspendues, aucun déclencheur de purge, pas de `--watch`, aucun changement
   d’horloge. Services seuls pour les gestes métier. Fermer les accès avant les mesures.
4. Sous le compte habilité, charger dans chaque console le [sélecteur privé TEC-05](../../mep-034/transport.md#tec-05--acl-et-démarrage-des-consommateurs)
   avec `$configuration`, `$backend`, `$dependencies` et `$runtimePython` de la pose approuvée.
   Renseigner `$kit7` et `$cloneDatabase` avec les chemins physiques absolus du répertoire
   vérifié et du fichier de la fiche. Avant d’ouvrir Django, exiger
   `Test-Path -LiteralPath $cloneDatabase -PathType Leaf` vrai et concordance avec `sqlite.file`.
   Vérifier les identités hors ligne, aucune interception de sortie sensible.
5. Recette et Exploitation enchaînent M1 puis M2/M3. Données et Exploitation enchaînent L1,
   L2 puis L3. Pour chaque ligne, témoin nominal, une cause changée, refus réel, relecture
   indépendante et R0. Réserver 20 minutes pour le plafond N, 15 minutes maximum de validité R,
   6 minutes pour l’abandon et 60 s par commande de purge sur ces petits jeux, sous réserve
   de la fenêtre autorisée. Les délais d’injection plus courts des cartes prévalent.

## Relevé à recopier et R0

`campagne | SHA et instrument | MEP/variante | opérateur/OS | visa | copie/point/UUID | UTC/écart/durée/borne`

`avant | geste/PID | attendu | observé/code/phase | ID ou alias | delta et cumul | effet interdit recherché`

`pièce privée/empreinte/détenteur | retour sûr | écart | verdict | relecteur et décision`

- Reporter par variante dans [034](../../mep-034/pv.md), [071](../../mep-071/pv.md) ou
  [072](../../mep-072/pv.md). Transmettre les seules références autorisées sous ACL pour la durée
  décidée. Exclure secrets, empreintes de secrets, adresses, corps, liens, sessions et traces brutes.
- Au premier doute, fermer entrées et départs. Isoler la copie, conserver les auxiliaires,
  identifier les seuls PID possédés, arrêter et joindre ces processus, contrôler port et verrou.
  Ne supprimer aucun fichier SQLite de reprise. Rapprocher chaque `sending/unknown` selon O04
  et tout reçu suspendu avant d’autoriser une reprise. Maintenir les tâches suspendues après restauration.
- Retirer les moyens, règles et certificats temporaires, fermer les consoles, rétablir la
  configuration visée, contrôler santé, intégrité, FK, métier, files et ACL. Documenter sort
  des copies et des pièces. Sans retour sûr, maintenir l’isolement et repartir sur copie saine.
- **Non exécuté** sans observation. **Bloqué** si prérequis ou moyen indispensable absent.
  **Échoué** si divergence, fuite, doublon, effet interdit ou absence de retour sûr.
  **Passé** exige concordance complète, y compris pour un refus attendu, et R0 à deux.

## Réserves de qualification

- Le visa couvre le relais TLS en boucle locale, la boîte volatile, l’observation masquée,
  les actions O04 hors navigateur et le SIGINT programmé. Restent à qualifier les variantes 071
  sous BUSY, le Ctrl+C manuel, les tâches Windows et les cycles réels sur leur candidat.
  Le témoin 08-F établit l’arrêt sans rejeu après fin de budget. Les douze combinaisons E/F
  restent à rapprocher en 5b.
- Exploitation et MESS, confirmer D1–5, I01/I03, C11, comptes, réseau, PKI, relais, boîtes,
  tâches, politiques, gels et visas de destination. Refaire les preuves de site sur le candidat
  qualifié, y compris l’expiration R, les autorisations réelles et les cartes non jouées sur banc.
- Recette, rattacher les remises à 068, F1/F3/F9/F10, 08-G, 12-C, 14–16 et les reçus G-J
  aux restaurations. Pour le lot 9, contrôler ancres et index, puis répétition hors ligne
  par un tiers. R3 et TEC-16 F3 restent [suivis séparément](../arbitrages.md).
  Les PV MESS restent vierges, les PBI de recette restent ouverts et le GO relève de MEP-035.

## Préparation du changement — 29 décembre 2026

- Périmètre : couvrir les six besoins 7a–f avec les points G-N, G-J du lot 4, les commandes du package et les gestes O04, hors production.
- Objectif : permettre au binôme exploitation et données de localiser la dernière phase certaine et de contrôler les effets durables sur une copie isolée.
- Effets attendus : fournir un relais de boucle locale, des barrières bornées, un verrou réutilisable pour 08-F, des relevés expurgés et les oracles par variante. Conserver intacts les lots, le ZIP 071, le produit et les PV cible.
- Risques : confondre acceptation et réception, renvoyer un message incertain, exposer un lien, toucher un autre PID ou une autre base, perdre le dernier reçu ou déduire une autorisation du seul format.
- Vérification : exercer les instruments par nominal et refus puis les deux workers et les actions de reprise, la commande de purge, les signaux, les deux processus, les contrôles SQLite et la relecture indépendante sur copies fictives vérifiées. Contrôler les ancres, liens, limites, secrets et le retour sûr. Interdire les envois externes et les modifications de l’horloge.
- Fichier : `scripts/recette_lot7/relais.py`
- Fichier : `scripts/recette_lot7/boite.py`
- Fichier : `scripts/recette_lot7/pilote.py`
- Fichier : `scripts/recette_lot7/verrou.py`
- Fichier : `scripts/recette_lot7/interruption.py`
- Fichier : `scripts/recette_lot7/negatifs.py`
- Fichier : `scripts/recette_lot7/test_instruments.py`

Aucun contrat HTTP, schéma, écran ni parcours modifié. Le retour local cible les instruments,
les commandes et les intégrations SMTP et SQLite. La règle des scripts communs impose toutefois
la sélection conservatrice du pré-push et de la CI, avec couvertures et E2E si requis.

## Revue documentaire

La préparation a précédé les travaux. Le périmètre a été précisé avant chaque ajout
pour distinguer le pilote de processus, la boîte et la production amont des défauts.
Relecture du README produit, des règles, de la charte, de la DoD, de la stratégie de tests,
de l’architecture, du contrat API et d’OpenAPI. Aucune évolution des interfaces publiques,
des paramètres du produit, des migrations, de la publication ou des tâches installées.
Les instruments sont des compléments autonomes et restent hors distribution applicative.
Le référentiel 034 précise la file temporaire en récupération et conserve les microsecondes.
Le backlog, le plan, la matrice et le rapprochement 08-F renvoient aux mêmes limites.
Le visa a été rapproché des [preuves et réserves](banc.md), du backlog, de la matrice et du
protocole 08-F. Le diff documentaire ne change aucune information publique ni contrat du produit.
La revue se limite aux pièces publiées. Aucun nouvel essai ni chantier n’est engagé.
