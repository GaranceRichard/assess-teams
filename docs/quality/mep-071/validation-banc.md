# MEP-071 — Preuves de validation de l’instrumentation sur banc

**Banc de contribution du 12 décembre 2026.** Windows local, fichier SQLite
jetable avec migrations réelles, Django de production, Python 3.12.10 et
SQLite du runtime de contribution. Les connexions HTTPS et SMTP du banc sont
limitées à la boucle locale et les identités sont fictives. Le serveur de
test traverse le vrai WSGI Django avec TLS. Le relais de test acquitte DATA
et conserve le nombre d’acceptations. Le certificat et les clés sont générés
hors remise. La cible REF-WIN-01 doit utiliser le runtime et les binaires
admis, les comptes effectifs et les commandes du cycle MEP-063.

## Exécution reproductible

Depuis un poste de contribution, sur le worktree de ce lot et son
environnement de validation. La commande de test démarre ses fichiers et
services locaux temporaires. Elle n’exécute aucun scénario sur la cible.

```powershell
& .\backend\.venv\Scripts\python.exe -B -m ruff check scripts/recette_mep071
& .\backend\.venv\Scripts\python.exe -B -m ruff format --check scripts/recette_mep071
& .\backend\.venv\Scripts\python.exe -B -m pytest -q scripts/recette_mep071
npm.cmd run quality:targeted -- --only repository
```

Pour assembler, fournir le SHA complet de provenance local, avec l’ensemble
des fichiers de remise dans cet objet Git. Le script lit leurs octets depuis
cet objet. Faire vérifier indépendamment les deux empreintes et remettre le
ZIP en dehors du checkout, avec les guides de pose, cycle et reprise requis.

```powershell
$sourceSha = git rev-parse HEAD
& $python scripts/recette_mep071/bundle.py --source-sha $sourceSha --output $archive
```

La vérification et l’exécution suivent le guide inclus. L’archive exclut les
tests, le générateur de certificat du banc, les identités et l’environnement
de contribution. Le processus sur cible n’emploie que le Python admis, les
dépendances déjà posées du candidat et les composants natifs déclarés.

## Capacités et témoins exercés

| Domaine | Résultats vérifiés sur banc |
| --- | --- |
| Clones et remise | Empreinte et liste positives. Refus d’un fichier altéré ou supplémentaire, d’une autorisation altérée, d’une base absente et d’une sortie du périmètre. |
| Paramètres et inspection | Deux ouvertures Django du fichier existant. DELETE/FULL, 5 000 ms et les autres paramètres documentés. Contrôles SQLite/FK et métier sur connexion neuve. |
| Charge HTTPS | Sessions et CSRF réels, écriture et relecture de scores, ordre du cycle, latences et compteurs séparés. Un nom TLS incorrect est rejeté. Le test instrumenté utilise des fenêtres raccourcies et le test de contrat vérifie les bornes CHG-REF-01. |
| Concurrence | Écrivain court, écrivain prolongé, lecteur empêchant le commit, fermeture puis intégrité. Deux copies distinctes et double finalisation avec preuve d’idempotence et de provenance. |
| SMTP et reprises | Vrai acquittement DATA suivi d’un BUSY sur la finalisation de remise, réservation `sending` et une seule acceptation. Reprise de la récupération après rollback et une seule acceptation. |
| Arrêt et O03 | Arrêt du seul processus de transaction à la barrière et contrôle après fermeture. Relevés natifs CPU/mémoire, processus et Health. La supervision des tâches Windows et du redémarrage d’hôte est à exercer avec le cycle livré. |
| Coordination MEP-072 | Lancement de l’O07 existant par le même runtime et obtention du lot fermé vérifié par O07. La référence +60 s est vérifiée dans les constantes de protocole. La restauration sur le candidat relève de MEP-072. |

### Observation à conserver

Un premier essai instrumenté à deux Coachs, sur HTTPS local et fenêtres de
banc réduites, a retourné HTTP 500 BUSY sur la sauvegarde d’une note lors
d’une tentative SQLite de promotion lecture-écriture. Le générateur a
arrêté le nominal et gardé le diagnostic et la relecture après fermeture.
Aucun paramètre SQLite ni mécanisme de rejeu n’a été changé. Le témoin à deux
clients vérifie que le générateur refuse cette issue quand elle survient.
Le premier palier reste interrompu et non concluant. La [revue de la v1.0.0](revue-v1.0.0.md#busy-observé-et-limites-dattribution)
précise le diagnostic applicatif et l’incertitude sur le détenteur du verrou.

## Correctif v1.0.1 soumis à validation produit

Le banc de contribution du 13 décembre 2026 reprend le montage Windows
local et SQLite jetable. Les composants et paramètres Django/SQLite, les
bornes de CHG-REF-01 et les 21 cas du catalogue MEP-040 restent identiques.
Trois cas MEP-040 sont exercés par les tests du lot. Les autres restent
instrumentés et à exécuter dans leur recette.

| Témoin | Preuve vérifiée |
| --- | --- |
| Régression BUSY/succès simultanés | Le premier client déclenche l’arrêt. Le succès du second, déjà en file, est conservé. Deux départs, deux issues uniques. |
| Réponse tardive et limite de drainage | Une réponse reçue après 30 s et dans les 60 s de drainage reste observée avec son écart instrumental. Passé la borne, l’effet non établi est conservé comme indécidable, sans latence inventée. |
| Arrêt et absence de rejeu | Le signal ferme l’admission suivante. Les témoins HTTPS rapprochent chaque événement de départ et son unique issue dans `calls.json` et `summary.json`. |
| Rapprochement O07 | Réelle commande O07 sur un fichier jetable. La note de banc est observée à 5 avant, 9 dans la copie fermée, 0 sur la source après. Les bornes et empreintes authentifient la copie. Une altération du fichier est refusée. |
| Incertitude de commit | Une réponse HTTP seule, les scores réécrits, les issues inconnues et l’absence de capture ne permettent aucune attribution individuelle. Une note durable et un log corrélé persisté apportent un rapprochement, avec position exacte indécidable. |

Les fenêtres raccourcies du banc démontrent l’instrumentation. Le premier
palier interrompu conserve son constat et son caractère non concluant.

Les 28 tests ciblés de l’instrumentation ont passé. Après l’ajout de la
fermeture immédiate des pairs encore actifs à la borne, les neuf tests de
drainage ont de nouveau passé, avec contrôle du seul client expiré.

## Autorisation et remise v1.0.1

Le 13 décembre 2026, le responsable produit a approuvé le correctif et
les preuves associées, puis autorisé la publication. L’essai de la remise
candidate issue de `211343c9df0de19d898fee5b4b28e8a63894f6db` a vérifié
la reproduction octet pour octet, les réglages Django, la conservation des
deux issues BUSY/succès et la lecture de la copie O07 hors checkout avec
Python 3.12.10 et SQLite 3.49.1. Le SHA final est celui du push contrôlé.

Pour clôturer la préparation, associer le run CI réussi au SHA exact,
reconstruire deux fois depuis ce SHA et vérifier les empreintes et le manifeste
après extraction. Conserver le ZIP définitif, son inventaire, les empreintes,
les résultats hors checkout et le [guide opératoire](guide-remise.md) hors
du worktree. L’[inventaire MESS](interfaces-mess.md#réemploi-par-dossier-et-besoins-à-consolider)
porte les besoins résiduels.

## Autorisation et remise v1.0.2

Le 15 décembre 2026, le produit a autorisé la publication du correctif TEC-08 et le passage
du kit en v1.0.2. Les deux variantes de relecture après désactivation exigent `discarded`.
Le dossier conserve les résultats avant et après correction, dont le refus de `skipped` lorsque
la demande est admissible. [Preuves de banc et visa produit](../autonomie-mess/lot-5/preuve-tec-08.md)

Le bordereau externe est rangé dans `MEP-071/v1.0.2/<SHA publié>` sous le répertoire de
livraison des instruments. `publication.json` identifie le SHA source et la CI indépendante
du push. `empreintes.json` ancre le ZIP et son manifeste. `preuve-remise.json` rapproche le
double assemblage, la vérification hors checkout et les trois témoins TEC-08 sur poses fictives.
La remise historique v1.0.1 et les traces initiales restent des pièces de comparaison.

Le correctif garde le contrat applicatif et les protections SQLite. Les options B et C
restent hors mandat et R3 demeure bloqué. L'admission de site et la qualification MESS
relèvent du candidat exact.

## Préparation du changement — remise définitive TEC-09

- Périmètre : promouvoir uniquement la candidate instrumentale 1.1.0-rc1 en 1.1.0 pour les deux compléments visés sur banc.
- Objectif : identifier la remise définitive par sa version, le SHA Git complet publié et des empreintes externes de confiance.
- Effets attendus : ZIP reproductible, manifeste vérifiable hors checkout, preuves de la candidate et témoins historiques toujours consultables sous ACL.
- Risques : confondre le SHA de l’application, celui des preuves et celui du kit publié, modifier le comportement des pairs ou étendre le visa à la cible MESS.
- Vérification : comparer les entrées du ZIP à la candidate qualifiée, vérifier l’inventaire historique, rebâtir deux fois et refuser un manifeste ou un fichier altéré hors checkout.
- Fichier : `scripts/recette_mep071/bundle.py`

Le feedback ciblé couvre les tests Python du kit, le lanceur, son catalogue et la chaîne
ZIP/manifeste issue du même SHA, puis la vérification indépendante des pièces de banc.
Les pairs Django et leurs dépendances SQLite, sessions/CSRF, passation, copie et Journal
gardent les mêmes sources. Le delta de remise ne justifie ni nouvel essai de contention
sur clone ni parcours navigateur ciblé. Le pré-push et la CI gardent le plan exhaustif
imposé par la classification des scripts de validation.

## Remise définitive v1.1.0

Les [deux compléments TEC-09](../autonomie-mess/lot-5/tec-09-b.md#visa-produit-du-30-décembre-2026)
sont visés dans leur périmètre de banc. La version **1.1.0** est l’instrument approuvé pour
ces deux ordres. La [v1.0.2](#autorisation-et-remise-v102) reste la référence des témoins TEC-08.

Le dossier privé `MEP-071/v1.1.0/<SHA publié>` contient l’archive, son manifeste et
les guides du même SHA. `publication.json` identifie la CI réussie de ce SHA et les SHA
distincts de la candidate instrumentale, des preuves publiées et de l’application de banc.
`preuve-remise.json` consigne le double assemblage, les vérifications hors checkout et les
contrôles de non-régression. Il rattache l’inventaire et le bundle source de la candidate
conservés à leur emplacement d’origine.

L’exploitation obtient la version, le SHA source et les SHA-256 de l’archive et du
manifeste depuis le bordereau `empreintes.json` transmis par le détenteur de la remise
sur un canal de confiance distinct. Appliquer le [guide](guide-remise.md) avant exécution.
Au premier écart, refuser le kit. Les empreintes présentes dans l’archive ne suffisent
pas à établir son authenticité.

Pour reproduire l’archive, utiliser le script du SHA complet désigné dans le bordereau
et le runtime d’assemblage indiqué dans `preuve-remise.json`. Chaque sortie est neuve.

```powershell
python -B scripts/recette_mep071/bundle.py --source-sha $sourceSha --output $archive
```

## Limites de preuve

Les témoins du banc exercent les capacités indiquées dans le tableau.
La [revue de complétude de la v1.0.0](revue-v1.0.0.md#exigences-instruments-et-preuves)
établit le défaut traité par le correctif v1.0.1.
Les neuf répétitions de référence sur le candidat, la disponibilité et les
objectifs contractuels MESS exigent leurs propres PV. Pour TEC-12, le lot
fournit les sondes et les arrêts des pairs instrumentés. Les arrêts et
redémarrages des services, les tâches réelles et le redémarrage de l’hôte
utilisent le cycle MEP-063 du candidat exact.

Le plan du dépôt classe le code de validation en exhaustif. Le retour local
porte sur les tests ciblés et la vérification du dépôt. Le pré-push complet et
la CI du code s’appliqueront à la publication, après validation produit. I01,
I03 et les décisions contractuelles C11 restent ouvertes. MEP-071 reste
**Ouvert**, date **N/A**.
