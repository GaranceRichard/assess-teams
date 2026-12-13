# Lot 1 — Ce que les pièces v1.0.1 permettent d’attribuer

[Décision à prendre](lot-1.md) · [Ordres 040](lot-1-ordres.md) · [PV 071](../mep-071/pv.md) ·
[PV 072](../mep-072/pv.md) · [Protocole de capture et de reprise](../mep-072/protocole.md)

**Le rapprochement est partiel.** Les valeurs successives d’une note peuvent disparaître sans laisser
de trace métier individuelle. Même avec deux réponses de succès, l’ordre global de deux écritures
sur des runs distincts peut rester inconnu. L’inventaire exhaustif des C-n récupérés est alors impossible.

## Sources et portée

Dossier externe `MEP-071/v1.0.1/e012f5535e26a0f6e9bc87e3d941ceeb2facbe7e`. Lecture du ZIP,
de `manifest.json`, `empreintes.json`, `publication.json`, `preuve-remise.json` et des deux extraits
ci-dessous. SHA-256 recalculés conformes à l’[inventaire](inventaire.md), 31 fichiers de taille et
empreinte conformes plus manifeste interne identique. Aucun écart Git dans `scripts/recette_mep071`
ou `backend` entre cette source et la base du mandat. Le reçu rapporte deux assemblages identiques
et un essai hors dépôt avec Python 3.12.10 et SQLite 3.49.1. Le reçu de publication cite la CI
49149747070 et exclut la qualification 071. L’authentification indépendante reste à P0.

Les extraits ne contiennent ni campagne brute complète, ni base source, ni lot O07 à vérifier à nouveau,
ni série d’événements SQL des trois conflits. La [validation](../mep-071/validation-banc.md) et les
tests précisent la construction des témoins. Ne pas fusionner les campagnes par proximité des horloges.

## Chronologie et quatre niveaux de preuve

| Exemple et nature | Départ et réponse | État durable | Commit individuel | Rapport à la copie |
| --- | --- | --- | --- | --- |
| Premier palier HTTPS réduit, [banc antérieur](../mep-071/revue-v1.0.0.md) | Deux Coachs, PUT 500 BUSY corrélé, code 5, tentative 1 sans rejeu. Départ précis, alias et latence non fournis par la revue. | Intégrité relue, registre des autres appels en vol incomplet. | La pile situe le refus à l’UPDATE après lecture, avant commit. Détenteur et ordre inconnus. | Aucun O07 associé. Palier interrompu, non concluant. |
| `appels-regression.json` et reçu v1.0.1, régression de collecte | a et b, cycle 0, mesure, note 0. Même monotone de départ et de fin publié 61344,562 s, 1 ms déclaré chacun. a 500 BUSY, b 204. Ni UTC ni corrélation dans l’extrait. | Deux départs, deux issues conservées malgré l’arrêt. Aucun état SQLite associé. | Aucun ordre SQL. La granularité et les durées ne permettent même pas de départager les deux fins. | Sans lien établi avec c1 ou O07. |
| [Drainage simulé](../../../scripts/recette_mep071/test_drain.py), succès tardif | Départs a/b à 0, a BUSY à 1 s, arrêt, limite à 61 s. b 204 à 1, 10, 40 ou 61 s selon variante, sans corrélation. À 40 et 61 s, dépassement des 30 s signalé. | Aucun fichier métier dans cette simulation. | Une réponse tardive conservée ne rétablit pas le nominal. Aucun C-n prouvé. | Sans capture. |
| Même simulation, réponse prévue à 62 s ou absente | À 61 s, b expiré seul, issue indéterminée, durée inconnue. Test distinct de timeout transport à 30 s sans statut. | Aucune preuve de fin serveur ni d’annulation. | Effet indéterminé, sans rejeu. Une durée de timeout mesurée est celle du transport. | Sans capture. |
| `rapprochement-o07.json`, écriture 1 | c1, run 1, cycle 1, demande 9, succès classé avant copie. Corrélation nulle, aucun Log rapproché. Pas de départ ou délai brut dans l’extrait. | 5 initial, 9 dans la copie. | Une tentative compatible. `individual_commit_unresolved`. | Valeur 9 présente. Attribution de la requête et instant du commit indéterminés. |
| Même pièce, écriture 2 | c1, cycle 2, demande 0, succès, début après fin de copie. Même limite de corrélation et d’horodatage. | 0 sur la source finale. La valeur 9 y a disparu. | Aucun reçu transactionnel lié au client. | `cannot_be_in_copy` exclut cet appel. Zéro tentative compatible avec la copie pour ce 0. |
| [Test sur données construites](../../../scripts/recette_mep071/test_reconcile_o07.py), note et Log | Fenêtre fictive [10,20], 9 demandé de 9 à 12, 204 corrélé, puis 0 de 21 à 28. | États fournis 5 → 9 → 0, Log du premier PUT dans la copie simulée. | Corroboration renforcée, sans rang ni heure de commit. | Première réponse en recouvrement, seconde demande exclue. |
| Même test, réécriture ou capture indisponible | 9 de 5 à 8, puis même 9 de 9 à 21 sans réponse établie. | Même valeur capturée, deux candidats. Variante O07 refusée sans état capturé. | Les deux restent non attribués, même avec le premier Log. | Recouvrement possible du second. Sans copie exploitable, aucune position. |

Dans le témoin réel O07, UUID `b5e325f1-0b8f-487f-a827-89adefbf9af2`, le 13 décembre 2026,
`copy_started` à 19 h 03 min 36,078 UTC puis `copy_finished` à 36,098 dans la même minute.
Monotone 61346,906 → 61346,921 s, soit 15 ms entre marqueurs contre 20 ms affichées en UTC.
Conserver les deux bases de temps, sans reconstituer une précision ni la durée interne de sauvegarde.
La pièce porte les empreintes du manifeste et de la base, distinctes de celles du ZIP d’instruments.

Le [test de remise O07](../../../scripts/recette_mep071/test_reconcile_o07.py) montre le cas sans
recouvrement. Il valide directement la note 9 en SQLite, lance O07, attend sa fin puis valide 0.
Les enregistrements d’appel sont construits, la référence de départ décalée de 60 s pour le test.
La séquence du témoin est connue par construction. Elle ne fournit pas deux PUT HTTPS tracés.
Le test refuse ensuite la copie altérée. Aucun de ces exemples ne démontre une capture sous CHG-REF-01.

## Ce que l’on peut contrôler sans apport technique

1. **HTTP.** Joindre `window.json`, `events.jsonl`, `calls.json` et `summary.json` par campagne,
   client, cycle et type. Le [départ](../../../scripts/recette_mep071/workload.py) précède l’envoi.
   Distinguer admission, `not_dispatched` si arrêt avant transport, [réponse](../../../scripts/recette_mep071/http_client.py)
   avec statut et UUID valide si reçu, et perte de réponse. Vérifier unicité et exhaustivité des issues.
   Le [drainage](../../../scripts/recette_mep071/drain.py) clôt les admissions, garde les réponses en vol
   et peut conserver un retour hors borne en annexe. Son horodatage de constat d’un manque ne date pas
   une fin serveur. Ni arrêt ni fin du client ne prouvent le rollback.
2. **État.** Lier les quatre profils aux acteurs, équipes, runs et questions. Vérifier [5, non noté]
   au départ, comparaison avant/copie/source finale puis clone restauré, seconde question intacte,
   assignation, snapshots, Beta, Journal, intentions, intégrité et FK. Contrôler la fermeture effective
   des écrivains avant d’appeler un relevé « final ». La [campagne](../../../scripts/recette_mep071/campaign.py)
   tente l’inspection même après échec, mais ne calcule la comparaison nominale des dernières notes
   qu’en l’absence d’échec. Les [compteurs](../../../scripts/recette_mep071/metrics.py) comptent les
   réponses de succès. Ils ne certifient pas des transactions. Débits annulés en cas d’échec.
3. **Commit.** Le [PUT](../../../backend/assessments/application/taking.py) remplace le score en place,
   sans activité par note. Le [middleware](../../../backend/journals/middleware.py) crée l’UUID côté
   serveur et tente le Log après la vue, séparément. Cette écriture peut échouer. Sa présence documente
   le traitement, son absence laisse l’issue ouverte. Le [rapprochement](../../../scripts/recette_mep071/reconcile_o07.py)
   vérifie UUID, PUT, acteur et statut, rapporte organisation et évaluation sans vérifier directement
   la question dans le Log. Pour corroborer, il exige 204 dans la copie, valeur changée concordante
   et un seul candidat client/score compatible. Ce décompte inclut des tentatives sans succès établi.
4. **Position.** Le [déclencheur](../../../scripts/recette_mep071/backup_handoff.py) entoure
   [`online_backup`](../../../backend/tools/sqlite_backup_checks.py), par pas de 128 pages.
   +60 s planifie le lancement. Ni ce repère, ni le manifeste, ni les bornes ne désignent l’instant
   SQLite. Sur temps comparables, départ strictement après la fin exclu, réponse strictement avant
   le début classée antérieure comme réponse seule. Égalité, incertitude d’horloge, recouvrement
   ou fin serveur inconnue laissent la position à établir. Un Log absent de la copie peut suivre
   une mutation déjà incluse. L’UUID et les empreintes identifient le lot, sans dater ses commits.

## Deux contre-exemples raisonnés, sans exécution

- **Ordre global.** Deux Coachs écrivent chacun sur leur propre run. Les intervalles se recouvrent.
  Les deux validations peuvent s’inverser avant les deux Logs et les réponses, avec mêmes scores,
  corrélations et ordre apparent des Logs. Une copie prise après les deux ne les départage pas.
  Les appels séquentiels d’un même Coach contraignent sa chronologie, sans ordonner les autres.
- **Écrasement et réponse perdue.** Dans une variante isolée, 5 initial, PUT 9 sans réponse ni Log,
  puis PUT 0 indépendant autorisé après résolution de l’incident. Copie après les deux et source à 0.
  Que 9 ait été validé puis écrasé, ou annulé, les pièces peuvent être identiques. Ce raisonnement
  n’autorise aucun départ après timeout dans le nominal. Même sans perte, la rotation 0/5/10
  peut ramener la même valeur à plusieurs rangs si la fenêtre recouvre plusieurs cycles.

## Condition de faisabilité pour une observation temporaire future

Sur un même fichier, exploiter l’[écrivain SQLite unique](../../operations/sqlite/critical-conflicts.md).
Une observation locale **pendant** la détention, après succès d’écriture dans la transaction externe,
pourrait classer les écrivains si l’horloge commune est strictement discriminante. Conserver aussi
les bornes de l’appel de commit et son retour effectif, ou le rollback. Écarter les écritures annulées,
y compris en savepoint. Le classement par retour seul est fragile si le premier processus est suspendu
après libération. Une trace avant commit seule peut encore être suivie d’une annulation.

Pour chaque tentative, lier fichier, processus, connexion, transaction, acteur, opération, cible,
valeur, activité et intention attendues, UUID serveur et clé client. Pour les workers, lier passe,
job et tentative. Séparer les transactions de Logs, callbacks et remises. En cas de réponse perdue,
exiger une liaison univoque indépendante du retour, par exemple une seule admission et une seule
entrée serveur compatibles sur le run isolé, avec couverture complète attestée. Sinon, bloquer.
Une interruption entre validation et enregistrement du retour peut laisser un trou irréparable.

Sur papier, partir de l’état initial et appliquer dans l’ordre chaque transaction confirmée en entier.
Garder les seuls préfixes compatibles avec la copie vérifiée, les bornes élargies de l’incertitude et
les témoins stables. Un commit confirmé avant la borne basse appartient à l’histoire capturée même
si sa valeur a été remplacée. Une transaction débutant après la borne haute en est exclue.
Pour les autres, si les préfixes possibles finissent aux rangs 8 et 10, 1–8 sont inclus, 9–10
indécidables et les rangs suivants exclus. Zéro préfixe signale une contradiction à instruire.
Un seul préfixe compatible suffit à situer les C-n si la trace est complète, sans dater le snapshot.

Reporter au PV par C-n l’intervalle de validation, le rang établi, les pièces et le sort de chaque effet
sur source, copie et restauration, y compris « inclus puis écrasé ». Isoler les acceptations SMTP du
sort de l’intention. Si le dernier commit retrouvé est borné entre t1 et t2 et l’incident à T sur
horloges rapprochées, l’écart est entre T − t2 et T − t1. Sinon, le laisser inconnu.
Un effet partiel avéré est un échec. Un ordre ou une absence non démontrable bloque le verdict.
