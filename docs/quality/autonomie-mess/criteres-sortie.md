# Conditions de sortie et répétition générale hors ligne

[Inventaire](inventaire.md) · [Matrice des besoins](matrice.md) · [Lots et arbitrages](plan-realisation.md)

**Inventaire approuvé et publication documentaire autorisée.** L’approbation porte aussi sur le principe
du plan. Les huit PBI restent Ouverts, date N/A. I01, I03 et C11 restent ouverts.
L’opérateur doit pouvoir effectuer la séquence complète, reconnaître un refus, préserver la preuve
et revenir à un état sûr avec la seule remise et les ressources approuvées.

## Du chantier d’inventaire aux deux mandats d’étude

Clore l’inventaire après publication documentaire, CI réussie sur le SHA exact et synchronisation sûre
de `main`. Soumettre les [deux mandats](plan-realisation.md) pour lancement. Deux lots actifs au maximum.
Mutualiser les procédures et configurations. Aucun développement, essai cible ou changement de contrat
n’est autorisé. Examiner les résultats suivants avant de décider des compléments.

- **Lot 1.** Fiche par ordre et par effet C-n, pièces réutilisables, lacunes et limites. Séparer retour HTTP,
  valeur durable finale, commit individuel et position par rapport à la copie. Présenter options, coûts
  et influence sur la mesure. Aucune journalisation transactionnelle permanente, modification SQLite
  ou réduction de protection.
- **Lot 2.** Concordance des packages, ancres, migrations, schémas et chemins sous la contrainte d’un
  unique runtime Python privé admis. Conclure sur la disponibilité d’une paire authentifiée présentant
  un écart réel, sans migration artificielle. Distinguer admissibilité du nominal et du refus TEC-16 F3.

Un constat d’impossibilité motivé et chiffré peut conclure une étude. Il laisse la variante en cause
bloquée et doit être soumis au produit avant toute suite technique.

## 1. Avant d’engager la répétition générale

Le responsable de recette et le relecteur examinent les pièces ci-dessous. Pour chaque ligne,
consigner référence, version, résultat du contrôle, responsable, réserve et décision. Un moyen indispensable
absent empêche la répétition complète. Un essai partiel peut éclairer une décision, avec sa portée indiquée.

| Condition d’entrée | Preuve à exiger du projet sur banc isolé |
| --- | --- |
| Couverture | Chaque ligne et sous-variante des huit matrices est reliée à un moyen de la matrice commune, une procédure figée, un témoin et une pièce attendue. Arbitrages tracés, dont F6, F15, C4, R1–3 et R10. |
| Remise pilote | Version et SHA du banc, deux packages authentifiés de répétition avec leurs reçus, liste des migrations et compatibilité, preuves de sélection et d’intégrité. Références distinctes du futur choix final. |
| Environnement | Hôte vierge, destinations restaurables, stockage suffisant pour sources, lots, journaux et preuves. Identités et ACL exercées, horloges, flux autorisés et règles de coupure vérifiés. Autorités du banc désignées. |
| Runtime | Une seule distribution privée admissible par hôte, préprovisionnée, vérifiée selon le cadre autorisé du banc. Versions et limites documentées. Aucun Python de contribution substitué à I01. |
| Instruments | ZIP 071 intact, compléments approuvés séparément, versions, empreintes, sources de confiance, notices et plans par clone. Essai nominal, véritable refus et arrêt borné pour chaque moyen à risque. |
| Données | Chaque état G0–G6 et G-A/S/N/J/R requis peut être reproduit, contrôlé et retrouvé. Inventaires d’alias, ID, rôles, relations, dates, états, volumes, témoins protégés et négatifs séparés. |
| Épreuves hors écran | Lecture indépendante avant/après, contrôles des textes et origines, incident de service avec statut observé, frontières TLS/proxy et CSRF, traces SMTP, arrêt ciblé, purge, barrières, ordre C-n et schémas démontrés dans la portée requise. |
| Disponibilité et retour | Créneaux réels réservés, comptes distincts, relais confiné et boîtes, droit de lecture des traces, sauvegarde et restauration témoin réussies avant geste destructif, procédures d’urgence testées. |
| Opérateur tiers | Personne n’ayant pas conçu les moyens, observateur, exploitant habilité et relecteur identifiés. Remise utilisable en lecture locale, aucune instruction orale indispensable. |
| Dossier de preuve | Trame P0, exemples de refus et de retour sûr, PV vierges, bordereau d’empreintes et zone privée sous ACL. Un second lecteur sait retrouver une pièce depuis une variante et inversement. |

Les habilitations de banc couvrent exclusivement le banc. Les [réserves I01 et I03](../../operations/installation-prerequisites.md)
restent du ressort du MESS. Documenter les différences entre banc et cible. C11 ouvert interdit de promettre
des objectifs non décidés. Une exigence de site décidée devient une entrée de la variante correspondante.

## 2. Contenu à remettre à l’opérateur de répétition

- **Entrée locale.** Sommaire par PBI et scénario, ordre des opérations, glossaire des chemins et variables,
  version, taille, empreinte de chaque pièce et liste des références de traçabilité sans action requise.
  Conserver une arborescence documentaire à côté des packages et du ZIP 071. Fournir des renvois locaux
  équivalents pour tout lien indispensable, y compris preuves historiques et planches visuelles retenues.
- **Corpus.** [Huit dossiers et PV](inventaire.md), contrats [MEP-030](../functional-acceptance.md),
  [MEP-031](../technical-acceptance.md) et [MEP-067](../ux-acceptance.md) avec leurs fiches détaillées,
  jeux, décisions, DoD, permissions, provenance et règles de conservation. Joindre les guides
  [028](../../operations/installation-guide.md), [066](../../operations/operations-guide.md), 024, 025,
  063, O01–O08, 065, [CHG](../../operations/operations-load-protocol.md), [REP](../../operations/operations-continuity.md),
  notices des instruments et procédure d’accès au schéma et à Swagger locaux.
- **Par variante.** Une fiche avec acteur et identité OS, droits, clone, état de départ, valeurs de site
  à renseigner, commande exacte ou geste illustré, durée et borne d’arrêt, codes attendus, comparaison,
  preuve à conserver, diagnostic par phase, retrait du dispositif et R0. Les opérateurs renseignent les
  paramètres approuvés. Le projet fournit les plans, requêtes, contrôles et procédures prêts à appliquer.
- **Séparation.** Remettre les ancres et le vérificateur indépendant par canal de confiance. Transmettre
  à part configuration, permis, accès, PKI, données, lots et témoins négatifs sous droits minimaux.
  Ne placer ni preuve ni pièce additionnelle dans une archive authentifiée, un lot O07 fermé ou sa copie.

## 3. Déroulé d’une répétition complète

1. **Partir sans assistance.** L’opérateur reçoit uniquement les éléments contrôlés. Interdire Internet
   avant la pose et pendant toute la campagne, y compris côté client. Vérifier les témoins de visibilité
   et de blocage. Aucun assistant IA, checkout Git, environnement de développement, Node/npm, Docker,
   deuxième Python, téléchargement ou compilation sur cible. Utiliser Windows, PowerShell, navigateur,
   composants admis et dépendances locales du package. TEC-17 est produit en amont et relu hors ligne.
2. **Poser et utiliser.** Refaire 032 sur état vierge, ses contrôles de relance et refus sur copies.
   Après constat de pose, parcourir 068 depuis un profil froid jusqu’à R0, avec traces continues,
   échéance due et remises réelles. Distinguer les défauts constatés A1/A2 ou R1/R2 des contre-épreuves
   contrôlées. Ne pas introduire de dépendance extérieure pour créer un défaut.
3. **Exercer les parcours.** Sur clones indépendants, dérouler 033, 069 et 070, refus inclus.
   Pour reprendre FON-17, vérifier SHA, installation, configuration utile, rôles, états, date D et pièce.
   Établir les attendus des résultats depuis les faits persistés avant lecture API puis UI.
   Pour FON-15, séparer Analyse qui conserve la restitution et ouverture directe qui force Graphique.
   En 15c, A3/v2 admissible passe de 6 à 5, A=2→0→5 et B=8→7. Vérifier ID, rang, date initiale,
   provenance et nombre de points inchangés. Sur clone indépendant, exiger le refus PASS-003 de
   révision de A2/v1 archivée et l’absence d’effet. Garder les deux verdicts séparés.
4. **Exercer les observations UX.** Vérifier les vingt combinaisons thème/palette prévues, les dix choix,
   les couleurs composées, le focus et les seuils 4,5:1, 3:1 et 1,15:1 selon leur usage. Mesurer aux tailles
   du cahier, dont faible hauteur et passation étroite, zoom natif 100 → 200 → 100 et débordement.
   Distinguer tactile manuel et émulation de notation. Conserver les états avant, refus, réessai et succès.
5. **Sécurité.** Sur 034, constater le nominal de chaque frontière avant sa variation. Tester une cause
   par copie. Documenter séparément client, frontal, pair et application. Pour 11.1, reprendre I2 seulement
   si les deux files, tâches, réception, topologie et jeu concordent. Exercer les incidents, la purge
   et ses refus sur clones dédiés avec les autorisations correspondantes.
6. **Concurrence.** Séparer 08, les 21 ordres de 09, les neuf passages de 10-N et les quatre variantes
   de 12. Laisser les workers prévus en nominal, les suspendre pour les injections selon la fiche.
   Relever le calendrier et l’identité des cinq tâches, sans chevauchement ni rattrapage en rafale.
   Conserver les observations du client indépendant pendant le redémarrage de l’hôte.
7. **Reprise.** Trois chaînes de capture sous charge puis restauration du lot de même index.
   Trois autres sources pour O06 puis retour sur précédente. Collecter A, B, U selon la chaîne,
   les commits concurrents, les externes et la disposition SMTP. Vérifier les quatorze refus F1–F3,
   F1–F6 et F1–F5 de TEC-14, 15 et 16, avec leurs sous-cas et copies propres.
   Distinguer refus de schéma, de provenance, d’intégrité et de point. Aucune bascule réelle.
8. **Conclure à deux.** Faire reconstituer une exécution, un refus et une interruption depuis les seules
   pièces. Toute intervention d’un concepteur, improvisation de commande ou preuve introuvable est un écart
   d’autonomie. Corriger en amont après accord et répéter les étapes dépendantes sur état initial vérifié.

## 4. Arrêt, diagnostic et remise en état

| Signal ou phase | Conduite et preuve avant reprise |
| --- | --- |
| Ancre, admission, chemin, espace ou droit invalide | Arrêter au premier contrôle. Relever phase, identité, code et absence d’effet. Codes 10–12 pour configuration, admission ou pose si 025 est atteint. |
| Perte, fuite, effet partiel, doublon, erreur inattendue, injecteur bloqué | Fermer les entrées et les départs, garder le filtrage, arrêter l’instrument selon sa fiche, libérer les verrous, joindre les seuls pairs possédés. Préserver les fichiers et auxiliaires. |
| Timeout ou BUSY | Suspendre les actes masquant l’effet. Conserver appel, corrélation, diagnostic natif et état durable. Aucun rejeu automatique. Timeout 30 s et drainage 60 s de CHG distincts du délai de service O02. |
| Échec de service | Appliquer O02 et vérifier tâches, processus, ports, connexions et files. Examiner Planificateur, codes 20–23 ou 30–33 de 025 selon phase. Rétablir configuration autorisée et confiance avant O01/O03. |
| SMTP incertain | Selon O04, acceptation démontrée → clôture sans renvoi. Absence démontrée → action dédiée si encore éligible. Indécidable → suivi sans renvoi. Maintenir les protections d’archive. |
| Purge interrompue | Désactiver le déclencheur de test, vérifier reçu et curseur en base, lots validés et intégrité. Reprise sur le même UUID seulement sous politique et autorisation valides. Isoler toute copie négative. |
| Capture ou mise à jour interrompue | Isoler l’incomplet, préserver source, traces, lots et marqueurs. Examiner la phase O06 et le couple effectif dès migration. Refuser 065 sans trace achevée et ancrée. |
| Fin de variante | Retirer les seuls profils temporaires, révoquer les sessions, conserver les rotations approuvées. Contrôler santé, ACL, métier, intégrité et files. Maintenir les trois tâches suspendues après reprise. Sans visa R0, isoler et repartir sur clone sain. |

## 5. Décision de sortie

Un enregistrement par scénario, rôle, variante, ordre et répétition relie campagne, SHA, version, clone,
instrument, paramètres non sensibles, prévu, observé, preuve et signataires. Indiquer les sources UTC,
écarts d’horloge et durées monotones. Conserver les traces expurgées et empreintes non sensibles sous ACL
pour la durée décidée. Exclure cookies, secrets et leurs empreintes, jetons, liens signés, corps SMTP,
captures réseau brutes et données réelles. Référencer séparément les pièces privées et leur détenteur.

- Charge évaluée par fenêtre de départ, drainage et appels franchissant les bornes identifiés.
  Recalculer n, P50/P95 au rang supérieur et maximum par type et issue. Signaler les trous.
  Aucune extrapolation d’un débit nominal depuis une fenêtre interrompue.
- Reprise mesurée du déclenchement au dernier contrôle réussi de service et données. Rapporter aussi
  l’écart entre incident et dernier commit retrouvé, les absences autorisées, les incertitudes et les
  bornes d’interruption. Sans corrélation suffisante, laisser la conclusion ouverte.
- **Non exécuté** sans observation. **Bloqué** si un prérequis ou une observation indispensable manque.
  **Échoué** si défaut, effet interdit, seuil applicable dépassé ou preuve exigée défaillante selon la fiche.
  **Passé** exige les preuves complètes et R0, y compris pour un refus au bon endroit sans effet interdit.

**Constitution définitive proposée seulement après** répétition autonome complète, revue indépendante,
aucune variante indispensable bloquée ou en échec, écarts corrigés et retestés, et visa produit.
Au gel, désigner et authentifier le couple final, rapprocher les preuves par SHA, refaire les contrôles
affectés par toute différence, vérifier la qualification exhaustive exacte et réouvrir le dossier local
après transfert. L’ouverture cible reste soumise aux visas P0, I01/I03 et aux PV d’entrée propres à chaque
recette. Les PV de répétition restent identifiés comme tels. Aucun GO de mise en production n’en découle.
