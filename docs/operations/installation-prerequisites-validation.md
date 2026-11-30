# MEP-055 — Décisions MESS, conformité et revue

Compagnon du [contrat des prérequis](installation-prerequisites.md), établi le 2026-10-19 à partir de
`a7cb03b`. Les identifiants D01–D09 ci-dessous sont des décisions de ce contrat, pas de nouveaux PBI.
Aucun entretien, accord MESS, test sur cible ou qualification d’installation vierge n’est attesté.

## Préparation de la consolidation du 2026-11-14

- Périmètre : dossier d’arbitrage D01–D09 et confrontation documentaire au dernier `origin/main` (`353a0ff`).
- Objectif : rendre les choix, risques, questions et preuves attendues directement utilisables en atelier MESS.
- Effets attendus : fiches motivées et tableau unique de validation, sans approbation ni clôture implicites.
- Risques : confondre proposition et accord, masquer les écarts hors ligne ou modifier des responsabilités C11.
- Vérification : sources/code et dépendances confrontés, liens et contrôles documentaires ; refus sans preuve conservé.

Aucun fichier technique ne sera modifié. Les preuves de 2026-10-19 restent historiques ; le README public,
les statuts/dates/indicateurs et les autres chantiers ne changent pas. La préparation précède la rédaction
des fiches et de la synthèse ; aucun audit applicatif acquis ne sera réexécuté.

<a id="décisions-indispensables-avant-clôture"></a>

## Correction du mandat — 2026-11-14

La procédure de neuf approbations externes n’a pas été demandée par le responsable produit.
Elle est retirée des prérequis courants. D01–D09 sont conservés comme axes d’analyse technique du
[profil REF-WIN-01](installation-prerequisites.md#profil-technique-de-référence-ref-win-01), sans accord MESS supposé.
Le [dossier publié](installation-prerequisites-arbitration.md) reste historique ; recommandations et preuves
techniques utiles sont conservées, ses conditions d’atelier ne pilotent plus les PBI.

Acceptation actuelle de MEP-055 : prérequis explicites, profil cohérent et contrôlable, adaptations de site,
incompatibilités et refus documentés. Le contrat n’attend pas l’installation complète de ses consommateurs.
La levée Bloqué→Ouvert a été approuvée explicitement le 2026-11-14 par le responsable produit ;
réalisation N/A, aucune clôture ni autre changement de statut autorisé par cette décision.
MEP-054/057 peuvent produire leurs sorties indépendamment de cette régularisation du suivi.

## Cohérence avec les capacités et les PBI consommateurs

La consolidation de MEP-055 porte sur le profil et cette grille. Elle rapproche les preuves
MEP-021/022/057 déjà publiées et vérifie la traçabilité des cas nominaux et des refus jusqu’au préflight.
La revue et les contrôles documentaires préservent les réserves I01/I03 et évitent d’attribuer
au site réel les résultats du banc. Le périmètre se limite à la prose et à ses liens.

| Consommateur | Entrée fournie / responsabilité conservée | Écart à ne pas masquer |
| --- | --- | --- |
| [MEP-054/021 — Configuration unique](configuration/unique-loading.md) | Schéma v1 et chargement commun en production, dont chemins, SQLite, HTTP, SMTP et références privées | ACL, certificats, flux, identité effective et services à contrôler sur l’hôte |
| [MEP-022 — Opérations](operations.md) | Rôles et procédures de référence pour SMTP, purge, charge, sauvegarde et reprise. Les cadences du banc sont adaptables. | Intervenants et conditions du site à préciser. Aucun SLA/RPO/RTO MESS établi. |
| [MEP-057 — Inventaire](distribution-inventory/qualification.md) | Profil OS/CPU/ABI, serveur/proxy, ordonnanceur, assets, licences, empreintes et incompatibilités documentés | I01 et I03 ouvertes. L’inventaire seul ne vaut pas admission du runtime ni intégration Windows Server. |
| MEP-058/059 — Frontend et wheels | [Assets locaux reconstruits](frontend-distribution/reconciliation-c2.md) et [wheelhouse contrôlé](python-wheelhouse/qualification.md) | Le précompilé Swagger refusé reste exclu. Les imports sur 3.13.17 ne qualifient pas le runtime final. |
| [MEP-024 — Package](autonomous-package/qualification.md) | Candidat incomplet et manifeste contrôlés | Remise installable refusée tant qu’I01 reste ouverte. |
| [MEP-060/061 — Préparation et installation](../backlog/source/mess/f13.md) | Préflight du profil/manifeste/ACL/chemins, refus avant effet destructif, installation locale | Aucun préflight ni installateur développé ici |
| [MEP-062/025 — Initialisation et diagnostic](../backlog/source/mess/f13.md) | Migrations/bootstrap explicite, même SQLite persistante ; health, schéma, statiques et workers | Commandes existantes ≠ installation vierge prouvée ; diagnostics sans secret à démontrer |
| [MEP-063/026 — Cycle de vie](../backlog/source/mess/f14.md) | Services, arrêt/reprise et mises à jour préservant configuration et données | Aucun mécanisme d’exploitation ni déplacement automatique de base ajouté |
| [MEP-064/027/065 — Sauvegarde](../backlog/source/mess/f15.md) | Chemins/droits et capacité pour sauvegarde cohérente, restauration et retour arrière | Ne pas qualifier une copie de base ouverte comme sauvegarde livrée |
| [MEP-032/068 — Recette hors ligne](../backlog/source/mess/f18.md) | Environnement vierge conforme, refus explicites, installation et usage sans Internet | Version/SHA/manifeste exacts et preuves réelles attendus ; cible actuelle inconnue |

MEP-054 et MEP-057 ne dépendent plus de la clôture MEP-055 ; MEP-022 ne dépend plus de 055/054.
Les versions/ABI et composants restent une entrée obligatoire du package ; aucun contrôle technique retiré.
Les mesures SQLite de MEP-039/010/040 n’attestent ni volumétrie ni disponibilité MESS.

## Critères de conformité et vrais refus

Cette grille est une spécification de recette/préflight pour les PBI suivants, **pas le résultat d’essais cible**.
La conformité ne peut être prononcée sur une valeur manquante ; conserver un diagnostic sans secret.

| Contrôle | Cas conforme à démontrer | Cas de refus / qualification suspendue |
| --- | --- | --- |
| C01 — Profil identifié | Comparer relevé OS/build/CPU et versions Python/SQLite, ABI, provenance et empreintes au profil et au manifeste du candidat admis | OS/version hors profil, architecture ou ABI différente ou non vérifiée, runtime refusé par I01 |
| C02 — Hors ligne | Installation puis parcours produit, admin/docs/assets, workers sans sortie Internet | Téléchargement pip/CDN, Docker, Node/npm, Vite, compilation frontend ou asset absent |
| C03 — Serveur | Service de production et routage React/API/admin/statiques locaux, lien profond fonctionnel | Serveur dev, build démo, 404 masquée par SPA, serveur manquant ou module incompatible |
| C04 — TLS/proxy | Chaîne reconnue hors ligne, URL HTTPS, hosts/CSRF/pairs exacts ; faux forwarded refusé | Certificat expiré/non reconnu, HTTP de mutation, wildcard/proxy universel, pair réécrit |
| C05 — Flux | Accès client au frontal, backend limité au proxy, SMTP/DNS/temps internes du profil | Backend exposé aux clients, port occupé/non autorisé, service obligatoire hors contrat |
| C06 — Identités/secrets | Service non administrateur, secrets forts privés, bootstrap production explicite | Credentials de développement, droits globaux, secret dans commande/rapport/assets |
| C07 — Persistance | Chemins absolus approuvés, ACL base/répertoire auxiliaire correctes, relance sans perte | Base SMB/NFS/synchronisée/multi-hôte, répertoire non inscriptible, données écrasées |
| C08 — SQLite | Même fichier API/workers. DELETE/FULL, timeout 5000 ms, DEFERRED, CONN_MAX_AGE=0, FK actives et espace disponible. | Autre moteur, réglage hors contrat dont WAL imposé, bases différentes, journal impossible ou volume insuffisant |
| C09 — SMTP | TLS/authentification/expéditeur valides, relais interne accessible ; états de remise observables | TLS/SSL simultanés, relais distant en clair, credentials partiels, fausse annonce de remise |
| C10 — Ordonnanceur | Deux workers et génération quotidienne effectifs sous même configuration ; sorties surveillées | Worker absent, autre base/settings, exécutions en rafale, erreurs ignorées, purge non autorisée |

Un refus SMTP temporaire reste compatible avec la persistance métier, mais interdit de déclarer la remise
réussie. Absence durable de relais ou d’ordonnanceur requis : qualification d’installation non acquise.
Pour le futur préflight, contrôler avant installation l’identité du candidat, le manifeste, les
chemins et le caractère local du volume SQLite, puis les comptes, ACL, ports, certificats, flux et
capacités de l’hôte. Une non-conformité ou une preuve indispensable manquante empêche l’admission.
Pour la recette, compléter la grille par les observations en service : routage et parcours hors
ligne, persistance après relance, remise SMTP et tâches planifiées. Les validateurs de démarrage
MEP-009/021 ne suffisent pas à attester ces observations.
Pour une future recette, consigner profil et SHA exacts, manifeste/empreintes, configuration expurgée,
conditions réseau, preuves conformes **et** refus, résultats/codes et réserves ; aucun faux succès partiel.

## Revue d’acceptation de MEP-055

| Critères et refus | Preuve documentaire et portée |
| --- | --- |
| CA01 | REF-WIN-01 D01–D09 couvre OS/CPU, Python/ABI, serveur/proxy, TLS, comptes/droits, chemins, ports, SMTP et ordonnanceur. |
| CA02 | Les contraintes acquises et les conventions du banc bornent les paramètres adaptables. Les incompatibilités sont rejetées par C01–C10. |
| CA03, CR01 | C01/C03 refusent un runtime ou serveur incompatible. MEP-057 fournit les preuves d’ABI et le refus I01 à réutiliser. |
| CA03, CR02 | C07/C08 refusent un volume partagé, une base divergente, un journal impossible ou des réglages hors contrat. |
| CA03, CR03 | C04–C06 et C09 refusent notamment chaîne TLS invalide, backend exposé, droits excessifs, secret exposé ou SMTP hors contrat. |
| CA03, CR04 | C02 refuse une dépendance cible à Docker, Node/npm, la compilation frontend ou Internet. |
| CA04 | Les références MEP-021/022/057 établissent les acquis et leurs limites. D01–D09 sont des axes de contrôle sans approbations externes requises pour le contrat. |
| CA05, CR05 | I01 et I03 restent ouvertes. Ce dossier établit les prérequis et les refus. L’admission d’un package, la recette sur Windows Server 2022 et la conformité du site MESS demandent leurs propres preuves. |

### Clôture fonctionnelle approuvée le 2026-11-30

Le [contrat publié](https://github.com/GaranceRichard/assess-teams/commit/31cf07a305767e56a141b4af4cafc80e83a822ae) établit REF-WIN-01, les axes D01–D09 et les contrôles C01–C10. La [CI du SHA exact](https://github.com/GaranceRichard/assess-teams/actions/runs/46336260286) est réussie.
Le 30 novembre 2026, le responsable produit d’Assess Teams a accepté explicitement dans l’échange
sur le mandat le contrat REF-WIN-01 et sa grille de conformité. Il a autorisé le passage de MEP-055
à `Réalisé` avec la date du `2026-11-30`.
La clôture couvre le profil et ses refus. I01 maintient le refus du runtime final et de la remise
installable. I03 maintient l’intégration Windows Server 2022 et le site MESS hors du périmètre qualifié.

## Revue historique des critères de MEP-055 et de la DoD

Revue du chantier initial du **2026-10-19** : les résultats et décomptes ci-dessous sont historiques,
non des indicateurs recalculés au 2026-11-14. Les conditions D01–D09 de ces revues sont remplacées par la correction du mandat ci-dessus.

| Attendu de la source | Résultat de ce chantier |
| --- | --- |
| OS/versions, Python, serveur/proxy, certificats, comptes/droits, chemins, ports, SMTP et ordonnanceur | Tous couverts par le contrat ; D01–D09 explicitement non validées |
| Définis avec MESS | **Non satisfait** : aucune décision MESS attestée ; MEP-055 reste Bloqué, date de réalisation N/A |
| Sans Docker, Node/npm ni Internet requis sur cible | Exigence conservée ; distribution et essai hors ligne à réaliser ; écart Swagger explicité |
| Refus environnement hors contrat / compilation frontend sur cible | C01/C02/C03 et grille de refus spécifiés, sans prétendre à une exécution sur cible |
| Limite de périmètre | Documentation seulement ; aucun installateur/package/service/ordonnanceur ajouté |

Revue documentaire effectuée : README annoncé préalablement ; règles agents, charte, DoD et stratégie
vérifiées et inchangées ; fondamentaux reliés ; API/OpenAPI, sécurité HTTP/SMTP, inventaire, SQLite,
notifications et purge confrontés au contrat. Aucun endpoint, modèle, migration, dépendance ou permission modifié.
Source F11, registre et vues dérivées alignés ; aucune autre clôture ou décision métier introduite.
Les tests applicatifs, couvertures, builds, lint/typecheck frontend, génération OpenAPI et migrations sont
non applicables à ce diff exclusivement documentaire selon la politique proportionnée du dépôt.
Les contrôles documentaires/structurels, secrets, limite de lignes, pre-push et CI restent obligatoires.
La livraison Git de cette préparation ne signifie pas que MEP-055 satisfait la DoD : l’acceptation MESS manque.
Validation locale : `npm run quality:targeted` réussi (scope documentaire seul), zéro échec ;
`git diff --check` conforme ; 296 liens locaux des documents modifiés résolus, aucun absent.
Registre MESS recompté : 51 Ouverts, 1 Bloqué (MEP-055), 10 Réalisés ; synthèses alignées.
Le pre-push et la CI du SHA publié sont vérifiables dans Git/GitHub Actions ; aucun résultat cible revendiqué.

## Revue historique de consolidation du 2026-11-14

La condition d’accord mentionnée dans cette revue décrit l’ancien mandat d’arbitrage.
La correction du mandat ci-dessus l’a retirée des conditions d’acceptation courantes.

Préparation effectuée dans ce document avant rédaction des fiches ; aucun travail technique entrepris,
aucun écart de procédure constaté. Six documents d’exploitation concernés : contrat/validation existants,
synthèse d’arbitrage et trois groupes de fiches. Leurs responsabilités sont séparées : exigences, preuves
attendues, décisions à recueillir et recommandations. Aucune approbation humaine attribuée à l’agent.

README public, AGENTS/règles, charte, DoD, stratégie de tests, fondamentaux/API et contrats HTTP/SMTP,
SQLite, configuration, notifications et purge relus pour impact ; aucun changement public ou applicatif.
F11, registre canonique, plans/dépendances et décisions/C11 consultés ; statuts, dates et indicateurs
inchangés. Historiques et preuves préexistants conservés ; leurs chiffres datés ne sont pas réactualisés.

Contrôles locaux : `npm run quality:targeted` réussi, scope documentaire seul, zéro échec ;
`git diff --check` conforme, 64 chemins de liens locaux résolus dans les six documents, fichiers <= 200 lignes.
Relecture des refus : absence d’accord bloque toujours ; CDN Swagger encore incompatible avec le hors ligne ;
profil/version/ACL/flux/services non qualifiés ne sont pas déclarés conformes. Aucun test applicatif,
coverage, build ou essai Windows/MESS déclenché pour ce diff documentaire. Pre-push et CI du SHA exact
restent requis par la publication ; leur résultat Git/GitHub ne vaut ni validation MESS ni clôture fonctionnelle.
