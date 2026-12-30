# MEP-071 — Mode opératoire autonome à finaliser avant recette

[Protocole et préconditions](protocole.md) · [Matrice](matrice.md) · [Instruments](instruments.md) ·
[PV](pv.md). Les commandes présentes ci-dessous renvoient à leurs guides propriétaires.
Les étapes signalées comme bloquées requièrent les commandes finales du lot MEP-071.
La version remise à l’exploitant doit fournir tout le nécessaire au déroulement.

## 1. Vérifier la remise et préparer un clone

1. Rassembler les pièces P0 et un dossier d’instruments vérifié. Identifier la version
   posée, le SHA complet qualifié, le schéma et les migrations, le manifeste, les
   empreintes du candidat, du runtime et des outils. Suivre le
   [lanceur vérifié du guide de pose](../../operations/installation-guide.md).
   Contrôler le Python privé admis, les ACL et la confiance TLS locale. Le banc
   n’accède qu’aux flux internes autorisés, y compris au relais de test.
2. Pour chaque ligne ou répétition, vérifier la filiation du clone autorisé, le
   chemin existant de SQLite et l’identité des tâches, des ports et des services
   avant fermeture ou injection. API et workers doivent désigner le même fichier
   local. Refuser toute ambiguïté d’identité, un partage SMB/NFS, un dossier
   synchronisé ou un clone partagé avec une autre recette.
3. Reprendre les [jeux G et les gestes FON](../technical-acceptance-protocol.md#g--jeux-fictifs-reproductibles)
   par les écrans et les interfaces autorisées. Constituer les données du scénario
   avant essai. Pour 10-N, quatre Coachs Alpha distincts, quatre équipes
   et quatre passations IN_PROGRESS indépendantes, version figée et notes [5, non noté].
   Préparer Beta, une invitation, une récupération et l’échéance réellement due.
   Pour la lecture Results, identifier un témoin de passation complétée accessible
   à chaque Coach, en dehors des quatre passations en cours de la boucle.
   Prévoir le créneau quotidien de 02:00 America/Toronto sur le banc sans
   déplacer l’horloge. Préparer G-N pour que les passes observées soient pertinentes.
4. Ouvrir le PV, relever l’état de référence avec des données expurgées et noter
   l’espace local disponible. Fixer avec l’exploitation le budget de sécurité
   pour données, journal SQLite, temporaires et traces à partir du volume isolé
   et des tailles réelles. Inclure le budget d’une sauvegarde seulement si un
   geste autorisé la prévoit. Une réserve non démontrée empêche le départ.

## 2. Utiliser les interfaces d’exploitation livrées

Suivre [O01–O04](../../operations/operations-lifecycle.md), avec [MEP-025](../../operations/installation-diagnostic.md#exécution)
et le [cycle MEP-063](../../operations/installation-cycle.md#exploiter-linstance).
Reprendre les variables de pose et le plan du clone selon les guides. Garder
les traces JSON et les codes de sortie. Si le cycle utilise une CA déjà approuvée
par le magasin, appliquer les options du guide.

```powershell
Invoke-AssessTool diagnose ($identity + $runtimeArgs)
Invoke-AssessCycle status --ca-file $ca
Invoke-AssessCycle start --runtime-admission $admission --ca-file $ca
Invoke-AssessCycle stop
Invoke-AssessCycle restart --runtime-admission $admission --ca-file $ca
```

La ligne `stop` ou `restart` s’exécute uniquement dans la phase correspondante.
Lancer les sondes selon l’état attendu du cycle et confirmer HTTPS, statiques,
migrations, `/api/health/` (200 avec `status=ok` et `database=ok`), lecture et
mutation témoin relue hors fenêtre nominale. Relever ports, tâches, instances
actives, prochain départ et dernier code. Le
[mode du cycle avec workers suspendus](../../operations/installation-cycle.md#exploiter-linstance)
sert uniquement lorsque le scénario validé le prévoit. Les files sont vérifiées
avant leur réactivation.

Depuis `backend`, avec le chemin absolu du Python du service, les wheels posés
et la configuration privée du clone selon MEP-031 et MEP-021, les commandes
suivantes existent. Ici `$python` désigne ce chemin autorisé et vérifié.

```powershell
& $python manage.py check --deploy --settings=config.settings_production
& $python manage.py showmigrations --plan --settings=config.settings_production
& $python manage.py send_pending_notifications --settings=config.settings_production
& $python manage.py send_password_reset_emails --settings=config.settings_production
& $python manage.py send_due_evaluation_notifications --settings=config.settings_production
```

En charge nominale, laisser l’ordonnanceur effectuer les passes. Les commandes
de remise manuelles servent aux variantes instrumentées après suspension
documentée de la tâche correspondante et confirmation de sa fin. Vérifier
le code, les compteurs et les états de remise, y compris `unknown`. Maintenir
la purge désactivée sauf décision applicable. Aucune commande de composition
du dépôt, aucun test pytest et aucun environnement de développement sur cible.

## 3. Figer la fiche des requêtes de charge

La fiche livrée fixe l’origine HTTPS, l’autorité de confiance, les IDs,
la version, la pagination et les paramètres réellement retenus, ainsi que les
attendus et les marqueurs de preuve. Les routes de référence à figer sont issues
des contrats [dashboard](../../architecture/dashboard-api.md),
[passation](../../architecture/evaluation-taking.md) et [résultats](../../architecture/results-api.md).

| Action | Requête et résultat prévu |
| --- | --- |
| Session, hors fenêtre | `GET /api/session/` initialise CSRF. `POST /api/session/login/` avec `username`, `password` et `X-CSRFToken`. Relire la session pour contrôler identité et rôle, utiliser le jeton en vigueur après connexion. |
| Lecture 1 | `GET /api/dashboard/` → 200. |
| Lecture 2 | `GET /api/evaluations/` → 200, passations autorisées. |
| Lecture 3 | `GET /api/evaluations/{run_id}/` → 200, run du Coach. |
| Lecture 4 | Requête Results de famille autorisée fixée dans la fiche, route proposée `GET /api/results/families/{family_id}/` → 200. Vérifier ce droit et les données témoins avant de figer la route. |
| Écriture | `PUT /api/evaluations/{run_id}/responses/{question_id}/` avec `{"score":0}`, puis 5, 10 et ainsi de suite → 204. `X-CSRFToken` et `Origin` conformes à la session. Première question uniquement. |

Les noms de compte, mots de passe et cookies sont remis en privé et restent hors
des preuves. Les témoins complémentaires, contrôles après timeout et relectures
d’invariants sont horodatés et comptés séparément du mix des clients. Les
collectes O03 sont identifiées comme telles.

## 4. Exercer et observer après livraison du lot

1. **TEC-08.** Lire les réglages effectifs et PRAGMA sur deux ouvertures Django
   du fichier exact via la commande d’inspection à livrer. Prendre le témoin
   nominal, puis sélectionner la variante de verrou avec le point confirmé, le
   signal de libération et le garde-fou du protocole. Exercer le refus au commit
   et les branches workers/SMTP. Collecter les diagnostics et états, libérer et
   joindre chaque pair. **Bloqué** sans inspecteur et injecteurs.
2. **TEC-09.** Pour les [cinq ordres retenus](matrice.md), charger l’état initial et les rôles indiqués.
   Déclencher les pairs selon la barrière prévue, consigner l’ordre effectif et
   comparer chaque invariant de la matrice après fermeture. **Bloqué** sans
   remise des barrières et du relevé de preuves.
3. **TEC-10.** Lancer et vérifier les observateurs O03, puis les clients authentifiés,
   sur un repère temporel commun. Observer début, chaque minute, fin et drainage,
   y compris Health, PID/tâches, CPU/mémoire, espace, files, échéance et erreurs.
   Appliquer les neuf exécutions de [CHG-REF-01](protocole.md#paramètres-de-référence).
   Arrêter la production à la fin mesurée et drainer suivant le protocole.
   **Bloqué** sans générateur et collecteur validés.
4. **TEC-12.** Relever l’activité admise, puis effectuer le cycle ordonné et les
   variantes sur clones distincts. Relever les instants, ports et codes et refaire
   les preuves d’API, d’état, de files et d’intégrité après redémarrage du service
   ou de l’hôte. Séparer la tenue du verrou, le drainage des clients (60 s pour
   CHG-REF-01) et la borne d’attente du contrôleur MEP-063 (O02).
   **Bloqué** pour les injections sans points d’arrêt et commandes livrés.
5. **Après fermeture des pairs.** Utiliser une nouvelle connexion d’inspection,
   en lecture seule, sur le fichier existant identifié. Relever
   `PRAGMA quick_check(1)` égal à `ok` et `PRAGMA foreign_key_check`
   sans ligne. Appliquer aussi `PRAGMA integrity_check` pour les inspections de
   rollback et de conflits reprises des preuves MEP-010/040. Fermer l’inspecteur,
   rapprocher les états du PV, puis appliquer R0 à chaque variante.

## 5. Arrêter, diagnostiquer et remettre en état

- Arrêter immédiatement la production et isoler le clone en cas de corruption,
  perte, effet partiel ou double, fuite, incohérence métier/de file, espace
  insuffisant ou injecteur bloqué. Lever la barrière ou libérer le verrou suivant
  son garde-fou. Fermer les connexions, arrêter et joindre les seuls pairs du
  clone, puis identifier PID/tâches et ports résiduels. Conserver les preuves.
- Après timeout de 30 s d’un appel, suspendre les actions susceptibles de
  masquer son effet. Établir si la mutation a été validée à partir de l’état
  et des traces avant toute autre action. Aucun rejeu automatique. Au terme
  des 60 s de drainage, arrêter la campagne et diagnostiquer, en gardant les
  effets indécidables explicites. Toute erreur inattendue invalide le nominal.
- Traiter SMTP selon O04. Acceptation attestée → clôture sans renvoi.
  Absence d’acceptation attestée → procédure dédiée. Issue indécidable →
  conserver l’incertitude. Documenter la décision opérateur et les pièces.
- Appliquer [R0](../technical-acceptance-protocol.md#r0--remise-en-état-et-refus).
  Rétablir les seuls réglages et tâches de la variante, contrôler l’état sûr et
  faire attester l’inventaire final. Garder le clone suspect isolé. Préserver
  les fichiers auxiliaires SQLite et les tables, puis utiliser uniquement un
  autre clone initial autorisé après diagnostic.


## Compléments TEC-09 sur banc

Utiliser la [remise approuvée 1.1.0](validation-banc.md#remise-définitive-v110).
Après P0 et 08-A, isoler chaque pose fictive, arrêter
les autres écrivains et vérifier le fichier commun, les ancres, la place et les deux ouvertures.
Employer le [guide](guide-remise.md), ses chemins relatifs privés et le Python admis.
Ne jamais injecter sur copie fermée. Vérifier les droits et IDs du plan avant le gel.

```powershell
Invoke-Recette071 inject @permitArgs @runtimeArgs --plan plan.json --case double_finalize --evidence double_finalize
# Sur une autre pose, avec son permis et son plan
Invoke-Recette071 inject @permitArgs @runtimeArgs --plan plan.json --case commit_rollback --evidence commit_rollback
```

1. Double finalisation. Exemple G3, Coach assigné puis Admin de son organisation, notes 5 et 7.
   Dans `events.jsonl`, exiger deux PID et deux `run_read` du même ID en cours avec notes
   présentes et aucune manquante avant le premier `write_attempt`. Le pilote libère le premier,
   attend les retours de l’UPDATE et du Journal, puis retient le commit. Le second doit rencontrer
   BUSY sur son UPDATE, annuler et rendre 500 avant le commit réussi et le 200 du premier.
   Comparer les deux `before-repeat-*.json` et l’état final. Chaque répétition rend 200.
   Vérifier séparément les droits `is_assignee` et `can_revise` de chaque réponse.
   Le reste du corps a la même empreinte, y compris auteur, date et notes.
2. Annulation. Exemple G2/G3, Admin, v1 validée et deux questions, run lié avec [5, null].
   Le lecteur reste tenu depuis `lock_held` jusqu’après le 500. Vérifier les retours SQL,
   puis dans `before_commit.state` le compteur avancé, le brouillon, ses questions avec
   lignées et repères, et l’activité attribuée. Exiger BUSY sur `commit_attempt`,
   `rolled_back`, diagnostic, refus et libération approuvée. Aucune différence durable.
3. Dans les deux cas conserver plan sous ACL, identité, cible, avant, événements, résultats et
   après. Rapprocher PID, acteur, ID, diagnostic natif HTTP non rejoué, tentative 1 et corrélation.
   Le Log HTTP séparé peut lui-même être bloqué. Contrôler les sorties jointes, intégrité, FK,
   invariants et files sur connexion neuve. Pauses et verrou bornés à 30 s. Au moindre écart,
   suspendre, vérifier le retrait des pairs et appliquer R0. Conserver toute trace incomplète
   comme telle. Les pauses et lectures supplémentaires modifient la durée de contention.
   Ces appels Django internes ne mesurent ni le frontal ni l’ordre d’une charge libre.
