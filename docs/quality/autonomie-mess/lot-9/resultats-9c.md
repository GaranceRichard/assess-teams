# 9c · Passage technique de la remise du 30 décembre 2026

## Préparation du passage

- Périmètre limité à la [fiche 9c](passage.md) de la copie `647d464` et au profil Windows existant du lot 8.
- Objectif de vérification sur état vierge à partir des seules pièces opérateur et des paramètres privés du banc.
- Effets attendus sur données fictives uniquement, avec maintien des suspensions, sans publication de version.
- Risques de confusion entre admission locale et I01, entre contrôle de copie et canal indépendant,
  entre compte interactif et comptes de service, entre assistance automatisée et visa humain.
  Arrêter la phase concernée en cas de prérequis absent. Isoler les témoins négatifs.
- Vérification progressive du bordereau, du runtime et des droits puis, sur profil autorisé, de la pose,
  du diagnostic, des accès, du cycle, de la capture, du refus et de la restauration avec retour sûr.
  Recouper les éléments réutilisés et les limites depuis le dossier opérateur. Aucun essai de charge,
  changement de schéma, campagne sur site ou qualification de promotion.
- Livraison documentaire avec contrôle des liens, cohérence des preuves, confidentialité, limite de lignes,
  pré-push et CI du diff. Sans évolution applicative, les suites de développement et E2E sont hors périmètre.

## Dossier soumis au produit

Le passage assisté s’appuie sur le profil du lot 8 confirmé par le responsable produit
le 30 décembre. La décision couvre le contrôle local, la pose et la restauration sur ce banc.
Le transfert authentifié, la connectivité du poste et le compte unique restent des réserves.
Elle ne vaut ni acceptation de l’indépendance humaine ni visa de sortie.

### P0 et réception

- Copie [9a/9b](controle.md) de `647d464eeb0e5e1bcc64a660b83819edb78a0692`.
  Archive de 228 304 804 octets, SHA-256 `6e86b591d4df8d15a124bf68960ac6e323067b8c8420351e9424b10a204b0784`.
  Empreinte **locale** d’`ancres.json` `01d495b1160e34a634da95fbc5e5bf0b4e6149fa21cc8da4a8b9fbb660c1ae99`.
  Le détenteur et les ancres sont du même côté du transfert. Aucun second canal démontré.
- À 17 h 48 min 40 s UTC, contrôle de cinq pièces de confiance puis extraction neuve.
  2 393 fichiers conformes en 5 351 ms, noms, unicité, tailles et SHA-256 compris.
  [Bordereau 024](bordereau.md) inchangé. Vérificateur séparé, code 0 pour les 698 fichiers
  de chaque version et les 703 de R1. Un octet ajouté à `PREREQUISITES.txt` sur copie isolée
  donne 1, `Missing or altered package file`, avant tout lancement. Relevé du même refus
  après interception du premier flux d’erreur par la console.
- Windows AMD64 10.0.26300 du projet, NTFS local, 689 Go libres, jeton interactif non élevé.
  Fenêtre technique de 17 h 51 min 10 s à 19 h 30 UTC. Horloge UTC du même hôte pour tous
  les rôles, écart à une référence externe non mesuré. Durées par compteur monotone.
  Racines de travail et de preuve limitées au détenteur et à SYSTEM. Arrêt au premier écart de phase.
- Les droits d’écriture de l’espace historique ne conviennent pas à R1. Les 34 fichiers
  concordent avec l’inventaire de l’[archive du lot 8](../lot-8/README.md).
  Une seule copie de travail pour la source et les deux destinations, sans changement des anciens lots.
  Admission technique locale `BANC-9C-20261230`, SHA-256
  `b5ff96fe275c46f5cd8f0aa54b731a2a8be32bc449f7b83190878b5d594d2a89`.
  Racine protégée, opérateur et OWNER RIGHTS en lecture/exécution, écriture réservée à SYSTEM.
  Contrôle statique puis sonde 024 réussie, CPython 3.13.17 GIL AMD64 et SQLite 3.50.4.
  Le runtime reste interdit de distribution. I01 du site reste ouvert.

### Exécution depuis les pièces remises

Aucun checkout, pilote privé des lots antérieurs, autre Python, compilation ou téléchargement
pour exécuter la copie. Les paramètres du banc, certificats éphémères localhost et témoins
ont été préparés séparément. Les adaptations suivantes délimitent la preuve d’autonomie.

- Le lanceur 024 de l’arrivée `a18a011` exécute plan, préparation, installation, initialisation
  et préparation du cycle. Le contrôleur 063 livré est appelé depuis un pilote externe au package
  avec l’adaptation interactive du Planificateur et une écoute Caddy limitée à 127.0.0.1.
  Le premier appel du pilote s’arrête avant démarrage faute de chemin vers pip. Reprise avec
  le pip vérifié de la remise. Aucune modification de ZIP ou de release posée.
- Un même SID exécute les deux services. La séparation effective des droits du frontal
  et de l’API reste à démontrer sur les comptes distincts du site. Les écoutes applicatives
  observées sont locales. Relais fictif de boucle locale sans destinataire en file.
  Le poste conserve sa connectivité IPv4. Pas de preuve de coupure physique, de filtrage
  intégral ni de collecte N1/N2 aux deux extrémités.
- Les deux organisations et leurs quatre profils Admin et Coach sont des témoins fictifs
  créés par l’ORM installé. Le sous-ensemble G0/G1 exclut le parcours d’invitation.
  Les connexions, refus, créations et relectures d’équipes utilisent la véritable API HTTPS.

| Geste sur la source | Observation du 30 décembre en UTC |
| --- | --- |
| Pose 028 à 17 h 51 min 45 s | Plan, préparation et pose 0 en 15 304, 14 228 et 56 705 ms. Quinze wheels, 26 notices, `NETWORK_ATTEMPTS=0`, reçu et journal `completed`. Initialisation 0 en 21 745 ms. Bootstrap retiré. 163 fichiers collectés. |
| Démarrage à 17 h 54 min 47 s | 54 245 ms, `running`, neuf contrôles 025 réussis. Une API, un frontal, deux remises à code 0, échéances planifiées. Statut contrôlé. |
| Accès à 17 h 56–57 | Beta lit 1 et Alpha lit 2, HTTP 200. Alpha demande 1 puis 999999, 404 de corps identique sans donnée Beta. POST sans CSRF refusé 403. Deux équipes et quatre activités inchangées, Logs de 14 à 17. Déconnexion 204 puis session 403. |
| Rotation Django | O02 en 5 715 ms, remplacement hors service, démarrage en 55 294 ms. Ancienne session 403, reconnexion et relecture Alpha 200. Les deux files restent vides. |
| Lecture à froid | Edge, profils neufs et clé publique du certificat local épinglée pour ce test. Formulaire React et opérations Swagger rendus. Chaîne TLS contrôlée séparément par les clients HTTPS. Second statut `running`, deux ports sur boucle locale. |

Les neuf contrôles portent sur composants, runtime, migrations, compte initial, tâches,
santé, OpenAPI, frontend et statiques. Les [preuves du lot 6](../lot-6/banc.md) et
[du lot 7](../lot-7/banc.md) conservent leurs limites pour proxy, rétention, purge et SMTP.
Aucun envoi ni rejeu demandé. Les contrôles de poste restent distincts de la recette MESS.

### O07 et reprise effective O08

L’Admin Alpha crée A (ID 3) et le relit à 17 h 59 min 09 s. Aucune pièce métier additionnelle
dans les données ou temporaires. Le journal de pose reste hors lot. L’inventaire R2 de ce
banc retient zéro externe supplémentaire. Les références privées restent sous ACL.

| Entrée ou phase | Résultat obtenu |
| --- | --- |
| Point O07 | `bf35f8c6-d143-451e-8f8b-01cd0b69cfc0`, manifeste `5bec117dbe2070bc651d6208d00f3f9440a9112e821dc21ea7e0452dcdd6a31d` |
| Capture de 17:59:14,258 à 17:59:21,700 UTC | 126 pages, 19 ms pour SQLite et 9 036 ms pour la commande. Trois codes 0 `VERIFIED` avec même point et ancre, dont vérifications avant et après transfert en 2 438 et 4 460 ms. Copie non chronométrée isolément. |
| Après fermeture | Création de B (ID 4), A et B relus en HTTPS, déconnexion. Arrêt O02 à 18:00:00,607 en 5 744 ms. Empreinte de source conservée, aucune bascule. |
| Deux destinations neuves | Plans et poses réussis, quinze wheels locales chacune, zéro tentative réseau signalée par les installateurs. Statiques collectées. Aucun bootstrap ni fichier de base ou auxiliaire avant O08. |
| TEC-15 F1, 18:01:51 UTC | `BANC-9C-f1-refusal`, un espace ajouté au manifeste sacrifié, ancre conservée. Code 1 `MANIFEST_ALTERED` en 11 078 ms. Destination vide, source arrêtée inchangée, original et transfert à nouveau comparés. Témoin isolé. |
| TEC-15 nominal, 18:02:48 UTC | `BANC-9C-nom-restore`, autre destination et transfert intact. Code 0 `restored` en 12 704 ms, UUID, manifeste, schéma et migrations conformes. |
| Clone | Après comparaison à froid, préparation 063 en 20 056 ms. Démarrage `--services-only` en 49 919 ms. Neuf sondes réussies, statut `running-with-workers-suspended`, API et frontal uniques. Notifications, réinitialisations et échéances désactivées, inactives et sans départ. |

Chaque décision technique R1 couvre dix minutes à partir de la seconde UTC indiquée.
Elle lie point, ancre, transfert, source, destination, configurations, contrôles, runtime admis,
arrivée et outillage `e8cd7e8`. Les deux JSON et leurs ancres sont distincts. Aucun ancien
permis réutilisé, aucune autorisation de site ou signature humaine déduite.

| Lecture SQLite | Témoins en plus de Beta et Alpha | Activités / Logs | Sessions / notifications / réinitialisations |
| --- | --- | --- | --- |
| Source arrêtée | A et B | 8 / 47 | 0 / 0 / 0 |
| Point fermé | A | 6 / 38 | 0 / 0 / 0 |
| Clone avant ouverture, après diagnostic et après arrêt | A | 6 / 38 | 0 / 0 / 0 |

Sur les trois bases, intégrité complète OK, zéro violation FK, 56 migrations.
SQLite du clone identique au point, SHA-256 `b85917d7768f3c6ded32915ca4c7dd5f2b406a1c7e5eaf985303b06d19d76b79`.
Les deux exemplaires du lot concordent avec les sources pour les 627 fichiers, dont une
configuration, trois privés, 231 applicatifs, 9 frontend, 349 statiques et 34 du runtime.
Les deux sources de santé correspondent aux [ancres R2](controle.md) dans les deux releases
et le package. Arbres frontend et statiques identiques. Aucune remise SMTP à rapprocher
dans les files vides. Aucune preuve de livraison à un relais réel.

Du déclenchement du lanceur nominal à la dernière comparaison après statut, **88 098 ms**
sur destinations déjà préparées, fin à 18:04:16,612 UTC. L’arrêt source commence environ
51 s après la dernière lecture de A avant capture. B est la seule équipe postérieure absente.
L’instant transactionnel exact et l’interruption vue par un client continu ne sont pas mesurés.
Aucun objectif RPO/RTO ni perte totale extrapolée.

### Retour sûr et contre-lecture

- O02 clone à 18:04:16,623 UTC en 4 362 ms. À 18:04:42, zéro processus du banc,
  ports réservés libres, dix tâches désactivées puis retirées, profils Edge et fichiers
  d’accès temporaires retirés. Aucune session en base. Les services restent arrêtés.
  L’original O07 créé en mode privé Windows donne accès au propriétaire, à SYSTEM et aux
  administrateurs locaux. Ce dernier groupe a été relevé lors du contrôle des ACL puis
  vérifié sur tout le lot. Transfert et preuves limités au détenteur et à SYSTEM.
- Relecture technique distincte à 18:05:46 UTC par le **même agent**. Depuis
  [072](../../mep-072/protocole.md), retrouver [TEC-15 F1](../../mep-072/matrice.md),
  [R6/R7](../lot-8/refus.md) puis le [PV vierge](../../mep-072/pv.md). En sens inverse,
  `MANIFEST_ALTERED` renvoie au manifeste, avant pose SQLite. Comparaison du seul espace
  supplémentaire, des deux autorisations et du refus enregistré, puis des fichiers intacts,
  du reçu nominal et de R0. Ne jamais réancrer le négatif pour le faire passer.
- [O06 et retour 065](../lot-8/reprise.md) relus sur le couple inchangé, sans rejeu.
  Le point antérieur `4587934c-59d4-40c6-bd4d-091b7fa91dd0` appartient à O06.
  Le retour `recovered-services-only` y conserve A sans B/U. F1 concerne les versions,
  F2 le point absent, F4 la relance et F5 l’ancre de trace ou le point substitué.
  Aucune équivalence avec le nouveau point 9c.

### Pièces et décision demandée

Exploitation projet conserve sous ACL `9c-20261230/9c-prive.zip` hors Git jusqu’à arbitrage
de conservation. 701 entrées relues, 14 614 105 octets, SHA-256
`348eaa698a7c319f27361234a5dfabcbeebc7f782e0862f00d590a6c35771170`.
Dans `pieces`, consulter `reception.json`, `p0.json`, `checks.txt`, `access.txt`, `browser.txt`,
les rapports source et clone, les relevés de capture, `f1-refusal-result.txt`, `nom-restore-result.txt`,
`cold-r0.txt`, `elapsed.json`, `r0.json` et `recoupement.json`. Les décisions et témoins
sont sous `banc`, le lot privé sous `point`. **Ne pas transmettre cette archive au MESS.**

**Bilan technique favorable sur le profil autorisé.** Aucun défaut de la remise n’a bloqué
ce passage. La vérification stricte par un opérateur tiers sans IA et un relecteur humain
distinct reste non démontrée. Produit doit statuer sur cette exigence et les limites du banc
avant le gel. Si elle est maintenue, recueillir les constats réels sur la [fiche](passage.md).
La réception authentifiée par canal indépendant reste à établir pour la remise finale.
Aucun visa humain, PV de site, gel, qualification de promotion, GO ou tag attribué.

La préparation précède les essais. Revue du README, règles, charte, DoD, stratégie de tests,
architecture, API/OpenAPI, exploitation et suivi. L’entrée publique reste valable. Les renvois
du dossier et le solde projet évoluent seuls. La copie de `647d464` reste intacte.
Recontrôler les entrées modifiées de la future remise en [9d](../../../backlog/planning/mess-10-residuel.md).
