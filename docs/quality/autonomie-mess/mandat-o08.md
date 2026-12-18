# Mandat — Correction ciblée d’O08 autonome

**Visa produit accordé pour R1.** Le produit a retenu le partage sécurisé du runtime en lecture
seule. Estimation **3–5 jours-personnes** pour réalisation et validation, hors disponibilité
ou qualification du site MESS. [Décision du Lot 3](lot-3/README.md#décision-produit-du-14-décembre-2026) ·
[Comparatif et hypothèses](lot-3/o08.md).

## Objectif et périmètre

Permettre à O08 autonome de restaurer un lot O07 fermé sur un clone du même hôte, avec
l’unique runtime Python privé admis et les mêmes octets. Réutiliser les protections
de MEP-065 et préserver les montages O08 à chemins déjà disjoints. Le changement cible
R1 et les contrôles associés de TEC-15. Le retour MEP-065 conserve son contrat de
trace O06 achevée et de point pré-upgrade. [Matrice R1 et R5–R7](matrice.md#sauvegarde-restauration-et-retour-de-version) ·
[Matrice TEC-15](../mep-072/matrice.md) · [Contrat MEP-065](../../operations/installation-rollback.md).

### Préparation de la réalisation après feu vert

1. Figer le chemin canonique exact, la preuve d’admission ancrée et le contrat de décision
   opératoire pour O08 autonome. Lier cette décision à la source, au clone, à l’UUID et
   à l’ancre du lot O07, et au chemin et à l’inventaire du runtime. La trace O06 continue
   d’autoriser exclusivement le parcours 065. Documenter le comportement existant quand
   aucune autorisation de partage n’est présentée.
2. Réutiliser la seule exception du chemin runtime exact et les contrôles d’octets
   déjà utilisés par 065. Vérifier l’admission, l’identité du runtime et les ACL avant
   lecture/exécution et avant la pose SQLite dans le parcours concerné. Protéger le runtime
   contre les modifications pendant l’intervention et tracer la fenêtre de maintenance.
   Refuser alias, liens, jonctions, chemins relatifs, recouvrements parent/enfant et
   runtime imbriqué dans le parent du lot ou présenté comme externe.
3. Maintenir l’isolation des configurations, secrets, TLS, releases et wheels posées,
   assets, SQLite et auxiliaires, contrôle et tâches, journaux, temporaires, externes et
   parent privé du lot. Conserver les vérifications d’intégrité du lot, de l’inventaire
   et du schéma, et l’installation SQLite exclusive sans écrasement.
4. Livrer la procédure hors ligne avec les outils existants. Maintenir l’accès filtré et
   les trois tâches métier suspendues au démarrage services seuls. Rapprocher les
   effets externes avant toute remise en service autorisée.
   [Contrat O08](../../operations/sqlite-restore.md) · [Conduite O02–O08](../../operations/operations-guide.md).

Le chantier se limite à la correction R1. Le transfert séquentiel reste l’option comparée
dans l’étude. Les campagnes TEC-16, F3 et R3, l’évolution SQLite, les contrats métier,
l’ajout d’un installateur et la création d’un PBI sont hors périmètre.

## Vérification et sortie attendue

| Niveau | Preuves à produire |
| --- | --- |
| Contrôles ciblés | Positif avec partage exact autorisé et runtime en lecture seule. Refus indépendants pour admission ou ancre absente, conflit de point, octets/runtime substitués, ACL inscriptible, alias et recouvrements. Prouver l’absence de pose sur destination et la préservation de la source et du lot avant toute correction. |
| Intégrations | O07 vérifié avant/après transfert, O08 et gardes de chemin, schéma/dépendances, SQLite/auxiliaires, ACL NTFS, cycle et diagnostic services seuls. Contrôler interruption, état partiel, reprise et relecture. MEP-065 conserve son nominal et ses refus de trace et de point. Couvrir le maintien des poses O08 à chemins disjoints. |
| Banc Windows isolé | Une chaîne fictive sur l’hôte autorisé, avec contrôle ACL positif et négatif sous identités effectives. Preuves d’octets et de schéma, neuf sondes MEP-025, trois tâches suspendues, contrôles de données et arrêt sûr. Les variantes TEC-15 exercées restent explicitement rattachées à leurs témoins. |
| Gates et limite de preuve | Préparer les documents propriétaires avant le code, appliquer le plan d’impact au diff réel, y compris la validation renforcée des protections et de SQLite, et justifier le périmètre frontend/E2E selon le contrat affecté. Pré-push, CI exacte et preuves locales. I01/I03 et admission cible restent des décisions distinctes. |

Sortie à soumettre au produit avec le diff, les résultats nominaux et négatifs, la procédure,
les limites, les réserves MESS et les conditions explicites pour reprendre les variantes
suspendues du Lot 4. Pour la suite, appliquer le [plan courant](plan-realisation.md#ordre-et-capacité).

## Suites de R1 pour le Lot 4

Le [socle indépendant du Lot 4](lot-4/README.md#décision-produit-du-14-décembre-2026)
fournit les états initiaux, les 39 points O07 ancrés et les preuves de banc.
Après livraison de R1 et réussite de la CI du SHA publié, reprendre les variantes
qui requièrent une restauration autonome avec un seul runtime admis.

- **J2.** Identifier le point O07 et son ancre. Vérifier l’absence de SQLite et de ses
  auxiliaires à destination, l’identité du schéma, l’empreinte et la préservation de la
  source. Prouver le démarrage en services seuls avant toute autorisation des passes.
- **J3.** Pour chaque jeu historique qui l’exige, effectuer deux restaurations sur deux
  destinations vierges distinctes. Comparer les dictionnaires, états et oracles des deux
  copies fermées avec le relevé initial. Garder les témoins incompatibles en quarantaine.

Le [dossier résiduel J2/J3](lot-4/restaurations.md) consigne la qualification des variantes.
Ces preuves relèvent du suivi de R1 et des variantes J2/J3 concernées. Les relever avant
de soumettre l’acceptation complète de ces deux besoins. La qualification MESS conserve
son propre périmètre et ses visas.

## Visa produit du 15 décembre 2026

Le produit approuve R1 sur la base du commit
`44768aaefdd2cfb5613826b64d7e2db05efae18a` et de la preuve Windows présentée.
La publication exige un pré-push exhaustif et une CI verte sur le SHA publié.
Les comptes dédiés d’exploitation, I01 et I03 restent ouverts sur le candidat MESS exact.

J2 et J3 restent à instruire avec les témoins et contrôles indiqués ci-dessus.
Le visa de R1 n’accorde aucun verdict sur ces variantes. R3 demeure bloqué et les
options B et C restent hors exécution. [Parcours de l’architecte organique](lot-3/procedures.md#parcours-de-larchitecte-organique-du-mess) ·
[Procédure et preuves O08 R1](../../operations/sqlite-restore-shared-runtime.md).
