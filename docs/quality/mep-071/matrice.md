# MEP-071 — Matrice des scénarios à exercer

[Protocole](protocole.md) · [Exploitation et R0](mode-operatoire.md) · [Trame de PV](pv.md).

Toutes les lignes sont **Non exécuté**. Appliquer P0 et R0 à chaque variante sur un clone
initial identifié. Pour les actions concurrentes, relever les deux acteurs, le PID, l’instant
de lecture, la prise de verrou ou la première écriture, le commit/rollback, la libération
et l’issue réelle. L’ordre des réponses HTTP seul ne prouve pas l’ordre des transactions.
Une barrière manquante ou un ordre contradictoire empêche le verdict.

## TEC-08 — Configuration et contention

[Attendus du cahier](../technical-acceptance-sqlite.md#tec-08) · [Contrat MEP-010](../../operations/sqlite/contention.md).

| Variante | Action et ordre à établir | Attendu et vérification après fermeture |
| --- | --- | --- |
| 08-A — Configuration et nominal | Lire réglages et PRAGMA sur deux ouvertures Django réellement distinctes du fichier partagé. Créer une équipe et exercer l’archivage admissible de G-S sur états définis. | Valeurs exactes du protocole, mutation unique et Journal/intention cohérents selon l’action. Relever chemin protégé, identité API et workers, objets/compteurs/files. |
| 08-B — Écrivain court | Détenteur indépendant confirmé, mutation API lancée pendant la tenue, libération à 200 ms. | Attente observée, succès unique et effet complet après libération. Sans preuve que la mutation a rencontré le verrou, l’essai ne démontre pas l’attente. |
| 08-C — Écrivain prolongé | Détenteur confirmé, demande API pendant la tenue, attendre le résultat sous garde-fou. | HTTP 500, `detail` « La base est occupée. Veuillez réessayer dans quelques instants. », `X-Correlation-ID` et diagnostic BUSY natif. Aucun retry HTTP, objet, activité ou intention partielle du perdant. |
| 08-D — Lecteur au commit API | Lecteur en transaction avec lecture confirmée, mutation API atteint l’écriture métier/Journal puis tente de committer avant libération. | Sur maintien, BUSY conforme avec rollback des objets et du Journal déjà écrits. Relever la preuve du point de commit atteint. |
| 08-E — Reprises récupération | Exercer séparément `claim_password_email` sous écrivain et sous lecteur empêchant le commit, puis tester résolution, épuisement et éligibilité modifiée après rollback. | Au plus trois tentatives et pauses après rollback de 50 puis 100 ms selon admission. Une seule réservation durable et remise si éligible. Après épuisement, job pending, compteur inchangé, pas de réseau. Job devenu inéligible, aucune remise. |
| 08-F — Reprises échéance | Exercer séparément `deliver_due_schedule` sous écrivain et sous lecteur empêchant le commit. Résolution, épuisement et relecture de l’échéance et des destinataires sur clones dédiés. | Une seule avancée, passation et intention selon le contrat. Refus final avec état initial conservé et callbacks annulés. Code non nul et `CommandError` si BUSY non résolu par la commande. |
| 08-G — SMTP accepté, fin bloquée | Barrière d’acceptation sur relais fictif et verrou sur l’écriture de fin. Relever l’ordre acceptation, refus et reprise opérateur. | Un seul envoi observé. Réservation `sending` puis traitement `unknown` selon le contrat. Aucun envoi ni métier rejoué après commit/SMTP. Observer les incertitudes par O04. |
| 08-H — Gardes de rejeu | Reprendre les cas de sécurité MEP-010 pour l’identification du code natif, la reprise après rollback et la transaction englobante. | LOCKED, panne disque et imitation textuelle ne déclenchent aucune reprise. La fenêtre d’admission est de 6 s depuis le début des tentatives. Aucune reprise locale d’un savepoint ni tentative après durabilité. Les preuves de développement documentent les gardes internes, et la recette consigne quelles branches ont été observées. |

Pour 08-C à 08-G, appliquer le garde-fou de 30 s de l’injecteur lorsque le
verrou est tenu jusqu’à l’issue. Un délai dépassé donne un essai interrompu.
Le timeout de SQLite règle une attente, et la fenêtre de 6 s règle l’admission
d’une nouvelle tentative. L’attente HTTP réelle est mesurée à part.
Le logger sûr `config.sqlite_contention` fournit code natif, opération,
issue et tentative. Utiliser les événements de reprise après rollback, de
résolution, d’épuisement, de budget écoulé et de non-rejeu selon la branche.

## TEC-09 — Conflits et provenance

Après 08-A nominal, appliquer le [périmètre 1.0](../autonomie-mess/arbitrages.md).
Sur site, jouer `double_finalize`, `commit_rollback` et les trois ordres sans ajout
`stale_score`, `stale_copy`, `writer_timeout`. Tout ordre requis non prouvé reste bloqué.
Les seize autres lignes restent des oracles de non-régression. Leurs compléments B sont
hors périmètre, sans succès cible implicite. Conserver la [matrice canonique MEP-040](../../operations/sqlite/critical-conflicts-matrix.md).
Les noms ci-dessous reprennent ses [21 cas de développement](../../operations/sqlite/critical-conflicts-validation.md#matrice-des-observations-exigées-par-les-tests).
Les codes et preuves correspondent à l’ordre indiqué. Les refus métier, BUSY et
erreurs inattendues ont des issues distinctes.

| Cas | Ordre à prouver | Résultat durable et effets à vérifier |
| --- | --- | --- |
| `double_finalize` | Deux snapshots avant la première écriture, puis nouvelle finalisation après commit (deux acteurs). | Premier chevauchement 200/500 BUSY. Les répétitions valent 200 avec auteur/date initiaux et toujours une seule activité de complétion. |
| `finalize_score` | Finalisation engagée avant l’écriture d’une note issue d’un snapshot déjà ouvert. | 200/500 BUSY. Notes initiales et seule provenance de complétion conservées. |
| `score_finalize` | Note engagée avant l’écriture de finalisation, puis finalisation explicite admissible. | 204/500 BUSY, puis 200. La note nouvellement validée est conservée. |
| `stale_score` | État en cours observé, finalisation commise, note soumise ensuite. | 200 puis 400. Notes et provenance inchangées après la tentative tardive. |
| `copy_finalize` | Copie et finalisation d’un run commencé sérialisées par le verrou réel. | 201 et 200. FK du run et snapshots historiques inchangés, complétion durable. |
| `double_copy` | Deux copies de même source, relectures ordonnées après verrou. | 201/201, numéros successifs distincts, compteur suivant, deux jeux de questions et deux activités, une seule active. |
| `copy_validate` | Validation v2 avant copie de v2. | 200/201. v1 archivée, v2 seule active, v3 brouillon cohérent. |
| `validate_copy_archived` | Validation v2 avant copie de v1 devenue ARCHIVED. | 200/201. Copie historique autorisée, nouveau numéro global, historique intact. |
| `double_validate` | Première validation engagée avant relecture du même brouillon par la seconde. | 200/400. Une seule transition avec un archivage et une validation au Journal. |
| `validate_edit` | Validation engagée avant édition du même brouillon. | 200/400. Nom inchangé, nouvelle active cohérente, aucun Journal du perdant. |
| `copy_edit` | Renommage commis avant relecture par le copieur. | 200/201. Le nouveau nom, les questions, repères et lignées proviennent du même état. |
| `stale_copy` | Copie a lu la source HTTP, autre processus la supprime et commit, service de copie relit. | Copie 404. Aucun numéro consommé ni question, copie ou activité du refus. |
| `double_deactivate` | Deux désactivations éligibles de deux Admins actifs, première sous verrou. | 200/400, un restant, une activité et une intention du succès. |
| `double_demote` | Deux rétrogradations éligibles de deux Admins actifs. | 200/400, un Admin actif, une activité de rôle et une intention. |
| `deactivate_demote` | Désactivation engagée avant rétrogradation, deux Admins. | 200/400. Identité, lien, rôle et responsabilités du perdant conservés. |
| `detach_deactivate` | Retrait commis avant désactivation avec deux Admins. | 200/400. Un Admin actif membre, une activité de retrait, aucun mail. |
| `delete_demote` | Désactivation via alias DELETE avant rétrogradation, deux Admins. | 204/400. Identité inactive conservée, une activité de désactivation, aucun effet du refus. |
| `put_deactivate_demote` | Désactivation via PUT avant rétrogradation, deux Admins. | 200/400. Même invariant et effets durables que la désactivation nominale. |
| `compatible_admins` | Deux désactivations sur trois Admins sous verrou commun. | 200/200. Un Admin actif, deux activités et deux intentions distinctes. |
| `writer_timeout` | Écrivain prolongé lors de la seconde copie. | 201/500 BUSY documenté, une copie et un numéro consommé, aucun rejeu. |
| `commit_rollback` | Lecteur maintenu jusqu’au refus du commit qui suit copie, questions, compteur et Journal déjà écrits. | 500 BUSY, rollback intégral. Source et passation antérieures intactes. |

Pour chaque ligne, comparer notes, état du run, assignation, FK historiques, auteur/date
de complétion et de révision, versions/compteur, seule active, questions/index/textes,
lignées/repères et snapshots. Comparer aussi le Journal (action, acteur FK, libellé
canonique, organisation, cible, description), les rôles et liens du perdant, les
responsabilités, les intentions et leur état. Utiliser des acteurs autorisés distincts,
dont un Superadmin pour les transitions du dernier Admin. Vérifier l’intégrité et les FK
par connexion neuve après fermeture de tous les pairs. Les seuls verrous invoqués sont
ceux effectivement observés sur le fichier SQLite.

## TEC-10 — Charge et disponibilité de référence

| Variante | Entrée et action | Attendu |
| --- | --- | --- |
| 10-N — Nominal | Trois séries 1/2/4 clients, clone neuf par palier, G-A/G-S/G-N étendus. Suivre CHG-REF-01 avec workers et instrumentation O03. | Aucun refus ni erreur inattendue. Rapprocher chaque succès, la dernière note, la seconde non notée, les effets uniques, la provenance, le Journal et les files. Beta isolée et inchangée. Intégrité et FK conformes. |
| 10-S — Stabilité additionnelle | Variante distincte si le produit décide une durée, une charge ou un volume de site. | Protocole et seuils arrêtés avant essai, résultats propres à cette variante. L’absence de décision laisse cette variante non planifiée. |

## TEC-12 — Arrêt, redémarrage et stabilité

| Variante sur clone dédié | Action avec le cycle livré MEP-063 | Attendu et preuves |
| --- | --- | --- |
| 12-A — Arrêt ordonné sous activité | Fermer les entrées, suspendre les départs, drainer les requêtes admises et passes, contrôler ports/tâches/PID/connexions, puis redémarrer le service. | Aucune instance résiduelle, ordre O02/O01 prouvé, commits admis et files conservés. HTTPS/Health, lecture/écriture relue et inventaire métier conformes. |
| 12-B — Arrêt brutal pendant transaction | Barrière avant commit d’une mutation identifiée, arrêt autorisé du seul processus désigné, réouverture contrôlée puis redémarrage. | Écritures durables antérieures présentes. Transaction interrompue avant commit entièrement annulée. Contrôler intégrité, FK, provenance, Journal et files. |
| 12-C — Arrêt pendant SMTP | Barrière sur une remise fictive, conserver trace du relais, arrêter selon le point prévu et reprendre sur le même clone sous contrôle opérateur. | `sending` et traitement `unknown` si issue incertaine. Preuves d’acceptation ou d’absence d’acceptation avant disposition O04. Aucun renvoi aveugle. |
| 12-D — Redémarrage hôte et supervision | Redémarrer le clone, vérifier double démarrage, horaire manqué, worker absent ou code non nul/BUSY et reprise observée. | Topologie unique, aucun orphelin ni rattrapage en rafale, échec visible et décision tracée. Purge suspendue si non autorisée. Mesurer interruption et retour avec O03. |

Pour chaque ligne, conserver le dernier succès, le premier échec, le dernier échec
et le premier succès des sondes. Relever l’instant d’injection, le retour HTTPS/Health,
puis la réussite des contrôles des données et des files. Appliquer les bornes de mesure
du [PV](pv.md#relevés-de-supervision-et-de-reprise). Les points d’arrêt précis et la procédure
d’arrêt brutal attendent la remise instrumentale.
