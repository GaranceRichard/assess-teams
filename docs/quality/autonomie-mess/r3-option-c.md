# R3 — Faisabilité de l’option C

**Avis au produit du 29 décembre 2026 — arrêter après l’étude.** L’attribution univoque
de tous les commits est **infaisable avec les moyens admis du cycle actuel**. Aucun point
autorisé ne couvre à la fois les connexions de l’API et celles des trois workers. Même
une trace complète des validations pourrait laisser plusieurs positions possibles pour O07.
L’ancien critère R3 restait donc bloqué. Le [contrat du 30 décembre](arbitrages.md)
retient les effets observables et la restauration effective. C n’est pas engagée.
Les estimations et conditions de réalisation ci-dessous restent celles de l’étude.

[Carte des écrivains et des preuves](r3-couverture.md) · [Backlog et coût résiduel](../../backlog/planning/mess-10-residuel.md)

## Mandat et méthode du 29 décembre 2026

Le responsable produit autorise uniquement la première tranche de C prévue par les
[arbitrages](arbitrages.md). Recette et Exploitation doivent établir sur pièces si chaque
commit concurrent peut être situé dans l’histoire de la copie O07. R3 concerne TEC-14 et
TEC-15 à chacune des trois répétitions de [MEP-072](../mep-072/pv.md), y compris la première.

Préparation documentaire sur `2131b6ba39e695a846f2a359fb6dde868c87c247`. Partir des
[limites du lot 1](lot-1-capture.md), suivre les écrivains depuis les tâches authentifiées,
puis opposer des historiques compatibles avec les mêmes pièces. Vérifier les protections,
le retrait, les coûts et les dépendances du backlog. Le risque principal est d’accepter un
faux classement ou de modifier la concurrence mesurée. Arrêt à toute frontière indispensable
inaccessible. Aucun prototype, essai, changement de package ou assouplissement des critères.

## Pourquoi le cycle authentifié ne suffit pas

Le [plan MEP-063](../../../scripts/distribution/cycle_plan.py) vérifie l’installation et
désigne le Python privé unique, les arguments `-I -S -B` et le [lanceur de la release](../../../scripts/operations/run_component.py).
L’[isolation Python](https://docs.python.org/3.13/using/cmdline.html) ignore les variables
`PYTHON*` et désactive ici le chargement automatique de `site` par `-S`. Le lanceur charge
les chemins prévus, sans option d’observation. Le [Planificateur](../../../scripts/distribution/cycle_scheduler.ps1)
contrôle notamment action unique, programme, arguments, répertoire et compte contre le plan.
Interposer un lanceur rendrait la tâche divergente. Changer ensemble plan et action sortirait
du cycle admis. Modifier la release compromettrait sa [vérification](lot-3/banc.md).

| Moyen examiné | Apport et cause d’arrêt |
| --- | --- |
| Clients, Logs, inspections fermées, O03 et traces de fichiers | Compatibles dans leurs usages approuvés. Ni les écritures physiques du journal DELETE ni les sondes n’identifient transaction, auteur, effets annulés et résultat final. Une lecture supplémentaire peut retarder un commit. |
| Pairs de B et enveloppe O07 du kit | Temporaires dans leurs propres processus. Utiles pour isoler une frontière ou borner la copie. Une barrière modifierait l’ordre étudié. Les 18 arbitrages de B ne donneraient toujours pas accès aux tâches réelles. |
| Observation Django et [trace SQL Python](https://docs.python.org/3.13/library/sqlite3.html#sqlite3.Connection.set_trace_callback) | Exigerait une installation dans chaque contexte dès l’ouverture. Une instruction tracée peut échouer. Risque de fuite des valeurs SQL et d’allongement du verrou. Une enveloppe des seuls commits explicites omet les écritures autonomes. |
| [Rappels natifs SQLite](https://www.sqlite.org/c3ref/commit_hook.html) | Propres à chaque connexion. Le rappel de commit peut encore provoquer un rollback et celui de rollback omet la fermeture implicite. Aucun accès natif admis dans le cycle. Injection, remplacement de bibliothèque ou nouveaux privilèges exclus. |
| Témoin écrit en base | Un historique couplé à la transaction changerait schéma, écritures, rétention et sauvegardes. Un fichier externe n’a pas cette atomicité. Aucun SQL de marquage, trigger, changement de journal ou d’architecture sous ce mandat. |

## Ce qu’il faudrait prouver par transaction

1. **Exhaustivité.** Rattacher à la campagne et à l’identité physique du fichier chaque tâche,
   PID et génération, fil, ouverture et fermeture de connexion, transaction externe et tentative.
   Rapprocher la liste indépendante des processus et les séquences locales continues avec compteurs
   de pertes, début, fin et vidage attestés. Un numéro manquant révèle une lacune. Une séquence
   continue seule n’exclut ni un processus oublié ni une fin de trace perdue.
2. **Provenance.** Joindre client, cycle, admission, méthode, acteur fictif, run, question et
   valeur à l’entrée serveur et son UUID, ou passe, job et tentative pour les workers. Une réponse
   perdue impose une correspondance unique indépendante du retour, par exemple une seule admission
   et une seule entrée compatibles dans un registre complet. Sinon, origine indécidable, même si
   l’état est connu. `not_dispatched` prouvé diffère d’un timeout. Aucun rejeu exploratoire.
3. **Ordre et issue.** Pour le [seul écrivain à la fois](https://www.sqlite.org/lang_transaction.html),
   un repère strictement ordonné après écriture réussie sous verrou et avant libération pourrait
   classer les transactions ensuite confirmées. Une tentative en DEFERRED peut échouer. Un retour
   peut être enregistré après celui du suivant si le premier processus est suspendu. En autocommit,
   l’écriture peut déjà être validée au retour de l’instruction. Il manque alors le repère interne.
   Borner le commit explicite entre son appel et son retour réussi, et l’implicite entre
   le début de l’écriture et sa fin effective confirmée. Conserver tous les ordres encore
   compatibles. Aucune priorité artificielle par PID.
4. **Effets.** Exiger les lignes touchées et leurs changements, y compris suppression, écriture
   identique, activité et intention attendues. Écarter les effets annulés aux
   [savepoints](https://docs.djangoproject.com/en/5.2/topics/db/transactions/) puis confirmer
   l’issue externe ou la fin effective de la transaction implicite. Un BUSY au commit peut laisser
   la transaction ouverte. Vérifier son dénouement. Un rollback confirmé reste au relevé des
   tentatives sans rang C-n. Un callback en échec après commit ne l’annule pas.
5. **Perte de trace.** Une panne entre validation SQLite et inscription externe du résultat laisse
   une issue inconnue. Bloquer même si le dernier score paraît plausible. Une impossibilité de
   garantir la détection de ce trou suffit à écarter la méthode.

## Règle de classement sur une capture vérifiée

Le [déclencheur 071](../../../scripts/recette_mep071/backup_handoff.py) encadre l’appel
[par pas de 128 pages](../../../backend/tools/sqlite_backup_checks.py). La
[sauvegarde en ligne](https://www.sqlite.org/backup.html) peut recommencer après une écriture
concurrente. Ni +60 s, ni une page copiée, ni le manifeste ne fixent l’instant de l’image.
Exiger succès, deux marqueurs cohérents, UUID, empreintes de base et manifeste, inventaire
et deux vérifications du lot fermé de part et d’autre du transfert. Copie absente ou refusée,
aucun classement sur ce point.

Conserver l’UTC et les valeurs brutes de l’horloge monotone. Vérifier la base commune aux processus, la résolution,
le décalage et la dérive avant et après. Pour des hôtes distincts exiger une conversion bornée.
Le [témoin v1.0.1](lot-1-capture.md) donne 15 ms entre repères monotones et 20 ms en UTC.
Ces écarts ne calibrent aucune horloge. Aucune précision interprocessus suffisante n’est
démontrée. Élargir chaque intervalle de son erreur maximale justifiée de chaque côté.
Sans borne, retirer la contrainte temporelle correspondante. Égalité et recouvrement ne tranchent rien.

- Soient L le début élargi de `copy_started` et H la fin élargie de `copy_finished`.
  Une validation dont la borne supérieure précède strictement L est incluse dans l’histoire.
  Si sa borne inférieure dépasse strictement H, elle est exclue.
- Pour chaque ordre admissible depuis l’état initial, retenir chaque coupure entre transactions
  entières compatible avec un même instant possible dans [L, H], les intervalles et les états
  observables. Comparer par identité les notes, relations, activités, Logs et files. Vérifier
  aussi la suite sur source drainée, A présent, B exclu de la copie, Beta et seconde question
  intacts. Rapprocher O08 avant nouvelles écritures, intégrité, FK et trois tâches suspendues.
  Distinguer une acceptation SMTP de l’état restauré de l’intention.
- Exiger le même rang et le même sort dans toutes les solutions pour chaque C-n. Pour un ordre
  fixé et des coupures après 8 ou 10, 1 à 8 sont inclus, 9 et 10 indécidables, les suivants
  exclus. Zéro solution exige investigation. Une incohérence ou un effet partiel avéré échoue.
  Consigner au [PV](../mep-072/pv.md) intervalles, rang, liens de preuve, sort de chaque effet
  sur source, copie et clone, ainsi que le rang de toute transaction qui le remplace.
  Si le dernier commit récupéré est borné en UTC entre a et b et l’incident connu à T,
  l’écart se situe entre T − b et T − a. Sinon le laisser inconnu. Un doute bloque le nominal.

### Contre-épreuves raisonnées, sans exécution

| Hypothèse | Conclusion |
| --- | --- |
| Exemple isolé, note initiale 5, deux validations à 9 puis 0 avant L, une à 10 après H. Ordre et issues prouvés, copie et clone à 0, source à 10. | 9 inclus puis écrasé par 0, 0 inclus et visible, 10 exclu. Le remplacement après H ne change pas le sort de 0 dans la copie. |
| Réservation en `sending` avant L, mise à jour finale après H et Log séparé. | Un job encore réservé dans la copie est compatible avec deux commits entiers. En revanche une équipe sans son activité exigée dans le même commit, sans suppression ultérieure, serait une anomalie. |
| Variante hors rotation nominale, copie à 9 après un premier 9. Second PUT du même 9 en recouvrement, Log du second postérieur à H. | Même projection avant et après la seconde validation. Si les autres témoins ne départagent pas ces coupures, inclusion du second et attribution de la dernière écriture indécidables, même avec son rang. |
| Deux PUT sur des runs distincts se recouvrent, tous deux validés avant les deux Logs puis la copie. | Inverser les deux validations préserve les mêmes états métier et l’ordre des Logs. Inclusion certaine, rang inconnu. R3 exige les deux. |
| Réponse et retour de commit perdus pour 9, puis 0 indépendant en variante isolée, copie à 0. | Rollback de 9 ou validation suivie d’écrasement restent compatibles avec ces observations. Si seule la réponse manque, une trace serveur complète et reliée peut trancher. Le timeout interdit néanmoins le succès nominal. |
| Annulation du seul bloc interne, ou rollback externe après écriture du Journal métier. | Dans le premier cas seuls les effets survivants peuvent être validés. Dans le second aucun ne doit subsister. Un Log HTTP ultérieur relève d’une autre transaction. |

## Conditions de réouverture et coût

**Ne pas engager la seconde tranche.** Recette et Exploitation devraient d’abord présenter
avec Distribution un point d’accès admis couvrant toutes les frontières manquantes, une preuve
de détection des pertes et de retrait, puis obtenir un **visa produit distinct** sur le moyen,
la charge et les tolérances. Toute modification du cycle imposerait un autre cadrage.
Les 2–3 j-p de faisabilité sont sortis du reste à faire, sans affirmation de temps consommé.
Sur les hypothèses initiales seulement, **9–15 j-p** resteraient à prévoir, dont 4–7 pour
la collecte et la corrélation et 5–8 pour contre-épreuves, comparaisons et revue. Hors attente,
nouvelle architecture, qualification et correction du produit. Réestimer si les prémisses changent.

Sur clone isolé seulement, conserver DELETE/FULL, DEFERRED, FK actives, attente 5 s,
verrouillage normal, isolation, reprises, ACL, TLS, séparation des comptes et runtime admis.
Limiter toute collecte future à des identifiants fictifs et effets autorisés hors base, sous
ACL existantes, sans SQL brut, secrets, cookies ni contenus SMTP. Borner taille, durée et
conservation avant essai. Saturation ou perte impose l’arrêt. Après arrêt sûr et R0, prouver
la fin des collecteurs, le retrait des traces temporaires et la concordance avant/après des
empreintes, tâches, comptes, droits, configuration et paramètres SQLite. Garder les seules
preuves expurgées autorisées. Isoler le clone si doute. Réversibilité et neutralité non démontrées.

### Tolérances proposées au produit, sans valeur contractuelle

Reprendre les [trois paires alternées du lot 1](lot-1.md#protocole-proposé-pour-vérifier-lincidence-sans-exécution-dans-ce-lot)
sur six clones comparables, séparées des neuf CHG et trois REP. Sans/avec, avec/sans,
sans/avec, deux Coachs, mêmes versions, charge, échéance, sondes et passes. Échauffement 60 s,
mesure 300 s, O07 à +60 s, appel 30 s, drainage 60 s. Aucun rang transféré entre passages.

- Zéro perte, ambiguïté, effet indu, défaut de protection, refus nominal, timeout ou BUSY
  non résolu. Aucune contention ou reprise supplémentaire, passe manquée ou chevauchée.
  Arrêter selon P0 et R0 sur écart et conserver les résultats interrompus à part.
- Proposition prudente par paire, dans les deux sens pour détecter aussi une charge allégée.
  Limiter la valeur absolue de l’écart relatif à 5 % pour les départs/s et la P50, à 10 %
  pour la P95 et le maximum par type et issue, ainsi que les durées de copie SQLite, d’O07
  au total et du drainage. Prendre la fenêtre sans observation pour référence. Publier aussi
  effectifs, écarts bruts, débit utile démontrable, attentes, CPU, mémoire, disque et dispersion.
- Ces seuils exploratoires distinguent cadence et tendance centrale des extrêmes plus variables.
  Aucune mesure ne les valide. Référence nulle, exiger zéro écart absolu. Mesure essentielle
  absente, bruit ou incertitude empêchant de trancher, ordre perturbé ou dépassement dans une
  paire bloquent la comparaison. Ne pas moyenner un refus. Trois paires ne prouvent pas la
  neutralité générale et ne définissent aucun SLA C11.

## Revue documentaire

Le cadrage a précédé la rédaction des conclusions. Carte, contre-exemples et backlog portent
l’étude sans préparation technique ni intervention sur banc. Le README public, les règles,
la charte, la DoD, la stratégie de tests, l’architecture, l’API et OpenAPI restent applicables
sans évolution. Préserver les décisions datées et les PV. Contrôles documentaires, pré-push
et CI du SHA publié. Aucun verdict de site, visa de réalisation ou clôture de MEP-071/072.
