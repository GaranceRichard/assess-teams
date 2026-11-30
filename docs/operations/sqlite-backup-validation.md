# MEP-064 — Preuves et revue documentaire

[Procédure et préparation préalable](sqlite-backup.md) · [Référence O07/O08](operations-continuity.md).

## Scénarios permanents

| Critère | Preuve automatisée |
| --- | --- |
| CA01 | `test_sqlite_backup_concurrency.py` : trois répétitions indépendantes DELETE et WAL, deux processus, 24 transactions organisation/journal, écriture suspendue entre les deux INSERT à l'entrée de la sauvegarde ; transactions entièrement présentes ou absentes |
| CA02 | `test_sqlite_backup.py` et `test_sqlite_backup_provenance.py` : configuration, références privées, application, assets, runtime et fichier supplémentaire conservés ; vérification après suppression des originaux et capture depuis un backend au format MEP-024 |
| CA03 | Fermeture avant empreinte, version par contenu, comparaison des migrations et objets SQLite à la référence de confiance, références résolues enregistrées à la capture |
| CA04 | Copie isolée, quick/full integrity, FK et invariants métier ; jalons et 24 commits sur la source ; lot intact vérifiable après déplacement et redirection des originaux |
| CR01 | Méthode de copie brute rejetée, fichier actif exclu des fichiers supplémentaires, répertoire brut sans manifeste et lot incomplet refusés |
| CR02 | Octets SQLite/privés/inventaire altérés, SQLite illisible, FK et provenance métier incohérentes ou migration manquante refusés, même après recalcul d'empreinte pour atteindre les contrôles profonds ; table, colonne et index incompatibles refusés ; source témoin préservée |
| CR03 | Manifeste à champs autorisés seulement, champ secret ajouté refusé sans écho, configuration invalide et diagnostics sans contenu ni chemin privé ; arguments invalides expurgés et aide disponible |
| Échecs opératoires | Espace insuffisant, source verrouillée avec expiration, interruption, fichier requis absent, configuration modifiée en cours de capture ; anciens lots valides préservés |

Les essais WAL vérifient la méthode de copie ; ils ne changent pas le profil DELETE/FULL de production.
Les octets privés restent dans les temporaires de tests ; aucun artefact de sauvegarde n'est versionné.

## Revue documentaire et DoD

Préparation réellement écrite avant les fichiers techniques dans `sqlite-backup.md`, puis liste
ajustée avant séparation des fichiers d'inventaire et d'échecs pour respecter les 200 lignes.
Le gate a d’abord refusé le regroupement des références sur des lignes « Fichiers » ;
ces références déjà préparées ont été reformattées en entrées « Fichier » unitaires.
Le document propriétaire couvre le contrat opératoire et tous les fichiers techniques du lot ;
aucun remplissage du README ne remplace cette préparation. La version par contenu est explicite.
Relecture des règles, charte, DoD, stratégie, architecture et contrat API effectuée : aucun changement
HTTP, modèle, migration, interface, permission produit ou parcours E2E. README produit inchangé :
les usages et l'installation publique ne changent pas ; l'index documentaire expose la procédure.
Les références historiques et preuves MEP-022 restent conservées ; son entrée O07 est reliée à l'outil.
La description SQLite et l'architecture sont actualisées sans annoncer une installation MESS qualifiée.

Restent distincts : ACL et compte réellement habilités, inventaire exhaustif propre au site,
package/runtime approuvé, stockage séparé, restauration et traitement des effets SMTP (MEP-027),
fréquence/rétention, qualification I01 et recette MEP-072. Aucun RPO/RTO ni GO MESS n'est déduit.
Le registre de statut n'est pas clôturé automatiquement par une preuve de code.

## Résultats de validation

Le dernier passage ciblé sur Windows a réussi 37 cas fonctionnels et d’intégration. Le contrôle
des permissions du parent de vérification est réservé à POSIX et s’exécute en CI Linux. Ruff,
formatage et cohérence des migrations sont passés.
La première campagne backend complète a été interrompue pour rendre explicites les permissions
privées du répertoire brut dans le test de refus POSIX ; aucun succès de campagne interrompue
n’est réutilisé. Le pré-push exécute le backend complet sur le candidat final commité.
Le plan calculé sélectionne documentation + backend complet ; frontend/E2E exclus comme prévu.
Les validations finales et la CI du SHA publié sont consignées dans le compte rendu de livraison.


## Préparation du changement — fermeture du banc multiprocessus en CI

- Périmètre : séparer le banc concurrent de la session pytest qui fusionne les données de couverture.
- Objectif : terminer les processus SQLite et leurs auxiliaires Python avant la collecte de la partition.
- Effets attendus : les assertions DELETE/WAL restent exécutées et le rapport de couverture reste complet.
- Risques : laisser un auxiliaire POSIX produire un fichier tardif ou diminuer la preuve de concurrence.
- Vérification : six cas multiprocessus ciblés, contrôle des rapports du SHA correctif et gate backend complet.
- Fichier : `backend/tests/sqlite_backup_process.py`
- Fichier : `backend/tests/test_sqlite_backup_concurrency.py`

Le pré-push de `8b82208` a réussi avec 1 808 tests et 98 % de couverture. Les dix partitions du
[run GitHub 44828198117](https://github.com/GaranceRichard/assess-teams/actions/runs/44828198117)
ont réussi. La fusion a refusé le fichier `.coverage.4.<hôte>.pid…` en plus de `.coverage.4`.
Le fichier supplémentaire est une collecte issue d’un interpréteur `-c` sous Python 3.13.
La partition 4 contient les six scénarios MEP-064 qui démarraient des enfants `spawn` dans le parent
pytest. Un auxiliaire POSIX peut donc écrire après la fusion. Le banc sera exécuté derrière les
sorties capturées d’un processus dédié, comme le [banc SQLite existant](../../backend/tests/sqlite_probe_helpers.py).
La couverture des processus et la règle d’exhaustivité de la fusion restent en vigueur.


## Contre-épreuves NC01 à NC03

Sur la base `a0fbc308`, dix cas échouent et les trois aides CLI passent. Le lot accepte
une table absente avec sa migration enregistrée, et un lot re-empreinté accepte une table
ou un index supprimé, ou une colonne ajoutée. Une jonction d'origine provoque un faux
refus. Le parseur donne des diagnostics variables et recopie les valeurs fictives dans
trois des quatre cas de saisie. Après correction, les treize cas passent sur Windows.

- `test_sqlite_backup_schema.py` capture une vraie base Django migrée et contrôle des lots dont
  les empreintes ont été recalculées en laboratoire, ainsi que le refus d'une version inconnue.
- `test_sqlite_backup_provenance.py` contrôle la jonction Windows ou le lien POSIX d'origine,
  le format historique, l'alias déjà présent à la capture, une référence altérée et un lien dans le lot.
- `test_sqlite_backup_cli.py` vérifie les deux flux et les codes de sortie pour la commande
  principale et ses sous-commandes, avec uniquement des marqueurs fictifs.

La préparation du correctif a précédé les régressions permanentes. La revue du README, des règles,
de la charte, de la DoD, de la stratégie de tests et des contrats d'architecture confirme que la
CLI O07 porte les seuls changements de comportement. Le profil SQLite, les contrats d'interface,
les modèles, les migrations produit et le registre canonique restent inchangés. La campagne
renforcée backend et la CI indépendante vérifient les entrées effectivement publiées.

Sur le candidat stabilisé, le passage ciblé O07 sous Windows donne 54 réussites et un cas
réservé à POSIX, dont les six essais concurrentiels. Ruff et le formatage des fichiers O07
passent. Un passage interrompu par une modification du code en cours de capture a correctement
refusé l'entrée avec `INPUT_CHANGED` et n'est pas utilisé comme preuve.

Le premier pré-push a bloqué la publication sur 37 refus de schéma, dont les six essais
concurrentiels. Les migrations historiques peuvent replacer une colonne dans la table
`journals_logentry` tout en conservant ses propriétés. Le cas ciblé de retour à la migration
`0010_journalpurgerun` et réapplication reproduit le refus avant la normalisation. Après
correction, la campagne associant les tests de migrations et O07 obtient 69 réussites
et un cas réservé à POSIX. Elle conserve les refus de structure après recalcul des empreintes.

Le passage complet suivant a révélé que le pré-push place son répertoire temporaire dans le
worktree. Les tests de provenance créent désormais leurs références privées hors dépôt avec
le montage fictif MEP-021 existant. Ce défaut de montage a été confirmé avec un répertoire
`--basetemp` dans le worktree, puis corrigé. Les quatre tests de provenance et le scénario
de contention interrompu par un saut d'horloge passent sur ce même montage de test. Les
quatre échecs de la campagne interrompue ne sont pas réutilisés comme preuve de livraison.


## Clôture fonctionnelle approuvée le 2026-11-30

Le responsable produit approuve la clôture de MEP-064 le 30 novembre 2026. Le [registre E03](../backlog/tracking/mess-e03.md)
consigne le statut Réalisé et sa date. La décision s’appuie sur la [réalisation initiale `8b822087`](https://github.com/GaranceRichard/assess-teams/commit/8b8220878480f7861a60005fef0bc09f23f4bca7),
le [correctif `507c7e0bcec95e260568bcd86cc237c8d6dd39b3`](https://github.com/GaranceRichard/assess-teams/commit/507c7e0bcec95e260568bcd86cc237c8d6dd39b3)
et la [CI indépendante 46517408789 réussie](https://github.com/GaranceRichard/assess-teams/actions/runs/46517408789).
Les contre-épreuves valident la levée de NC01, NC02 et NC03. Les preuves et dates historiques sont conservées ci-dessus.

La décision accepte les réserves de compatibilité des lots historiques et les préconditions
opératoires du [contrat O07](sqlite-backup.md). La restauration MEP-027, le rollback MEP-065 et la
recette de reprise MEP-072 restent à réaliser. I01 et I03 restent ouvertes. MEP-026 et MEP-027
conservent leur dépendance à MEP-063.

La clôture actualise le registre, ses vues et les références courantes à la qualification de
sauvegarde. La validation de ce diff documentaire vérifie les indicateurs dérivés et la cohérence
avec les sources. La CI du correctif fournit la preuve applicative.
