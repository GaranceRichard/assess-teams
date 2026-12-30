# 8g et 8h · Mise à jour et retour sur la précédente

[Dossier du lot](README.md) · [Couple authentifié](../lot-3/tec-16.md) ·
[Commandes TEC-16](../../mep-072/protocole.md) · [Oracles et arrêt sûr](../../mep-072/matrice.md)

## Préparer les sources

Trois sources distinctes `u1`, `u2`, `u3` sont parties d’une image fermée du
[G-R](refus.md), avec des chemins et ports séparés, mêmes migrations et release précédente
`1cd9e46`. La première a servi à C6, la deuxième à la chaîne ci-dessous, la troisième au
contrôle de préparation. Les pannes O06 ont leurs propres copies. Les trois passages
nominaux de recette restent à faire sur **trois nouvelles sources** après les autorisations,
le rapprochement M1 et les contrôles d’entrée. Ces passages relèvent du MESS sur site, hors vérification 9c.

Sur le banc, réutiliser les deux poses hors ligne vérifiées sous l’admission de banc.
Vérifier les identités, les reçus, les arbres des dépendances et les migrations historiques.
Refuser un plan inattendu. Isoler le frontal, les producteurs, la purge et le relais.
Le banc réserve le port SMTP local sans écoute pour empêcher toute remise. Aucun destinataire
réel. Le démarrage O06 active les tâches et peut modifier les files même ainsi.

## R8 · Chaîne technique observée le 29 décembre, en UTC

1. Sur `u2`, A est l’équipe 5. Partir des services seuls, relever PID et état des cinq tâches.
   Appeler [O06](../../../operations/installation-upgrade.md) vers `a18a011`, en désignant
   le manifeste précédent. Garder sa release exacte et le reçu. La trace passe de `stop`
   à 18:24:13,977 à `completed` à 18:27:31,300. Code 0, `updated`, neuf contrôles réussis.
   La phase de sauvegarde commence à 18:24:19,168, la vérification à 18:25:34,022.
2. Recouper les neuf étapes ordonnées, les identités de début et de fin, la trace et le
   reçu du lot O07 créé par **ce** passage. Revérifier avec la précédente. Les 6 198 fichiers
   comprennent les 627 entrées ordinaires et 5 571 entrées supplémentaires pour la release,
   le plan de cycle et Caddy. La base du point est identique à G-R. Conserver les ancres
   hors de la copie. Ne jamais substituer un lot de charge.
3. Après arrêt contrôlé de la pose mise à jour, créer et relire les deux jalons par la vue
   de création d’équipe, organisation 1 avec Admin fictif dans le client DRF du banc.
   B donne l’ID 6 à 18:28:33,346 puis U l’ID 7 à 18:28:35,310 (fins de contrôle).
   Reprendre les services seuls pour les refus puis le retour. Documenter à l’avance
   l’absence autorisée des deux jalons et les écarts de files sur le clone fictif.
4. Préparer un clone vierge avec les octets de la précédente conservée, mêmes dépendances,
   même runtime en lecture seule, chemins propres, port SMTP identique, secrets du clone.
   Après les refus ci-dessous, appeler [MEP-065](../../../operations/installation-rollback.md)
   avec référence de banc, nom et ancre de trace, UUID et ancre du point. Aucune modification
   des marqueurs pour permettre un démarrage.
5. Code 0, `recovered-services-only`, source arrêtée, API et frontal du clone actifs
   une fois chacun, trois tâches métier désactivées et inactives. Durée interne 133 938 ms
   dont restauration 23 679 ms. Fenêtre de contrôle incluant les comparaisons
   18:30:31,094 à 18:33:16,724. Aucun RTO contractuel déduit. Relire à froid après R0.

| Pièce | Valeur ou SHA-256 |
| --- | --- |
| Trace O06 achevée | `4a9f85de9772d2b76bc7fa78b2eb4a67022ad6ba1de02162dd53e0594150fb9d` |
| UUID antérieur propre à O06 | `4587934c-59d4-40c6-bd4d-091b7fa91dd0` |
| Manifeste du point | `8ad0eb5f3fbf4ca20e06097d9e1df5b8bbc117fedd8f41056fbce589a4ce37b0` |
| Source arrêtée, A/B/U, 531 instructions exportées | `5a173c00a7221bef872a40f9f786c9f888b9a007930ed689faff2e28a0fab45f` |
| Clone et point, A seul, 517 instructions exportées | `d410566c91e8ac2c7795e91b648a6a562d2cf52c194fa59964c4ccce32e678fe` |

Le schéma, les 56 migrations et les lignes du clone concordent avec le point. Intégrité complète
et aucune violation FK sur source et clone. Consigner séparément les observations de files.
Sur source en activité, une notification en envoi, cinq à reprendre, une annulée et dix déjà
envoyées. Après drainage, six à reprendre, une annulée et dix déjà envoyées. Sur clone,
sept en attente, dix déjà envoyées. File de récupération vide sur ces observations.
Ces valeurs ne qualifient aucune remise. Le lot 7 doit fournir M1 pour les deux files
(intention, passe, Message-ID, acceptation, boîte et conséquences de la reprise).
Aucune réactivation des workers du clone avant rapprochement et autorisation.

## R9 · Contre-épreuves sur destinations isolées

| TEC-16 | Geste et observation | Vérification |
| --- | --- | --- |
| F1 arrivée | Ajouter un octet à `PREREQUISITES.txt` sur copie. Vérificateur externe, code 1 `Missing or altered package file`. | Aucun lancement du package modifié. |
| F1 précédente | Même écart sur la précédente d’un autre clone. Code 1, `previous-release`, `rollback-step-refused`. | Refus avant drainage ou installation. |
| F2 | Déplacer temporairement le point de la source jetable sous ACL en gardant les ancres, puis rétablir le même répertoire. Code 1, `snapshot`, `MISSING_FILE`. | Trace partielle et marqueur conservés sur ce clone, aucune base installée. |
| F4 | Réserver exclusivement la lecture du certificat à la relance du frontal sur `u5`. Le frontal sort avec 1. O06 échoue à `startup`, `service-exited`, nettoyage `stopped`. | Verrou de test levé, cinq tâches désactivées et inactives, ports libérés. `upgrade.pending` conservé, aucune trace achevée. Aucun appel 065. |
| F5 ancre | Empreinte de trace erronée, code 1 `upgrade-trace-anchor`. | Refus au précontrôle. |
| F5 point | Présenter l’UUID et l’ancre valides du témoin R7 à la place du point O06. Code 1 `upgrade-point-mismatch`. | Refus au précontrôle. |

Avant et après chacun des quatre refus 065, les fichiers du lot, la trace et la base source
restent identiques. Source toujours disponible en services seuls et répertoire de données
de chaque destination vide. Les journaux privés distinguent les deux refus F5.
Le premier essai F4 sur `u4` avait mêlé une sortie de pilote au JSON. Reprise complète sur
`u5`, sortie séparée. Les deux bases sont identiques à G-R et restent isolées sous maintenance.
Sur toute trace inachevée suivre le diagnostic O06, préserver les pièces et demander une décision
sur le couple effectif. Aucune bascule. Le refus F4 et la table de TEC-15 ne démontrent
pas [TEC-16 F3](../lot-3/f3.md), toujours bloqué.
