# MEP-071 — Revue de complétude du lot v1.0.0

Revue du code et de la remise du SHA `9b51b2417c12a657314aabb6ecd8bc4bb8547b15`,
sur la base `origin/main` `56e3a12a70716323648777c0f80cd98e2c066ddc`.
[Exigences approuvées](instruments.md#décision-produit-du-12-décembre-2026) ·
[Résultats de banc](validation-banc.md) · [Interfaces communes](interfaces-mess.md).

**Condition de publication non satisfaite.** L’arrêt de la charge ne fournit
pas une disposition pour toutes les mutations déjà lancées. Les couvertures
nominales sur cible restent à établir. MEP-071 est Ouvert, date N/A. I01, I03
et C11 restent ouverts.

## BUSY observé et limites d’attribution

- **Application.** Le premier essai HTTPS à deux Coachs, sur banc local
  et fenêtres réduites, a retourné 500 BUSY pendant un PUT de note. Le
  diagnostic Django correspondant (`a67a6a82-6ef3-463a-ae96-0b7d6c05980b`)
  indique `sqlite_code=5`, `operation=http`, `outcome=non_replayable` et
  `attempt=1`. La pile situe le refus SQLite dans l’UPDATE de la note, après
  les lectures de la transaction atomique. Elle ne le situe pas au commit.
  L’entrée qui détenait le verrou concurrent, sa durée et son ordre exact
  ne sont pas établis. Les autres requêtes et leurs écritures de log sont
  des candidats possibles. Le journal `non_replayable` ne donne pas le PID
  ou la phase du détenteur.
  [Écriture de note](../../../backend/assessments/application/taking.py) ·
  [Traduction BUSY](../../../backend/journals/exceptions.py).
- **Instrument.** Il a classé la réponse du serveur BUSY, arrêté le nominal
  sans relancer l’opération et produit une relecture d’intégrité. Le premier
  palier est **interrompu et non concluant**. La relecture confirme la base
  contrôlée après arrêt, avec la limite de preuve des appels en vol ci-dessous.
  Le résultat demeure celui de ce banc.
- **Témoin de la revue.** Le nouveau test isolé à deux Coachs
  (`test_campaign.py -k "scores and 2"`) a réussi en 15,01 s. Son
  échauffement de 1 s a relevé 10 appels et sa fenêtre de 4 s, 40 appels dont
  8 mutations avec réponse de succès, sans BUSY. Ce second passage confirme
  la variabilité du symptôme. Les paramètres du produit sont restés identiques.

## Exigences, instruments et preuves

| Exigence approuvée | Instrument livré dans v1.0.0 | Preuve vérifiée | Limite |
| --- | --- | --- | --- |
| HTTPS, TLS et sessions distinctes | `load`, `Session` et un processus par Coach | Vrai WSGI sous TLS, deux sessions authentifiées séparées, refus d’un nom TLS incorrect. | Banc en boucle locale. Caddy, PKI et rôles effectifs relèvent de l’ouverture sur le candidat. |
| CSRF et séquence CHG-REF-01 | Cookie sécurisé, Origin et jeton propres à la session. 4 GET, 1 PUT de note. | Authentification et réponses réelles au banc, notes 0/5/10 et séquence vérifiées. | Pas de campagne 1/2/4 × 3 cible. L’exercice des refus CSRF relève des témoins consommateur. |
| Mesures et cadence | `events.jsonl`, `window.json`, `summary.json`. Horloges monotone et UTC, cadence ≤ 1 cycle/s/Coach, rang supérieur pour P50/P95. | Test de séquence/constantes et calcul sur échantillons, témoin HTTPS à fenêtres réduites. | Le résumé d’un essai interrompu utilise la durée prévue et les seuls appels collectés. Aucun débit exploitable pour ce palier. |
| Drainage et effets indécidables | `collect`, timeout d’appel 30 s, échéance de collecte à fin de fenêtre +60 s, arrêt et jointure des pairs. | Arrêt sur BUSY, sans rejeu. La simulation à deux pairs ci-dessous confirme une réponse en vol omise. | **Bloquant.** La sortie d’erreur quitte la collecte avant disposition des mutations des autres clients. La jointure ne prouve pas le résultat du serveur. |
| Barrières et 21 cas MEP-040 | `inject --case`, pairs indépendants, événements avant écriture, source lue avant service, avant/après commit et rollback. | Égalité des 21 noms canoniques avec les entrées correspondantes. Trois témoins exercent le code livré. | La [matrice ci-dessous](#contrôle-des-21-cas-mep-040) distingue le catalogue, les témoins et les contrôles PV à compléter. |
| Injecteurs SQL lecteur et écrivain | `lock_peer`, verrous bornés, `write_short`, `write_busy`, `commit_rollback`. | Écrivain court et long, lecteur qui bloque le commit, rollback et intégrité. Refus BUSY confirmé avec le ZIP extrait. | Les essais portent sur clones fictifs. La temporisation ne remplace pas les barrières. |
| Observation SMTP et arrêt ciblé | `smtp_busy`, `stop_smtp`, `stop_transaction`, traces d’acceptation et fermeture par PID possédé. | Vrai DATA acquitté une fois, état `sending` après BUSY. Arrêt avant commit et état durable relu. | Le test SMTP du lot couvre le BUSY après acceptation. L’arrêt du worker après acceptation et la reprise O04 exigent leurs propres observations. |
| Lecture seule technique et métier | `settings`, `inspect --full`, `mode=ro`, `query_only`, projections fixes par organisation. | Deux ouvertures Django, paramètres canoniques, FK, intégrité, invariants et copie de banc identique octet pour octet après inspection du ZIP. | Les empreintes des textes/repères servent à comparer des états. Elles ne livrent pas les textes. Les projections ne constituent pas un export exhaustif. |
| Refus d’intégrité, TLS et chemins | `verify`, autorisation empreintée, contrôle du volume et du fichier existant, contrôle du certificat. | ZIP altéré ou fichier supplémentaire, autorisation divergente, base absente, échappement `..` et nom TLS discordant refusés. | Le refus d’intégrité de remise est exercé. Les branches SQLite/FK non conformes restent à exercer sur une copie de contrôle et les ACL sur la cible. |
| Arrêt borné et supervision | `stop`, jointures puis arrêt des seuls pairs détenus, `observe`, O03 natif Windows et cycle MEP-063. | Arrêt à la barrière, sorties de pairs, CPU, mémoire, PID et Health. | Gardes par pair. Aucune preuve d’une borne globale de fermeture après incident. Un processus client clos ne confirme pas la fin de son appel côté serveur. |
| Interface O07 pour MEP-072 | `load --level 2 --rep-ref`, sonde O03, lancement de l’O07 existant à +60 s et inspection du lot fermé. | Garde `o07_confirmed`, constante +60 s, véritable commande O07 lancée au banc avec lot fermé vérifié, et ZIP reproductible. | Le témoin de déclenchement et le témoin O07 sont distincts. L’association à chaque commit concurrent et au contenu de la sauvegarde reste à établir. |
| Autonomie de la remise | ZIP construit depuis l’objet Git, manifeste, licence, guide et commandes. | Même archive obtenue deux fois. Vérification, refus d’empreinte, lecture et injection sur copie hors checkout avec un Python, sans Git, Node/npm ni Docker dans le PATH. | Banc Windows/Python 3.12.10. Runtime privé MESS et installation réelle soumis à I01/I03. |

### Reproduction déterministe du manque de disposition

Appeler la fonction livrée `collect` avec deux canaux de test et le même
tour de collecte pour les réponses. Faire enregistrer les deux
`start/score`, puis rendre disponibles le retour A (`busy`) et le retour B
(`success`). Fixer l’ordre de lecture A puis B. Le collecteur persiste
`start A`, `start B` et `call A`, puis lève `NOMINAL_BUSY`. La réponse B
reste dans son canal. Aucun enregistrement ne classe B comme terminé ou
indécidable. L’application, les verrous et les réglages SQLite ne sont pas
intervenus dans cette simulation.
[Collecteur](../../../scripts/recette_mep071/campaign.py) ·
[Fermeture](../../../scripts/recette_mep071/peers.py).

En exécution réelle, la réponse B peut être déjà disponible ou encore
en cours lorsque les pairs reçoivent l’ordre d’arrêt. Le client ne rejoue
pas. La lecture `after.json` et le log HTTP écrit après la vue restent
utiles, avec deux limites. Un score peut avoir été écrasé par une écriture
ultérieure et le log ne donne pas le moment du commit. Pour O07, ils ne
démontrent pas à eux seuls de quel côté du point de capture chaque commit
concurrent se trouve.
[Preuves G-R/Commits C-n](../mep-072/pv.md#relevé-g-r-et-témoins).

## Contrôle des 21 cas MEP-040

Les 21 entrées ont été comparées à la [liste canonique](../../operations/sqlite/critical-conflicts-validation.md#matrice-des-observations-exigées-par-les-tests).
Les vérifications d’état complètent les codes et l’ordre enregistré. Les
traces, le Journal et les comparaisons résiduelles du PV restent requis.

| Cas dans `inject --case` | Dispositif et codes attendus | Preuve directe dans les tests du lot |
| --- | --- | --- |
| `double_finalize` | Commit retenu, concurrent BUSY, 200/500 puis deux 200 idempotents. | Oui, provenance et activité unique. |
| `finalize_score` | Finalisation avant note concurrente, 200/500. | Catalogue et marqueurs. Relire notes et activité. |
| `score_finalize` | Note avant finalisation concurrente, 204/500 puis finalisation explicite 200. | Catalogue et marqueurs. Relire note 9 et provenance. |
| `stale_score` | Finalisation avant note tardive, 200/400. | Catalogue et séquence. Relire notes et activité. |
| `double_copy` | Commit retenu, copie concurrente puis 201/201. | Oui, numéros et forme des questions. |
| `copy_finalize` | Finalisation retenue, copie concurrente, 200/201. | Catalogue et marqueurs. Relire la FK historique et les snapshots. |
| `copy_validate` | Validation avant copie de v2, 200/201. | Catalogue et marqueurs. Relire v1 archivée et v2 seule active. |
| `validate_copy_archived` | Validation de v2 avant copie de v1, 200/201. | Catalogue et marqueurs. Relire l’état historique. |
| `double_validate` | Première validation retenue, 200/400. | Catalogue et marqueurs. Relire les activités exactes. |
| `validate_edit` | Validation retenue avant modification, 200/400. | Catalogue et marqueurs. Relire le nom et le Journal. |
| `copy_edit` | Renommage retenu avant copie, 200/201. | Catalogue et marqueurs. Relire le nom et les lignées de la copie. |
| `stale_copy` | Source HTTP lue, suppression 204 avant engagement de la copie 404. | Catalogue et barrière source. Relire le compteur et l’activité. |
| `double_deactivate` | Désactivation concurrente avec deux Admins, 200/400. | Catalogue et marqueurs. Relire identité et intentions. |
| `double_demote` | Rétrogradations concurrentes avec deux Admins, 200/400. | Catalogue et marqueurs. Relire rôle et intentions. |
| `deactivate_demote` | Désactivation avant rétrogradation, 200/400. | Catalogue et marqueurs. Relire les effets du seul succès. |
| `detach_deactivate` | Retrait de membre avant désactivation, 200/400. | Catalogue et marqueurs. Relecture autorisée supplémentaire pour l’identité d’un membre retiré du périmètre. |
| `delete_demote` | Alias DELETE avant rétrogradation, 204/400. | Catalogue et marqueurs. Relire l’identité inactive conservée. |
| `put_deactivate_demote` | Désactivation par PUT avant rétrogradation, 200/400. | Catalogue et marqueurs. Relire rôles, états et effets. |
| `compatible_admins` | Deux désactivations avec trois Admins, 200/200. | Catalogue et marqueurs. Relire activités et intentions distinctes. |
| `writer_timeout` | Copie retenue avant BUSY concurrent, 201/500. | Catalogue et marqueurs. Le vrai verrou prolongé est exercé dans `write_busy`. |
| `commit_rollback` | Lecteur maintenu jusqu’au refus de commit de copie, 500 BUSY. | Oui, rollback et contrôles après fermeture. |

## Écart soumis à décision produit

Rendre la **disposition des mutations concurrentes vérifiable en fin de
campagne**, y compris pour la preuve O07. Arrêter les nouveaux départs,
drainer les appels déjà lancés dans la borne approuvée ou tracer explicitement
chaque effet indécidable. Vérifier les résultats reçus, distinguer les
portées de la relecture finale et de la preuve de commit, et établir une
corrélation suffisante pour O07 lorsque des scores se recouvrent. Tout nouveau
moyen d’observation du commit doit être évalué sur banc quant à son effet sur
la mesure, avec le produit et les paramètres SQLite actuels.

Le seuil de publication reste attaché à cet écart. Le code de la remise
v1.0.0 et les preuves déjà publiées conservent leur provenance. La revue
locale produit uniquement la décision et l’inventaire nécessaires à la
suite. Aucun verdict de recette MESS.
