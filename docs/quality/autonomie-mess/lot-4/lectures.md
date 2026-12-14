# E1–E3 — Identité, preuves et extraits fixes

[Dossier du lot](README.md) · [Guide 071](../../mep-071/guide-remise.md#identité-du-clone-et-entrée-privée) ·
[Journaux 034](../../mep-034/journaux.md)

## E1 · Admission et lecture de la copie

1. Comparer le bordereau d’ancre externe au SHA du package, au manifeste O07, à l’UUID,
   à l’empreinte SQLite et au schéma (migrations et objets). Vérifier O07 en place avec le
   backend de confiance. Relever propriétaire, autorisation, destination physique locale
   et absence d’auxiliaire SQLite.
2. Créer un permis 071 `closed-copy` avec la portée des ID d’organisation de la fiche,
   le candidat exact et le chemin relatif du fichier. Inclure l’ID d’origine d’une
   organisation supprimée quand la lecture de ce témoin est autorisée. Faire viser
   l’empreinte du permis hors du dossier copié. Fermer tous les écrivains.
3. Avec l’instrument authentifié et le Python privé, reprendre la commande de la remise.

```powershell
$before = (Get-FileHash -LiteralPath $database -Algorithm SHA256).Hash
Invoke-Recette071 inspect --permit $permit --permit-sha256 $permitSha --backend $backend --full --evidence lot4-avant
$after = (Get-FileHash -LiteralPath $database -Algorithm SHA256).Hash
if ($before -ne $after -or $after -ne $databaseSha) { throw 'Empreinte SQLite divergente' }
```

Conserver `identity.json` et `inspection.json` avec intégrité complète, quick check, FK à zéro
et concordance des invariants O07. Comparer par ID et ordre. Lire uniquement le témoin prévu
par la fiche. Lors d’un refus de permis, la comparaison du fichier source est conservée.
Pour un témoin incompatible, suivre la procédure d’isolement du [lot historique](historique.md).

## E2 · Rapprochement par identité

| Pièce | Clé de rapprochement | Contrôle |
| --- | --- | --- |
| Compte courant / sorti | ID utilisateur, rôle, appartenance, organisation et équipe | Superadmin confirme identité et appartenance avant/après. Après retrait, garder la session existante pour le refus de lecture. Conserver l’identité d’auteur et l’assigné historique dans leurs snapshots. |
| Journal métier | Organisation ou origine, ID d’activité, ID acteur, action, équipe, cible et fenêtre UTC | L’action légitime produit la ligne attendue. Le doublon ne produit pas d’activité de succès. Pour une organisation supprimée, contrôler l’origine stable, le nom au moment du fait, la FK vide et la visibilité réservée au Superadmin. |
| Logs techniques | `X-Correlation-ID`, ID de Log, méthode, statut, origine, acteur et fenêtre UTC | Le 400 du refus se rapproche du Log de la requête et du gel sans changement métier. Une lecture globale a une origine vide. Contrôler Beta et les filtres combinés séparément. La corrélation HTTP identifie le Log, puis les faits de l’action relient le Journal. |
| Intention de planning et récupération | ID d’intention, organisation, équipe, planning, version, compte, tentative et état | Une file agrégée situe le contrôle. L’intention précise et l’acceptation SMTP sont des pièces séparées. La disparition d’un travail de récupération se rapproche de son état initial et de la passe qui l’a traité. |

## E3 · Sélection minimale

Comparer d’abord les libellés connus par les empreintes SHA-256 UTF-8 de 071, et les repères
sur la représentation JSON observée. Garder la valeur exacte quand l’absence, l’ordre,
l’orthographe historique ou l’ambiguïté fait partie de l’oracle. Les vues SQLite ci-dessous
sont limitées à des sélections rattachées au bordereau. Le banc a exercé la lecture fermée
avec `inspect_db.readonly` de 071, puis le refus d’une carte hors sélection. Le poste de
recette reçoit la fiche et les paramètres approuvés avant transfert.

| Carte | Sélection admissible | Champs exacts à relever |
| --- | --- | --- |
| Snapshot G2/G3/G4 | Un run identifié, de l’organisation autorisée, de la version indiquée dans l’inventaire | `index, text, appreciation_markers, score` des questions de ce seul run, en ordre d’index. Exemple G3 B initial, Collaboration et Livraison avec [0, 10]. |
| Origine G-J | Un ID d’activité et l’ID d’organisation d’origine approuvé, y compris si l’organisation est supprimée | `organization_id, organization_origin_id, organization_name`. Une origine inconnue reste une absence, avec vérification sur la fiche autorisée par ID. |
| Log G-J | Un ID de Log et sa corrélation inscrite sur la fiche | `id, status_code, organization_id, organization_origin_id, actor_id`. Pour UUID SQLite utiliser ses 32 hexadécimaux sans tirets. |
| File G-N | Un ID de récupération ou d’intention prévu par le relevé d’avant, une fenêtre et une organisation si présente | `id, state, attempts` pour récupération. Pour notification de plan, ajouter les ID d’origine projetés par 071, la date de reprise et l’état. Pour récupération réussie, attendre l’absence du job après remise. |

Pour une carte, vérifier de nouveau permis, ancre O07, SHA de la base et schéma,
puis prendre une transaction par connexion `mode=ro` et `query_only=ON`. Le projet
fournit les extraits fixes. Toute demande hors de la sélection signée doit échouer
avant ouverture. Vérifier l’empreinte après fermeture. Exclure colonnes de secret,
sessions, contenu SMTP et données de configuration. Les agrégats globaux de 071
sont réservés au rôle qui a le droit de lecture sur l’ensemble de la copie fictive.
