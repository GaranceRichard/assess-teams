# Topologie et conditions matérielles REF-WIN-01

[Entrée du dossier](README.md) · [D01–D09](../../../operations/installation-prerequisites.md) ·
[Contrat JSON v1](../../../operations/configuration/unique-contract.md)

Choisir des chemins absolus courts sur NTFS local sans jonction, lien de redirection ou
dossier synchronisé. Les exemples désignent des racines physiques distinctes. Reprendre la
topologie pour chaque clone et chaque témoin négatif nécessaire. Résoudre les références du
JSON avant de vérifier les recouvrements. Pour MEP-065 seulement, le répertoire runtime exact
est commun aux deux instances et protégé en lecture/exécution.

| Racine d’exemple | Contenu et propriétaires | Accès attendus par identité |
| --- | --- | --- |
| `C:\AT\trust` et `C:\AT\staging\<remise>` | Vérificateur, bordereau d’ancres, archive reçue et arbre de transfert. Hors des racines configurées et du contrôle. | Écriture réservée à l’installateur et à l’autorité du canal de remise selon la pièce. Lecture de la remise par l’identité qui authentifie et pose. |
| `C:\AT\python` | Runtime I01 unique. JSON d’admission et son ancre conservés séparément sous contrôle privé. | Écriture au seul provisionneur autorisé durant une intervention. Lecture/exécution par installation et API/workers. Frontière protégée pendant contrôle et usage. |
| `C:\AT\<instance>\releases\<manifeste>` | `package/`, `site-packages/`, `installation.json`. Conserver l’ancienne release utilisée par O06. | Écriture réservée à la pose. Lecture/exécution du backend/wheels par API/workers, lecture/exécution du seul Caddy nécessaire au frontal, sans accès aux pièces privées. |
| `C:\AT\<instance>\assets\{front,static}` | React et Swagger de la remise, statiques collectés par Django. | Lecture par le frontal. Écriture bornée par l’identité de déploiement et l’identité habilitée à la collecte. |
| `C:\AT\<instance>\{config,data,logs,tmp}` | JSON v1, secrets Django/SMTP, SQLite et auxiliaires, journaux et temporaires. Placer TLS dans une racine prévue pour le frontal avec ACL distinctes. | API/workers lisent config/secrets et créent, modifient et suppriment base/auxiliaires selon la procédure. Frontal sans droit sur ces données, lit sa paire TLS. Écriture restreinte des secrets et du JSON. |
| `C:\AT\ctl\<instance>` | `cycle.json`, sous-dossier `frontend`, `caddy.json`, `admin.sock`, stockage Caddy, verrous, `upgrade.pending` et traces de transition. | Exploitant écrit plan, tâches, marqueurs et traces. API/workers lisent plan et gardes. Frontal lit son plan et écrit socket/stockage dans son dossier. Vérifier chemin complet du socket <108 octets et refus d’accès par une identité non autorisée. |
| `D:\AT\points\<source>` et `D:\AT\preuves\<dossier>` | Lots fermés protégés, pièces de reprise et preuves. Racines indépendantes des clones et de tout chemin restauré. | Exploitant habilité écrit O07 et ferme le lot. Vérificateur/relecteur disposent des droits approuvés. Lots, configurations capturées et externes restent privés. Restreindre aussi les pièces expurgées selon P0. |
| `C:\AT\instruments\<version>` | Instrument MEP-071 immuable. Permis et rapports placés dans l’espace approuvé du clone. | Distinguer l’opérateur, le lecteur d’une copie fermée et les consoles d’injection. Aucune écriture du kit en exécution. |

L’installateur et l’exploitant sont habilités aux tâches et à l’accès contrôlé aux traces.
Les deux comptes Windows de service sont distincts et non administrateurs, avec droit de session
en tant que tâche et validation hors session interactive. Le compte Superadmin Django est nominatif
et indépendant des comptes Windows. Les credentials des tâches sont entrés dans les invites
Windows prévues. Tester les ACL effectives et héritées, par identité, sur source et clone.
Prouver les droits positifs, le refus frontal sur base/secrets, le refus d’écriture sur le runtime
et le code, le refus de lecture par un tiers sur le lot et le refus d’accès au socket de contrôle.
[Cycle et ACL](../../../operations/installation-cycle.md#préparer-une-instance).

## Capacité à réserver par volume

Les besoins s’additionnent pour les objets simultanément présents. Mesurer par volume libre,
inclure quotas et fichiers temporaires, puis valider une marge avec l’exploitation dans P0.

| Poste | Quantités à relever au pic |
| --- | --- |
| Transfert | Taille des ZIP retenus, reçus et preuves. Prévoir la présence simultanée des archives et de leur extraction, plus une seconde extraction jetable si un refus est exercé. |
| Runtime et pose | Additionner une seule racine Python, l’amorçage temporaire (pip et wheels posées), les releases conservées avec leurs wheels installées, les assets et les statiques de chaque instance. Pendant O06, compter ancienne release, arrivée et staging. Pendant 065, compter aussi la copie exacte de la précédente avec ses dépendances. |
| SQLite et clones | Pour chaque source et clone, taille réelle de la base, pic du journal DELETE et des temporaires de migration, journaux applicatifs et contrôle. Réserver le fichier restauré et les temporaires du contrôle sur le volume local de destination. Compter un espace de quarantaine si la reprise garde un clone partiel. |
| O07, externes et preuves | Par point retenu, compter copie SQLite, externes, configuration et inventaire privés, puis les copies de transfert et pièces nécessaires au rapprochement. Ajouter traces Windows/réseau, rapports, quotas et rétention signés. |
| Piscine de banc | Allouer une base vierge par montage simultané. La rotation séquentielle réduit la concurrence disque si les sauvegardes et les preuves restent disponibles. Les trois chaînes TEC-16 sont à dimensionner séparément des scénarios TEC-14/15. |

Le profil de banc D01 indique 2 vCPU, 4 Gio RAM et un disque de 40 Gio. Mesurer le libre
avant chaque pose, migration ou restauration et faire confirmer le pic et la rétention.
Aucune cible contractuelle de charge, de stockage, de RPO ou de RTO ne découle de ces chiffres.
[Objectifs C11](../../../operations/installation-prerequisites.md#objectifs-dexploitation--c11).

## Flux internes et isolement

| Source → destination | Autorisation et preuve attendue |
| --- | --- |
| Client de recette → Caddy | HTTPS même origine, port validé (8443 en profil de banc). Certificat/chaîne et nom contrôlés. Routes React, Swagger, admin, DRF, API et assets servis localement. |
| Caddy → Waitress | TCP loopback (8000 en profil de banc). Pair de proxy explicitement approuvé, Host attendu et un seul `X-Forwarded-Proto`. Aucun accès client direct à Waitress. Socket d’administration Caddy local protégé. |
| Hôte et clients → réseau MESS | Résolveur, temps, PKI et services d’administration internes selon liste approuvée source/destination/port/sens. Pas d’ACME public ni de CDN. |
| Workers → relais SMTP interne | Relais approuvé avec STARTTLS 587 ou TLS implicite selon la décision de site, confiance TLS et expéditeur fictif. Prouver acceptation et réception séparément. Maintenir le relais confiné et les sorties suspendues aux points prescrits de reprise. |

N1 exige le blocage Internet client et serveur, IPv4/IPv6 et chemins indirects compris, avec
témoins positifs internes et refus convenus visibles de chaque côté. Attribuer les tentatives
admises et refusées sur toute la fenêtre à froid, en corrélant navigateur, processus, filtre,
DNS et relais. Des lignes manquantes, pertes de collecte ou tentatives non attribuées laissent
le verdict ouvert. [Protocole MEP-068](../../mep-068/protocole.md#démonstration-réseau-à-préparer-avec-lexploitation-mess).
