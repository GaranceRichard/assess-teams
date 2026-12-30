# MEP-031 — Sauvegarde, restauration et retour arrière

Pour les essais sur REF-WIN-01, les axes D et paramètres C11 sont des entrées techniques définies par
le projet, sans signatures externes. Les opérations sur le site réel gardent leurs habilitations et les
politiques de données réellement nécessaires ; [cadre courant](../operations/installation-prerequisites.md).


[Index](technical-acceptance.md) · [P0, jeux G, R0 et PV](technical-acceptance-protocol.md).
La sauvegarde utilise le [contrat et l'outil MEP-064 publiés](../operations/sqlite-backup.md). La reprise dépend des outils MEP-027/065
et le retour après upgrade dépend de MEP-026. Vérifier leur disponibilité sur le candidat.
Ni copie brute d'une base ouverte, ni ancien code lancé sur schéma nouveau ne constitue une solution livrée.

## Portée MESS 1.0

Les [arbitrages R3 et R10](autonomie-mess/arbitrages.md) s’appliquent à toutes les fiches.
Les trois répétitions REP-REF-01 relèvent de la recette du site. Le projet vérifie
[l’autonomie de la remise](autonomie-mess/criteres-sortie.md) sur banc autorisé.
Pour R3, vérifier l’intégrité du lot, la cohérence transactionnelle des données observables
et la restauration effective du point. Séparer effets démontrés et écritures indécidables.
Aucun ordre global ni classement exhaustif par commit requis. Une perte inexpliquée ou un effet
partiel échoue. Sans preuve des invariants, bloquer. L’écart au dernier jalon retrouvé
ne mesure ni la perte exacte ni le respect d’un objectif de site à lui seul.

## TEC-14

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-14 — Produire une sauvegarde cohérente avec écritures actives et contenu/provenance contrôlables. |
| Références | [O07 et REP-REF-01](../operations/operations-continuity.md), [outil MEP-064](../operations/sqlite-backup.md#exécuter-o07), [contraintes MEP-039](../operations/sqlite/README.md). |
| Préconditions | P0 ; outil/méthode MEP-064 livré et vérifié, chemins/ACL D06/D07, politique et responsables C11 ; exploitant backup et propriétaire données ; G-R sur instance isolée, destination séparée autorisée, espace mesuré. |
| Données | G-R : jalons métiers avant/pendant/après sauvegarde ; relevé des appels et effets observables, schéma, fichiers nécessaires, empreintes du package et références protégées de configuration. Pas de secret dans manifeste public. |
| Procédure | Exécuter O07 via create puis verify MEP-064, avec empreinte antérieure du manifeste et inventaire privé. Sur trois clones nominaux REP-REF-01, lancer au palier deux clients, 60 s après début de la mesure ; figer version/configuration/migrations et fichiers externes. Relever jalons, appels et effets vérifiables, fermer et vérifier le lot sur copie isolée puis transmettre à TEC-15 pour qualification de restauration. Tester séparément destination refusée, espace insuffisant et interruption. |
| Injection | ACL de destination non autorisée, capacité insuffisante mesurée et arrêt du processus de backup ; mécanisme OS, état intermédiaire et conditions d'arrêt approuvés avant essai. Ne pas saturer un disque partagé. |
| Attendu | Artefact complet et identifiable par version/schéma/empreinte, point cohérent sans mutation partielle ni perte de provenance ; API/workers d'origine restent intacts. Fichiers/configuration nécessaires récupérables depuis stockage protégé selon méthode. |
| Seuil | Intégrité SQLite et FK satisfaites selon MEP-064 ; lot fermé et vérifié, invariants et inventaire exacts, aucun commit partiel. Durée monotone de l'appel backup à la fermeture de copie ; contrôles et transfert chronométrés séparément. Aucune fréquence ni durée maximale MESS implicite. |
| Refus | Code non nul/diagnostic prévu par MEP-064 pour destination/écriture/interruption ; artefact incomplet explicitement non qualifié, jamais référencé comme restaurable. Aucune modification/écrasement des données d'origine, secret exposé ou faux reçu de succès. Codes finaux à confirmer avec l'outil réel. |
| Preuves | Commande/version/codes, jalons et point de backup, manifeste/empreintes et contrôles d'intégrité, ACL sans contenu secret, mesures et références de restauration ; inventaire des fichiers attendus/manquants. |
| Remise en état | R0 ; libérer la ressource simulée, isoler artefact incomplet, conserver preuve d'échec ; vérifier état source, espace et ordonnanceur sans écraser une sauvegarde valide. |
| Consommateur / verdict | MEP-072 — **Non exécuté**. |

## TEC-15

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-15 — Restaurer le bon point avec intégrité et provenance, et refuser une sauvegarde invalide avant écrasement. |
| Références | [Commandes et refus MEP-027](../operations/sqlite-restore.md), [C11 RPO/RTO](../operations/installation-prerequisites.md#objectifs-dexploitation--c11), [MEP-003](../architecture/sqlite-transactions.md). |
| Préconditions | P0 ; lot TEC-14 fermé et vérifié par MEP-064, qualification de restauration attendue de TEC-15 ; outils MEP-027 et MEP-063 disponibles. Destination isolée, distincte de la source et des autres PV, avec témoins et autorité explicitement désignée. |
| Données | G-R selon REP-REF-01 : jalon A avant capture, B après et observations concurrentes pendant la copie. Variantes : empreinte altérée, fichier absent, schéma incompatible, point non autorisé ou destination non inscriptible. |
| Procédure | Suivre [O08 et REP-REF-01](../operations/operations-continuity.md) sur les trois lots nominaux TEC-14. Relever incident et décision explicite, préserver l'état de destination arrêtée O02 et restaurer dans un chemin neuf avec MEP-027. Contrôler intégrité/FK/migrations, comparer A/B et effets internes et externes observables puis O01 avec `--services-only`. Rapprocher les remises du relais avant tout redémarrage des tâches. Rejouer chaque refus sur destination témoin distincte. |
| Injection | Indisponibilité de l'instance de recette puis altération/incomplétude/incompatibilité sur copies jetables de sauvegarde ; ne jamais corrompre l'original ni les données d'une autre recette. |
| Attendu | A et les mutations retrouvées sont cohérents avec leur Journal et intention applicables. Chaque absence établie est listée et autorisée explicitement pour le clone. Mesurer la reprise entre incident et contrôles de service/données réussis, puis l'écart UTC incident − dernier jalon retrouvé ; conserver précision et intervalle de capture. Aucun renvoi SMTP incertain. |
| Seuil | Sur référence : point de restauration choisi, jalons et durée mesurés selon MEP-022 ; quick_check(1)=ok, FK sans ligne et état exact au point. RPO/RTO contractuels réels seulement s’ils ont été effectivement décidés, sans garantie par défaut. |
| Refus | Échec si altération, incomplet, schéma incompatible, point non autorisé ou destination non inscriptible ne sont pas refusés avec diagnostic et code non nul avant substitution. Perte non autorisée, incohérence, écrasement témoin ou démarrage partiel = Échoué. Un objectif de site applicable qui est dépassé reste un échec. |
| Preuves | Provenance/empreintes, commandes/codes, comparaison témoin avant/après refus, schéma/intégrité, jalons perdus/récupérés, mesures brutes avec bornes, vérification des services et files, décision d'acceptation. |
| Remise en état | R0 ; garder source et sauvegarde qualifiée intactes ; arrêter/isoler destination invalide, puis recréer le clone autorisé. Vérifier SMTP avant toute remise après restauration. |
| Consommateur / verdict | MEP-072 — **Non exécuté**. |

## TEC-16

**F3 reporté, non exécuté** à graphe identique. La contre-épreuve ancien code / nouveau
schéma devient obligatoire avant livraison de la première évolution réelle du schéma.
Maintenir le nominal, F1/F2/F4/F5 et les gardes de compatibilité, dont TEC-15 F3.

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-16 — Revenir à un couple code/schéma/données cohérent après upgrade sans perte acceptée implicitement. |
| Références | [O06](../operations/operations-lifecycle.md#o06--maintenance), [O08 et REP-REF-01](../operations/operations-continuity.md), [MEP-026](../backlog/source/mess/f14.md), [MEP-065/027/064](../backlog/source/mess/f15.md). |
| Préconditions | P0 ; outils MEP-026/065 livrés, TEC-14/15 vérifiés ; deux versions réellement compatibles selon matrice approuvée et sauvegarde pré-upgrade ; exploitant et autorité rollback nommés. Un seul candidat disponible = variante Bloquée. |
| Données | G-R avant upgrade, jalon après upgrade, package précédent et nouveau avec empreintes ; configuration privée courante, version des migrations et files. Traitement des données post-upgrade explicitement approuvé avant essai. |
| Procédure | 1. Vérifier intégrité/compatibilité/package et sauvegarde ; relever point initial. 2. Exécuter mise à jour MEP-026 réelle puis vérifier persistance/configuration/services et produire jalon post-upgrade. 3. Déclencher incident convenu et décision de retour, relever le déclenchement suivant REP-REF-01 et la fin après les contrôles de service et de données. 4. Exécuter MEP-065 pour restaurer le couple approuvé ; vérifier notes/snapshots/auteurs/Journal/files et données conservées/perdues. 5. Rejouer avec package altéré, backup manquant et, lorsque F3 s’applique, ancien code sur schéma incompatible pour vérifier refus avant effet. |
| Injection | Échec de migration ou service post-upgrade selon le mécanisme livré et approuvé, sur clone isolé ; pour F3 applicable, paire code/schéma volontairement incompatible comme témoin, jamais démarrée manuellement pour contourner l'outil. |
| Attendu | Upgrade contrôlé puis retour reproductible au couple sauvegardé ; configuration/données gérées par contrat et provenance conservée. Toute conséquence sur jalon post-upgrade explicitée, autorisée et mesurée ; aucun secret révoqué restauré. |
| Seuil | Appliquer REP-REF-01 au cas upgrade/retour : trois répétitions nominales indépendantes, jalon U après upgrade, inventaire exact des absences explicitement autorisées, durée de reprise et écart temporel observés. Couple approuvé, empreintes et intégrité exacts ; aucune perte réelle autorisée par le test. |
| Refus | Package/backup invalide ou couple incompatible : diagnostic non nul avant effet interdit ; témoins inchangés. Ancien code sur nouveau schéma, perte ou incohérence non autorisée, renvoi SMTP aveugle ou commande ad hoc = échec. Appliquer un objectif chiffré seulement s'il fait partie des exigences du site. |
| Preuves | Empreintes des deux versions/backup, migrations avant-après, commandes/codes et décision rollback, mesures et jalons, comparaisons métier/queues/provenance, refus sans effet et contrôles d'intégrité. |
| Remise en état | R0 ; ne conserver en service que le couple approuvé et vérifié ; isoler clone incompatible, restaurer ordonnanceur/flux validés et traiter les files par TEC-11. |
| Consommateur / verdict | MEP-072 — **Non exécuté**. |
