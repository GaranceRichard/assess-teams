# M1–M3 — Deux files, une intention par essai

[Dossier et P0](README.md) · [11.1–4](../../mep-034/smtp.md) · [O04](../../../operations/operations-lifecycle.md#o04--smtp-et-échéances) · [Preuves](banc.md)

## Préparer un témoin par copie

1. D08 réserve un port libre de boucle locale, un émetteur fictif et une boîte par destinataire
   en minuscules `@example.test`. Faire approuver la configuration v1 du clone avec `smtp.host`
   égal à `127.0.0.1`, ce port, `ssl` vrai, `starttls` faux, sans authentification, délai produit
   de 10 s. Restreindre les flux à cette boucle. Fermer les autres producteurs.
2. Fournir sous ACL le certificat PEM valide pour l’IP (SAN), sa clé privée et l’ancre PEM
   approuvée séparément. Renseigner leurs chemins absolus dans `$cert`, `$key` et `$ca`.
   Dans une console neuve réservée au pilote, poser `$env:SSL_CERT_FILE = $ca`.
   Vérification TLS native obligatoire. Aucune modification du magasin. Refaire le nominal
   sur relais et boîte autorisés du site pour les PV de réception réelle.
3. Reprendre les [gestes de création 034](../../mep-034/smtp.md) un par copie. Pour N,
   invitation 201, confirmation d’un planning futur 201, puis sur un autre jeu échéance
   réellement due avec `Invoke-RecetteDjango send_due_evaluation_notifications`. Attendre
   une passation et une avance, puis zéro au second passage. Pour R, demande de récupération
   avec session anonyme et CSRF, 202. Hors limitation, une adresse absente donne aussi 202,
   puis le worker écarte le travail sans envoi.
4. Par [E1–3](../lot-4/lectures.md), rapprocher action, activité, acteur, planning, date,
   organisation, équipe, version, run et intention. Réserver [F10](../lot-6/parcours.md)
   à des copies distinctes. Une seule intention admissible dans la file du pilote,
   aucune autre en vol ou à reprendre. Ne pas modifier les compteurs ni les dates.

## Lire et déclencher

Dans la console [préparée](README.md), relever l’état avant et après chaque passe.
Ne rien sortir des adresses, contenus, liens, jetons ou valeurs de claim.

```powershell
$files = @"
from notifications.models import EmailNotification
from identities.password_models import PasswordResetDelivery
fields = ('pk','state','attempts','created_at','next_attempt_at','error_code')
for model, extra in [(EmailNotification, ('claimed_at','sent_at','schedule_id','team_id')),
                     (PasswordResetDelivery, ())]:
    for row in model.objects.order_by('pk').values(*fields, *extra):
        print(model.__name__, *(str(row[k]) for k in fields + extra))
"@
Invoke-RecetteDjango shell --command $files
if ($LASTEXITCODE) { throw 'Lecture impossible' }
```

Fixer `$job` à l’UUID canonique N, ou `password-` suivi de l’ID décimal R. La correspondance
privée est `<job@assess-teams.local>`. Sur copies restaurées cet ID peut se répéter.
Distinguer copie, fenêtre et destinataire. Ne publier que l’alias. Choisir `$carte` ci-dessous.
Comparer l’empreinte de la copie fermée au relevé approuvé après chaque changement.

```powershell
$empreinte = (Get-FileHash -LiteralPath $cloneDatabase -Algorithm SHA256).Hash
& $runtimePython -I -S -B -u "$kit7\pilote.py" $backend $dependencies $cloneDatabase $empreinte $cert $key $job $carte
$LASTEXITCODE
```

Le pilote vérifie base, empreinte, relais, unicité et échéance, puis lance le relais TLS
à usage unique et la vraie commande du package. `ready` ouvre la fenêtre. Le lanceur identifie
ses PID et les rejoint à la sortie. Le relais ne transfère rien à l’extérieur.
Attente de connexion 45 s, délai par opération 15 s, boîte 3 s. À 90 s au total, interrompre
la seule console du pilote, vérifier les PID et isoler sans relancer. `aborted`, `missed_*`,
`job_mismatch` ou `clone_mismatch` interdisent une conclusion positive. Un code nul indique
seulement la fin du dispositif. Vérifier les refus et les compteurs séparément.

## Cartes par file

Exécuter chaque ligne en N puis R avec témoin nominal préalable. La passe **de contrôle**
est `Invoke-RecetteDjango send_pending_notifications` ou `Invoke-RecetteDjango send_password_reset_emails`
sans pilote ni écoute sur le port réservé. Relever code, compteurs, état, traces réseau et métier.
Pour tout envoi attendu, réarmer le pilote avec `ok` sur le même job à sa date d’éligibilité.

| Carte | Point de contrôle et verdict attendu |
| --- | --- |
| M1 · `ok` | `tls`, `rcpt`, `data_matched` puis exactement un `accepted`, un `acknowledged` (250) et un `received`. Le PID boîte distinct reçoit par tube le message complet, vérifie To, Message-ID, corps non vide et rend son UTC. N `sent` avec date, R retirée. Contrôle à vide, aucun nouvel effet. |
| M2 · port fermé | Sans pilote, prouver absence d’écoute et refus de connexion sur ce port, lancer la commande seule. `retry/connection_refused`, pas de DATA. Contrôler avant éligibilité puis remettre une fois avec `ok`. |
| M2 · `timeout` | TLS ouvert, bannière retenue 12 s. `greeting_delayed` sans RCPT ni DATA, `retry/connection_unavailable`. Contrôle anticipé sans effet puis `ok` à l’échéance. |
| M2 · `450` puis `ok` | Refus RCPT temporaire, `retry/recipient_refused`. Comparer l’échéance à l’heure de réservation, passe anticipée sans effet et une remise après rétablissement. |
| M2 · `550` | Refus RCPT définitif, `failed` à 1. Contrôle sans effet. Après correction et constat d’éligibilité, Superadmin reprogramme uniquement l’échec valide, puis `ok`. |
| M2 · plafond | Répéter `450` uniquement à chaque échéance. N, intervalles 1/2/4/8 min depuis chaque réservation, `failed` au 5e. R, une minute entre essais, `failed` au 3e dans les 15 min depuis création. Contrôler après retour du nominal sans action admin, compteur inchangé. |
| M2 · inéligible | Avant la première passe, désactiver le compte via le produit, isoler la notification éventuelle de désactivation. Contrôler le job d’invitation N `cancelled` ou R retiré. Sur copie R distincte attendre plus de 15 min avant première passe, retrait sans envoi. Aucun accès réseau du job. |
| M2 · archive | Deux passes normales sur les origines protégées [C05](../../../architecture/email-notifications-c05.md), puis action admin selon état. Comparer toutes les colonnes, dont tentative et reprise. Aucune remise ni avance archivée. Vérifier séparément le témoin actif. |
| M2 · `hold` | Après DATA, barrière 6 s. Le second PID travaille pendant `sending` et doit finir en 5 s avant le premier. État et compteur inchangés, un seul DATA, une réception. Si recouvrement manqué, reprendre sur copie neuve. |
| M3 · `drop` | DATA reçu, rejet local attesté avant acceptation, coupure sans réponse. `unknown`. Seule l’action dédiée après preuve d’absence permet une nouvelle tentative. |
| M3 · `lost` | Acceptation et boîte, connexion coupée sans 250. `unknown`. Confirmer sans renvoi. |
| M3 · `blind` | Coupure après DATA, vue opérateur volontairement incomplète (`observation_unavailable`). `unknown` en suivi. Ni confirmation ni reprise. Ne pas déduire une absence de la carte simulée. |
| M3 · `stop` | Acceptation et boîte, réponse retenue 6 s. Le pilote vérifie `sending` et arrête son seul enfant worker avant confirmation SQLite. Relever `terminated`, sortie non nulle du fils et état persistant. Contrôle immédiat intact, puis contrôle après abandon, `unknown/worker_interrupted`. |

## Décision O04 et clôture

- Abandon N strictement après `claimed_at + 5 min`, R après `next_attempt_at + 4 min`
  (cinq minutes depuis la réservation). Attendre une seconde de marge. Contrôler ensuite
  chaque `unknown` par une passe normale puis l’action ordinaire de reprise des échecs.
  Aucune nouvelle tentative. Ne jamais rejouer l’invitation, le planning ou la récupération.
- Appliquer au seul ID les [actions 034](../../mep-034/smtp.md#clore-une-incertitude-et-appliquer-r0).
  Acceptation prouvée, confirmer sans renvoi (N `sent`, R retirée). Non-acceptation prouvée,
  revérifier C05 et validité R, reprise dédiée, `pending` à zéro puis une seule acceptation.
  Preuve incomplète, tracer responsable et suivi sans action. Un 250 sans boîte laisse la
  réception ouverte et interdit tout renvoi aveugle. Aucune reprise R après la fenêtre.
- Recompter sur toutes les passes par ID et effet métier. Un doublon, une connexion interdite,
  une seconde avance ou une action hors périmètre échoue. Refaire les lectures, fermer la console
  TLS et appliquer [R0](README.md). Pour TEC-08 G et TEC-12 C, joindre aussi les traces du pair
  071 sur la même intention. La coupure du pilote ne produit pas le BUSY de `smtp_busy`.
