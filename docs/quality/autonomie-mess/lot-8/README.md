# Lot 8 — Supervision et reprise sur banc

**Visa produit demandé pour les moyens indépendants du lot 8.** Cette revue du banc
Windows ne clôt aucun PBI MESS. Aucun PV du site, engagement de disponibilité ou GO.

| Décision attendue | Preuve et limite |
| --- | --- |
| 8a · Accepter la mesure locale de C6 | [Sonde et cinq tâches](supervision.md), [89 mesures brutes](mesures.md) et [contre-lecture](sonde.md). Confirmer sur poste distinct pendant redémarrage hôte. |
| 8d · Statuer sur la couverture du code de santé | [Inventaire R2](inventaire.md). Aucun externe métier supplémentaire sur les deux poses. Deux sources de santé nécessitent le package conservé. Décider si cette conservation suffit et signer la sélection de chaque instance. |
| 8e · Accepter les moyens R4, R6 et R7 dans leur portée | [Refus et protection](refus.md). Examiner la taille logique faute de quota dédié, le signal sur BUSY et le préfixe de diagnostic sous R1. |
| 8g et 8h · Accepter la chaîne technique et les cartes de refus | [O06 et MEP-065](reprise.md). Un retour, deux mauvais ancrages, défauts d’intégrité, point indisponible et panne du frontal. Le rapprochement des remises et les trois répétitions restent dus. |

## Ce qui conditionne la suite

- Lot 7, M1 pour les deux files en charge et en reprise, M3 pour la panne SMTP en 8c,
  L1 pour les journaux en R5. Les preuves de chaque scénario peuvent être consommées séparément.
- 8b puis 8d pour les trois captures et transferts en charge. **R3 reste bloqué** faute
  d’attribution de tous les commits C-n. Ni l’intégrité ni la présence des jalons ne
  lèvent le blocage de R5. Aucune autorisation de réaliser C.
- **TEC-16 F3 reste bloqué**. Les deux versions ont les mêmes migrations. R10 nécessite
  une paire authentifiée avec un écart réel et le diagnostic 21 de la précédente.
- Conserver les décisions I01/I03 et C11, l’admission du couple final, les visas propres
  aux clones, les preuves du lot 7, les créneaux réels et la qualification du SHA exact.
  [Backlog résiduel](../../../backlog/planning/mess-10-residuel.md) · [Arbitrages](../arbitrages.md)
  · [Conditions de sortie](../criteres-sortie.md).

## Banc et filiation

Les [deux remises du lot 3](../lot-3/tec-16.md) sont reproduites avec leurs SHA-256 et tailles
de ZIP exacts. Dans l’espace privé, rétablissement de 21 fichiers vides manquants dans la
copie temporaire d’arrivée et des six fichiers du runtime absents à partir du G-R vérifié.
Pour la précédente, reprise du document de rollback depuis Git et des identités Git et web
propres à cette version. Vérificateur indépendant épinglé, 698 fichiers par remise et
703 pour [O08 R1](../lot-4/restaurations.md). Runtime de banc unique CPython 3.13.17,
34 fichiers conformes à l’inventaire du lot 4, 15 wheels hors ligne et Django 5.2.19.

Adaptations de banc hors des packages, à conserver dans la lecture des résultats.
Le pilote de préparation appelle les modules de distribution depuis le poste de projet
et les processus installés avec le Python privé. Les tâches Windows utilisent le jeton
interactif selon le montage du lot 4, y compris à la mise à jour. Caddy écoute sur la
boucle locale avec certificat temporaire, sans modification du magasin de confiance.
La preuve ne couvre ni les deux comptes de service hors session, ni les ACL du site,
ni une remise SMTP. Après les essais, cinq groupes de cinq tâches absents du Planificateur,
ports contrôlés libres à l’arrêt, bases et runtime relus. Les échecs restent isolés.

## Bordereau privé

Sous ACL dans l’espace projet `autonomie-mess-lot-8-20261229`, conserver les deux ZIP
séparés et le dossier `lot8-prive.zip`. Contrôler taille et SHA-256 avant extraction dans une
racine privée neuve. Distribuer les ancres par un canal distinct des fichiers privés.
Ne publier ni secrets, ni contenu de base, ni chemins et identités de comptes.
Les décisions de test expirées restent des pièces historiques.

Archive vérifiée, 285 570 156 octets et 20 653 entrées. SHA-256
`c37224c34a163fcd14d6175ba88ddcb82f46456c5ca8fc12dc6f3d8533536af7`.
Les sockets d’administration locales sont exclues de l’archive.

| Variante | Dans `pieces/` | Dans `banc/` |
| --- | --- | --- |
| C6 | `c6.txt`, `c6-*.json`, `sonde-example.json` | `u1/ctrl` et base |
| R2 et R7 | `reconciliation.json`, `ctrl.json`, `delta.json` | `ctrl/backups`, `delta/backups` |
| R4 et R6 | `r4f*.json`, `o08-*.json` | `r4/backups`, décisions et destinations préfixées par d |
| R8 | `u2-anchors.json`, `marker-*.json`, `back-report.json`, `back-proof.json` | `u2/ctrl`, `u2/backups`, `back/ctrl`, données de la source et du clone |
| R9 | `tamper.json`, rapports et preuves de refus, `u5-upgrade.json`, `final-check.json` | `badtrace`, `badid`, `altered`, `missing`, `u5` et diagnostic initial `u4` |

Lire les rapports avec les procédures publiées. Les pilotes privés documentent le montage
et ses chemins de préparation. Ne pas les exécuter sur une pose réelle. Refaire les calculs,
contrôler les manifestes et comparer les témoins sur copies privées avant tout réemploi.


## Préparation du 29 décembre 2026

- Périmètre de banc à partir de `5bd7858` pour C6, inventaire R2, R4, R6–7 et partie indépendante de R8–9.
- Objectif de la revue produit, rendre les mesures et les refus vérifiables avant la convergence des lots.
- Effets attendus sur copies G-R fictives exclusivement, avec réemploi des moyens Windows des lots 3, 4 et 6.
- Risques de confusion entre versions, faux succès après interruption, perte de témoins et effets SMTP.
  Isoler les données et habilitations, couper les producteurs, borner chaque geste, conserver les preuves
  privées et la maintenance en cas d’incident. Aucune bascule, sortie SMTP ni modification de package livré.
- Vérification progressive selon la [matrice 072](../../mep-072/matrice.md). Contrôler ancres, schéma,
  FK et intégrité puis O07/O08 en succès et refus, le cycle et la sonde HTTPS pendant arrêt et retour,
  puis les phases O06 et 065 accessibles. Relever toute adaptation du banc et tout prérequis absent.
  Rapprocher les états à froid et vérifier le retrait des moyens temporaires. Aucun PV de site.
- Plan de livraison documentaire, liens, cohérence, lignes et secrets. Les essais d’exploitation portent
  sur les remises existantes. Aucun changement applicatif, de schéma, de contrat, de script distribué
  ou de parcours React ne justifie les suites de développement ou Playwright pour ce diff.

## Revue documentaire

La préparation a précédé les essais. Relecture du README, des règles, de la charte, de la DoD,
de la stratégie de tests, des fondamentaux, du contrat API et OpenAPI, des guides O03, O06–08,
des protocoles 071/072 et des visas antérieurs. L’écart d’inventaire est soumis à arbitrage.
Les sources, contrats, migrations, packages distribués et parcours publics restent inchangés.
Les deux exemples Python de la fiche C6 ont été exécutés sur le banc. Deux réponses valides
et une erreur TLS sous un autre nom ont été observées. La contre-lecture retrouve les centiles
et refuse une ligne retirée, un trou signalé et une série sans retour. La revue de banc
ne vaut pas acceptation humaine. Livraison documentaire par le pré-push et la CI du SHA publié.
