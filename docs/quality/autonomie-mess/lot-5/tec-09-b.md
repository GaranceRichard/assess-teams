# TEC-09 — Preuves de banc et visa de deux ordres du lot 5

[Ordres et oracles](ordres.md) · [Matrice 071](../../mep-071/matrice.md) · [Backlog](../../../backlog/planning/mess-10-residuel.md)

## Préparation du changement — option B du 29 décembre 2026

- Périmètre : Recette instrumente uniquement les pairs du kit 071 pour double_finalize et commit_rollback sur clones fictifs autorisés.
- Objectif : établir les deux lectures complètes avant écriture et identifier les effets présents dans la transaction avant son annulation.
- Effets attendus : ordonner par acquittements les faits corrélés et confronter chaque résultat aux projections indépendantes et aux oracles 040.
- Risques : confondre tentative et succès, déplacer la contention, exposer des données ou accepter un mauvais acteur et un rollback sans Journal.
- Vérification : tester le refus des traces incomplètes et des écarts durables puis les deux conflits Django sur fichier avec délais et protections de production.
- Fichier : `scripts/recette_mep071/actions.py`
- Fichier : `scripts/recette_mep071/bundle.py`
- Fichier : `scripts/recette_mep071/scenarios.py`
- Fichier : `scripts/recette_mep071/tec09.py`
- Fichier : `scripts/recette_mep071/tec09_boundaries.py`
- Fichier : `scripts/recette_mep071/tec09_effects.py`
- Fichier : `scripts/recette_mep071/test_tec09.py`

Le responsable produit autorise la réalisation de ces deux priorités et du socle nécessaire.
Les 6–9 h marginales et 18–27 h de socle complet sont les estimations initiales, sans
plafond prescrit. Aucun autre ordre B, aucun changement du candidat ni du contrat de recette.
Arrêter au premier repère manquant, à toute dérive de protection ou impossibilité de retrait.
Rouvrir en cas de changement de code, réglage, entrée ou environnement pertinent.

Le plan part des contrôles de l’observateur, du pilote, des oracles et du manifeste.
Les dépendances sont les pairs bornés, la session avec CSRF, les vues, la passation,
la copie de version, le Journal, SQLite et l’inspection du kit. Intégration sur clones
neufs, témoins historiques, contre-épreuves et contrôle hors checkout. Aucun parcours
navigateur ni changement du schéma ou de l’API. Le pré-push et la CI appliquent néanmoins
le plan conservateur des scripts de validation. Le visa produit et le PV cible restent distincts.

## Résultats soumis au visa du produit

Recette a soumis les observations du banc Windows du 29 décembre 2026 et leur réemploi
conditionnel. Les 21 oracles sont conservés, dont cinq ordres retenus sur cible.

### Conditions et témoins

Quatre poses neuves MEP-062, une par couple kit/ordre. Aucun lot O07 historique ouvert
en écriture. Reconstitution G0 à G3 commencé par les gestes du [lot 4](../lot-4/constitution.md),
sur remise `a18a011ea5e3a68544e2f950ec882d57c1e337e8`, 698 fichiers vérifiés contre
le manifeste `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4`.
CPython privé 3.13.17, SQLite 3.50.4, Django 5.2.19. Invitations fictives en mémoire
durant la constitution. Exécution hors checkout, sessions et CSRF réels dans les pairs
Django, permis de clone et fichiers distincts sous ACL. Autres écrivains suspendus.

Chaque pose candidate passe 08-A avant conflit. Sur deux ouvertures du même fichier,
DEFERRED, autocommit actif, ATOMIC_REQUESTS désactivé, CONN_MAX_AGE 0, sans health checks,
DELETE, synchronous 2, timeout 5 000 ms, FK actives, verrouillage normal, lectures sales
interdites. Avec le kit approuvé, création puis archivage de l’équipe 5, 201 puis 204,
deux activités, équipe inactive, files stables. La candidate reconfirme les réglages.
Le service HTTPS, les workers du site et leur identité restent à vérifier sur cible.

Témoins [v1.0.2](../../mep-071/validation-banc.md#autorisation-et-remise-v102) du SHA
`69903b934c0c8af1bc1f4cee7600a6763f336831` sur les deux autres poses, après contrôle
des réglages. Comparaison des effets avec les [oracles 040](ordres.md).
Le témoin de copie rend 500, avec annulation et projections inchangées. Il ne détaille
pas les lignes déjà écrites. La double finalisation donne 200/500 puis 200/200,
avec départ tardif du second et refus du pilote `FINALIZATION_PROVENANCE_CHANGED`.
L’empreinte de réponse entière varie entre Coach et Admin. Le test de régression
reproduit le refus avant correction. Pour ce seul ordre, vérifier séparément
`is_assignee` et `can_revise` selon l’identité, l’assignation et le modèle. Garder
les empreintes complètes et comparer aussi tout le corps hors de ces deux champs.

### Double finalisation

Les [sondes](../../../../scripts/recette_mep071/tec09_boundaries.py) observent le retour
de `locked_evaluation_run` puis les deux `exists` du service pour ce run, avec contrôle
des filtres et résultats. Le signal précède l’exécution de l’UPDATE ciblé.
Le [pilote](../../../../scripts/recette_mep071/tec09.py) ne libère aucun écrivain avant
les deux acquittements. Séquence observée en secondes monotones du même hôte, arrondies.

| Repère | Fait observé sur le run 1 d’Alpha, équipe 1 |
| --- | --- |
| 953837,227762 puis 953837,239997 | Coach 4 PID 25008 et Admin 2 PID 15556 voient chacun `in_progress`, questions présentes, aucune note absente. |
| 953837,240948 à 953837,248322 | Tentative puis retour de l’UPDATE du Coach, retour d’écriture de l’activité et relecture dans la transaction encore ouverte. |
| 953837,249490 à 953837,250387 | UPDATE de l’Admin sur le même run, BUSY natif 5 puis rollback terminé. |
| 953842,857444 à 953842,881009 | Refus 500 corrélé de l’Admin, ensuite tentative et succès du commit du Coach, puis 200. |
| PID 20020 puis 19588 | Répétitions explicites du Coach et de l’Admin après commit, toutes deux 200. Droits respectifs vrai/faux et faux/vrai. |

Les deux lectures indépendantes avant répétitions et la lecture finale retrouvent
l’état du gagnant, notes 5 et 7, auteur 4, date SQLite `2026-12-29 13:02:55.613135`.
Seuls les champs de complétion de ce run et une activité `evaluation_completed` 44
du Coach changent (32 → 33 entrées). Les autres projections, intentions et files
restent identiques. Aucune révision ou activité métier du perdant. Empreinte commune
des trois corps contrôlés `35a726d533b254892ce5b34e07cac8e185c4b1b99fb971674c9f94a4dcec0eb7`.

### Annulation au commit

Lecteur PID 12324 tenu à 953849,673480. Le pair Admin 2 PID 15096 retourne des
écritures de verrou d’organisation, du compteur, de la version, des questions et du Journal.
À 953849,683834, après consommation des résultats SQL, les
[contrôles](../../../../scripts/recette_mep071/tec09_effects.py) sur la même connexion
retrouvent la famille 1 passée de 3 à 4, le brouillon v3 ID 6 issu de v1 ID 1, les
questions 8 et 9 conformes en ordre, contenu, lignées et repères, et l’activité
`evaluation_version_created` 44 de l’Admin. Tentative de commit à 953849,684491,
BUSY 5 à 953855,284523 puis rollback terminé à 953855,285743. Le 500 à
953860,898287 précède la libération approuvée du lecteur à 953860,898838.

Après fermeture, égalité intégrale des projections et files. Compteur 3, aucune
version 6 ni question 8/9 ni activité 44, Journal de 32 entrées. Le run 1 reste en cours
sur v1 avec [5, null] et ses snapshots. Les deux ordres passent les invariants,
quick_check, integrity_check et zéro violation FK sur connexion neuve. Les six pairs
ont été joints avec code 0. Contre-lecture indépendante en mode ro, aucun fichier
de journal SQLite résiduel. Les deux 500 sont associés au diagnostic HTTP
`non_replayable`, tentative 1, même corrélation que la réponse. Aucun Log HTTP
persisté pour ces 500 sous contention. Les trois POST 200 corrélés sont présents.
Ces Logs distincts ne déterminent ni le verdict métier ni le rang du commit.

## Conservation et reproduction

La candidate instrumentale **1.1.0-rc1** est issue de
`29aad026a2f529b78989edf685c6139839ca6ed6`. Deux assemblages avec `bundle.py`
depuis ce SHA donnent le même ZIP. Le contrôle du manifeste et de ses 34 fichiers
passe après extraction. La v1.0.2 servait de témoin historique sur les deux autres poses.
Conservation privée sous `MEP-071/v1.1.0-rc1/<SHA instrumental>` dans le répertoire
de livraison. L’inventaire identifie 81 pièces, dont plans sans mots de passe,
empreintes de permis, états, événements, relevés des Logs et témoins sur poses séparées.
La resynchronisation avec le lot 8 a conservé les entrées du kit. Pour reproduire le
SHA préalablement testé, le fichier privé supplémentaire
`source-avant-resynchronisation.bundle` conserve les deux commits sur la base
`5bd785867c16901a580456bc0ed47d0167333d13`. Son empreinte SHA-256 est
`565d8041976e9b2cc4b91def4f675621607fe41f72e7f265f0ed1acc2a2fdfe0`.

| Pièce | SHA-256 |
| --- | --- |
| Inventaire | `8d95321b1b89947a5ca591e940561d4096b9b4945fa5bcf7812b39128988ed13` |
| ZIP | `84e14332f504a9617f16191b78ee159f5e339d93dc8c64ad199e339d7a84279b` |
| Manifeste | `f1bf01842da0bac2ffc5c161a98c0db382c2bd0e8c6e7841bbb7b7efd78227d4` |
| events.jsonl historique double_finalize | `62e8ca921b7c4191a07978828eb218fff32809100acfd8683663a97b9891b1a5` |
| events.jsonl historique commit_rollback | `63facdba9919dd2c0395c397b84b2a2f17edca9c1beecaf2e677d25361afd121` |
| events.jsonl candidat double_finalize | `062a5bc28326ef22512e4fc2636093da53f090eb0cad40c922b25ee63c14c8bb` |
| events.jsonl candidat commit_rollback | `a9b894959cb32d3495fa5b12d7f392afee0c4b1611fe03df5c3cdcf90290e3c5` |

Suivre le [guide](../../mep-071/guide-remise.md) et la
[procédure des deux ordres](../../mep-071/mode-operatoire.md#compléments-tec-09-sur-banc).
Le kit se retire à la sortie des processus. Sondes temporaires, aucune modification de
l’application, des droits, des transactions, du timeout ou du schéma. Conserver sous ACL,
interrompre sur écart, vérifier les PID et isoler le clone pour R0. Le suivi reconnaît les
appels ORM et le SQL de ces deux chemins, sans tracer tous les savepoints ou écrivains.
Les lectures et pauses influencent les durées. Les projections autorisées et les retours
natifs attestent l’annulation métier. Aucune égalité octet à octet du fichier, mesure
de latence, généralisation au site, à R3 ou aux 19 autres ordres.

## Visa produit du 30 décembre 2026

Le responsable produit approuve les preuves publiées à
[`6bec194`](https://github.com/GaranceRichard/assess-teams/commit/6bec194a3daa8eca41954c5cc713701b205150cb)
et autorise le réemploi des deux moyens et de leur socle dans le périmètre démontré :

- `double_finalize` : deux lectures complètes du même run avant écriture, refus BUSY
  du second avant commit du gagnant, puis deux répétitions 200 avec notes, provenance
  et activité unique préservées. Les droits sont contrôlés pour chaque acteur.
- `commit_rollback` : lecteur maintenu, copie, questions, compteur et Journal déjà écrits
  dans la transaction, refus BUSY au commit, puis annulation intégrale après fermeture.

Recette emploie la [remise définitive v1.1.0](../../mep-071/validation-banc.md#remise-définitive-v110)
sur poses fictives autorisées. Le réemploi exige le rapprochement du candidat exact, des
entrées et de l’environnement selon la [politique de qualification](../../validation-costs.md#preuves-et-resynchronisation).
Suspendre au premier écart de protection, d’ordre ou d’effet. Rouvrir le visa si une
entrée probante change. Les deux compléments et leur socle sortent du reste à faire.
Les seize autres compléments restent non engagés et exclus du périmètre MESS 1.0.

Les 21 oracles et tests sont conservés. Les cinq passages sur site suivent le
[périmètre MEP-071](../../mep-071/matrice.md), avec les PV, I01, I03, C11 et les
répétitions de référence applicables. L’option C reste hors du chemin de remise.
Les processus Django du banc ne couvrent ni le frontal HTTPS ni les workers du site.

## Revue de livraison

Préparation consignée avant les changements techniques, ajustement de la comparaison
Coach/Admin dans les fichiers annoncés suite au témoin. Revue du README, règles, charte,
DoD, stratégie de tests, architecture, API et OpenAPI sans impact public ni de contrat.
Le dossier, les deux guides, la matrice et le backlog portent les effets. Les 43 tests
Python du kit passent, dont la régression par rôle et les refus de lecture absente,
cible ou acteur erroné, note manquante, mauvaise phase, corrélation divergente, annulation
absente et effets partiels. Ruff et formatage conformes. Le pré-push et la CI restent
obligatoires. [Coûts individuels et hypothèses](ordres.md#reste-par-ordre-au-29-décembre-2026).
MEP-071 reste ouvert, date N/A, dans l’attente de la qualification sur cible.

Pour la remise 1.1.0, la préparation a été consignée dans le dossier MEP-071 avant
le changement de version. La revue couvre les mêmes documents de référence :
aucun impact sur le README public, l’API, les migrations, les protections ou les
parcours. La comparaison de l’archive avec la candidate vérifie les sources
d’exécution et la conservation de ses pièces, avec les résultats de la remise
consignés dans le bordereau privé. La resynchronisation sur `f2eb02b` réconcilie
le visa avec les cinq passages retenus sur site et préserve les réserves de ce périmètre.
