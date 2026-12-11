# MEP-069 — Protocole de recette des évaluations et de la notation

**Préparation approuvée sur le principe le 11 décembre 2026. Ouverture bloquée.**
MEP-069 reste **Ouvert**, date **N/A**.
Base documentaire vérifiée sur `origin/main` à `d1b64d2fc6e05459f44ae04bba52c091710c9f1c`.
Le SHA et le package du candidat seront consignés dans le [PV](pv.md).

## Autorités et ouverture de la recette

Le [contrat F19](../../backlog/source/mess/f19.md#mep-069--vérifier-les-parcours-dévaluation-et-de-notation),
le [cahier MEP-030](../functional-acceptance-evaluations.md), le [cahier MEP-067](../ux-acceptance.md)
et la [DoD](../definition-of-done.md) font autorité. La [matrice](matrice.md) relie les observations
à leurs critères. Chaque action, variante et refus du cahier FON-08 à FON-13 reste à exercer.

| Condition d’ouverture | Pièce attendue |
| --- | --- |
| Dépendances F19 | PV et décision MEP-068 ainsi que dépendances MEP-030, 067, 044, 013, 045, 017, 049, 018, 050, 051, 019, 052 et 053 vérifiées dans les registres [expérience](../../backlog/tracking/mess-e02.md) et [recette](../../backlog/tracking/mess-e04.md). Les acquis de développement sont référencés dans la matrice. |
| Candidat exact installé et environnement disponible | Version, SHA complet, manifeste, package et empreinte, preuve d’installation [MEP-032](../mep-032/protocole.md) et correspondance avec le candidat couvert par MEP-068. Faire constater tout écart par la recette avant d’exécuter. Préserver les décisions I01 et I03, ouvertes selon le [protocole MEP-068](../mep-068/protocole.md). |
| Moyens de recette | Instance isolée, accès distincts, jeux fictifs, clones identifiés, navigateur(s), écran tactile ou émulation selon MEP-067, relais et boîte de recette, worker existant, exploitant habilité et zone protégée pour les pièces. |
| Revue de préparation | Arbitrages du 11 décembre consignés dans ce dossier. Vérifier les moyens locaux et documenter tout nouvel écart dans le PV. |

Une condition d’ouverture absente bloque l’exécution qualifiante. Une variante indisponible
après ouverture est consignée **Bloquée**, avec la pièce ou le moyen manquant. La mise en place
des exécutions et les preuves de cette préparation sont deux étapes du [PV](pv.md).

Les travaux d’administration MEP-033 et de résultats MEP-070 conservent leurs propres PV.
Une pièce commune peut être référencée avec son contexte et sa pertinence, notamment pour FON-08/09.
Les préparations d’installation MEP-032 et hors ligne MEP-068 sont des entrées en lecture.
Le [registre fonctionnel](../../backlog/tracking/pbis.md) confirme la réalisation de PLAN-002, PLAN-005, NOTIF-002 et PASS-003.
Les recettes techniques de charge, de concurrence SQLite, d’incident SMTP, de restauration et de
rollback relèvent des cahiers techniques. TEAM-007, PLAN-003, PLAN-004, PASS-002 et NOTIF-003
restent hors des parcours attendus. La reprise de saisie PASS-001 et l’édition pour réaffectation
USER-004 demeurent dans FON-11 et FON-13.

## Jeux et ordre de passage

Reprendre les [jeux G0 à G3, G5 et G6](../functional-acceptance-data.md) et les règles de preuve de MEP-030.
Préparer les cas via le produit ou sur un clone fictif préparé et inventorié par l’exploitant.
Sur candidat installé, utiliser les interfaces existantes et le worker prévu par le contrat.
Les fixtures publiées documentent les jeux et les gestes des validations acquises.

- **G0/G1.** Comptes séparés par rôle et par contexte navigateur. Superadmin global `rec-sa`,
  Admin Alpha `rec-admin-a`, Coach assigné `rec-coach-a`, Coach non assigné `rec-coach-autre`,
  Viewer Alpha `rec-viewer-a`, équipe A/B Alpha et équipe, comptes et modèle Beta pour les refus de périmètre.
  Conserver un Admin actif dans chaque organisation et prévoir un second Superadmin fictif actif
  avec adresse pour le refus R7. Relever son ID avec l’exploitant habilité.
- **G2.** Modèle Recette v1 avec Collaboration et Livraison. Repères de Collaboration à 0 « Absent »,
  5 « Partagé », 10 « Maîtrisé ». Livraison sans repères. Réserver le Modèle vide et un brouillon
  non utilisé. Après copie, Collaboration v2 et repère 5 « Partagé v2 ». Noter les IDs générés.
- **G3.** Préparer un run vierge pour FON-11, un run distinct avec toutes les notes sauvegardées
  `[0, 10]` pour FON-12 et une complétion `[0, 10]` sur une version admissible pour FON-13.
  La complétion Coach de FON-12 peut servir à FON-13 après conservation des preuves FON-12.
  Pour FON-09, réserver une attente v1 jamais démarrée, une v1 en cours partiellement notée,
  une v1 en cours entièrement notée pour le refus de première finalisation, et une v1
  déjà complétée et révisée. Préparer le Modèle suppléance et des runs distincts pour
  Superadmin, la réaffectation, le clavier, le toucher et la simulation de sauvegarde.
- **G5/G6.** Isoler l’échéance récurrente et les témoins actifs/archivés selon les variantes de la
  matrice. Relever la date de référence du backend et la date locale d’affichage. Conserver les
  événements Journal par ID et horodatage avec les états avant/après.
- **PLAN-005.** Sur le clone dédié, créer vingt équipes actives Alpha et une archivée. Sur une
  active, faire une complétion par suppléance, avec Admin comme auteur et Coach comme
  responsable prévu, puis modifier l’affectation du plan. Utiliser un modèle historique
  différent du modèle du lot. Réserver une équipe sans historique et une dont le dernier
  responsable est devenu inadmissible, avec un responsable admissible dans une complétion plus
  ancienne. Sur un autre jeu de trois équipes, créer un plan actif en doublon pour l’équipe
  médiane et un second modèle validé pour corriger cette seule ligne. La
  [fixture publiée](../../../frontend/e2e/planning-multiple-fixture.ts) fournit une preuve de développement.

Exécuter FON-08, planifier (FON-10), puis exercer la sauvegarde et la reprise de FON-11 sur son run.
Exécuter FON-12, puis FON-13 sur la complétion admissible prévue. Après ces opérations,
FON-09 observe l’archive v1 et le démarrage sur v2. Exercer les variantes sur leurs jeux dédiés,
en isolant les cadences et couples équipe/version. Consigner l’ordre, les états initiaux, les
clones et les IDs dans le PV.

## Comparaison et persistance

1. Avant chaque geste, relever rôle et périmètre, URL/méthode, ID d’objet, état métier, données
   pertinentes et compteurs. Pour une mutation, capturer la réponse puis refaire un GET autorisé
   de l’objet et de la liste après rechargement. L’Admin compétent vérifie l’intégrité après
   un refus d’accès lorsque l’acteur refusé ne peut relire l’objet.
2. Pour les passations, comparer organisation, équipe, planning, échéance, famille, version exacte,
   assigné historique, run, état, questions ordonnées, textes, IDs et lignées, repères et scores
   (y compris `null` et `0`). Comparer `completed_by`/`completed_at`, `revised_by`/`revised_at`
   et leurs libellés à l’écran. Relever flags et droits à part, car l’archive peut les faire évoluer.
   Pour les champs internes absents de la réponse, demander un relevé en lecture seule à l’exploitant
   sur le clone et indiquer la source exacte. Signaler toute preuve requise indisponible.
3. Pour les plannings, comparer la paire équipe/version, l’assigné, le mode, les dates, les
   occurrences, intentions et événements liés. Pour le SMTP, joindre le relevé expurgé du
   relais/boîte avec horodatage et identifiant corrélable. Garder distincts intention, remise
   observée et résultat HTTP. Conserver avant/après les dates, états et compteurs protégés.
4. Faire la reprise dans une page rechargée ou un nouveau contexte authentifié du même rôle.
   Pour un refus, vérifier le code, le motif et l’absence de mutation ou d’événement de succès.
   Reprendre la procédure API MEP-030 (session/CSRF valides, corps issu du schéma ou d’un nominal).
   Expurger cookies, jetons, mots de passe, adresses réelles et liens sensibles avant archivage.
5. Joindre captures, vidéos et observations UX aux pièces serveur correspondantes, avec horodatage,
   rôle et IDs. Identifier les simulations comme telles. La simulation 400 de FON-11/UX-08
   s’exerce sur clone et complète les vrais refus d’invariant. Elle fournit une preuve des états
   de saisie, du réessai et de la relecture après réponse réussie.

## Arbitrages validés le 11 décembre 2026

| Référence | Décision produit et application |
| --- | --- |
| FON-11 à FON-13 | Préparer les états G3 distincts. FON-11 observe notamment `[null, null]`, `[5, null]`, `[5, 0]`, `[6, 0]` et `[10, 0]`. FON-12 finalise `[0, 10]`, avec verrouillage, idempotence et suppléance. FON-13 révise `[0, 10]` en `[1, 9]` tant que la version l’autorise. |
| FON-10 · Superadmin | Appliquer [R7 du contrat d’isolation](../../architecture/organization-isolation.md). Un Superadmin peut s’affecter lui-même. Un Admin désignant un Superadmin ou un Superadmin en désignant un autre reçoit 404. Vérifier les deux refus sur une paire équipe/version disponible en remplaçant seulement le responsable. |
| FON-09 · PASS-003 | Conserver les protections d’archive. La lecture historique et les opérations idempotentes autorisées relisent l’état existant. La sauvegarde, la première finalisation et la révision sont refusées. |
| Exécution MESS | Utiliser le dossier embarqué et le candidat installé avec des moyens internes. Confirmer le dispositif ci-dessous avant l’ouverture et reporter les manques dans le PV. |

Les mentions historiques de MEP-013/045 dans MEP-030 sont conservées. Le registre courant les
donne réalisés. Soumettre au produit toute divergence nouvelle, avec référence, cellules
affectées, décision et date. Une cellule critique sans preuve empêche le verdict **Conforme**.

## Mode opératoire hors ligne au MESS

1. Remettre une copie locale datée des trois fichiers et des références nécessaires, avec liens
   relatifs conservés ou sommaire indiquant les fichiers et sections hors ligne équivalents.
   Embarquer F19, DoD, MEP-030 (cahier, FON-04, FON-08–13 et jeux), MEP-067, R7, contrats
   de la matrice, O04, PV d’entrée MEP-032/068 et preuves ou planches retenues pour la
   comparaison. Relever les révisions et vérifier l’ouverture des pièces sur le poste de recette.
   Les liens GitHub et les tests de développement documentent la provenance des acquis publiés.
2. Depuis le poste client autorisé, ouvrir l’URL HTTPS interne et préparer les jeux via
   Utilisateurs, Modèles, Planification et Évaluations. Vérifier chaque rôle dans un profil séparé.
   Pour un jeu déjà constitué, rapprocher SHA, clone, dates, états et IDs de l’inventaire avant usage.
3. Ouvrir le panneau Réseau et conserver les entrées à travers le rechargement. Lire les GET du
   candidat et le contrat à l’URL interne `/api/schema/` ou dans Swagger local. Pour un vrai
   refus, utiliser le renvoi avec édition du navigateur autorisé ou le client HTTP interne
   validé. Partir d’un nominal capturé sur un jeu témoin ou du schéma local, modifier la seule
   donnée du refus et envoyer une fois avec la session et le CSRF du rôle testé. Pour un refus
   de rôle, reprendre le corps et l’URL dans le profil de ce rôle avec son propre CSRF.
   Relever code, motif et relecture autorisée. Un refus CSRF ne valide aucune cellule métier.
4. Pour le calendrier et le courriel, l’exploitant observe les tâches posées `due` et
   `notifications` selon [O04](../../operations/operations-lifecycle.md#o04--smtp-et-échéances).
   Capturer l’état initial, laisser agir le mode de lancement prévu, relever l’heure et la
   sortie, puis relire les objets et rapprocher les intentions du relais ou de la boîte de
   recette. Le Superadmin peut consulter états, tentatives et dates dans l’administration
   technique locale. La remise s’atteste avec une pièce du relais ou de la boîte.
5. Pour l’UX, utiliser le navigateur approuvé, l’inspecteur, le zoom natif et un dispositif
   tactile pour les gestes manuels. Relever thème, palette, viewport, mode d’entrée,
   couleurs et ratios selon MEP-067. Enregistrer les pièces dans l’espace interne du PV,
   avec IDs et horodatages, et relire les références visuelles copiées localement.

La recette utilise le navigateur installé, le produit, les tâches d’exploitation et les canaux
de preuve internes. Les fixtures sont des références. L’exécution se déroule sans Codex,
sans Internet, sans checkout de développement et sans lancement de Playwright.

## Moyens indispensables à confirmer avant ouverture

| Détenteur | Moyen et preuve de disponibilité | Cas bloqués en l’absence |
| --- | --- | --- |
| Responsable de recette | Copie locale et lecteur pour dossier, pièces d’entrée et comparaisons visuelles. Client autorisé capable d’envoyer une requête same-origin authentifiée avec le CSRF du rôle. Vérifier la lecture d’un GET et la préparation d’une mutation de refus. | Ouverture si dossier ou prérequis indisponible. Refus API si aucun moyen d’envoi authentifié n’est admis. |
| Exploitant du candidat | Clones datés et inventoriés pour les échéances dues et les intentions déjà persistées protégées, avec témoin actif. Fournir dates, IDs et procédure approuvée de constitution. Un clone fourni ou une procédure admise reste nécessaire pour les origines lacunaires et les états anciens indisponibles par l’interface courante. | Variantes récurrentes, PLAN-002 et NOTIF-002 concernées. |
| Exploitants applicatif et SMTP | Traces des tâches, relais et boîte. L’API de passation expose question source, scores et repères. L’administration montre l’état de file. Pour les lignées exactes et les références d’origine des intentions absentes de ces vues, fournir des extraits bornés aux IDs du jeu, en lecture seule sur le clone, avec source et relevés horodatés avant/après. Procédure et accès aux extraits à confirmer. | Lignées FON-09, provenance NOTIF-002 et preuve de remise si le relais ou la boîte manque. |
| Responsable de recette et exploitant | Moyen local autorisé et vérifié pour simuler un HTTP 400 sur la seule sauvegarde FON-11/UX-08 et le refus de préférence UX-04, sur clone et sans toucher à la version installée. Montrer le refus simulé, le lever, réessayer et relire l’état. Aucun mécanisme de simulation local n’est attesté sur cible. | Variantes simulées FON-11/UX-08 et UX-04. Un vrai refus métier ou un blocage réseau ne valide pas la simulation. |
| Responsable de recette | Dispositif tactile, capture locale et méthode de mesure utilisables sur le poste. L’émulation couvre la cellule de notation prévue par MEP-067. | Cellules tactiles manuelles, mesures et captures requises si le moyen manque. |

Renseigner dans le PV la disponibilité, la pièce, son détenteur et les cellules bloquées.
Ces moyens restent à vérifier sur le candidat exact.

## Revue d’impact de la préparation

Le périmètre local couvre les trois Markdown de MEP-069 et leurs liens vers les cahiers, les contrats
d’architecture et les dossiers de preuve. Les acteurs, jeux, oracles et refus sont rapprochés
des sources et les arbitrages approuvés sont reportés ci-dessus. Le README public, la charte et la stratégie
de tests gardent leur usage actuel, puisque la préparation ne change aucune capacité ni parcours
exposé. Les contrôles applicatifs, d’intégration, de contrat, E2E, de migration et de couverture
sont sans objet pour ce diff documentaire. La DoD du futur verdict de recette reste à instruire
avec les preuves du candidat exact.
