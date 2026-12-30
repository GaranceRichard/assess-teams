# MESS 1.0 — Conditions de sortie de la remise logicielle

[Inventaire](inventaire.md) · [Matrice](matrice.md) · [Arbitrages](arbitrages.md) · [Lot 9](../../backlog/planning/mess-10-residuel.md)

Le projet remet à l’architecte organique un logiciel vérifiable et exploitable hors ligne,
ses preuves et les moyens de réaliser la recette. La vérification proportionnée ci-dessous
remplace la répétition générale des huit recettes sur banc. La qualification exhaustive
du SHA de livraison demeure obligatoire. Aucune de ces étapes ne signe un PV du site.

**Décision applicable à MESS 1.0.** Le [visa terminal](lot-9/visa-9d.md) accepte pour la remise
projet les écarts au profil de banc, à la coupure réseau et à l’intervention de deux personnes
prévus ci-dessous. La vérification par canal indépendant est obligatoire à la réception effective.
La décision ne modifie ni les contrôles sur cible ni les exigences de qualification du SHA.

## 1. Entrées du lot 9 et responsabilités

| Responsable | Contrôle et conséquence |
| --- | --- |
| Distribution | Désigner le candidat et la précédente compatible. Vérifier SHA complets, archives, reçus, filiation, schémas, migrations, dépendances locales, licences, configuration et inventaire des externes. Conserver les ancres indépendantes. Un couple douteux bloque. |
| Recette et Sécurité | Rattacher aux entrées exactes les preuves des lots 1–8 et les tests de non-régression. Réexaminer tout changement d’octets, de profil, de scénario ou de dépendance. Compléter uniquement les contrôles affectés ou manquants. Aucun transfert de verdict à un autre SHA. |
| Exploitation projet | Hôte isolé autorisé, stockage local, identités et ACL minimales, données fictives, horloges, origines, PKI de banc, coupure Internet et procédure d’arrêt. Véritables refus sur copies jetables, sauvegarde vérifiée avant tout geste destructif. |
| Opérateur tiers et relecteur | Utiliser la copie remise, sans appui oral des concepteurs. Conserver les gestes, résultats et preuves expurgées, y compris en cas d’échec. |
| MESS | Fournir et autoriser les ressources du site D1–5, décider des paramètres institutionnels et signer ses propres PV. Les habilitations et résultats du banc restent limités au banc. |

**I01, I03 et C11 restent ouverts.** [Prérequis et responsabilités](../../operations/installation-prerequisites.md).
Aucune installation sans admission vérifiée du seul runtime Python privé pour l’environnement
concerné. Refuser avant toute mutation si le permis manque ou diverge. Ne pas distribuer
les octets refusés du banc. La remise hors runtime peut précéder I01, qui conditionne
toute installation MESS. I03 qualifie la pose et les services sur l’infrastructure réelle.
C11 relève des autorités du site. Sans objectif décidé, publier les observations et leurs
limites. Un objectif applicable non démontré interdit la conclusion de conformité correspondante.

## 2. Contenu à remettre à l’opérateur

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
- **Par variante applicable.** Une fiche avec acteur et identité OS, droits, clone, état de départ, valeurs de site
  à renseigner, commande exacte ou geste illustré, durée et borne d’arrêt, codes attendus, comparaison,
  preuve à conserver, diagnostic par phase, retrait du dispositif et R0. Les opérateurs renseignent les
  paramètres approuvés. Le projet fournit les plans, requêtes, contrôles et procédures prêts à appliquer.
- **Séparation.** Remettre les ancres et le vérificateur indépendant par canal de confiance. Transmettre
  à part configuration, permis, accès, PKI, données, lots et témoins négatifs sous droits minimaux.
  Ne placer ni preuve ni pièce additionnelle dans une archive authentifiée, un lot O07 fermé ou sa copie.

## 3. Vérification proportionnée hors ligne

1. **Authentifier la copie.** Sur poste isolé, retrouver localement une procédure, un témoin,
   un refus et sa preuve dans les deux sens. Contrôler bordereau, ancres et octets, montrer
   le refus d’une substitution sur copie. Aucune aide IA, Internet, source Git, compilation,
   Node/npm, Docker, téléchargement ou seconde installation Python sur cible.
2. **Installer et démarrer.** À partir du dossier seul, sur état vierge admis, vérifier préflight,
   droits, pose, configuration, initialisation et diagnostic. Observer HTTPS, statiques,
   connexion et accès autorisé, puis un refus hors périmètre sans mutation. Contrôler les
   tâches et les files, l’arrêt propre, le redémarrage sans doublon et l’absence de sortie Internet.
3. **Vérifier la sécurité.** Rattacher les preuves à la version livrée pour secrets et rotation,
   TLS, proxy, CSRF, sessions, permissions et isolation des organisations, stockage SQLite,
   Journal, rétention, purge et non-rejeu SMTP. Refaire les contrôles affectés sur banc admis.
   Une fuite, une autorisation indue ou une protection non démontrée bloque la remise.
4. **Récupérer les données.** Sauvegarder par O07, vérifier avant et après transfert et
   restaurer réellement par O08 sur clone neuf. Appliquer [R2 et R3](arbitrages.md).
   Vérifier A, absence de B, schéma, intégrité/FK, provenance, Journal, fichiers, HTTPS,
   files et trois tâches suspendues. Refuser un lot altéré avant effet. Retrouver la trace
   O06 et la preuve de retour 065 au couple compatible, les refus et le traitement de B/U.
   Rejouer la chaîne si le couple ou les entrées pertinentes changent. Aucun ancien service
   sur schéma incompatible. TEC-16 F3 suit R10, sans équivalence avec TEC-15 F3.
5. **Conclure à deux.** À partir des seules pièces, expliquer un incident, isoler l’échec,
   trouver la reprise et vérifier R0. Un lien indispensable inaccessible, un secret exposé,
   un geste improvisé ou une dépendance à l’auteur empêche la sortie. Corriger et revérifier
   les étapes dépendantes. Ne jamais comptabiliser une lecture comme une exécution.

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

Pour chaque contrôle exécuté, relier scénario, rôle, variante, ordre si applicable, SHA, version, clone,
instrument, paramètres non sensibles, prévu, observé, preuve et signataires. Indiquer les sources UTC,
écarts d’horloge et durées monotones. Conserver les traces expurgées et empreintes non sensibles sous ACL
pour la durée décidée. Exclure cookies, secrets et leurs empreintes, jetons, liens signés, corps SMTP,
captures réseau brutes et données réelles. Référencer séparément les pièces privées et leur détenteur.

- Pour les essais de charge du site, identifier départs, drainage et appels franchissant les bornes.
  Recalculer n, P50/P95 au rang supérieur et maximum par type et issue. Signaler les trous.
  Aucune extrapolation d’un débit nominal depuis une fenêtre interrompue.
- Reprise mesurée du déclenchement au dernier contrôle réussi de service et données. Rapporter aussi
  l’écart entre incident et dernier jalon validé retrouvé, les absences autorisées, les incertitudes et les
  bornes d’interruption. Séparer la mesure de perte indéterminée du verdict d’intégrité.
- **Non exécuté** sans observation. **Bloqué** si un prérequis ou une observation indispensable manque.
  **Échoué** si défaut, effet interdit, seuil applicable dépassé ou preuve exigée défaillante selon la fiche.
  **Passé** exige les preuves complètes et R0, y compris pour un refus au bon endroit sans effet interdit.

**Sortie du projet.** Appliquer le visa produit au compte rendu 9c et à ses limites de revue.
Tout défaut bloquant ou preuve requise manquante interdit le tag. Figer les octets et rattacher
CI verte, [qualification exhaustive réussie et promotion](../ci.md) au SHA complet exact,
avec l’artefact correspondant. Vérifier le bordereau et l’ouverture locale après transfert.
Tout changement impose de recontrôler ce qu’il affecte et de qualifier le SHA effectivement livré.

**Qualification institutionnelle.** Le MESS exerce sous ses habilitations les contrôles réels
de stockage, comptes, certificats, réseau, relais et postes, puis les recettes selon leurs
[prérequis](../../backlog/planning/mess-dependances.md). Après 032 et 068, il consigne
les PV métier et UX 033/069/070, sécurité 034, concurrence et charge 071 et reprise 072.
Les fenêtres CHG, incidents, trois captures et restaurations REP et trois retours sur sources
distinctes restent au site, avec les limites [TEC-09, R3 et R10](arbitrages.md).
Aucune clôture automatique des PBI. Seul [MEP-035](../../backlog/tracking/mess-jalon.md)
porte la décision institutionnelle. **La remise logicielle ne vaut pas GO de production.**
