# Préconditions techniques du Lot 4

[Entrée du dossier](README.md) · [Plan des lots](../plan-realisation.md#suites-conditionnelles-par-capacité-commune) ·
[Jeux MEP-030](../../functional-acceptance-data.md) · [SQLite et témoins](../../mep-072/protocole.md)

## Démarrage sur banc

Le produit approuve le principe du démarrage du Lot 4 sur poses neuves, O07 et copies fermées.
Le [mandat soumis](../mandat-lot-4.md) requiert un feu vert distinct, une remise de travail
authentifiée à schéma stable et un banc isolé autorisé. Réserver le runtime privé compatible,
les chemins et le stockage mesuré. Utiliser une référence du
[couple TEC-16 préparé](tec-16.md) comme base de travail pour le graphe post-0011 et relever
le SHA complet et l’ancre de la version effectivement posée. Les versions 0.0.0 ne suffisent
pas à identifier le schéma. Les deux remises ont les mêmes 43 fichiers Python de migration,
initialisateurs inclus. Le banc O08 historique observe 56 lignes dans `django_migrations`,
dont `journals.0011_organization_origin`, les deux colonnes et index d’origine. Relever le
plan vide, l’intégrité et les FK sur chaque base initialisée de référence. Le candidat
de recette est gelé lors d’une décision ultérieure.

| Montage | Topologie, procédure et preuve |
| --- | --- |
| Socle vierge G0 | Instance physique propre, code identifié, JSON v1 fictif sous ACL, ports libres et distincts, une SQLite absente. Poser MEP-060/061, initialiser via 062 et bootstrap explicite, retirer le bootstrap, collecter les statiques, diagnostiquer et relever l’inventaire. |
| Constructions indépendantes | Deux poses vierges successives avec le même runtime de banc. Réutiliser l’ordre des gestes métier autorisés, relever alias, ID réels, périmètres Alpha/Beta, résultats calculés et UTC. Comparer les états normalisés et les invariants. Les identifiants générés et les horodatages peuvent demander un rapprochement. |
| Clones positifs et négatifs par fiche | Une instance ou réinitialisation autorisée par état muté, refus ou calendrier indépendant, sans partage de base ni d’auxiliaires. Racines privées pour contrôle, données, secrets, statiques et journaux. Choisir une pose neuve pour les préparations répétables. Identifier séparément les états inaccessibles à l’écran ou les témoins invalides. |
| Copies fermées pour E1–E3 | Produire un lot par point de gel via O07, vérifier à la capture et après transfert. Sur une copie vérifiée, utiliser l’instrument de lecture avec permis et ACL de lecture. Rattacher les extraits strictement nécessaires à l’ID, au lot, à l’empreinte et au scénario. Mesurer l’absence de modification de la copie. |
| Restauration opératoire | O08 exige un clone approuvé, le même contenu applicatif et runtime, un chemin destination admissible et une base absente. Retenir R1 tant que le montage de l’unique runtime n’est pas résolu. MEP-065 peut être étudié dans son parcours O06 complet, lié à sa trace. Les points O07 ne sont pas remplacés par une copie brute du fichier actif. |
| Jeux datés et messagerie | Fixer le jour D, le fuseau Toronto et les passes réelles. Réserver D−1, D et futur selon la fiche. Scinder les états avec et sans matérialisation. Utiliser uniquement adresses, expéditeur et relais fictifs autorisés. Conserver l’heure, les preuves d’acceptation et la distinction avec la réception. |

Avant toute écriture, vérifier le [budget par volume](topologie.md#capacité-à-réserver-par-volume)
pour les copies en parallèle ou en rotation, les lots conservés et la quarantaine. L’installateur,
l’opérateur, le compte API/workers, le frontal et les lecteurs de preuves ont les [droits
définis pour leurs racines](topologie.md). Garder tâches et SMTP suspendus pour les montages
qui l’exigent. Définir le gel, les critères de comparaison, l’origine des copies et la rétention
avant de produire les témoins. Faire vérifier chaque jeu normal par une seconde constitution
ou la restauration vérifiée prévue par sa fiche.

## Lots et visas indépendants

- En banc projet, pose neuve, fiches de constitution reproductibles, contrôle de schéma, capture
  O07 et relecture de copies fermées peuvent commencer après feu vert de lancement et autorisation
  du banc. Le nominal TEC-16, F3, R3 et C11 ne conditionnent pas ces gestes. Leur résultat
  reste une préparation de jeux fictifs.
- Les preuves J2/J3 qui exigent O08 direct et les deux restaurations sur le montage à runtime
  unique restent liées à R1. Distinguer dans les fiches la constitution rejouable par pose
  neuve et le retour à un état restauré. Garder les variantes dépendantes en attente.
- Les gestes qui dépendent de fonctions instrumentées nécessitent le permis et la compatibilité
  071 pour les fonctions effectivement employées. Les gestes opératoires sans instrumentation
  peuvent avancer selon le lot autorisé.
- Toute recette MESS requiert I01, I03, le candidat exact qualifié, le dossier P0 et les
  droits/flux correspondant au scénario. Les valeurs C11 restent dues au site si requises.
