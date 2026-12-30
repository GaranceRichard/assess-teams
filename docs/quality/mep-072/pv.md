# MEP-072 — PV de préparation et relevé de recette

**MEP-072 Ouvert, date N/A.** Les exercices sont Non exécutés. I01, I03 et les décisions
contractuelles C11 restent ouvertes. [Protocole](protocole.md) · [matrice](matrice.md) ·
[registre canonique](../../backlog/tracking/mess-e04.md) · [DoD](../definition-of-done.md).

## Décision produit du 12 décembre 2026

Base de préparation `fcb2ee0804a9d9066bf353bf77b5150328aff03b`. La décision reporte le choix du candidat final et de la précédente admissible à la constitution de la remise MESS. La base sert à la revue du dossier.
Les preuves antérieures fondent les commandes et points d’arrêt.

| Preuve réutilisée | Limite pour la recette |
| --- | --- |
| [MEP-064 — sauvegarde et refus](../../operations/sqlite-backup-validation.md) | Observer CHG-REF-01 à deux clients et qualifier la restauration de chacun des trois lots. |
| [MEP-027 — restauration et cycle](../../operations/sqlite-restore.md#qualification-indépendante-sur-banc-windows) | Rejouer sur le candidat, avec lot, runtime, ACL et rapprochement du relais de recette. La décision MEP-027 reste ouverte au registre. |
| [MEP-026 — upgrade](../../operations/installation-upgrade.md#qualification-indépendante) | Le banc utilise le même graphe produit dans les deux versions. La migration additionnelle et son échec sont couverts par des tests techniques. |
| [MEP-065 — retour](../../operations/installation-rollback.md#qualification-indépendante-du-10-décembre-2026) | Les remises de banc `bd24277` et `87c55f5` partagent leur graphe. La base revue conserve les mêmes fichiers de migrations que `bd24277`. La dernière évolution constatée de ces fichiers (`757c129`, `journals/0011_organization_origin.py`) précède MEP-064. Aucun couple admissible à écart de graphe n’a été établi à partir de ces références. |
| [MEP-063](../../operations/installation-cycle.md#preuves-et-limites-de-qualification) et [MEP-066](../../operations/operations-guide.md) | Réutiliser le cycle et les gestes d’exploitation. Vérifier comptes, ACL, tâches hors session, PKI et relais sur la remise retenue. |

Le responsable produit approuve la préparation et autorise la publication de ces trois documents
après resynchronisation, contrôle documentaire et CI sur le SHA publié. La désignation de la paire
est reportée à la constitution du candidat final. Le [protocole de sélection](protocole.md#sélection-des-deux-packages-sur-le-poste-de-préparation)
fixe la méthode à appliquer et les preuves de compatibilité à réunir.

- Le montage isolé est approuvé dans son principe. La [matrice](matrice.md#montage-minimal-de-contre-épreuve-avant-remise)
  fixe le témoin O08 et la comparaison code/schéma. Les refus d’intégrité, d’empreinte ou de
  provenance conservent leur résultat propre. Le montage utilise les entrées et contrôles livrés,
  les migrations réelles du produit et les packages authentifiés intacts.
- La réalisation du lot hors ligne [MEP-071](../mep-071/instruments.md#décision-produit-du-12-décembre-2026)
  est autorisée. MEP-072 consomme la remise MEP-071 pour la charge, l’inspection et les mesures.
  Les commandes et formats exacts seront ceux du lot approuvé. Cette préparation ne développe aucun instrument.
- La publication clôt le chantier documentaire après CI. L’ouverture de la recette dépend encore
  des réserves opérationnelles ci-dessous. I01, I03 et [C11](../../operations/installation-prerequisites.md#objectifs-dexploitation--c11)
  conservent leurs décisions propres. Un seul package ou une paire non admissible bloque TEC-16 nominal.
  Une paire admissible à graphe identique laisse à établir la contre-épreuve sur un schéma réellement différent.

## Consolidation de l’autonomie avant remise

| Responsable | À produire ou fournir | Preuve de disponibilité |
| --- | --- | --- |
| Projet, distribution et recette | Désigner et authentifier les deux remises, compiler le dossier P0, la matrice de compatibilité, les empreintes, reçus et preuves par SHA. Figer les lots et les commandes par variante. | Archive, reçu et ancres vérifiés, rôles des deux remises et visa de couple. Si le candidat ne donne pas un delta de schéma exploitable, consigner le report de TEC-16 F3 selon R10. |
| Projet, MEP-071 | Une interface de charge pour deux clients avec signal de début de fenêtre et déclenchement coordonné d’O07 à +60 s, état du générateur et arrêt/drainage. Une interface d’inspection en lecture seule sur clone ou lot fermé. Une interface de collecte horodatée et corrélée (appels, états observés, sondes, erreurs, phases, états métier et files). | Lot authentifié, version et compatibilité, commandes/arguments/codes exacts, formats expurgés, cadence, garde-fous et démonstration autonome hors ligne. Les contrôles techniques intégrité/FK/migrations complètent la preuve des effets G-R. [Mode opératoire MEP-071](../mep-071/mode-operatoire.md). |
| Projet, préparation du banc | Fournir les deux fixtures du montage O08, les bases authentiques pour MEP-025 lorsque R10 s’applique, les jeux G-R et le mode opératoire des montages de refus (ACL, espace, interruption O07, défaut O06). | Chaque variante a des entrées identifiées, commande, point d’arrêt, diagnostic et témoins attendus. Préparer et vérifier hors site le chemin vers le contrôle visé. Réutiliser les [témoins du lot 8](../autonomie-mess/lot-8/README.md) selon leurs limites. |
| Projet, remise documentaire | Préparer le dossier contrôlé hors ligne à côté des packages. Inclure les trois fiches, P0/G-R/R0, REP-REF-01, CHG-REF-01, MEP-066, les guides de pose/reprise requis et le guide de l’instrumentation. | Inventaire versionné, empreintes indépendantes, ouverture des références et répétition technique de lecture du dossier hors ligne avant remise. L’assemblage MEP-024 fournit une partie des guides. |
| Exploitation MESS | Fournir le runtime admis I01, l’hôte I03, les volumes NTFS et espaces dédiés, les deux comptes Windows et l’identité exploitant, les ACL, ports, PKI, DNS, filtrage et le relais de recette avec ses journaux. | Attestations et références protégées sur les ressources effectivement fournies. Exercer les droits des identités sur les clones, le stockage des lots et les traces. |
| Exploitation et autorités MESS | Autoriser chacune des sources/destinations et les contraintes isolées, désigner décideurs O06/O08 et autoriser point, écarts fictifs et effets externes. Réserver les moyens d’observation et de rapprochement SMTP. | Visa P0 puis décision explicite au point de reprise avec inventaire des absences. Les objectifs de site éventuels restent soumis à C11. |

Avant départ, le projet et l’exploitation vérifient ensemble que les commandes de l’ensemble remis
sont réalisables sur le banc prévu, avec le seul Python privé, PowerShell et les composants autorisés.
La fiche de remise liste les variantes prêtes et bloquées, les causes et leurs détenteurs.
Le MESS renseigne les valeurs propres au site dans les fiches et applique les séquences remises.
Une capacité indispensable absente maintient la variante concernée à l’état Bloqué.

La [revue MEP-071 v1.0.0](../mep-071/interfaces-mess.md#réemploi-par-dossier-et-besoins-à-consolider)
précise les commandes communes. Le [correctif v1.0.1](../mep-071/validation-banc.md#correctif-v101-soumis-à-validation-produit)
ajoute le registre des appels et le rapprochement des notes durables et des
logs persistés autour de la copie O07. Le lot v1.0.1 est approuvé pour
publication. Appliquer les contrôles du tableau avec les limites de mesure [R3](../autonomie-mess/arbitrages.md). Inscrire TEC-16 F3
« reporté, non exécuté » à schéma identique. Exiger le PV concluant avant livraison
de la première évolution réelle du schéma.
[Inventaire partagé des besoins](../mep-071/interfaces-mess.md#réemploi-par-dossier-et-besoins-à-consolider).

## Dossier d’ouverture

Dupliquer cette fiche par variante/répétition et renseigner dans un relevé ACL privé.
Une entrée obligatoire absente donne **Bloqué**. Les chemins sont absolus et propres à l’instance.

| Champ | Valeurs à relever |
| --- | --- |
| Identité du PV | Campagne, TEC/variante, R1/R2/R3 ou refus, UTC, exécutant, responsable recette, observateur, relecteur, exploitant et autorités O06/O08/données. |
| Candidat | Version du manifeste, SHA Git complet `$source`, archive et son SHA-256, `$package` arbre authentifié, `$manifestSha256` indépendant, contrôle MEP-024, PV MEP-068, reçu `installation.json`, versions des outils. |
| Précédente | Même relevé de version, SHA, archive, manifeste, contrôle et reçu. `$oldManifestSha256` est l’ancre recoupée avec le plan source. Référence de la décision de couple, preuve Git, absence de baisse de version, release précédente conservée par O06. |
| Schéma | Listes `django_migrations` et empreintes schéma/migrations de la précédente, du candidat, du lot et du clone. Delta réel ou absence de delta, ordre des migrations, raison d’admissibilité et témoins de schéma incompatibles applicables. |
| Poste et runtime | Hôte, clone, D01–D09, OS/build/CPU/RAM/disque/espace/NTFS, versions Python/Django/SQLite/Waitress/Caddy et client, `$runtime` racine privée, `$admission` JSON admis, `$admissionSha256` ancre indépendante, `$verifier` obtenu par le canal de confiance, `$ca` PEM de l’autorité approuvée. |
| Chemins | `$configuration` JSON MEP-021, `$control` racine MEP-063, `$sourceControl` source mise à jour, `$release` sous `paths.releases/<manifestSha256>`, `$toolsBackend` backend de confiance compatible. Relever `sqlite.file`, `paths.backups`, répertoires des assets et `$transferRoot` stockage séparé et protégé. |
| Configuration privée | Référence/édition expurgée, réglages et adaptations autorisées, ports, origines, filtrage, relais, politique de conservation. Compte API `services.account` et `$frontendAccount` distinct, ACL, exploitant et présence des secrets valides. Exclure valeurs et empreintes de secrets des pièces diffusées. |
| Inventaire externe | Chaque fichier, source et emplacement de restitution, cause métier, taille, SHA non secret, références privées et gel des producteurs. `$requiredPaths` est le tableau des chemins absolus à utiliser, dans l’ordre de déclaration ou de restitution. |
| Point, trace et autorisation | `$bundle` chemin du lot fermé, `$point` UUID, `$pointSha` ancre de capture, `$upgradeTraceName` nom seul de la trace achevée, `$upgradeTraceSha256` ancre hexadécimale minuscule, `$decisionReference` opaque. Joindre les identités, la destination, les absences établies et incertitudes, leurs effets et le visa explicite. |
| Instruments et injection | Référence/version de MEP-071, des moyens de lecture et des sondes, identité, commande, UTC et précision, cadence/timeout, fenêtre et seuils d’arrêt. Relever l’injection exacte, les témoins et le diagnostic attendu. |
| Ouverture | Visa P0, références des décisions, entrées applicables, états initiaux et rôles. Attester l’isolation et les contrôles avant de passer les confirmations CLI. |

## Relevé G-R et témoins

Constituer G-A/G-S/G-N/G-J selon le [jeu G-R de MEP-031](../technical-acceptance-protocol.md#g--jeux-fictifs-reproductibles)
sur chaque chaîne. Relever comptages et IDs créés : Alpha/Beta, rôles et scopes, versions et
lignées des modèles, auteurs/dates, notes du run commencé [5, non noté], notes [0,10] et snapshots
du run complet, Journal/Logs et files d’invitation, de récupération et d’échéance. Employer le
montage fictif autorisé pour les témoins G-J, sans réutiliser une base d’une autre recette.

| Témoin | Préparation et oracle | Collation à consigner |
| --- | --- | --- |
| A | Créer et relire un jalon pré-capture stable hors boucle, par exemple la complétion autorisée d’une passation fictive dédiée. | ID privé, rôle, UTC observée du jalon et précision, notes, provenance, activité et intention éventuelle présents sur source et clone. |
| Écritures concurrentes C-n | Appels, réponses ou timeout, corrélation, états source, lot et clone. | Effets présents, absences établies et autorisées, écrasements ou positions indéterminés distingués. Vérifier atomicité, activité, intention et provenance. Aucun rang déduit du HTTP. |
| B | Créer un témoin indépendant après fermeture et contrôle du lot choisi. | Présent sur source, absent du clone. Documenter UTC et effets externes. |
| U | Créer un second témoin indépendant après O06 achevé. | Présent sur la source mise à jour, absent du point récupéré. UTC et effets. |
| Témoins fixes | Beta hors portée, configuration et reçu, fichiers, schéma, ACL, ports, actifs et files. | Comparaison par point, avec adaptations autorisées et rapprochement du relais. Pour chaque remise, référencer l’intention et l’acceptation ou l’incertitude. |

## Mesures REP-REF-01

Dans la console d’observation, lancer `$reprise = [Diagnostics.Stopwatch]::StartNew()` et
`$incidentUtc = [DateTimeOffset]::UtcNow` au déclenchement, avant la décision. Relever
`$reprise.Elapsed.TotalSeconds` à chaque phase et appeler `$reprise.Stop()` au dernier contrôle
de service et données réussi. En cas d’arrêt, renseigner durée écoulée, phase et cause.

| Mesure | Entrées et résultat à reporter |
| --- | --- |
| Sauvegarde | Temps monotone SQLite `backup_milliseconds` du relevé privé et durée totale create. Durées des deux verify et du transfert séparément. UTC début/fin du manifeste et décalage réel par rapport à +60 s. |
| Reprise | UTC incident et points monotones de décision, arrêt, vérification/copie, démarrage, sondes et relecture finale. Total observé du déclenchement au dernier contrôle réussi. |
| Interruption et incertitude | Dernière sonde réussie avant et première après, échecs et trous. Joindre pas de mesure, deadline, horloges/écarts, phases et fenêtre de capture. L’instant exact du snapshot reste indéterminé. |
| Point et écart observé | Version, schéma, intervalle de capture, précision, UTC incident − UTC dernier jalon validé retrouvé. Absences établies (dont B/U), types, nombres observés, effets externes et confrontation au visa. Ni total exact des pertes ni RPO garanti. |
| RPO/RTO | Si approuvés et applicables, référence, valeurs/unités, formule et comparaison. Sinon, mention « objectifs contractuels ouverts ». Les durées observées restent dans le relevé. |

## Résultat et visa

- Commandes effectives, identité, UTC, code, phase, attendu/observé, injection et limites.
- Comparaisons avant/après, pièces et empreintes autorisées, référence protégée du rapprochement SMTP.
- Écart, propriétaire existant et retest, R0 et état sûr, signatures exploitant et relecteur.
- Verdict par ligne et itération. **Non exécuté** à la préparation. **Bloqué** si une entrée
  empêche l’essai ou si un invariant ne peut être vérifié. L’ordre seul indécidable est consigné sans bloquer. **Passé** après preuves complètes du nominal ou du refus et de R0.
  **Échoué** en cas d’effet interdit, de divergence ou de seuil applicable dépassé.
