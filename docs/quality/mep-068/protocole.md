# MEP-068 — Protocole de préparation de la recette

Préparation locale du 11 décembre 2026 depuis `de31d54d2ad4013d6faa09d7742c5ecfce199770`
(`main` et `origin/main` synchronisés au démarrage). Le candidat de recette reste à désigner.
**Préparation approuvée sur le principe. Ouverture de la recette bloquée.** MEP-068 reste **Ouvert**, date **N/A**.
I01 et I03 restent ouvertes.

[F18](../../backlog/source/mess/f18.md#mep-068--vérifier-le-fonctionnement-sans-connexion-internet) ·
[Contrat commun MESS](../../backlog/source/07-pre-mep.md#contrat-commun-des-pbi) ·
[DoD](../definition-of-done.md) · [Registre E04](../../backlog/tracking/mess-e04.md) ·
[Matrice](matrice.md) · [Trame de PV](pv.md).

Le dossier reprend le [protocole MEP-032](../mep-032/protocole.md), ses pièces P0 et son modèle de PV.
MEP-068 observe l’autonomie à l’usage sur l’installation qualifiée. Les étapes de pose et les preuves
TEC-01/17 sont référencées depuis MEP-032. La recette applique
[TEC-02](../technical-acceptance-installation.md#tec-02), le cycle nominal
[TEC-12](../technical-acceptance-operations.md#tec-12) et le nominal interne
[TEC-11](../technical-acceptance-operations.md#tec-11), avec [P0, G et R0](../technical-acceptance-protocol.md).
Les parcours servent de témoins de fonctionnement hors Internet. Les verdicts des recettes MEP-033, 069,
070, 034, 071 et 072 relèvent de leurs dossiers respectifs.

## État des prérequis et ouverture

| Condition | État à la préparation | Pièce et responsable avant ouverture |
| --- | --- | --- |
| MEP-032, TEC-01/17 | Ouvert. Les remises recensées par MEP-032 sont préparées et déclarées non installables. Candidat, qualification exacte et pose conforme sur cible vierge restent à établir. | Responsable recette et dépôt. PV MEP-032 conforme avec attestation d’origine vierge REF-WIN-01, version, SHA Git complet, manifeste et empreintes, référence de qualification exhaustive et de son artefact, versions de schéma et migrations. Reprendre ces références et identifier l’installation qualifiée utilisée. Pour un clone autorisé, tracer sa filiation et attester son équivalence sur les entrées de recette. |
| I01 et I03 | Ouvertes. Dossier d’admission MESS et conformité de l’environnement cible à fournir selon MEP-032. | Autorités MESS compétentes. Pièces d’admission authentifiées du CPython privé, inventaire et attestations de la cible, identités/ACL, chemins et configuration approuvés. Appliquer les gardes du lot. |
| MEP-063 | Ouvert au [registre E03](../../backlog/tracking/mess-e03.md). Cycle publié et preuves de banc, avec lanceurs copiés à part lors de l’essai. | Produit et exploitation. Satisfaire la dépendance canonique et identifier la livraison du cycle compatible avec le candidat exact, les versions et provenances des composants, les cinq tâches, les comptes et la paire TLS. Les essais de banc ne suffisent pas à l’ouverture. |
| MEP-030 | Réalisé le 22 octobre 2026. Cahier et jeux acquis. | Recette. Référencer les [FON](../functional-acceptance.md), préparer G-A/G-S/G-N et fixer les témoins par rôle, leurs données fictives et leurs attendus. La qualification fonctionnelle cible demeure distincte. |
| Politique de flux et moyens d’observation | Aucune règle effective ni source de traces du site fournie dans les références consultées. | Exploitation réseau et recette. Visa D05/D08/D09, matrice de flux et plans d’observation client/serveur, contrôle négatif de blocage et contrôle positif de visibilité approuvés, droits de collecte, rétention et procédure R0. |
| Relais interne de recette | Configuration et interfaces publiées. Disponibilité, règles de routage et traces du relais cible à attester. | Messagerie. Fournir DNS/PKI/temps internes selon le profil, destination et port SMTP autorisés, boîtes fictives et journal d’acceptation. Attester le routage interne des messages d’essai et leur confinement au périmètre MESS. |

Le responsable de recette réunit ces pièces et les visas d’exploitation, réseau et messagerie, puis
renseigne P0 pour chaque variante avec la [trame](pv.md). Le responsable produit a autorisé la
publication de la préparation. L’ouverture de la recette exige la satisfaction des conditions
ci-dessus, la validation effective des témoins et des moyens de mesure par l’exploitation, les bornes
UTC, les commandes et entrées exactes et les ressources autorisées pour R0. Une pièce obligatoire
manquante donne lieu à un PV **Bloqué** avec son détenteur.

## Démonstration réseau à préparer avec l’exploitation MESS

| Classe | Exemples et contrôle |
| --- | --- |
| Local à la cible | Socket d’administration Caddy, Waitress sur loopback, fichiers statiques, SQLite et commandes locales. Rapprocher écoute, processus et configuration. |
| Interne MESS autorisé | Client de recette vers Caddy HTTPS, DNS, temps, PKI et relais SMTP internes du profil, selon besoin. Identifier source, destination approuvée (nom/IP), protocole, port, sens et finalité. Le relais est interne par sa destination et son routage effectif. |
| Internet interdit | Toute destination ou résolution publique, service ou CDN tiers, téléchargement, proxy ou transit indirect vers Internet. Traiter les autres flux non approuvés comme écarts à instruire. Une adresse privée seule ne suffit pas à autoriser un flux. |

1. **Prouver le blocage.** Faire appliquer la politique approuvée au client et au clone avant ouverture
   du navigateur et toute action de la variante. Relever la règle effective, son point d’application
   et ses compteurs. Couvrir IPv4/IPv6, interfaces actives, passerelles, proxys et chemins indirects,
   dont DNS, éventuel DNS chiffré et relais internes. À l’ouverture, l’exploitation valide les témoins
   de filtrage et de visibilité séparément depuis le client et depuis le serveur. Pour chaque côté,
   observer un témoin négatif autorisé vers une destination de test convenue et vérifier la trace du
   rejet au point attendu. Observer aussi un témoin positif vers une destination interne autorisée et
   vérifier sa trace dans la collecte. Rapprocher chaque témoin des sources prévues pour ce côté.
   Consigner en UTC la source, la destination, le résultat, la pièce et le visa de l’exploitation.
   Exercer les témoins hors des actions du candidat, sans rétablir l’accès Internet.
2. **Prouver la visibilité des tentatives.** Retenir les journaux ou captures déjà disponibles et
   approuvés côté client et serveur, au point de filtrage et côté résolveur interne. Relever les
   transactions admises et bloquées, y compris DNS, et les demandes relayées par les intermédiaires.
   Les journaux déjà actifs du pare-feu ou de la passerelle et les moyens de capture natifs présents
   sur le site sont des options à confirmer. Sur le navigateur, utiliser l’onglet Réseau avec journal
   conservé, profil neuf et cache désactivé. Conserver une trace expurgée des URL, initiateurs, statuts,
   erreurs et redirections. Rapprocher avec les sources hôte et réseau, les PID/services/tâches,
   les logs applicatifs et, si disponible, la corrélation HTTP. Formaliser les sources, versions,
   filtres, pertes, accès et limites avant de l’utiliser comme preuve.
3. **Borner et interpréter.** Couvrir en continu du premier chargement à froid jusqu’à la dernière
   relecture après redémarrage et au constat des trois passes. Relever les horloges UTC, l’écart de
   synchronisation, les interfaces et les bornes de chaque pièce. Classer les destinations et attribuer
   les événements aux actions, aux processus ou au bruit de fond documenté. Exclure du décompte seulement
   les témoins réseau identifiés et les flux étrangers au candidat dont l’attribution est démontrée.
   Un blocage efficace, un journal navigateur, une liste de connexions ponctuelle ou le compteur de
   pose MEP-032 pris isolément laissent des angles morts. Une source absente, des pertes de collecte
   ou un événement externe inexpliqué empêchent le verdict tant que le rapprochement reste incomplet.

Si les moyens existants ne permettent pas de voir les tentatives bloquées ou relayées, ou d’attribuer
les événements au client et à la cible, soumettre le déficit de preuve à décision produit. L’ouverture
requiert un dispositif complet au moyen des capacités déjà disponibles sur le site.

## Déroulement futur

1. Reprendre le PV conforme MEP-032 et ouvrir P0. Relever version, configuration, services, ports,
   tâches, files et données avant action. Démarrer et vérifier la collecte et l’isolement selon le plan.
   Exercer les deux nominaux sous le même blocage Internet. Documenter des fenêtres et PV distincts,
   même si les deux nominaux partagent une collecte continue.
2. Sur le clone qualifié, employer le [cycle MEP-063](../../operations/installation-cycle.md#exploiter-linstance)
   et le [diagnostic MEP-025](../../operations/installation-diagnostic.md) avec les chemins, identités
   et paramètres publiés pour la remise retenue. Si le cycle n’est pas déjà préparé sur l’installation qualifiée,
   suivre `prepare` et l’enregistrement des tâches tels que livrés, puis `start` et `status`.
   Observer Waitress en loopback, Caddy en HTTPS avec chaîne de confiance active et les sondes
   MEP-025, dont Health, `/api/schema/`, `/api/docs/` et `/admin/login/`.
3. Charger les écrans à froid, puis parcourir les témoins métier et les opérations locales de la
   matrice avec G-A/G-S/G-N. Réaliser les opérations SMTP nominales avec les seules boîtes de recette.
   Laisser le Planificateur exécuter les deux remises et une échéance réellement due. Planifier la
   fenêtre autour de l’heure d’échéance configurée, sans modifier l’horloge. Capturer l’exécution de
   `send_due_evaluation_notifications`, `send_pending_notifications` et
   `send_password_reset_emails`, leurs états avant/après et leurs effets. N’utiliser des passes manuelles publiées
   qu’en complément documenté, en évitant toute exécution concurrente avec l’ordonnanceur.
4. Redémarrer par le cycle publié sous le même blocage et relire l’état métier, les files et les
   statiques depuis le client. Corroborer les rapports des tâches et du diagnostic avec les pièces
   réseau de la fenêtre complète. Appliquer R0 et attester l’état sûr. Conserver les limites de preuve.

## Décision produit et traitement des écarts

Le 11 décembre 2026, le responsable produit a approuvé le principe de la préparation et autorisé
la publication des trois documents. Les arbitrages validés s’appliquent à la recette future.

- Distinguer les communications locales, les flux internes MESS autorisés et les tentatives Internet.
- Refuser le verdict conforme pour toute tentative Internet imputable au candidat, même bloquée.
- Refuser le verdict conforme quand les moyens de mesure offrent une couverture insuffisante.

À l’ouverture, l’exploitation confirme les moyens existants et valide la capacité de détection
des témoins côté client et côté serveur. La dépendance MEP-063 et la disponibilité de ses interfaces
sur la remise retenue restent à établir. Pour tout écart constaté, consigner l’étape, le périmètre,
la pièce, l’impact et le responsable, puis soumettre l’écart à décision produit avant correction ou
nouvelle exécution. Aucun constat sur candidat n’a été établi lors de la préparation.

## Revue du préparatoire

La revue rapproche F18, les dépendances du registre, le dossier MEP-032, les TEC applicables et
les interfaces publiées des guides MEP-025 et MEP-063. Le README, les règles agents, la charte,
la DoD, la stratégie de tests, les fondamentaux et le contrat API ont été vérifiés pour l’impact.
Le changement porte sur la documentation interne de recette. Les gates documentaires et la
cohérence des liens s’appliquent à ces trois fichiers. Les tests de composant, d’intégration et E2E
ne s’appliquent pas à cette préparation de prose. Les résultats des scénarios seront consignés
dans les PV futurs.
