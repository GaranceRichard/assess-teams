# MEP-031 — SQLite, concurrence et stabilité

Pour les essais sur REF-WIN-01, les axes D et paramètres C11 sont des entrées techniques définies par
le projet, sans signatures externes. Les opérations sur le site réel gardent leurs habilitations et les
politiques de données réellement nécessaires ; [cadre courant](../operations/installation-prerequisites.md).


[Index](technical-acceptance.md) · [P0, jeux G, R0 et PV](technical-acceptance-protocol.md).
Les [mesures MEP-039](../operations/sqlite/measurements.md) et les suites multiprocessus sont des preuves
de développement sur fichiers jetables. Elles ne mesurent ni capacité ni disponibilité de la cible MESS.
L'[incident CI du 11 novembre 2026](ci-incident-20261111/sqlite.md) est documenté séparément.

## TEC-08

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-08 — Vérifier la configuration réelle et un refus de contention sans effet partiel ni rejeu dangereux. |
| Références | [MEP-039](../operations/sqlite/README.md), [MEP-010](../operations/sqlite/contention.md), [preuves MEP-010](../operations/sqlite/contention-validation.md), [atomicité MEP-003](../architecture/sqlite-transactions.md). |
| Préconditions | P0 ; exploitant SQLite et recette ; fichier local partagé par API/workers, aucun SMB/NFS/dossier synchronisé ; services MEP-063 ; G-S/G-N sur clone. Instrumentation cible et synchronisation des processus validées par MEP-071/C11 avant injection. |
| Données | Une création d'équipe, un archivage admissible, jobs de récupération et échéance distincts ; état des objets, activités, files et compteurs avant chaque variante. |
| Procédure | 1. Lire via connexion Django au fichier cible les PRAGMA du protocole à l'ouverture puis à une seconde ouverture ; vérifier les settings effectifs. 2. Faire la mutation nominale. 3. Rejouer avec écrivain indépendant tenant le verrou, puis lecteur tenant une transaction qui empêche le commit ; libérer selon le protocole approuvé. 4. Couvrir API sans retry et les deux opt-in `claim_password_email`/`deliver_due_schedule`, y compris après rollback au commit. 5. Suspendre SMTP après acceptation puis provoquer le refus d'écriture de fin ; constater absence de nouvel envoi. 6. Fermer tous les pairs et vérifier objets/Journal/files et intégrité depuis une nouvelle connexion. |
| Injection | Selon [CHG-REF-01](../operations/operations-load-protocol.md#refus-et-conditions-darrêt), confirmer la prise du verrou par barrière ; variante courte : libérer après 200 ms. Variante prolongée : tenir jusqu'au résultat, garde-fou 30 s puis libérer et consigner essai interrompu si aucun résultat. MEP-071 livre l'instrumentation ; garder le timeout du candidat et des variantes séparées pour lecteur/commit et SMTP. |
| Attendu | Sur les deux ouvertures Django : DELETE/FULL (synchronous=2), busy_timeout=5000, foreign_keys=1, locking_mode=normal, read_uncommitted=0 ; DEFERRED, autocommit=True, ATOMIC_REQUESTS=False, CONN_MAX_AGE=0 et CONN_HEALTH_CHECKS=False. Verrou libéré : succès unique. BUSY durable : rollback intégral, API 500 avec message/corrélation MEP-010 et commande concernée en CommandError non nul. Trois tentatives maximum pour les deux opt-in seulement, pauses 50 puis 100 ms après rollback ; aucun rejeu après commit/SMTP. |
| Seuil | Conformité exacte MEP-039/010 et zéro effet interdit. Mesurer l'attente réelle ; cinq secondes de timeout SQLite et six secondes de fenêtre de reprise ne sont pas des deadlines HTTP. Les bornes 200 ms/30 s régissent l'injection. |
| Refus | Accepter uniquement le BUSY natif identifié et traduit par le contrat, jamais un 500 inattendu. Perdant sans équipe/activité/intention partielle ; après acceptation SMTP : sending puis traitement unknown, aucun renvoi aveugle. LOCKED, panne disque ou texte ressemblant à un verrou ne justifient pas un retry. quick_check(1)=ok et foreign_key_check sans ligne. |
| Preuves | PRAGMA/settings et chemin non secret, PID/barrières/horodatages, réponses/codes, logger sûr `config.sqlite_contention`, comptes de tentatives, états avant/après et résultats d'intégrité ; acceptation SMTP corrélée. |
| Remise en état | R0 ; rollback/fermeture du détenteur, arrêt et jonction des processus d'injection ; traiter unknown par TEC-11. Aucune suppression de fichier auxiliaire ou hausse arbitraire du timeout. |
| Consommateur / verdict | MEP-071 — **Non exécuté**. |

## TEC-09

En MESS 1.0, [l’arbitrage TEC-09](autonomie-mess/arbitrages.md) maintient les 21 ordres,
leurs invariants et les tests MEP-040. Pour la recette cible, retenir les deux compléments
réalisés et les trois ordres sans ajout de la [matrice 071](mep-071/matrice.md).
Les seize compléments B exclus ne sont ni requis pour la remise ni réputés passés sur cible.

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-09 — Exclure les doubles effets incompatibles en préservant opérations compatibles et provenance. |
| Références | [MEP-040 : invariants](../operations/sqlite/critical-conflicts.md), [matrice exhaustive des combinaisons](../operations/sqlite/critical-conflicts-matrix.md), [méthode et preuves](../operations/sqlite/critical-conflicts-validation.md). |
| Préconditions | P0 ; TEC-08 nominal, G-S avec clone par combinaison ; Superadmin pour dernier Admin, Admin/Coach selon droit ; harness cible à barrières MEP-071 approuvé, aucun `select_for_update` considéré comme verrou de ligne SQLite. |
| Données | Run complétable, run commencé et note initiale, modèle source/copies/brouillon/active, organisations avec deux puis trois Admins ; relevé complet provenance, compteurs, questions/lignées, activités et intentions. |
| Procédure | Rapprocher les 21 lignes des preuves MEP-040. Sur site, jouer les cinq ordres retenus, relever lecture, verrou et commit selon le cas. Après fermeture des pairs, relire par connexion neuve les invariants de chaque ligne ; répéter la finalisation après commit pour distinguer idempotence et double effet. |
| Injection | Chevauchements contrôlés et précondition modifiée avant engagement du service ; écrivain prolongé et lecteur empêchant commit selon TEC-08. Aucun changement de tests pour reproduire un résultat supposé de l'incident CI. |
| Attendu | Résultats exacts par ligne : finalisation durable unique et répétition 200 sans nouvelle activité ; note tardive 400 ou BUSY documenté ; deux copies compatibles 201 avec numéros successifs, une active ; deux validations : 200 puis 400 ; source disparue : 404 sans numéro consommé ; dernier Admin protégé, un seul succès sur deux pertes incompatibles. |
| Seuil | Invariants exacts MEP-040 pour chaque ordre applicable, avec clone vierge par combinaison. Zéro double effet ni corruption ; consigner chaque exécution et chaque absence de preuve. Les trois répétitions par palier CHG-REF-01 concernent TEC-10. |
| Refus | Perdant conserve note/identité/liens et ne produit ni copie partielle, numéro consommé, Journal ou notification de faux succès ; auteur/date/snapshots conservés. Deux 200 idempotents ne sont pas deux premières finalisations. Un refus artificiel de copie d'ancienne version est aussi un échec. |
| Preuves | Tableau combinaison/ordre réel/statuts, barrières et corrélations, inventaire avant/après de tous les invariants de la matrice, intégrité finale. Refus métier distingué du BUSY technique. |
| Remise en état | R0 ; conserver le clone de preuve de chaque combinaison, puis recréer un état initial identifié ; aucune édition manuelle de provenance ni réactivation cachée d'Admin. |
| Consommateur / verdict | MEP-071 — **Non exécuté**. |

## TEC-10

| Champ | Contenu |
| --- | --- |
| Identifiant / objectif | TEC-10 — Mesurer les limites du candidat sous charge réelle API/workers et après interruption, sans déduire un SLA des tests. |
| Références | [CHG-REF-01](../operations/operations-load-protocol.md), [O03](../operations/operations-lifecycle.md#o03--supervision), [limites MEP-039](../operations/sqlite/README.md), [MEP-071](../backlog/source/mess/f20.md). |
| Préconditions | P0 ; REF-WIN-01 ou variante identifiée, service MEP-063, instruments locaux et générateur MEP-071 ; paramètres et requêtes versionnés avant le départ ; clone initial distinct à chaque répétition. |
| Données | Extension CHG-REF-01 de G-A/G-S/G-N : quatre Coachs, équipes et passations indépendants, notes [5, non noté], une invitation, une récupération et une échéance due ; Beta témoin. Inclure les écritures Logs HTTP. |
| Procédure | Suivre CHG-REF-01 : trois séries 1/2/4 clients, un cycle/client/s maximum, quatre lectures puis une écriture (0/5/10), une minute d'échauffement et cinq minutes mesurées par palier. Échéance au début de la fenêtre ; deux workers, une passe chacun/minute. Observer O03 chaque minute. Comparer notes, provenance, Journal, files, Beta et intégrité après drainage. Isoler les variantes verrous TEC-08, conflits TEC-09, SMTP TEC-11 et arrêt/reprise TEC-12. |
| Injection | Appliquer les conditions d'arrêt CHG-REF-01 ; les variantes de refus restent séparées du nominal. MEP-071 fixe le générateur et une éventuelle extension de stabilité avant la campagne. |
| Attendu | Nominal : aucune erreur technique ni refus métier, chaque succès persiste une seule fois, seconde note inchangée, Beta isolée, quick_check(1)=ok et foreign_key_check sans ligne. Après interruption contrôlée : contrôles TEC-12 réussis et aucune incohérence métier ou de file. |
| Seuil | Timeout instrumental 30 s par appel sans rejeu ; drainage 60 s, puis diagnostic et arrêt si effets indécidables. Zéro refus/erreur en nominal et zéro perte, corruption ou double effet. Les latences, le débit et la durée de reprise sont mesurés ; aucun seuil MESS implicite. |
| Refus | Arrêter selon CHG-REF-01 en cas de fuite, corruption, incohérence, injecteur bloqué ou espace insuffisant. Toute erreur inattendue invalide le nominal. Un instrument ou une fenêtre non vérifiable bloque le verdict ; une écriture après timeout doit être vérifiée avant toute autre action. |
| Preuves | Conserver latences brutes, n/P50/P95/max par type et issue (rang ceil(p × n)), appels/s et mutations réussies/s, BUSY et refus distincts, drainage et relevés O03. Borner l'interruption par les probes, conserver les trous comme inconnus et fournir les comparaisons avant/après. |
| Remise en état | R0 ; arrêter le générateur et tous ses processus, attendre/contrôler les files suivant contrat, rétablir les services uniques et isoler toute base suspecte. |
| Consommateur / verdict | MEP-071 — **Non exécuté**. |
