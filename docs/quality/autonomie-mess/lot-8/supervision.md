# 8a · Qualifier la mesure C6

[Décision](README.md) · [Échantillons](mesures.md) · [Sonde et contre-lecture](sonde.md) · [O03](../../../operations/operations-lifecycle.md#o03--supervision)

## Série interprétable du 29 décembre, en UTC

Sur G-R, précédente du lot 3, démarrage limité aux services. Le processus client HTTPS distinct
a continué pendant O02 puis O01. Même hôte et boucle locale, sans mesure du réseau du site ni
preuve de survie au redémarrage de l’hôte. Les durées ne valent ni C11 ni qualification de charge.
Sur 89 départs consécutifs, 78 réponses santé conformes (87,64 % des sondes, pas un taux
de disponibilité en temps continu). Débit observé 89 appels sur 88,009949 s du premier départ
à la dernière fin. Aucune mutation sous charge mesurée.

| Issue | n | P50 en ms | P95 en ms | Max en ms |
| --- | ---: | ---: | ---: | ---: |
| HTTPS 200 et contenu exact | 78 | 7,340 | 29,358 | 800,918 |
| Délai socket dépassé | 8 | 805,655 | 807,365 | 807,365 |
| HTTP 502 | 3 | 4,486 | 8,574 | 8,574 |

- O02 demandé à 18:24:26,676. Dernier succès n° 7 à 18:24:29,625 au départ.
  Premier échec n° 8 à 18:24:30,626. Dernier échec n° 18 à 18:24:40,625.
  Premier retour n° 19 à 18:24:41,626, fin environ 18:24:42,426.
- O01 demandé à 18:24:33,244. Environ 9,182 s jusqu’à la fin du premier succès,
  **75,610 s** jusqu’au retour contrôlé des services et des neuf contrôles MEP-025.
  Garder les deux temps. Le second inclut les contrôles d’installation sur ce poste.
- Les requêtes délimitent des intervalles. Sous hypothèse d’un seul épisode, écart entre
  fin du premier échec et début du dernier 9,194155 s. Enveloppe entre début du dernier
  succès et fin du premier retour 12,801004 s. Un timeout constate une absence de réponse
  au client. Des retours entre sondes restent possibles. Aucun instant de panne serveur déduit.

## Rapprochement du cycle

| Fin de relevé UTC | API / frontal, PID d’écoute | CPU cumulé s et mémoire résidente en octets par PID | Libre en octets |
| --- | --- | --- | ---: |
| 18:24:26,671 | 5524 / 13276 | 2,234375 et 43 405 312 / 0,421875 et 23 490 560 | 694 680 231 936 |
| 18:24:33,242 | aucun / aucun | cinq tâches inactives et désactivées, services sortis avec 0 | 694 582 353 920 |
| 18:25:50,209 | 25412 / 9772 | 2,578125 et 51 384 320 / 0,28125 et 24 748 032 | 688 129 785 856 |

Avant et après, API et frontal actifs une fois chacun, code 267009. Derniers départs après
relance à 18:24:35 et 18:24:36. Notifications, récupérations et échéances désactivées,
zéro instance, aucun dernier départ, code 267011 sur les trois relevés. Prochains horaires
affichés après retour 18:26:21 pour les files et 07:00 le lendemain pour les échéances.
Ces horaires ne prouvent aucune passe. Base à chaque relevé, sept notifications en attente,
dix envoyées, aucune récupération. Arrêt final contrôlé et retrait des cinq tâches.

## Reproduire et relire

1. Appliquer [P5 et le cycle](../lot-3/procedures.md) sur un clone réservé. Séparer client
   et serveur en recette. Relever version, origine, certificat, expiration, erreurs d’horloge
   et P0. Fixer cadence, durée et timeout avant départ. Tester confiance et réponse témoin.
2. Le pilote privé `sonde.py` utilise une nouvelle socket TLS par départ, CA explicite, SNI
   et nom vérifié, sans proxy, redirection, cookie ni reprise automatique. GET `/api/health/`,
   HTTP 200, type JSON, 4 096 octets maximum et objet exact
   `{"status":"ok","database":"ok"}`. Au banc, localhost vers 127.0.0.1, 0,8 s **par opération**
   de socket. Départs toutes les secondes sur horloge monotone, fin par fichier d’arrêt,
   plafond de 900 créneaux. Pour le site substituer le poste, l’adresse et la PKI autorisés,
   garder le client hors du périmètre de panne et consigner sa disponibilité propre.
3. Avant, pendant et après chaque geste, puis chaque minute en campagne, horodater
   `cycle_scheduler.ps1 -Action snapshot -PlanFile $planFile`, rapprocher ports du plan,
   PID en écoute (`netstat.exe -ano -p tcp`), début, CPU et mémoire (`Get-Process -Id $pidMesure`).
   Relever espace, ACL, historique des cinq tâches et états O03, âges, passes, erreurs, BUSY,
   journaux, départs et drainage [071](../../mep-071/protocole.md). Aucun rapprochement
   SMTP sur les seuls compteurs. Joindre les écarts de collecte. Vérifier O02 en sortie.
4. Utiliser les numéros consécutifs depuis zéro et la cadence. Déclarer les créneaux
   manqués, le début ou la fin tronqués et tout décalage d’horloge. Couper le calcul
   à chaque trou. Séparer les épisodes et les issues. Trier les durées fin − début et
   prendre le rang supérieur de p × n, base 1. Sans observation, inscrire non mesuré.
   Calculer le débit utile uniquement avec les mutations réussies et la fenêtre de charge.
   Conserver les bruts et refaire les calculs sans consulter les synthèses.

Deux essais de mise au point sont exclus. Le premier a buté sur la lecture de la sortie
localisée des ports. Le second a perdu les deux processus avant la photographie initiale
(code −1073741510, cause non attribuée). Arrêt vérifié avant répétition. Les 89 lignes
retenues proviennent d’un seul essai, sans assemblage. La panne hôte, les profils de
charge, les passes normales et le poste physiquement indépendant restent à exercer.
