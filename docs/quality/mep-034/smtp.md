# MEP-034 — Conduite de TEC-11 sur le relais de recette

[Matrice 11](matrice.md#smtp-et-journaux) · [MEP-004](../../architecture/email-notifications.md) · [Récupération](../../architecture/password-management.md) · [O04](../../operations/operations-lifecycle.md#o04--smtp-et-échéances).

Les [cartes du lot 7](../autonomie-mess/lot-7/smtp.md) fournissent le pilote des deux files, le relais TLS confiné et la boîte de banc. Rapprocher leurs preuves du profil effectivement autorisé avant ouverture.

## Préparer relais, identités et décompte

L’exploitant D08 et le responsable recette réservent le clone, des boîtes `@example.test`, un expéditeur autorisé et un relais TLS interne limité à ces destinations. Le compte API/workers est l’exécutant local. Un Superadmin distinct observe les deux files dans `/admin/` et exécute les actions administratives. L’opérateur SMTP conserve seulement l’heure UTC, l’alias du Message-ID et l’issue d’acceptation de l’enveloppe. Les corps et liens restent hors des traces. Rapprocher l’heure du relais et du clone. Vérifier avant incident que le relais peut reconnaître une acceptation et distinguer son absence démontrée d’une perte de preuve.

Utiliser la même version, les mêmes settings et le même SQLite que l’API du clone. Préparer une référence G-N et une copie ou un point autorisé par variante. Déclarer les états initiaux des deux files, le nombre de tentatives et le premier départ éligible. Sous le mode manuel, préparer un clone MEP-027 avec les services seuls et les trois tâches métier suspendues. Faire confirmer `running-with-workers-suspended` selon [MEP-063](../../operations/installation-cycle.md#exploiter-linstance). Pour l’essai d’ordonnancement nominal, utiliser le cycle publié et ses tâches. Les deux modes utilisent les mêmes commandes métier. Le cas de réservation concurrente est le seul chevauchement demandé ici.

## Passer les commandes sur le package

Reprendre le [chargement privé](transport.md#tec-05--acl-et-démarrage-des-consommateurs) et son sélecteur sur le clone de la variante. Au déclenchement prévu, exécuter uniquement la passe concernée. La troisième passe traite une échéance effectivement due selon la date du profil. Préparer son créneau sans déplacer l’horloge. Omettre `--watch`.

```powershell
Invoke-RecetteDjango send_due_evaluation_notifications
$LASTEXITCODE
Invoke-RecetteDjango send_pending_notifications
$LASTEXITCODE
Invoke-RecetteDjango send_password_reset_emails
$LASTEXITCODE
```

1. Inviter un compte fictif via Utilisateurs ou `POST /api/admin/users/` avec `identifier`, `email`, `role`. Attendre 201. Créer un planning via les [entrées PLAN-001](acces.md#tec-07--requêtes-et-invariants-de-scope), 201 et intention de confirmation. Pour l’échéance d’un planning admissible, viser un vrai jour dû. Relever planning, run et activité avant/après. Le worker génère une seule passation et avance une seule fois même si le relais est indisponible.
2. Pour la file indépendante de récupération, dans un profil anonyme initialisé par `GET /api/session/` (403 et CSRF), saisir une adresse fictive active dans le parcours de récupération ou appeler `POST /api/password/recovery/` avec `{"email":"rec-coach-a@example.test"}`, jeton valide et origine du clone. Attendre 202 générique. Refaire le témoin avec adresse inexistante et vérifier la même réponse. Hors limitation, l’adresse saisie entre en file avant contrôle du compte. Vérifier son retrait par la passe avec `discarded` et aucune soumission SMTP. Séparer les alias de récupération des autres remises et archiver seulement la projection sûre des files.
3. Au nominal, corréler chaque intention et son acceptation. La remise générale devient `sent` après acceptation. La récupération acceptée disparaît de sa file. Les deux ne matérialisent à elles seules ni lecture ni remise finale. Pour l’usage hors Internet, le [PV MEP-068](../mep-068/protocole.md) est réutilisable si les conditions de la [préparation](protocole.md#ouvrir-p0-sur-le-candidat-retenu) sont satisfaites.

## Injecter chaque condition et observer sa reprise

L’exploitant messagerie applique une carte de panne par copie, dans le créneau P0. Pour l’indisponibilité avant connexion, suspendre seulement le point de service du relais dédié de recette par sa commande existante ou la règle de test préautorisée. Vérifier le refus de connexion par trace du point de filtrage/relais, puis créer les intentions et exécuter les passes. Restaurer ce point, confirmer TLS nominal et attendre l’éligibilité réellement affichée avant la nouvelle passe. Le rapprochement UTC couvre première panne, rétablissement, première passe éligible et issue vérifiée. Les commandes d’incident sont celles du relais retenu et figurent dans les cartes remises hors ligne avant ouverture.

| Défaut à exercer, une fois par file si applicable | Constat, preuve requise et sortie |
| --- | --- |
| Connexion indisponible, 4xx et timeout avant soumission | Réseau bloqué ou refus contrôlé au stade prévu et absence de soumission. Succès métier et activité présents une seule fois. File générale `retry`, cinq essais maximum et délais 1/2/4/8 min avant plafond. La récupération dispose de trois essais dans la fenêtre de quinze minutes depuis la création. Relever compteurs/éligibilité sur chaque passe et le résultat après retour du relais. |
| 5xx et plafond épuisé | Code définitif corrélé et `failed` selon le contrat de la file. Sur copie, exercer le plafond sans réinitialiser le compteur. Une passe après retour sans action dédiée ne remet pas `failed`. |
| Coupure après début de soumission | Prouver le stade et la disposition sur le relais. Attendre `unknown`. Nouvelle passe de contrôle sans renvoi. Couvrir acceptation corroborée, non-acceptation corroborée et preuve indécidable sur variantes séparées. |
| Arrêt après acceptation et avant confirmation SQLite | Relever acceptation du relais et état `sending` non confirmé. À la passe après délai d’abandon (cinq minutes), attendre `unknown`. Aucune feinte de concurrence par relance du métier. Le moyen d’arrêt doit identifier précisément le worker et la fenêtre. Si le point n’est pas prouvé, variante bloquée. |
| Inéligibilité ou planification archivée | Désactiver le destinataire ou archiver l’équipe d’origine via le produit avant la passe. Une récupération inéligible est ignorée ou retirée selon son état et son âge. Une notification générale inéligible passe à `cancelled` si applicable. C05 protège l’intention d’équipe archivée et ses colonnes, y compris en reprise administrative. Aucun envoi. |
| Deux workers contrôlés, même intention | Suspendre les déclencheurs planifiés. Préparer une seule intention éligible dans une file et identifier les deux consoles/PID. Avec le relais de recette gardant la remise réservée observable, exécuter une passe de la même commande dans chacune. Une seule réservation, une acceptation au plus et aucun doublon de l’objet, de l’activité ou de l’échéance. Répéter pour l’autre file à partir de son jeu propre. |

Remettre hors ligne le profil du relais avec identités de test, adresses, paramétrage TLS et émetteur. Fournir les cartes 4xx/5xx/timeout/coupure annotées par phase, les commandes de déclenchement et de retour, le moyen d’arrêter le seul worker du clone au point prévu et le mode de rapprochement des acceptations. Les guides et tests MEP-004 ne fournissent pas ces moyens opérateur. Retenir un dispositif déjà autorisé s’il couvre ces observations. L’exploitation confirme son fonctionnement contrôlé avant transfert. Tant que l’instrument ou la carte manque, la variante correspondante reste non lançable.

## Clore une incertitude et appliquer R0

- Choisir le seul job concerné sous le Superadmin technique. Pour `failed/retry` de la file générale, après correction appliquer « Reprogrammer les notifications en échec ou en reprise » si autorisé. Pour la récupération, appliquer l’action des échecs encore valides uniquement dans sa fenêtre et selon son contrat.
- En `unknown`, utiliser « Confirmer l’acceptation dans les journaux SMTP » si l’acceptation est démontrée. La notification générale devient `sent` et le job de récupération est retiré, sans renvoi. Si l’absence d’acceptation est démontrée, utiliser l’action séparée « Après vérification SMTP : reprendre les remises incertaines » dans la file adéquate, avec éligibilité C05 et fenêtre valide de récupération. Garder un job `unknown` en suivi sans renvoi quand la preuve reste indécidable.
- Relever les dernières acceptations, comparaisons métier et délais. Un code worker nul ne tranche pas la remise. En cas d’écart, distinguer échec TLS/authentification, état en file, retard de tâche, absence de preuve relayée et erreur métier. Le relais nominal et les tâches ne reviennent qu’après rapprochement des intentions et acceptations, notamment après restauration. Arrêter les passes et alias de test, vérifier exécution unique des échéances/workers et rendre compte du clone remis en état ou isolé.
