# Lot 1 — Les 21 ordres MEP-040 face au kit 071

[Décision à prendre](lot-1.md) · [Preuves C-n](lot-1-capture.md) · [TEC-09](../mep-071/matrice.md) ·
[Conflits métier](../../operations/sqlite/critical-conflicts-matrix.md) · [PV](../mep-071/pv.md)

**Trois témoins partiels, dix-huit autres ordres sans démonstration du kit.** Aucun PV cible.
Le produit arbitrera l’option B ordre par ordre selon les preuves historiques disponibles et les
obligations de qualification sur cible. Les observations décrites ci-dessous restent des pistes.
La [qualification historique](../../operations/sqlite/critical-conflicts-validation.md) atteste 21 × 2
cas de développement et production à son SHA. Le [test actuel](../../../backend/tests/test_sqlite_critical_conflicts.py)
en énumère 23 par environnement avec `archive_score` et `score_archive`, hors des 21 demandés.
Les [20 paires](../../../scripts/recette_mep071/cases.py) et `commit_rollback` du
[pilote](../../../scripts/recette_mep071/scenarios.py) constituent ici le périmètre exact.

## Ce qu’attestent les marqueurs

Sur clone isolé, avant puis après fermeture des pairs, conserver `before.json`, `events.jsonl`,
`results.json` et `after.json` si produits. Identifier le fichier, le plan, les acteurs distincts,
la cible de chaque opération et le PID. Autres écrivains et workers suspendus. Les
[pairs](../../../scripts/recette_mep071/actions.py) emploient le client Django avec session et CSRF.
Aucune traversée HTTPS du frontal. `ready` précède le signal de départ. `result` apporte statut,
indicateur BUSY, corrélation éventuelle et empreinte de finalisation réussie. Ni le motif de chaque
400 ni la durée exacte de l’appel ne figurent dans ce résultat.

| Repère des tableaux | Observation [v1.0.1](../../../scripts/recette_mep071/boundaries.py) et réserve |
| --- | --- |
| L | `snapshot_read` après exécution du premier SQL non mutateur en bloc atomique mentionnant la table du run. Ni ID ni valeur ni garantie de lecture complète. Peut viser le périmètre de la vue avant relecture du service. |
| S | `source_read` suspend la copie après retour de la recherche HTTP de source dans `stale_copy`. La recherche du service est distincte. |
| E | `write_attempt` avant le premier UPDATE, INSERT ou DELETE reconnu hors Log HTTP, avec indicateur atomique. Ni table, ni succès, ni ligne touchée, ni instant de prise du verrou. |
| P | `before_commit` suspend le premier commit après E quand demandé. Des écritures sont attendues en amont, leur contenu reste à identifier. |
| C / R | `commit_attempt` puis `committed` au retour réussi, ou `rolled_back` au retour du rollback après E. P précède la tentative. Un refus avant E peut rester muet. Le drapeau d’écriture persiste dans le pair, sans ID de transaction ni suivi des savepoints. |
| V / I | Retour réussi de l’UPDATE neutre d’organisation pour versions / identités, puis relecture métier. Frontière recherchée, absente des événements actuels. Ne jamais assimiler `select_for_update` à un verrou de ligne SQLite. |
| B | Refus 500 BUSY attendu. Exiger détail, corrélation avec `sqlite`, code natif, opération, tentative 1 et `non_replayable`, puis contrôle de l’annulation. Un 500 seul ne suffit pas. |

Les flèches expriment des relations causales à vérifier. Les [canaux](../../../scripts/recette_mep071/peers.py)
sont lus séparément. L’ordre des lignes enregistrées par le parent peut différer des émissions.
Utiliser signaux, PID, UTC, monotone et résolution vérifiée. Une égalité ne tranche rien.
Les temps entourant le commit bornent son issue, sans dater la libération exacte du verrou.

### Séquences communes du pilote

- **BUSY** — premier E → P, puis départ du second → E → B avant libération du premier → C.
  Rechercher R du second et la cause sur son écriture. La séquence attend le résultat avant de libérer.
- **Attente** — premier E → P, second E, premier libéré vers C. Le second doit réussir son UPDATE
  de verrou puis relire avant son propre C ou R. Son E peut précéder une suspension du processus
  par l’ordonnanceur. Il ne prouve aucune durée d’attente. Le retour observé de C du premier peut
  même être enregistré après la prise du verrou suivant.
- **Série** — résultat du premier avant lancement du second. **Source** — S du copieur, suppression
  intégrale par l’autre pair, reprise du copieur. **Lecteur** — [injecteur](../../../scripts/recette_mep071/contention.py)
  en transaction de lecture confirmée, tenu jusqu’au résultat, puis libération.
- Les séquences désignent le mécanisme disponible. Dans les tableaux, C/R et V/I indiquent les
  faits à contrôler, y compris ceux que le pilote n’exige pas. **M** indique une démonstration
  manquante avec les moyens existants, **Lacune** un fait que leurs seules sorties ne tranchent pas.
  Les deux peuvent coexister. Sans preuve de l’ordre et des effets, la ligne reste bloquante.

## Trois témoins exercés dans les tests du kit

[Deux paires](../../../scripts/recette_mep071/test_bank_extras.py) ·
[Refus au commit](../../../scripts/recette_mep071/test_peers.py) · [Assertions](../../../scripts/recette_mep071/checks.py)

| Ordre | Lecture, écriture, verrou et issue attendue | Preuve disponible et effet à relire | Limite |
| --- | --- | --- | --- |
| `double_finalize` | Deux L du même run en cours avant tout E, puis écriture de complétion tenue, promotion concurrente B/R, C du premier. | BUSY 200/500 puis 200/200, représentations concordantes, auteur/date et une activité de même acteur. Relire les notes et la provenance initiale. | **Lacune**. Le second démarre à P, trop tard pour l’ordre demandé. |
| `double_copy` | Attente, V puis source et compteur relus dans chaque transaction, créations et C/C. | 201/201, deux brouillons successifs, compteur +2 et contenu comparé. Pour v1 seule, v2/v3 et prochain 4. | **Lacune**. Ni acquisition ni valeurs relues tracées. Contrôler attribution de chaque numéro, index, seule active et deux activités. |
| `commit_rollback` | Lecteur confirmé → E de copie → V, compteur, source, copie, questions et Journal → P → tentative de commit → B/R avant libération. | 500, P et R contrôlés, projections et files inchangées, intégrité. Source, run et compteur à comparer. | **Lacune**. Relever tentative effective, diagnostic, écritures achevées avant P, dont Journal, et absence de C de cette transaction. L’égalité finale seule admet une absence d’écriture. |

### Pourquoi les deux lectures sont décisives

La [vue](../../../backend/assessments/adapters/api/taking_views.py) ouvre la transaction et lit le run.
Le [service](../../../backend/assessments/application/taking.py) le [relit](../../../backend/assessments/application/taking_scope.py)
avec contrôle du périmètre, de l’affectation, du modèle et des notes selon la branche.
Un second lecteur peut encore voir l’état antérieur après l’UPDATE non validé du premier.
Deux lectures avant **commit** sont donc compatibles avec le résultat observé. L’exigence porte
sur deux snapshots avant **écriture**. Le [banc 040](../../../backend/tests/sqlite_critical_harness.py)
attend même `written` du premier avant de lancer le second. Il ne comble pas cet écart.

Pour une future preuve, suspendre chaque pair après lecture effective du même run en cours et
vérification de la complétude, avant son premier UPDATE. Exiger les deux acquittements avant
d’autoriser le premier, confirmer son écriture et son activité, laisser le second tenter la sienne,
contrôler BUSY et rollback avant de libérer le premier. Puis relire et répéter avec les deux acteurs.
Refuser une lecture absente, un autre run, un E prématuré et un simple 200 idempotent sans conflit.
Les [repères 040](../../../backend/tests/sqlite_critical_process.py) après note ou activité sont
réutilisables comme principe. Les délais réduits de certains tests historiques restent exclus.

## Dix-huit ordres du catalogue sans témoin correspondant dans les tests du kit

### Passations

| Ordre | Lecture, écriture, verrou et issue attendue | Effets durables exigés | Preuve manquante ou limite |
| --- | --- | --- | --- |
| `finalize_score` | BUSY, L puis complétion écrite tenue, L note avant son E concurrent, B/R, C complétion. | 200/500, notes initiales intactes, une activité et provenance unique. | M pour le chevauchement L/E/P. Lacune sur le run et l’état effectivement lus, l’UPDATE refusé et l’activité déjà écrite. |
| `score_finalize` | BUSY, L puis note 9 tenue, L de complétion, E concurrent B/R, C note, nouvelle finalisation C. | 204/500 puis 200, 9 et seconde note conservées, une complétion. | M pour les issues. Lacune sur l’écriture de 9 avant le conflit et l’état entre C et la finalisation explicite. |
| `stale_score` | Série, état en cours observé puis L, E et C de complétion, nouvelle L, note refusée avant UPDATE. | 200/400, aucune altération des notes, de l’auteur ou de la date. | M pour état initial dans `before` et ordre série. Aucun départ de lecture préalable du second imposé. Refus sans E invisible à R, motif et état relu à établir. |

### Versions

La [vue de copie](../../../backend/assessments/adapters/api/version_views.py) recherche d’abord la source.
Le [service](../../../backend/assessments/application/versioning.py) tente V, incrémente le compteur,
relit la source et sa famille, calcule l’index, écrit copie, questions et activité. La
[validation](../../../backend/assessments/adapters/api/lifecycle_views.py) et l’[édition](../../../backend/assessments/adapters/api/scope.py)
relisent le modèle après V. Pour chaque ligne en attente, **M** pour les résultats et l’inspection,
**Lacune** pour V et la relecture indiquée. Exiger la clé recherchée et la version effectivement obtenue.

| Ordre | Lecture, écriture, verrou et issue attendue | Effets durables exigés | Preuve spécifique à obtenir |
| --- | --- | --- | --- |
| `copy_finalize` | Attente, L et écriture de finalisation en premier, C puis V, relecture v1 et C copie. | 200/201, FK du run sur v1, notes et snapshots intacts, complétion et copie journalisées. | Relier la lecture du run à v1 et la relecture de la source au nouveau numéro. |
| `copy_validate` | Attente, V et lecture brouillon v2, archivage/validation C, V et relecture v2 puis copie C. | 200/201, v1 archivée, seule v2 active, v3 brouillon et trois activités. | Établir v2 validée à la relecture, indépendamment de la première lecture HTTP. |
| `validate_copy_archived` | Attente, V et validation v2 C, V puis relecture v1 archivée, copie C. | 200/201, v3 issue de v1, compteur global, v2 active, aucun historique écrasé. | Distinguer v1 de v2 par ID et contenu témoin, même si les noms coïncident. |
| `double_validate` | Attente, V et validation v2 C, second V et relecture non brouillon, R. | 200/400, un archivage, une validation, aucune transition supplémentaire. | Prouver la cause du 400 et l’absence d’activité du second. |
| `validate_edit` | Attente, V et validation C, V puis relecture immuable avant renommage, R. | 200/400, nom initial, active correcte, aucune activité de renommage. | Relier le refus à l’immutabilité et comparer le nom avec l’initial. |
| `copy_edit` | Attente, V et renommage C, V puis relecture du nouveau nom, copie C. | 200/201, deux activités, nom modifié sur les deux, questions, repères et lignées cohérents. | Vérifier une vraie différence avec l’initial. Comparer seulement deux noms finaux égaux est insuffisant. |
| `stale_copy` | Source, S → V et suppression C → reprise, E du copieur, recherche sans résultat, R. | 204/404, seule suppression journalisée, aucun numéro ou enfant ajouté. | M pour S et ordre. Lacune sur la relecture vide après UPDATE pouvant toucher zéro ligne et sur le motif du 404. |
| `writer_timeout` | BUSY, première copie sous V tenue à P, second E bloqué avant relecture, B/R, puis C. | 201/500, une copie, un numéro, une activité, aucun rejeu. | M pour le refus réel sur copie. Lacune sur instruction bloquée et durée de détention. `write_busy` seul ne vaut pas cette paire. |

### Dernier Admin

Deux Superadmins distincts autorisés, deux cibles avec adresses fictives distinctes et deux Admins actifs, trois pour la dernière ligne.
[Activation](../../../backend/identities/adapters/api/lifecycle_views.py), [PUT et DELETE](../../../backend/identities/adapters/api/admin_views.py)
et [membres](../../../backend/identities/adapters/api/organization_views.py) partagent le
[verrou I](../../../backend/identities/application/lifecycle.py). Toutes les lignes suivent **Attente**.
E puis I avant lecture des rôles, appartenances et Admins restants, modification et C du premier.
Le second tente E pendant P et doit relire sous I après le premier. **M** pour les effets,
**Lacune** pour I, les valeurs relues et la cause du refus. Pour tout R, vérifier identité,
rôle, activation, liens et responsabilités du perdant, zéro activité et intention du refus.

| Ordre | Écriture puis relecture sous I et issue | Effets durables exigés | Preuve spécifique à obtenir |
| --- | --- | --- | --- |
| `double_deactivate` | Désactivation C, dernier actif, seconde désactivation R. | 200/400, un actif, une désactivation et une intention. | Signal de réaffectation sur les seules responsabilités concernées. |
| `double_demote` | Passage Coach C, dernier Admin, second changement R. | 200/400, un Admin, un changement de rôle et une intention. | Premier actif devenu Coach, aucun signal de désactivation. |
| `deactivate_demote` | Désactivation C, dernier actif, rétrogradation R. | 200/400, un Admin actif, une activité et une intention. | Lier le signal au premier, exclure toute modification du second. |
| `detach_deactivate` | Retrait C, dernier membre Admin, désactivation R. | 200/400, un Admin membre actif, un retrait, aucun mail. | Vérifier l’identité détachée hors de la projection des membres. |
| `delete_demote` | DELETE logique C, dernier actif, rétrogradation R. | 204/400, compte inactif conservé, une activité et une intention. | Vérifier ID, lien, signal et absence de suppression physique. |
| `put_deactivate_demote` | PUT inactif C, dernier actif, rétrogradation R. | 200/400, un actif, une activité et une intention. | Vérifier identifiant et adresse conservés, signal conforme et cause du refus. |
| `compatible_admins` | Désactivation C, deux actifs relus, seconde désactivation C. | 200/200, un actif, deux activités, deux intentions distinctes. | Rattacher chaque acteur, cible, signal et intention à sa transaction. |

## Règle de clôture des fiches

Pour chaque ligne, confronter les [projections](../../../scripts/recette_mep071/snapshot.py) aux
[assertions 040](../../../backend/tests/sqlite_critical_assertions.py) et [Admin](../../../backend/tests/sqlite_critical_admins.py).
Comparer aussi révision, assignation, FK, index, textes et repères par empreinte, Journal par acteur,
organisation, cible et description, files et états SMTP séparés. Les identifiants de connexion et
adresses ne sont pas projetés. Prévoir lectures autorisées E2/E3 sur copie ou maintenir la réserve.
Une [intention](../../../backend/notifications/queue.py) et sa remise éventuelle après C sont distinctes.
Contrôler la sortie de chaque pair, la libération, puis intégrité et FK sur nouvelle connexion.
Un ordre absent reste bloquant. Un ordre observé contraire à l’attendu ne valide jamais le scénario.
