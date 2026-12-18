# Lot 4 — Preuves exécutées sur banc

[Index de validation](README.md) · [Bordereau et dictionnaires](bordereau.md)

## Environnement

Banc projet du 14 décembre 2026. Remise du Lot 3 `a18a011ea5e3a68544e2f950ec882d57c1e337e8`.
Intégrité externe des 698 fichiers et du kit 071 v1.0.1 vérifiée avec les ancres publiées.
Un Python de banc CPython 3.13.17, SQLite 3.50.4, Django 5.2.19. Quinze wheels locales avec
`NETWORK_ATTEMPTS=0`. NTFS local et ACL privées. Environ 703 Go libres à la préparation.
Transferts entre deux répertoires distincts du même volume, avec source et preuve séparées.
Le transfert sur le stockage du destinataire demeure un geste de remise.

L’étape isolée MEP-062 a initialisé les SQLite sur les composants vérifiés, avec configuration
v1 et retrait du bootstrap. Les gestes API utilisent le client Django/DRF dans le processus,
avec sessions et CSRF. Les références TLS sont des témoins fictifs d’inventaire. Le banc
ne fournit aucune preuve de transport HTTPS, de tâches Windows ni d’admission I01.
Les récepteurs SMTP de boucle locale apportent une preuve d’acceptation.

## Résultats de banc approuvés

| Besoin | Résultat de banc |
| --- | --- |
| J1 | Deux constitutions vierges `pose-c` et `pose-d`, huit points concordants après rapprochement par alias, appartenance, état, notes, auteurs, Journal et files. Refus observés pour modèle vide, lecture Beta sous Admin Alpha, liste d’identités sous Viewer, passation par Coach non assigné, révision Coach et doublon d’équipe. |
| J2 | 39 points retenus, vérifiés O07 au départ et après transfert, avec intégrité complète, FK à zéro et empreinte inchangée à la lecture 071. Schéma commun, 56 migrations. Copie altérée refusée `DATABASE_ALTERED`. G-R prouve la présence du jalon avant O07 et l’absence du jalon postérieur. |
| J3, G4 | G4 15b et deux poses indépendantes de 15c. A3 passe à [5, 9, 8]. A2 archivé refuse `evaluation_archived`. La provenance initiale reste stable. 15d confirme la sélection invalide ou hors périmètre, la non-fusion des lignées homonymes et l’absence de repli sur un run plus ancien. Le témoin séparé A2 avec score manquant a passé intégrité et FK et a été refusé `BUSINESS_INTEGRITY` par O07. |
| J3, organisations | 23 DELETE retournent 400 sur les familles, versions, plans sans run, états de passation, mix et sept états de notification. Projections 071 et files identiques avant/après. R7 constate 404 puis 201 avec deux Superadmins et assignation finale au seul acteur. |
| J3, G-J | Le vrai reçu G-J est suspendu après un lot. La reprise finit à deux suppressions cumulées. Les lignes à la borne, après la borne, hors plafond et l’activité historique subsistent. |
| J4 | L’oracle G5 au 14 décembre à Toronto donne 3 actives, 2 avec résultat, 1 sans résultat et 1 échéance en retard. L’API l’a confirmé. G-N historique matérialise une attente réellement due et fait accepter un message par le relais. La répétition produit zéro remise. L’intention archivée reste `pending`, 0 tentative, reprise inchangée. Les deux poses courantes ont chacune 8 acceptations dont une récupération. Sur NOTIF-002, deux confirmations/avis admissibles seuls sont acceptés. Dix intentions à provenance ancienne ou ambiguë restent identiques. |
| E1–E3 | Intégrité, liaisons, notes [0, 10] et repères exacts, corrélations ID/portée, retrait de droit sur une session de Coach conservée et origine du Journal détachée. Récupération ID 1 en attente avant et absente après. Refus de l’empreinte du permis et d’une sélection hors fiche. |

Les premières poses partielles et le premier montage G-J ont servi au diagnostic. Seuls les
points `gr` et `e2` de la pose B participent au bordereau. Le calcul de concordance exclut
des comparaisons directes les dates, UUID et corrélations propres à chaque pose. Aucun ordre
de commit pendant une capture concurrente ne peut être tiré de la preuve G-R.

La [qualification J2/J3 après R1](restaurations.md) complète ce relevé du socle.

## Écarts et suites

| État | Pièces restantes et condition |
| --- | --- |
| Variantes J2/J3 à instruire | Le [visa R1](../mandat-o08.md#visa-produit-du-15-décembre-2026) couvre le correctif. Exercer J2 avec un point ancré et le démarrage services seuls, puis les doubles restaurations J3 sur deux destinations vierges par jeu historique. Produire les comparaisons et faire valider chaque variante suivant les [suites de R1](../mandat-o08.md#suites-de-r1-pour-le-lot-4). |
| Couverture de banc partielle | Les scénarios de défaut au contrôle final de purge, de longue durée et de transport réel utilisent leurs propres cartes. Les pièces négatives couvrent le score absent, la dernière série incomplète, l’origine attachée incohérente, l’altération de transfert et le fichier tronqué à l’entrée. La copie tronquée a échoué à la lecture d’intégrité. Son emploi par le cycle destinataire reste à vérifier. |
| Exécution sur site | Visas I01 et I03, stockage et ACL destinataires, fenêtre quotidienne et présence en boîte lorsque requises, admission du candidat exact et valeurs C11. Le parcours G-R O06/065 exige ses propres pièces. R3 reste ouvert et bloqué. |

## Revue documentaire et DoD

Le document de préparation a précédé les gestes et la construction du banc. Revue du README
produit, des règles, de la charte, de la DoD, de la stratégie de tests, de l’architecture/API et
des fiches propriétaires. Diff de prose, notices et bordereau. Le code, les migrations, les
contrats, l’outillage du dépôt et les interfaces publiques conservent leur portée. Les gates
applicatifs, la couverture et les E2E sont hors du plan de ce diff. Le produit a validé le socle
et ses limites. La livraison applique le pré-push et la CI du SHA exact selon le circuit de
publication. I01, I03, C11 et R3 restent ouverts.
