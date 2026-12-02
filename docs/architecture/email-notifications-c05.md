# Protection des intentions de planning archivées (NOTIF-002)

[Contrat de remise](email-notifications.md) · [Décision C05](../backlog/source/00-arbitrage-c05-reactivation-equipes.md) · [Critères canoniques](../backlog/source/04c-notifications-c05.md)

## Préparation du changement — NOTIF-002

- Périmètre : file générale, remise SMTP et rejeux des confirmations et avis d’échéance déjà persistés.
  PLAN-002 reste propriétaire de la génération des échéances, des plans et des passations.
- Objectif : protéger l’équipe d’origine dès l’archive effective et refuser les provenances ambiguës,
  y compris lorsqu’un plan a changé de cible ou qu’un opérateur demande une reprise.
- Effets attendus : conserver les lignes protégées avec leurs références et leurs issues. Maintenir les
  remises admissibles, les règles des autres courriels et la résolution explicite des incertitudes SMTP.
- Risques : confusion entre cible courante et provenance, saturation de la sélection par les intentions
  protégées, mutation lors d’un rejeu, autorisation interorganisation, course entre réservation et archive,
  interruption après engagement SMTP.
- Vérification : contre-épreuves sur intentions persistées, SQL/ORM et SMTP simulé, concurrence sur SQLite
  fichier avec connexions indépendantes, puis plan d’impact du candidat. Les intégrations couvrent
  planification, réaffectation, archive, journaux, administration, post-commit, récupération du mot de passe
  et relais local. Les statiques et la suite backend complète sont requis pour la concurrence et les droits.
  Aucun changement de contrat HTTP ou d’interface ne justifie de parcours navigateur de développement.
  Le gate final applique le plan d’impact calculé, y compris frontend et E2E s’il les prescrit.
- Fichier : `backend/notifications/eligibility.py`
- Fichier : `backend/notifications/delivery.py`
- Fichier : `backend/notifications/transport.py`
- Fichier : `backend/notifications/queue.py`
- Fichier : `backend/tests/test_email_archive.py`
- Fichier : `backend/tests/test_email_archive_concurrency.py`

## Provenance et éligibilité

Le producteur MEP-004 enregistre la notification avec `schedule_notification`, `schedule_id`,
`team_id`, `organization_id`, `evaluation_id`, `user_id`, l’adresse et le contenu destinés à la remise.
L’équipe, l’organisation et le modèle de **l’intention** font foi. La clé `schedule:…` contribue
à reconnaître la famille et à dédupliquer. Elle contient le plan, le type, l’échéance, le destinataire
et une empreinte du contenu, sans identifiants d’équipe, d’organisation ou de modèle.

Le contrôle exige des références d’origine complètes et cohérentes entre elles. Une équipe
d’origine archivée bloque l’intention. Un plan déplacé vers une autre équipe ou un autre modèle
rend le contexte de remise incohérent, même si la nouvelle cible est active. Une référence
d’origine absente ou un marqueur de planning incomplet entraîne le même refus conservatoire.
Le texte du courriel et les données actuelles du plan ne servent jamais à reconstituer l’origine.
La suppression du plan laisse une origine exploitable quand les autres références subsistent.
Dans ce cas, l’intention d’une équipe active conserve le traitement d’inadmissibilité MEP-004.

Sur une origine établie et active, le compte actif, l’adresse, la responsabilité courante,
l’absence de suspension et l’appartenance sont revérifiés. Sans assigné, le rôle Coach et
le lien courant à l’équipe sont nécessaires. L’exception Superadmin de l’affectation est
conservée. Un journal d’annulation de planning ne recopie pas l’identité du compte refusé.
Une ligne retenue par C05 conserve ses champs et reste consultable dans l’administration
technique selon les droits existants. Le refus ne met pas à jour ses tentatives ni sa date de reprise.

## Chemins de remise et de reprise

| Chemin | Contrôle et effet |
| --- | --- |
| Worker `send_pending_notifications` | Filtre les origines protégées avant la limite de passe. Le retry échu suit la même sélection que `pending`. |
| Remise directe et callback post-commit | `deliver_email` contrôle de nouveau l’origine lors de la réservation atomique. La réservation conditionnelle empêche deux workers de soumettre la même intention. |
| Avant SMTP | Le planning est relu avant l’ouverture de la connexion puis, dans une seule lecture ORM, après son ouverture juste avant l’entrée dans `EmailMessage.send`. Si l’archive ou une incohérence est constatée après réservation, le worker restitue les champs réservés sous son propre jeton. |
| Reprogrammation de `failed/retry` et reprise explicite de `unknown` | Les requêtes de mise à jour respectent l’origine et le destinataire actuels pour le planning. L’action `unknown` exige toujours la vérification préalable sur le relais. Le worker applique à nouveau le contrôle à la remise. |
| Réémission d’une clé déjà `cancelled` | L’affectation explicite conserve sa capacité de reprise sur un périmètre inchangé et admissible. Une clé identique ne suffit pas à remplacer les références ou le contenu de l’intention. |
| Confirmation humaine d’une acceptation SMTP | Le Superadmin peut marquer `unknown` comme `sent` après preuve sur le relais. Aucun envoi ne résulte de ce geste, même si l’équipe est archivée. |
| Récupération du mot de passe, invitations, modifications et activations de compte | Les critères de planning s’appliquent à leur seule famille. La file de récupération conserve également sa borne de reprise administrative. |

Le test de dernière lecture voit les archives déjà validées en SQLite. Le code libère la base
avant le transport. Une archive peut donc intervenir après cette lecture ou pendant l’échange
avec le relais. Le traitement conserve l’acceptation, le refus ou l’incertitude constatés,
et le `Message-ID` reste corrélable au relais. Le système ne peut rappeler un message soumis.
Un `sending` interrompu reste soumis à la détection MEP-004 et devient `unknown` sans
rejeu automatique. Un refus C05 constaté sans soumission n’est ni un échec SMTP ni une annulation.

## Qualification fonctionnelle

| Critère | Preuve sur intentions persistées |
| --- | --- |
| CA01 | Confirmation et avis archivés en `pending/retry`, comparaison de toutes les colonnes avant/après et absence de leur `Message-ID` parmi les remises. |
| CA02 | Deux passages de taille 1 franchissent la file protégée pour remettre l’événement admissible et une invitation. Le passage suivant est vide. La file de récupération a ses propres preuves de non-régression. |
| CA03 | Remplacement de l’équipe ou du modèle du plan après persistance pour chacun des deux types de notification. Refus malgré la cible active. |
| CA04 | Origine lacunaire et marqueur incomplet. Aucune remise, annulation ni substitution de provenance lors d’un nouvel appel. |
| CA05 | Sept états exercés, refus des reprises protégées, confirmation d’acceptation sans transport et passage d’un `sending` interrompu à `unknown`. Le relais local et le journal confirment le cas d’acquittement perdu. |
| CA06 | Worker, remise directe, callback post-commit, échéance retry, reprises opérateur et réémission d’une ligne annulée. |
| CA07 | Archive validée sur une autre connexion SQLite après réservation et pendant l’ouverture SMTP. Aucune remise, réservation restituée et répétition sans effet. |
| CA08 | Acceptation relayée pendant la course et perte simulée de l’acquittement. Deux issues distinctes, trace corrélable et aucun second message pour la même intention. |
| CA09 | Retrait de rattachement, changement d’adresse, suspension et réaffectation via la suite existante. Demande de reprise mixte avec un destinataire d’une autre organisation et refus de divulgation par le diagnostic. |
| CA10 | Qualification sur le schéma existant, avec tests MEP-004 et TEAM-005. La génération des échéances, les passations et la réactivation restent dans leurs lots respectifs. |

- **S08** couvre la file, tous les états et les deux voies de reprise avant toute réactivation.
  Le rejeu après réactivation relève de TEAM-007 et sera à éprouver avec sa protection durable.
- **S10** couvre la part Notifications du scénario amendé. Les objets mixtes et les passages
  répétés ne rétablissent aucune ancienne remise protégée et les intentions admissibles passent une fois.
- **S13** couvre la course autour de la réservation, le rollback de l’archive concurrente,
  l’acceptation et l’incertitude du transport sur SQLite fichier. Les courses de production des
  échéances et de réactivation relèvent respectivement de PLAN-002 et TEAM-007.

Les contre-épreuves concernent `tests/test_email_archive.py` et `tests/test_email_archive_concurrency.py`.
La base de référence `eaeb198ba966724d675f5d94bacda16c96332bb7` échoue à 22 des 24 cas de la
contre-épreuve initiale. Les assertions visées reproduisent notamment la remise au mauvais contexte,
la réouverture de lignes protégées et la soumission malgré l’archive confirmée avant remise.
Les bases sont isolées. Le transport est en mémoire ou en boucle locale.

## Contrat à consommer par TEAM-007

Le critère actuel porte sur l’origine persistée et sur l’état archivé courant. TEAM-007 doit ajouter
le blocage durable des intentions antérieures concernées dans ce même contrôle commun, avant que
l’équipe redevienne active. Le changement d’état et le blocage devront être visibles atomiquement
des workers et des reprises administratives. Les tests avant et après réactivation devront
inclure une provenance modifiée, une ancienne ligne `cancelled`, une remise incertaine et une
nouvelle intention admissible. Le support de ce blocage reste une décision de TEAM-007.

Les références déjà perdues restent indéterminées. Le candidat applique le refus existant de C05
sans migration, campagne de rapprochement ni changement de rétention. Les courriels déjà au
relais restent soumis à son résultat. La preuve locale ne vaut ni qualification MESS ni validation
fonctionnelle du responsable produit.

## Revue documentaire

La préparation de cette page précède les modifications techniques. Les fichiers listés portent
l’éligibilité, ses consommateurs directs et les contre-épreuves. Les règles des agents, la charte,
la DoD, la stratégie de tests, l’architecture et le contrat OpenAPI ont été revus. Le contrat de
remise est explicitement relié à ce dossier. L’impact reste interne à la file, aux chemins SMTP
et aux reprises existantes. Le README, les routes, les schémas et les statuts du backlog gardent
leur portée actuelle. Avant validation fonctionnelle, le candidat avait été présenté avec
NOTIF-002 encore **Ouvert / N/A**.

[Clôture et qualification conjointe I1](../backlog/planning/arbitrage-c05/qualification-notif-002.md#clôture-fonctionnelle-approuvée-le-2026-12-02).
