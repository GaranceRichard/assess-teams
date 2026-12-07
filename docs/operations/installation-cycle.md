# MEP-063 — Cycle d’exploitation REF-WIN-01

[Critères F14](../backlog/source/mess/f14.md) · [Séquences MEP-022](operations-lifecycle.md) ·
[Diagnostic MEP-025](installation-diagnostic.md) · [Profil REF-WIN-01](installation-prerequisites.md).

## Préparation du changement — MEP-063

- Périmètre : automatiser start, status, stop et restart après préparation, pose et initialisation, avec Waitress, Caddy et les tâches natives de REF-WIN-01.
- Objectif : démarrer une instance supervisée et arrêter son exposition puis ses traitements en cours en préservant les commits et les états de files.
- Effets attendus : une instance par composant, observation HTTPS et codes du Planificateur, aucun rejeu automatique à l’arrêt ou au redémarrage et aucune résolution externe à l’exécution.
- Risques : arrêt masquant une passe active, double départ, port occupé, dérive des définitions, confiance TLS contournée et frontal avec accès à des secrets Django.
- Vérification : tester les transitions et refus du contrôleur, les définitions Windows, l’arrêt pendant une écriture réelle et le cycle sur le banc du diagnostic MEP-025 avec les dépendances déjà posées.
- Fichier : `scripts/distribution/installation_cycle.py`
- Fichier : `scripts/distribution/cycle_controller.py`
- Fichier : `scripts/distribution/cycle_plan.py`
- Fichier : `scripts/distribution/cycle_scheduler.ps1`
- Fichier : `scripts/distribution/cycle_windows.py`
- Fichier : `scripts/operations/run_component.py`
- Fichier : `scripts/operations/waitress_service.py`
- Fichier : `backend/tests/test_distribution_cycle.py`
- Fichier : `backend/tests/test_distribution_cycle_plan.py`
- Fichier : `backend/tests/test_distribution_cycle_drain.py`

Le plan local couvre le contrôleur, la configuration et le reçu, les définitions du Planificateur,
les sorties des processus et l’intégration SQLite/Waitress/Caddy. Le protocole du banc réutilise
le lot MEP-024, le runtime technique MEP-059, la pose MEP-061, l’initialisation MEP-062 et les
sondes MEP-025. Les parcours React et les contrats HTTP restent ceux des composants posés.
L’E2E de développement ne vérifie pas les tâches Windows et ne fournit pas de retour ciblé sur
ce changement. Le pré-push et la CI appliquent la matrice du diff réel.

## Préparer une instance

Exécuter MEP-060, MEP-061 et MEP-062, créer le Superadmin initial et collecter les
statiques Django selon [MEP-025](installation-diagnostic.md#exécution). Utiliser un
package MEP-024 construit avec les lanceurs MEP-063, le runtime admis et les
outils de préparation locaux du même candidat. Conserver les empreintes
externes employées à la pose. Sur l’hôte, garder le filtrage des accès
utilisateurs pendant les vérifications de démarrage O01.

Créer un répertoire de contrôle local dédié, du type `C:\AssessControl\instance`,
et son sous-répertoire `frontend`. Garder le chemin complet de `frontend\admin.sock`
sous 108 octets. Installer des ACL distinctes avant toute exécution.

| Identité | Accès requis |
| --- | --- |
| Installation / exploitation habilitée | Outils de préparation, contrôle, tâches et diagnostic. Peut préparer la définition et piloter les tâches. |
| `services.account` | Lecture de la version, du runtime, de la configuration privée et de `cycle.json`. Lecture des marqueurs de cycle. Écriture SQLite et auxiliaires, temporaires et journaux applicatifs selon MEP-021. |
| Frontal | Lecture de Caddy, de `frontend\caddy.json`, des assets et de la paire TLS. Écriture du socket AF_UNIX et du stockage Caddy dans `frontend`. Retirer l’accès à SQLite, aux secrets Django/SMTP et au fichier de configuration de l’application. |

Les deux comptes de service doivent être distincts, non administrateurs et autorisés
à ouvrir une session en tant que tâche. Réserver les droits d’écriture du plan,
des marqueurs et des définitions à l’exploitant habilité. La commande d’administration
Caddy passe par le socket du répertoire protégé. Vérifier positivement et négativement
ces ACL, y compris l’accès au socket depuis une identité sans droit, sur la cible.

Depuis l’environnement de préparation MEP-025, reprendre la configuration,
le SHA complet, le manifeste et la preuve admise correspondant à la pose.
`$runtime` et `$release` désignent les chemins retournés par la préparation et la pose.
Le bloc utilise le Python privé et les wheels déjà installées.

```powershell
$tools = (Resolve-Path "scripts/distribution").Path
$python = Join-Path $runtime "python.exe"
$wheels = Join-Path $release "site-packages"
$entry = "import runpy,sys; tools,wheels=sys.argv[1:3]; sys.path[:0]=[tools,wheels]; del sys.argv[1:3]; runpy.run_module('installation_cycle',run_name='__main__')"
function Invoke-AssessCycle { & $python -I -S -B -c $entry $tools $wheels --state $control @args }
Invoke-AssessCycle prepare --configuration $configuration `
  --source $source --manifest-sha256 $manifestSha256 --runtime-admission $admission `
  --runtime-admission-sha256 $admissionSha256 --frontend-account $frontendAccount
& (Join-Path $tools "cycle_scheduler.ps1") -Action register -PlanFile (Join-Path $control "cycle.json")
```

`prepare` vérifie l’admission, le reçu, les statiques posés, le schéma et le compte initial.
Il produit le plan et la configuration du frontal. Le Planificateur conserve les
identifiants des comptes saisis dans les invites natives. L’enregistrement crée les
cinq tâches désactivées et refuse un nom déjà pris. Les noms dérivent du chemin
SQLite pour que deux préparations de la même base entrent en conflit. Un changement
de configuration exige une intervention d’installation. La [mise à jour MEP-026](installation-upgrade.md)
fait évoluer les actions des tâches avec le plan et la version. Le marqueur de maintenance bloque
`prepare`, `start` et `restart` en cas d’intervention inachevée.

## Exploiter l’instance

```powershell
Invoke-AssessCycle start --runtime-admission $admission --ca-file $ca
Invoke-AssessCycle status --ca-file $ca
Invoke-AssessCycle stop
Invoke-AssessCycle restart --runtime-admission $admission --ca-file $ca
```

`--ca-file` est utile quand l’autorité privée est absente du magasin de confiance.
Les composants sont lancés directement sous le Planificateur Windows. L’API
Waitress écoute sur 127.0.0.1 et Caddy termine TLS avec la paire locale, sur le
port de l’origine configurée. Caddy route API/admin et sert React et les
statiques locaux. Le démarrage attend les sondes MEP-025 et une passe réussie
de chaque worker de remise. D09 utilise l’intervalle de MEP-021 dans la plage
prise en charge par le Planificateur (60 secondes à 31 jours). L’échéance
quotidienne suit l’heure locale configurée (02:00 America/Toronto sur le profil).
Le fuseau Windows doit suivre les mêmes heures civiles et transitions que le
fuseau IANA configuré. Les départs manqués pendant un arrêt sont ignorés.
Les tâches de remise utilisent `IgnoreNew` et une seule passe par lancement.
La purge reste une intervention [MEP-020](journal-purge.md) à coordonner
avec l’arrêt selon O02. La remise SMTP conserve les états MEP-004.

Sur le clone [MEP-027](sqlite-restore.md), ajouter `--services-only` à `start`, `restart`
et `status`. Ce mode démarre et diagnostique Waitress et Caddy en gardant les trois
tâches métier désactivées. Le statut `running-with-workers-suspended` confirme ces
conditions et Health. Utiliser `stop` pour arrêter le clone selon O02.

L’arrêt suspend les nouveaux départs, demande à Caddy d’achever ses requêtes et
ferme ensuite l’API aux nouvelles requêtes. Waitress laisse terminer le code WSGI
engagé. Le contrôleur attend la sortie des tâches en cours, vérifie leurs codes
et contrôle les ports. `--wait` borne chaque attente du contrôleur, avec une
valeur par défaut de 120 secondes. Le délai écoulé déclenche un refus. La tâche
peut continuer et l’arrêt peut être relancé après diagnostic. Un restart lance
le cycle suivant après la réussite de l’arrêt.

Le rapport JSON horodate les opérations en UTC. Il expose le nombre d’instances
actives, l’activation, les dates et le dernier code brut de chaque tâche.
Le code 0 du worker atteste la fin de sa commande. Vérifier la remise SMTP dans
les files et l’administration selon O03/O04. Un code de sortie 1 du contrôleur
signale un refus. En cas de `scheduler-*`, relever les définitions, l’état et
l’historique du Planificateur. Si `health` ou `diagnostic` échoue, reprendre
les contrôles MEP-025. Si `port-open` ou un drainage échoue, appliquer O02 et
identifier le propriétaire avant de sauvegarder à froid ou de redémarrer.

Le cycle utilise les binaires, certificats, statiques et dépendances déjà
posés. Aucun build, gestionnaire de paquets ni émission de certificat n’est
lancé par les commandes d’exploitation. DNS et SMTP internes suivent REF-WIN-01.

## Preuves et limites de qualification

Le banc Windows AMD64 10.0.26300 a réutilisé le package MEP-024 de
`e24cf9dd60555f9f55fcbc01584f657ea6dc0c3f`, avec le manifeste
`59fbe7a54ff41248d8386c123262c016d8101d762af1347876afd5c67ca94170`.
Le lot est resté intact. Les lanceurs MEP-063 ont été copiés à part pour
l’essai. Le banc a utilisé les binaires Waitress 3.0.2 et Caddy 2.11.9, le
CPython 3.13.17 de MEP-059 et une paire TLS jetable vérifiée par le client.
La tâche Windows de chaque composant utilisait le compte interactif du banc.

| Critère | Résultat observé |
| --- | --- |
| CA01 | Cinq tâches enregistrées dans le Planificateur natif. Les deux services sont actifs, les échéances ont un prochain départ et les deux commandes de remise terminent leur première passe avec le code 0. Les neuf sondes MEP-025 passent, dont Health, OpenAPI et les statiques réellement servis. |
| CA02 | Caddy s’arrête via son socket local et Waitress se draine. Le Planificateur indique zéro instance active et les ports sont libres. Le test d’intégration lance une requête avec une transaction SQLite ouverte et relit son commit après l’arrêt. |
| CA03 | Le banc enchaîne démarrage, arrêt et nouveau démarrage sur la même base initialisée. Le démarrage doublé est refusé. Le test ciblé d’arrêt attend également une passe de remise encore active. |
| CA04 | Le banc refuse l’admission absente et un port occupé. Les tests reproduisent un frontal qui quitte, un dernier code de worker non nul, une passe qui demeure active et une passe active qui échoue avant de sortir. |
| CA05 | MEP-061 a posé les quinze wheels avec `NETWORK_ATTEMPTS=0`. Le cycle a réutilisé ces entrées et une origine HTTPS locale. Un essai avec coupure des flux sortants et relais SMTP interne reste à consigner dans la recette cible. |

La réserve I01 porte toujours sur l’admission du runtime. I03 et les futurs PV
portent sur le package exact assemblé, Windows Server, les comptes de service
hors session, les ACL et la PKI du site, les cycles du Planificateur sur la durée,
les effets SMTP avec le relais interne et les contrôles de données de recette.
Le banc confirme la disponibilité des commandes pour les essais indépendants
sur clones MEP-026 et MEP-027. MEP-068 conserve la recette hors Internet du
candidat réel. Le registre conserve le statut Ouvert et la décision produit.

## Revue documentaire et DoD

La préparation du cycle a été écrite avant les travaux techniques. Le contrôle
natif Windows a été extrait du contrôleur lors de la réalisation et rattaché
au même périmètre. Revue de contenu par l’agent. Le README et les index
donnent accès au nouveau point d’entrée, et les liens du diagnostic,
du profil, de l’inventaire et des consommateurs pointent vers son propriétaire.

Revue du README, des règles agents, de la charte, de la DoD, de la stratégie
de tests, des fondamentaux et d’OpenAPI. Le test d’intégration couvre le
drainage de la transaction et le banc traverse les routes existantes via
Caddy et Waitress. Les modèles, migrations, règles des files et contrats
d’API n’évoluent pas. Les 26 tests ciblés de cycle, de drainage et de
diagnostic passent. Les suites larges et les seuils applicables relèvent
du pré-push fondé sur le diff réel et de la CI indépendante du SHA publié.
