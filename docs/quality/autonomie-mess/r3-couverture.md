# R3 — Couverture des transactions de la source O07

[Verdict et critères d’attribution](r3-option-c.md) · [CHG-REF-01](../../operations/operations-load-protocol.md) ·
[Protocole TEC-14/15](../mep-072/protocole.md)

**Aucun des quatre composants écrivains du cycle ne fournit une trace exhaustive.**
La carte identifie les chemins possibles sur le profil prescrit. Elle ne certifie ni les
processus effectivement présents sur un hôte, ni l’issue d’une transaction particulière.

## Périmètre vérifié dans les sources

Sur la base de l’[étude](r3-option-c.md), comparaison Git avec la [pose de banc](lot-6/banc.md)
`a18a011`. Les différences dans `backend`, `scripts/distribution` et `scripts/operations`
concernent la restauration, son outillage et ses tests. Les chemins de charge et de capture
ci-dessous sont inchangés. Le répertoire `scripts/recette_mep071` est identique à celui du
correctif `6646702`. Depuis la v1.0.1 étudiée (`e012f55`), seuls `bundle.py`, `contention.py`
et `test_password_recheck.py` y diffèrent. La [v1.0.2](../mep-071/validation-banc.md)
traite TEC-08. Ces comparaisons de sources ne réauthentifient aucune archive.

Les cinq tâches du [plan](../../../scripts/distribution/cycle_plan.py) se répartissent ainsi.

- Caddy sert le frontal et transmet les appels. Son [compte distinct](../../operations/installation-cycle.md)
  doit rester privé d’accès SQLite. Le client HTTPS et le relais SMTP ne valident rien sur la source.
- [Waitress](../../../scripts/operations/waitress_service.py) compte les requêtes admises pour
  l’arrêt. L’API utilise les connexions Django des différents fils de traitement. Chaque réouverture
  compte, même dans un même fil. Aucun identifiant de transaction dans le compteur d’admission.
- Le [lanceur](../../../scripts/operations/run_component.py) invoque les trois commandes sans
  mode continu, sur autorisation du cycle. Chaque lancement a ses propres connexions. Suivre
  séparément les deux remises à la minute et l’échéance quotidienne réellement due en début de
  mesure. Un dernier code de tâche ne recense ni les passes précédentes ni leurs transactions.

Le [réglage installé](../../../backend/config/installation_settings.py) dirige l’alias
`default` vers le fichier local commun. [Django](../../../backend/config/settings_base.py)
utilise `CONN_MAX_AGE=0`, `ATOMIC_REQUESTS=False` et l’autocommit. Le
[contrôle 071](../../../scripts/recette_mep071/inspect_db.py) vérifie deux ouvertures
de son propre processus. Il ne suit aucune connexion de service. Recenser les connexions dès avant A
et l’authentification des Coachs, jusqu’à B, drainage et fermeture effective des écrivains.
Séparer préparation, échauffement, mesure et sorties tardives. Purge, administration libre,
maintenance, migrations, autres charges et pairs de conflit doivent rester absents. Tout
accès en écriture imprévu ou impossible à exclure invalide l’exhaustivité.

## API et écritures transverses

| Chemin | Unité de validation et effets attendus | Limite des pièces |
| --- | --- | --- |
| [Connexion](../../../backend/identities/adapters/api/session_views.py) hors mesure | [Limitation](../../../backend/identities/application/login_limits.py) atomique avec mise à jour de garde, nettoyage et compteurs. Puis connexion Django, dernière connexion, création ou rotation et sauvegarde de session selon cas, Log distinct. | Une authentification peut produire plusieurs écritures. Fixer les effets acquis au départ et couvrir tout chevauchement. Ne recueillir aucune clé de session. |
| [Quatre GET et PUT](../../../scripts/recette_mep071/workload.py) | Tableau de bord, liste, détail et résultats sont des lectures métier. Chaque requête applicative, refus compris, peut écrire un Log. Vérifier séparément toute modification de session. | Compter uniquement les PUT omet des écrivains à chaque cycle. |
| [EvaluationScoreView.put](../../../backend/assessments/adapters/api/taking_views.py) | Le bloc atomique de la vue englobe celui de [save_evaluation_score](../../../backend/assessments/application/taking.py). Mise à jour de la question en place, sans activité ni intention par note. Seule la sortie externe réussie valide le score. | Une sortie du point de sauvegarde interne, un 204 ou la dernière note ne donne aucun rang global. |
| [Journal HTTP](../../../backend/journals/middleware.py) | UUID serveur, traitement puis [insertion atomique](../../../backend/journals/services.py) du Log. Nouvelle insertion possible après annulation si l’organisation disparaît. Échec de journalisation intercepté. | Le Log peut suivre la copie alors que la note y figure. Son ID ordonne au mieux des insertions de Logs. Un Log interne à une transaction métier en dépend, contrairement au Log HTTP. |
| [Jalons G-R](lot-4/constitution.md) | Pour le témoin par [création d’équipe](../../../backend/teams/adapters/api/views.py), garde, équipe et activité sous le même bloc, Log HTTP séparé. Identifier A antérieur et B après contrôle du lot. | Deux bornes stables, sans rang des opérations intermédiaires. Toute autre procédure de création exige sa propre carte. |

## Commandes et effets externes

| Tâche et service | Frontières sur la source | Ce qui pourrait manquer |
| --- | --- | --- |
| [due](../../../backend/assessments/management/commands/send_due_evaluation_notifications.py) → [échéances](../../../backend/assessments/application/schedule_notifications.py) | Une transaction rejouable par planification. UPDATE de garde à valeur égale, relecture, [passation attendue](../../../backend/assessments/application/expected_evaluations.py) imbriquée, [intentions](../../../backend/notifications/queue.py) et prochaine date selon éligibilité. Sans destinataire, Log possible sans avance. | Le compteur des planifications notifiées ignore des écritures. Un retour faux peut laisser une passation ou un Log validé. [En production](../../../backend/config/settings_production.py), remise sur commit désactivée. |
| [notifications](../../../backend/notifications/management/commands/send_pending_notifications.py) → [remise générale](../../../backend/notifications/delivery.py) | Récupération éventuelle des abandons en `unknown`, réservation conditionnelle en `sending` avec tentative, puis soumission éventuelle hors transaction. UPDATE final ou restitution de l’état antérieur, puis Log selon branche. | Les UPDATE autonomes peuvent se valider sans appel Django à `commit()`. Une réservation puis restitution peut redevenir invisible. Distinguer zéro ligne touchée et retour à la valeur initiale. |
| [password-resets](../../../backend/identities/management/commands/send_password_reset_emails.py) → [récupération](../../../backend/identities/application/password_delivery.py) | Abandons traités séparément. Réservation atomique rejouable, garde et relecture, suppression, échec ou `sending`. Si envoi, SMTP hors verrou, Log puis changement d’état ou suppression après succès. | La copie peut contenir le Log avant suppression du job. Un décompte final ne situe ni la réservation ni la suppression. |

Joindre passe, job, tentative et acceptation du relais séparément. Une intention restaurée
peut déjà avoir été soumise. Aucun renvoi pour établir une preuve. Une passe vide peut se
limiter à des lectures. Vérifier aussi les tentatives abandonnées avant acquisition.

## Ce que couvrent réellement les observateurs

- [O03](../../../scripts/recette_mep071/observe.py) échantillonne tâches, processus, santé et
  files. La route health est exclue du Log HTTP. Les inspections en lecture seule peuvent
  retenir un verrou de lecture. [O07](../../../backend/tools/sqlite_backup_checks.py) lit la
  source en `mode=ro` et écrit dans une destination neuve. Vérifications sur copie isolée et
  O08 sur autre fichier ne font pas partie des C-n de la source.
- [Ouverture](../../../backend/config/sqlite_backend/base.py) avec reprises BUSY avant remise de
  la connexion. Les [reprises métier](../../../backend/config/sqlite_contention.py) sont réservées
  aux opérations annotées, trois tentatives au plus, pauses 50/100 ms, budget de reprise de 6 s.
  Séparer chaque rollback puis la tentative suivante. Le témoin `on_commit` local protège du
  rejeu après validation. Aucun reçu durable par appel ou par connexion n’en résulte.
- Le [pair 071](../../../scripts/recette_mep071/actions.py) entoure une connexion pendant
  `perform`. Les [marqueurs](../../../scripts/recette_mep071/boundaries.py) détectent une
  première tentative UPDATE/INSERT/DELETE avant exécution, hors Log, puis certains appels
  et retours de commit ou de rollback. Le drapeau reste armé après cette écriture. Pas de
  découpage complet par transaction, de suivi des savepoints, de preuve de possession
  du verrou à la tentative, ni de couverture des validations implicites. Les pauses imposent
  un ordre sur ces pairs. Aucun de ces marqueurs ne se propage à Waitress ou aux commandes.
