# MEP-065 — Retour au couple précédent après mise à jour

[Contrat F15](../backlog/source/mess/f15.md#mep-065--revenir-à-la-version-précédente-après-une-mise-à-jour) ·
[O06 / MEP-026](installation-upgrade.md) · [O08 / MEP-027](sqlite-restore.md).

## Préparation du changement — MEP-065

- Périmètre : orchestrer sur Windows le retour au couple précédent d'une mise à jour achevée et tracée par MEP-026. Utiliser une destination O08 distincte, préparée avec l'ancienne version et un seul CPython privé sur l'hôte.
- Objectif : rattacher le point sélectionné à la mise à jour réelle, conserver la base mise à jour et vérifier la reprise HTTPS avec les tâches suspendues.
- Effets attendus : relire la trace et l'ancre O07, vérifier la configuration et les fichiers du couple précédent, installer une copie SQLite neuve via O08, drainer la source et démarrer seulement les services sur le clone. Garder des traces privées et les marqueurs de maintenance nécessaires.
- Risques : substitution d'une trace ou d'un lot, écart de configuration, écrasement d'une base, partage de chemins modifiables, dérive de schéma, incident après arrêt et réémission SMTP.
- Vérification : tester les vrais refus avant reprise, la provenance, le verrouillage des deux instances, le maintien des tâches désactivées et le drainage après échec. Exercer le parcours Windows avec packages identifiés et jalons fictifs selon REP-REF-01.
- Fichier : `scripts/distribution/installation_rollback.py`
- Fichier : `scripts/distribution/rollback_operation.py`
- Fichier : `scripts/distribution/rollback_history.py`
- Fichier : `scripts/distribution/rollback_snapshot.py`
- Fichier : `scripts/distribution/package_sources.py`
- Fichier : `scripts/distribution/cycle_windows.py`
- Fichier : `scripts/distribution/invoke-package.ps1`
- Fichier : `scripts/distribution/package_assemble.py`
- Fichier : `scripts/distribution/package_tooling.py`
- Fichier : `backend/tools/sqlite_backup_schema.py`
- Fichier : `backend/tools/sqlite_backup_bundle.py`
- Fichier : `backend/tools/sqlite_restore.py`
- Fichier : `backend/tools/sqlite_restore_destination.py`
- Fichier : `backend/tests/test_distribution_rollback.py`
- Fichier : `backend/tests/test_distribution_rollback_snapshot.py`
- Fichier : `scripts/distribution/test_package_tooling.py`

## Plan de validation

Commencer par le contrôle de provenance et les transitions MEP-065, puis exercer les refus et
l'intégration avec le vrai lot MEP-064, la restauration MEP-027, le cycle MEP-063, les actions Windows,
les outils du package MEP-024 et le diagnostic MEP-025. Les dépendances transitives sont SQLite,
les migrations Django de la version d'origine, CPython et les wheels, les ACL et chemins Windows,
Caddy et Waitress. Le parcours utilisateur concerné est le parcours d'exploitation HTTPS du banc
Windows. Les parcours Playwright de développement ne pilotent pas la CLI ni le Planificateur.
Aucun modèle ni contrat API ou React n'évolue. Le pre-push et la CI conservent le plan imposé
par le diff, y compris le périmètre transverse de l'outillage de distribution.

## Sélectionner le point

L'autorité O06/O08 désigne le clone, les deux identités, la mise à jour et son point
de retour. Elle recense les commits postérieurs au point et leurs effets externes,
et autorise leur absence sur le clone. Conserver séparément le nom et le SHA-256
de la trace MEP-026 achevée, l'UUID et le SHA-256 du lot O07 relevés à la capture,
ainsi que la référence de l'autorisation. La trace doit provenir du contrôle de la
source et son identité d'arrivée doit être celle du cycle installé. Une trace de
mise à jour inachevée relève du diagnostic O06.

Garder l'accès au frontal limité aux vérificateurs. Suspendre les producteurs
hors Planificateur, notamment la purge, et les sorties SMTP jusqu'au rapprochement
O08. Contrôler l'espace du lot, des releases et de la copie, les ACL et les deux
comptes Windows selon [MEP-063](installation-cycle.md#préparer-une-instance).
L'autorité conserve la source mise à jour avec ses données, sa configuration,
ses journaux et son plan. Ces éléments servent à rapprocher les commits absents
et les acceptations du relais.

## Préparer le clone

Préparer des racines de clone locales et courtes avec MEP-060. Copier la release
précédente conservée par MEP-026, avec son package, ses wheels posées et son reçu
d'installation, sous le même nom par empreinte dans la racine du clone. Demander à
MEP-061 de réutiliser cette pose en lui présentant le package authentifié hors des
racines du clone. Une réinstallation séparée peut régénérer les lanceurs
Windows de pip avec des octets différents. O08 exige les octets du lot et
contrôle aussi le reçu. Partager le CPython privé de la source, en lecture seule
et avec la même preuve d'admission. Utiliser une configuration MEP-021 issue du
point sauvegardé. Adapter les chemins, l'origine et les ports
HTTPS/API, la paire TLS, les références des secrets valides et le compte Windows
du clone. Conserver les autres réglages du point, dont les limites de connexion,
les proxys, les paramètres SMTP, les déclencheurs et la conservation. Consigner les
adaptations dans la décision et protéger le lot privé avec des ACL dédiées.

Collecter les statiques avec la release précédente et le CPython privé suivant
[MEP-025](installation-diagnostic.md#exécution), en pointant vers la configuration
du clone. Réserver une base SQLite neuve, sans initialisation ni bootstrap.
Préparer un contrôle neuf avec le sous-répertoire `frontend`, les ACL MEP-063
et des ports libres distincts. Rétablir les fichiers persistants externes du
point sur des chemins propres au clone, dans l'ordre déclaré lors de MEP-026.

## Exécuter le retour

Dans le [lanceur authentifié MEP-024](installation-guide.md), pointer `$package` et
ses ancres vers une remise qui expose `rollback`. La configuration passée à la
commande est celle du clone. Fournir à chaque `--required-file` le chemin absolu
d'un fichier persistant externe rétabli sur le clone.

```powershell
Invoke-AssessTool rollback @(
  '--state', $sourceControl, '--clone-state', $cloneControl,
  '--configuration', $cloneConfig, '--upgrade-trace', $upgradeTraceName,
  '--upgrade-sha256', $upgradeTraceSha256, '--point', $backupId,
  '--backup-sha256', $backupManifestSha256, '--authorization', $decisionReference,
  '--runtime-admission', $admission, '--frontend-account', $frontendAccount,
  '--ca-file', $ca, '--maintenance-confirmed', '--private-storage-confirmed'
)
```

La commande verrouille les deux contrôles. Elle compare le plan sauvegardé, la
configuration de départ, Caddy et les fichiers de l'ancienne release avec le lot
lié à la trace. O08 vérifie le schéma dérivé des migrations de l'ancienne version,
l'inventaire, les dépendances posées, les statiques et les fichiers externes. La
copie SQLite est installée de façon exclusive. Le cycle prépare le plan du clone
et inscrit cinq tâches désactivées via les deux invites de credentials Windows.
Le drainage O02 arrête alors la source. Le clone démarre après l'arrêt vérifié de
la source et termine par le diagnostic MEP-025 avec les trois tâches suspendues.

| Résultat | Exploitation |
| --- | --- |
| `recovered-services-only`, code 0 | Conserver le JSON et le journal privé `rollback-*.jsonl` du clone. Vérifier le point métier, les effets externes et les mesures avant toute décision de bascule. |
| `failed` avant le drainage | La commande conserve la base source. Si le clone est partiellement préparé, garder son contrôle, sa copie et ses preuves pour le diagnostic. |
| `failed` pendant le drainage ou le démarrage | Garder les accès filtrés. Lire la phase, le diagnostic, les composants et le résultat du nettoyage disponibles. Confirmer l'état réel via O02, puis terminer l'arrêt si nécessaire. |

Le marqueur `upgrade.pending` protège le clone dès la restauration et la source
dès le drainage. Les deux restent présents après la reprise des services.
O02 permet toujours le statut et l'arrêt, avec `--services-only` pour observer le
clone. Toute levée de ces marqueurs relève d'une intervention autorisée sur
l'état vérifié. Avant une reprise métier, rapprocher les intentions restaurées
avec les acceptations du relais. Traiter les situations incertaines avant de
réactiver les tâches selon O08.

## Mesurer selon MEP-022

Déclencher un chronomètre monotone à l'incident simulé, relever son UTC et
journaliser décision, vérification/copie, arrêt, diagnostic et contrôle final
des données. Le journal MEP-065 fournit les étapes de commande et les durées O08.
Comparer le jalon A récupéré, B/U absents et l'inventaire des autres commits
et effets externes. Calculer l'écart à l’UTC du dernier jalon validé retrouvé, consigner
la fenêtre O07, la précision retenue et les bornes des sondes d'interruption.
Un refus donne le temps écoulé et la phase. Le temps de reprise observé inclut la
décision et le dernier contrôle réussi. [Mesures de référence](operations-continuity.md#mesures-et-bornes).

## Qualification indépendante du 10 décembre 2026

Le banc Windows 11 AMD64 10.0.26300 utilise CPython privé 3.13.17, SQLite 3.50.4,
Caddy 2.11.9 et Waitress 3.0.2. La pose et le démarrage ont utilisé les artefacts
vérifiés et des données fictives. Les sources et manifestes sont épinglés.

| Usage | SHA Git | SHA-256 du manifeste |
| --- | --- | --- |
| Avant mise à jour et restauré | `bd24277b118012921991249428783d9c3cacbb5d` | `dfe12935c5416efac66d0ae9053ee2d2229923de35f21de701f97dcb996d24bc` |
| Après mise à jour MEP-026 | `87c55f55a66422fd974968a1c605d389cdd9a809` | `9671eb86e28a169c7be5f6e59014a9236c44695d54ee6074eec34281d0c75e24` |
| Lot d’outillage de l’essai final | `c68c849a7ed01eec424ae81cbcfd58c82ba4c958` | `a78bf4bd9848b8170c11f270f131826682c639a300aa59523464683576d78bc7` |

Point `5f41414d-32aa-4a20-b9e7-71ab428dc6ba`, manifeste O07
`13f7f491c4ff7e2455d5b9a04f3e9aaee4f5d4a4aa025c7dff85f97f799409eb`,
empreinte de trace O06 `f8dc812da3cc9712df4b2381dce3ddbeea175fd835d0ad768bad859c0d3185dc`.
Après la mise à jour réelle, le banc a refusé la trace désancrée et une pose
dont quatre lanceurs pip, leurs fichiers RECORD et le reçu divergeaient.
Après réutilisation de la release conservée, les neuf sondes MEP-025 passent.
Le clone retrouve A et le fichier externe. La source arrêtée conserve A, B et U
et son empreinte SQLite. Les trois tâches du clone restent inactives et désactivées.
Les contrôles gardent les marqueurs et la trace d'origine.

| Mesure MEP-022 | Observation |
| --- | --- |
| Jalon récupéré A | 14:25:14,432 UTC. B et U sont absents du clone, conservés sur la source et observés à 14:28:13,082 et 14:28:13,092 UTC. |
| Fenêtre de capture O07 | 14:26:37,633 à 14:27:27,350 UTC. |
| Incident et écart au jalon A | 14:33:51,339 UTC. Écart de 516,9 s, incluant la préparation du banc entre la mise à jour et l'incident simulé. |
| Reprise de l'incident au dernier contrôle | 47,9 s. L'acceptation est simulée, la copie vérifiée par O08 prend 15,0 s et le drainage prend 5,2 s. |
| Fenêtre entre sondes HTTPS réussies | 12,2 s entre la dernière réponse 200 source à 14:34:22,391 et la première du clone à 14:34:34,575 UTC. 54 sondes, cadence de 250 ms entre cycles et délai de 700 ms par requête. |

Les phases utilisent une horloge monotone. Les écarts des jalons sont rapportés
au dixième de seconde. Les bornes HTTPS décrivent les sondes observées.
Le banc a piloté de vrais processus avec un adaptateur du Planificateur. Les comptes,
ACL, enregistrements COM et opérations de relais en cible restent à qualifier dans
le cadre d'I01/I03 et d'O08. Les deux packages partagent le graphe des migrations.
Les tests SQLite exercent la migration supplémentaire et les refus de schéma.
Les jalons sont des écritures fictives suivies dans la base. La recette MEP-072
et les décisions fonctionnelles restent à leurs échéances propres.

| Campagne locale | Résultat | Durée |
| --- | --- | ---: |
| Intégrations initiales rollback, O08/O07, update, cycle et diagnostic | 51 réussites | 91,1 s |
| Entrée de remise MEP-024 et compatibilité historique | 5 réussites | 2,4 s |
| Non-régression du processus isolé | Échec reproduit avant correction, puis 6 réussites sur le fichier concerné | 19,1 s après correction |
| Rollback et restauration après le contrôle des chemins optimisé | 25 réussites, dont schéma incompatible, lot altéré, provenance et diagnostic non démontré | 55,6 s |
| Assemblage du lot d’outillage final de banc | 698 fichiers, vérification des entrées et du ZIP réussie | 23,1 s |

## Revue documentaire et décision

La préparation précède les changements. Les ajustements tirés du banc restent
dans les fichiers et risques préparés. Le README, l'index, les fondamentaux, O06,
O08 et le contrat de remise signalent le nouveau parcours. Les règles agents, la
charte, la DoD, la stratégie de tests et le contrat HTTP/OpenAPI ont été vérifiés.
Le diff touche l’outillage distribué et impose le plan exhaustif du pré-push et de
la CI.

## Clôture fonctionnelle approuvée le 2026-12-11

Le responsable produit approuve sans dérogation la clôture de MEP-065 le 11 décembre 2026.
Le [registre E03](../backlog/tracking/mess-e03.md) consigne la réalisation au 10 décembre 2026.
La décision s’appuie sur les essais ci-dessus et la
[CI indépendante du SHA `1cd9e46763bef70448e03968fe3c1600b889f846`](https://github.com/GaranceRichard/assess-teams/actions/runs/48594883949).
I01 (admission du runtime), I03 (qualification sur cible) et la recette MEP-072 restent ouvertes.
Les mesures décrivent les observations du banc. Les engagements de service MESS, dont RPO et RTO,
relèvent d’une décision distincte selon MEP-022 et C11.
