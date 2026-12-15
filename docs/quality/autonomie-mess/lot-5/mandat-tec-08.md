# Mandat — Confirmer et corriger l’anomalie TEC-08

**Le produit a approuvé le correctif et la version 1.0.2 le 15 décembre 2026.** La publication
est autorisée sous réserve des contrôles complets. [Dossier de preuve](preuve-tec-08.md)
La présente proposition concerne uniquement `password_writer_recheck` et `password_reader_recheck`
du kit MEP-071. Les [arbitrages TEC-09](ordres.md), les options B et C et la levée de R3 restent
hors périmètre. [Constat sur pièces](tec-08-s10.md#anomalie-tec-08-confirmée-sur-pièces)

## Hypothèse à éprouver

Après un premier BUSY et son rollback, le kit libère le verrou et désactive le compte du
job de récupération. Si le job est encore admissible, le service le supprime et retourne
`discarded`. Le kit v1.0.1 attend `skipped` et refuse ce résultat avec
`UNEXPECTED_WORKER_STATE`. Le cas historique MEP-010 fait passer le **job** à `failed`,
ce qui donne légitimement `skipped`. [Kit et reçus](../inventaire.md#vérification-du-lot-mep-071-v101) ·
[Preuve historique MEP-010](../../../operations/sqlite/contention-validation.md)

## Confirmation expérimentale avant correction

1. Identifier le candidat, le kit v1.0.1 et son manifeste, le runtime Python privé unique, le
   fichier SQLite et la configuration. Constituer deux poses fictives neuves et indépendantes à
   partir du [G-N du Lot 4](../lot-4/constitution.md#points-de-gel-et-oracles). Garder le relais
   fictif et suspendre les autres écrivains et producteurs. Vérifier par [E1–E3](../lot-4/lectures.md)
   l’ID du compte actif et du job de même adresse. Confirmer que le job est dû, âgé de quinze minutes
   au plus, `pending` ou `retry`, et à moins de trois tentatives. Garder l’ID et les seules valeurs
   nécessaires, sous autorisation de lecture.
2. Exécuter les scénarios avec le kit authentifié dans son état d’origine. Les deux variantes
   exigent BUSY natif, rollback, diagnostic de reprise hors transaction, libération avant la
   désactivation 200, retour du compte inactif et reprise du job identifié dans la fenêtre
   d’admission. Rapprocher l’état initial, le rollback, le contrat de désactivation et le temps écoulé pour établir que le job satisfaisait encore les conditions de file à la reprise.
3. Relever l’événement `result` du pair dans `events.jsonl`, même si le refus du pilote précède
   l’écriture de `results.json`. Rapprocher la valeur `discarded`, le refus explicite de
   l’instrument, la disparition du job et zéro acceptation SMTP de récupération pour cet ID.
   Relever séparément l’activité et la notification propres à la désactivation. Vérifier
   fermeture des pairs, libération du fichier, intégrité et FK sur nouvelle connexion.

| Variante | Observation minimale qui distingue la phase |
| --- | --- |
| `password_writer_recheck` | Écrivain confirmé avant le premier UPDATE, BUSY à l’écriture et rollback. Aucun commit de réservation sur cette première tentative. |
| `password_reader_recheck` | Lecteur confirmé, tentative de commit de la réservation, BUSY au commit puis rollback avant libération. Aucun état `sending` ni incrément durable issus de la tentative annulée. |

Refuser tout verdict si l’ordre, l’ID, la fraîcheur du job ou la phase ne sont pas prouvés, si la
désactivation échoue ou si le budget de 6 s expire avant la reprise. Une demande expirée peut
elle aussi donner `discarded`. Un job absent ou hors état admissible peut donner `skipped`.
Si le kit et les lectures autorisées ne permettent pas d’écarter ces explications, conserver
l’écart ouvert et soumettre le seul fait non observable au produit.

## Correction et preuve attendue après confirmation

- Corriger l’oracle des deux variantes de relecture du kit dans
  [`scripts/recette_mep071/contention.py`](../../../../scripts/recette_mep071/contention.py).
  Exiger strictement `discarded` dans le scénario de désactivation. Conserver l’attendu
  `sent` du témoin admissible et la sémantique `skipped` pour un job devenu inadmissible.
  Le contrat applicatif, les paramètres SQLite, les délais et les protections du kit restent
  ceux du candidat.
- Documenter la préparation dans le dossier propriétaire avant tout travail technique, puis écrire les tests du banc 071. Établir la
  régression des deux phases, avec la même séquence et des clones équivalents. Le kit
  d’origine doit rejeter le résultat correct du service et le kit corrigé l’accepter, avec
  les mêmes effets durables. Garder un témoin négatif qui refuse `skipped` pour la
  désactivation d’un compte avec job admissible, et un témoin MEP-010 à job `failed`
  qui légitime ce résultat dans sa propre portée. Contrôler `password_writer_release`
  pour une récupération admissible et une seule acceptation sur le relais.
- Pour la correction autorisée, valider d’abord le test du pilote, puis les deux variantes
  d’intégration avec le worker de récupération, le relais et SQLite sur fichier. Calculer
  les gates du diff réel pour livraison. Toute remise modifiée suit le circuit normal de
  construction, vérification et authentification du ZIP, avec nouveaux manifestes et reçus.
  Garder le ZIP d’origine et ses preuves pour la comparaison.
- Remettre au produit les preuves avant/après, le contre-exemple, les empreintes, le diff
  autorisé, les résultats de validation et les réserves. La preuve de banc porte sur ces
  deux variantes TEC-08 et leur environnement.

## Charge soumise à décision

| Variante | Préparation, correction et validation estimées |
| --- | ---: |
| Écrivain seul, correction commune comprise | 5–8 h |
| Lecteur seul, correction commune comprise | 5–8 h |
| Les deux variantes, correction commune mutualisée | 7–12 h |

Les fourchettes reprennent [l’arbitrage TEC-08 du Lot 5](tec-08-s10.md#arbitrages-tec-08-à-distinguer-de-tec-09).
Elles supposent le banc admis et les jeux disponibles, hors qualification MESS. Le périmètre
soumis comprend la confirmation expérimentale en premier, puis la correction seulement si la
preuve est concluante. Le visa documentaire du Lot 5 ne lance pas ce mandat.

## Préparation du changement — TEC-08, 15 décembre 2026

Le produit a autorisé les deux variantes de relecture, avec un visa séparé pour toute publication.
Les essais réutilisent le Python privé, la remise applicative approuvée et le montage G-N du Lot 4
sur des poses fictives neuves au banc. Le mandat s’exécute sans restauration O08.

- Périmètre : confirmer le refus du kit v1.0.1 sous écrivain puis sous lecteur. Après confirmation,
  modifier exclusivement l’attendu de la relecture après désactivation dans le pilote.
- Objectif : reconnaître la suppression du job de récupération au retour `discarded` lorsque le
  compte associé devient inactif après rollback.
- Effets attendus : les deux variantes acceptent `discarded`, refusent `skipped` dans ce scénario
  et conservent le résultat `sent` pour une récupération encore admissible.
- Risques : confondre contention à l’écriture et au commit, expiration et compte désactivé,
  ou remise de récupération et notification de désactivation. Conserver les gardes du permis,
  les paramètres SQLite, les tentatives et le contrat applicatif.
- Vérification : authentifier le kit original et rapprocher les traces sur deux fichiers SQLite
  isolés, le résultat du pair, le job et le relais. Puis tester le pilote, les intégrations du
  worker et l’oracle historique MEP-010. Comparer les effets durables avant et après correction.
- Fichier : `scripts/recette_mep071/contention.py`
- Fichier : `scripts/recette_mep071/test_password_recheck.py`
- Fichier : `scripts/recette_mep071/bundle.py`

Le diff concerne le pilote de banc, son consommateur `inject`, les tests et l’identité de
l’archive candidate. Les dépendances directement exercées sont le worker de récupération,
l’API de désactivation, Django, SQLite sur fichier et le relais fictif. Vérifier d’abord
l’oracle isolé, puis ces intégrations et l’entrée normale de l’archive candidate. Le code
applicatif, les contrats, les migrations et les parcours frontend/E2E restent hors du
feedback ciblé. Les gates du diff réel s’appliqueront avant toute publication.

[Résultats et candidat soumis à validation produit](preuve-tec-08.md).
