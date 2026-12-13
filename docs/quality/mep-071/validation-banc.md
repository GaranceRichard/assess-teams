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

## Limites et validation produit

Les témoins du banc exercent les capacités indiquées dans le tableau.
La [revue de complétude](revue-v1.0.0.md#exigences-instruments-et-preuves) établit
un défaut de disposition des mutations concurrentes après arrêt.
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
