# Publication optimiste

Chaque tentative associe le SHA de la branche dédiée au SHA distant de `main`. Le vrai hook Git compare
cette paire à l'annonce de la destination, exécute sa garde et son plan hors verrou commun, puis
demande une autorisation au processus de publication par un canal nommé propre à la tentative.
L'absence de feu vert bloque le hook. Les mécanismes existants de preuve et de sélection restent la
référence. Le canal est retiré de l'environnement avant l'exécution du plan.

Le processus de publication vérifie la base distante après le gate, puis la relit sous le verrou
commun avant d'autoriser le hook. Il revérifie la branche, le SHA, la propreté du chantier et
l'état non divergent du principal. Git refuse toute mise à jour non fast-forward ou concurrente
avec l'ancienne référence annoncée. Une base remplacée impose une nouvelle tentative hors verrou.
Le fetch préparatoire fixe `FETCH_HEAD` dans le worktree. La phase finale met à jour `origin/main`.
Le verrou commun est libéré après le fast-forward sûr et avant l'attente de la CI.

Le journal local de tentative est écrit dans les métadonnées Git du worktree juste avant l'autorisation.
Après une interruption ou une réponse Git perdue, relancer `npm run publish` depuis la même branche.
Si le distant contient le SHA enregistré, le script rattrape le principal et attend la CI de ce SHA.
Il conserve le journal tant que la livraison reste incomplète. Il signale un Git précédent encore en
cours et le contrôle de reprise de validation s'applique au fichier `running.lock`.

Les anciens worktrees gardent le même verrou OS commun et le hook sans canal exécute son gate habituel.
Une ancienne publication qui détient le verrou peut encore retarder l'intégration finale, tandis que
les validations des nouveaux éditeurs continuent hors verrou. Le changement prend effet pour chaque
chantier avec sa resynchronisation normale. Le verrou reste local au dépôt Git partagé.

Les journaux `validationMs`, `lockWaitMs` et `lockHeldMs` séparent le temps du plan, l'attente du verrou
et sa détention. Les vérifications réseau hors du verrou sont distinctes de ces durées.

## Préparation du changement — publication optimiste

- Périmètre : déplacer la validation native de publication hors du verrou commun et conserver le circuit direct, la politique des preuves et la CI du commit exact.
- Objectif : permettre au chantier déjà validé de publier pendant la validation d'un autre worktree.
- Effets attendus : figer la plage, demander admission après le pré-push et garder le verrou commun durant la seule intégration et le fast-forward sûr du principal.
- Risques : ref annoncée devenue obsolète, modification du candidat, concurrence avec un ancien éditeur, reprise ambiguë après perte d'accusé de réception, verrous orphelins.
- Vérification : utiliser un remote Git jetable et des barrières entre processus, contrôler refus et reprise, chronométrer validation, attente et détention avant et après, puis appliquer le gate exhaustif au changement transverse.
- Plan de validation : tester d'abord le hook, la validation et les preuves locales, puis les interactions avec Git natif, le remote jetable et le checkout principal. Le changement est transverse pour les gates de livraison, qui gardent leur plan exhaustif. Aucun parcours produit ne change et aucun E2E applicatif distinct n'est requis pour le diagnostic local.
- Fichier : `scripts/publish.ps1`
- Fichier : `scripts/publish-git.ps1`
- Fichier : `scripts/quality/publish-hook.mjs`
- Fichier : `.githooks/pre-push`
- Fichier : `scripts/quality/selective.mjs`
- Fichier : `scripts/quality/validate.mjs`
- Fichier : `scripts/quality/main-protection.mjs`
- Fichier : `scripts/quality/wait-ci.mjs`
- Fichier : `scripts/quality/tests/validation-publish.test.mjs`
- Fichier : `scripts/quality/tests/publication-fixture.mjs`
- Fichier : `scripts/quality/tests/publication-concurrency.test.mjs`
- Fichier : `scripts/quality.ps1`
- Fichier : `scripts/quality/tests/scopes.tests.ps1`

## Préparation du changement — lecture du diff sous Windows sans console

- Périmètre : préserver le décodage du diff de préparation dans le processus Git sans console.
- Objectif : accepter les sections conformes dont les libellés accentués proviennent du diff Git.
- Effets attendus : lire le diff UTF-8 sur la même base de publication et conserver le verdict des vrais refus.
- Risques : erreur Git ou fichier temporaire laissé après le contrôle documentaire.
- Vérification : rejouer les traces indexée et commitée, le contrôle de CI sur HEAD détachée et le pré-push natif.
- Fichier : `scripts/quality/documentation-policy.ps1`

## Revue documentaire

La préparation a précédé les changements techniques. Ce document porte le contrat du script,
le comportement du hook et la reprise. La règle des agents, la matrice d'impact et la page CI
renvoient au même circuit. Le README produit conserve son périmètre. Les décisions historiques
de publication directe et les preuves CI antérieures restent documentées à leur emplacement.

Le banc de test utilise un remote Git jetable, deux worktrees et une barrière dans le hook natif.
Il vérifie la publication effective du chantier court avant la sortie du hook long, la
resynchronisation après mouvement de main, la compatibilité de transition et le refus Git après
un push concurrent externe. La reprise couvre aussi la disparition du processus avant admission,
l'interruption après écriture distante et la protection d'un principal modifié pendant le gate.

## Mesure sur le banc Windows du 4 décembre 2026

| Mesure | Ancien éditeur | Éditeur optimiste |
| --- | ---: | ---: |
| Validation synthétique du chantier long | 8 039 ms | 8 011 ms |
| Attente du court avant de pouvoir retenter ou acquérir le verrou | 8 692 ms | 2 ms |
| Détention pour la publication du long | 10 115 ms | 1 071 ms |
| Détention pour la publication du court | 1 898 ms | 1 200 ms |

Le court a terminé son premier appel en 3 939 ms, alors que la barrière du hook long était
fermée. L'ancien script refusait immédiatement cet appel et le court a dû retenter après
la fin de la publication du long. La détention du verrou pour le chantier long a diminué
d'environ 89 % dans ce scénario. Les durées sont des mesures du banc local synthétique.


## Préparation du changement — longueur du canal Unix

- Périmètre : construire un chemin de socket court pour le canal d'admission des publications sous Unix.
- Objectif : corriger l'échec du gate Linux observé sur le SHA publié 8c5401b.
- Effets attendus : le hook et l'éditeur communiquent quand le dossier temporaire a un chemin long.
- Risques : divergence d'adresse entre PowerShell et Node, perte de l'isolation du canal entre utilisateurs.
- Vérification : reproduire avec un TMPDIR long, rejouer les fixtures Git natives sur les plateformes disponibles et livrer avec le pré-push et la CI indépendants.
- Plan de validation : couvrir la création et l'usage du canal, le push, la concurrence et la reprise dans les fixtures Git. Le gate du dépôt classe les scripts de validation en transverse. Aucun parcours produit supplémentaire ne relève du diagnostic ciblé.
- Fichier : `scripts/publish.ps1`
- Fichier : `scripts/quality/publish-hook.mjs`
- Fichier : `scripts/quality/tests/publication-fixture.mjs`
- Fichier : `scripts/quality/tests/validation-publish.test.mjs`

## Vérification du canal Unix

La CI Linux du premier push a reproduit une limite de longueur de socket lorsque le chemin du
dossier temporaire du gate est long. L'éditeur Unix utilise une adresse absolue courte et réserve
le canal à l'utilisateur courant. Le test de régression lance le vrai hook et vérifie le SHA du
remote Git jetable avec un dossier temporaire de plus de 108 caractères.

Le test a échoué avant correction dans un conteneur Linux hors réseau et a réussi après correction.
La suite ciblée Linux a validé les onze scénarios applicables avec un dossier temporaire profond.
La mesure du push initial vers GitHub a relevé 4 080,744 s de validation, 2 ms d'attente et 3 608 ms
de détention du verrou, fast-forward local inclus. Son échec CI Linux reste visible dans
[le premier run de publication](https://github.com/GaranceRichard/assess-teams/actions/runs/47579222701).
