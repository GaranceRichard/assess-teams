# MEP-071 — Préparation technique de la remise de recette

Décision produit du 12 décembre 2026. Le lot local est soumis à revue produit
avant publication du code et clôture de la préparation. [Mandat approuvé](instruments.md#décision-produit-du-12-décembre-2026)
· [Protocole](protocole.md) · [Scénarios](matrice.md).

## Préparation du changement — instrumentation hors ligne MEP-071

- Périmètre : ajouter un lot distinct du produit pour la charge HTTPS, les variantes de concurrence, les lectures protégées, les mesures et l’arrêt sur clones fictifs.
- Objectif : exécuter les scénarios de référence sur un candidat identifié avec des commandes remises et des preuves reproductibles, à l’aide de son seul runtime privé.
- Effets attendus : neuf exécutions identifiables CHG-REF-01, ordres horodatés, états et effets attribuables, vérification des empreintes et fermeture de tous les pairs.
- Risques : lancement contre une instance non autorisée, fuite de preuve, conclusions tirées d’un ordre non observé, modification des réglages SQLite, replay ou mesure biaisée.
- Vérification : éprouver les outils isolément puis sur fichier SQLite et interactions réelles Django, HTTPS et SMTP du banc, avec témoins d’échec et contrôle des traces.
- Fichier : `scripts/recette_mep071/run.py`
- Fichier : `scripts/recette_mep071/inputs.py`
- Fichier : `scripts/recette_mep071/inspect_db.py`
- Fichier : `scripts/recette_mep071/snapshot.py`
- Fichier : `scripts/recette_mep071/http_client.py`
- Fichier : `scripts/recette_mep071/campaign.py`
- Fichier : `scripts/recette_mep071/workload.py`
- Fichier : `scripts/recette_mep071/metrics.py`
- Fichier : `scripts/recette_mep071/observe.py`
- Fichier : `scripts/recette_mep071/backup_handoff.py`
- Fichier : `scripts/recette_mep071/peers.py`
- Fichier : `scripts/recette_mep071/actions.py`
- Fichier : `scripts/recette_mep071/boundaries.py`
- Fichier : `scripts/recette_mep071/scenarios.py`
- Fichier : `scripts/recette_mep071/contention.py`
- Fichier : `scripts/recette_mep071/cases.py`
- Fichier : `scripts/recette_mep071/checks.py`
- Fichier : `scripts/recette_mep071/bundle.py`
- Fichier : `scripts/recette_mep071/test_instruments.py`
- Fichier : `scripts/recette_mep071/test_campaign.py`
- Fichier : `scripts/recette_mep071/test_bank_tls.mjs`
- Fichier : `scripts/recette_mep071/test_peers.py`
- Fichier : `scripts/recette_mep071/test_bank_extras.py`

## Interfaces et limites

- Un inventaire SHA-256 vérifiable lie les scripts de recette à leur provenance.
  Le lot est distinct du packaging normal, sans nouveaux endpoints, middleware
  de production, dépendances ou commandes Django. L’exploitant reçoit un
  manifeste, un guide et des paramètres bornés. Les entrées propres à la
  campagne renseignent des données et des chemins vérifiés.
- Charge par HTTPS sur origine et adresse locale/privée approuvées, avec contrôle
  TLS du nom et de la chaîne, aucune redirection, aucun proxy implicite, session
  et CSRF réels. Un processus possédé par le générateur pour chaque Coach. Les
  codes de succès et les effets durables sont rapprochés après drainage, sans
  publier de cookies ni données de connexion. Un timeout conserve un effet
  indécidable jusqu’à preuve.
- Inspection partagée MEP-033/069/072. Commande de lecture protégée sur une
  base SQLite existante, une capture cohérente et une sélection fixe de champs
  utiles. Réutiliser les invariants de lecture de MEP-064, restituer le contrôle
  SQLite/FK et le relevé des états à comparer. Pour les preuves historiques,
  utiliser les copies d’avant/après fournies par les procédures propriétaires.
  Aucune requête arbitraire, aucun changement de données, aucun secret dans la sortie.
- Interface MEP-072. Le mode REP-REF-01 utilise la même boucle au palier de deux
  clients et déclenche la commande O07 existante à +60 s de la fenêtre mesurée.
  Le relevé porte le déclenchement réel et son résultat, avec contrôle
  d’intégrité commun. La vérification, restauration et qualification de chaque
  lot restent chez MEP-072.
- Les variantes injectées utilisent uniquement des processus fils éphémères
  à barrières, une attestation du clone contrôlée avant ouverture et les
  implémentations du candidat. Les marqueurs internes repris des preuves
  MEP-010 et MEP-040 vivent dans ces processus. Rejouer l’API homologuée par
  HTTPS pour le nominal, puis interpréter les variantes éphémères comme des
  mesures séparées. Un signal de fin interdit toute nouvelle production et
  entraîne fermeture/jonction bornée, avec conservation des preuves.

## Plan de validation préalable

| Niveau | Périmètre prévu |
| --- | --- |
| Composants | Intégrité de la remise, bornes temporelles et percentiles, sessions, autorisation du clone, verrou et fermeture, champs autorisés. Exercer succès et vrais refus. |
| Intégration | Réutiliser SQLite sur fichier et les interactions réelles avec Django et HTTPS, SMTP au point d’acceptation si le banc le permet. Relier les variantes aux services de production sans modifier leurs paramètres. |
| Parcours sur banc | Lancer la remise depuis un arbre hors checkout avec le seul Python du banc. Vérifier état et preuves de bout en bout. Une exécution bornée valide les instruments. Aucun seuil de capacité MESS déduit. |
| Gates | Recalculer le plan réel signé par Git. Aucun changement React, contrat API, modèle, migration ou paramètre SQLite planifié. Aucun parcours graphique touché. Le plan du pré-push et la CI restent obligatoires après feu vert produit. |

Le [PV](pv.md) reste vierge de résultats cible. Les résultats du banc, la
version et les limitations réelles seront consignés dans la remise et son dossier.

## Préparation du changement — drainage et rapprochement O07

Décision produit sur l’[écart de la v1.0.0](revue-v1.0.0.md#écart-soumis-à-décision-produit).
La révision instrumentale est identifiée par la version 1.0.1.

- Périmètre : corriger la clôture des appels de charge et rapprocher les observations SQLite autour de la capture O07 existante.
- Objectif : conserver chaque réponse disponible et attribuer une issue unique à chaque départ, y compris après un arrêt sur BUSY.
- Effets attendus : couper les nouvelles admissions, drainer dans la borne CHG-REF-01 et relier chaque écriture à ses traces et aux états durables disponibles.
- Risques : perdre une réponse déjà en file, masquer une expiration, relancer une mutation, confondre un log HTTP avec le commit métier ou assumer un point de capture exact.
- Vérification : reproduire le BUSY avec succès simultané, couvrir retards, expirations et absence de rejeu, puis rapprocher une vraie capture O07 sur banc et vérifier la remise extraite.
- Fichier : `scripts/recette_mep071/campaign.py`
- Fichier : `scripts/recette_mep071/drain.py`
- Fichier : `scripts/recette_mep071/workload.py`
- Fichier : `scripts/recette_mep071/metrics.py`
- Fichier : `scripts/recette_mep071/backup_handoff.py`
- Fichier : `scripts/recette_mep071/reconcile_o07.py`
- Fichier : `scripts/recette_mep071/bundle.py`
- Fichier : `scripts/recette_mep071/test_drain.py`
- Fichier : `scripts/recette_mep071/test_reconcile_o07.py`
- Fichier : `scripts/recette_mep071/test_campaign.py`
- Fichier : `scripts/recette_mep071/test_bank_extras.py`

Le signal partagé ferme les admissions des pairs HTTP. Une admission acquise
avant le signal reste à rapprocher. Le débit et les latences d’une campagne
interrompue restent des mesures partielles. La borne de drainage court à
compter de l’arrêt anticipé ou de la fin de la fenêtre. L’O07 existant
continue d’utiliser ses propres contrôles et sauvegarde SQLite. Les seuls
marqueurs supplémentaires entourent la copie dans son processus dédié.
Les preuves rapprochent les réponses, les logs corrélés qui ont persisté
et l’état durable des notes du lot authentifié. Elles laissent explicites
les attributions et positions de commit qui restent indécidables.

Contrôles locaux prévus sur les composants modifiés, l’intégration HTTP/SQLite
de charge et l’intégration O07. Vérifier le catalogue canonique MEP-040 et les
témoins existants. Les suites applicatives complètes sont réservées aux gates
de publication après validation produit. Aucun changement des réglages SQLite,
des services ou contrats métier. Le premier palier demeure interrompu et
non concluant.
