# 8d · Inventaire avant capture R2

[Décision](README.md) · [O07](../../../operations/sqlite-backup.md) ·
[Refus de banc et deux ancres](refus.md) · [REP-REF-01](../../mep-072/protocole.md)

## Inventaire de banc et condition de signature

Sur les deux poses G-R d’essai du 29 décembre, **zéro fichier persistant métier additionnel**
à passer par `--required-file`. La liste ordonnée proposée est `[]` pour ces poses seulement.
La remise authentifiée complète reste nécessaire pour retrouver le code de santé, les dépendances
et les outils. Ne pas lancer la capture de recette sur la seule foi de cette liste.

| Périmètre relu indépendamment | Témoin et contre-épreuve, par pose | Source de restitution |
| --- | ---: | --- |
| SQLite | 1 base, 56 migrations | Sauvegarde en ligne dans `database.sqlite3`. Aucune copie des WAL, SHM ou journaux actifs. |
| Configuration effective | 1 JSON + 3 fichiers privés | Clé Django et paire TLS inventoriées, aucun secret SMTP configuré sur le banc. À la reprise, rétablir les références valides du clone sous ACL. |
| Backend Python et JSON du manifeste MEP-024 | 233 attendus, 231 dans O07 | 231 identiques, y compris les migrations. Les deux autres sont dans la release vérifiée. |
| Interface et statiques | 9 + 349 | Arbres posés et collectés, repris par inventaire récursif. |
| Runtime | 34 | CPython unique de banc rapproché de l’admission et de la pose. Ne jamais exécuter le contenu d’une sauvegarde. |
| Fichiers supplémentaires | 0 | Répertoires de logs et temporaires vides, répertoire de données limité à la base. Aucun dépôt de fichiers métier sur ces deux clones. |
| Supports conservés à part | Hors des 627 entrées | ZIP, manifeste, vérificateur, admission, 15 wheels et reçu de pose, Caddy, procédures, preuves, permis, décisions, configuration du cycle et pièces de confiance. Protéger séparément les effets SMTP, logs et historiques nécessaires au rapprochement. |

Comparaison par `inventory8.py` sous ACL. Partir du JSON et du manifeste **de pose**,
énumérer tous les fichiers backend Python/JSON et les arbres réellement posés. Comparer les
chemins aux sources du privé, exiger une seule occurrence et contrôler index contigu, taille,
SHA-256 du fichier réel et de chaque copie. Vérifier l’ancre du manifeste puis celle de
l’inventaire avant lecture. Relire séparément la base et rapprocher intégrité, FK et contenu.
Les octets du runtime et des fichiers déjà capturés ne sont pas à ajouter deux fois.

| Pose | Fichiers hors base, octets | SQLite, octets | Minimum strict à dépasser en octets |
| --- | ---: | ---: | ---: |
| Témoin | 30 041 321 | 544 768 | 31 130 857 |
| Table indépendante | 30 041 332 | 548 864 | 31 139 060 |

Le précontrôle exige plus de deux fois la taille de la base plus les fichiers inventoriés.
Ajouter la marge réelle pour variations, stockage, temporaires, transfert et vérification.
L’ancien G-R d’origine comportait 186 statiques. Le dérivé J2 et ces poses en comportent 349.
Conserver le relevé de la pose réellement utilisée.

## Couverture retenue pour R2

`backend/health/__init__.py` et `backend/health/views.py` sont hors de la sélection
[application_files](../../../../backend/tools/sqlite_backup_files.py).
La route de la [sonde](supervision.md) dépend du second. Les deux fichiers ont les mêmes
octets que le package sur les deux poses. Leur identité se vérifie dans le package,
en complément des vérifications du lot O07.

Le [visa R2](../arbitrages.md#r2--couverture-du-lot-fermé-et-du-package) retient le
package exact authentifié pour ces fichiers. Avant d’autoriser la capture et lors de la
reprise, vérifier sa disponibilité, son intégrité et sa concordance avec la pose et le
point sélectionné. Consigner SHA, manifestes et empreintes des deux fichiers. Suspendre
le geste si un de ces prérequis manque. Aucune extension d’O07 ni option D pour ce motif.

Le [déclencheur 071](../../../../scripts/recette_mep071/backup_handoff.py) confirme
l’inventaire et ne transmet aucun externe. Si un externe obligatoire non couvert est découvert,
suspendre R2 et soumettre l’[option D](../lot-1.md) à visa (2–4 j-p conditionnels).
Exiger une liste ordonnée vérifiée avant départ, avec refus si elle est absente, permutée
ou divergente. Aucun ajout manuel après capture. O06 ajoute la release complète, le
plan, la configuration Caddy et les externes désignés dans sa propre capture.

## Fiche à signer pour chaque capture

Consigner sous ACL l’instance, le couple SHA/manifestes, l’UUID G-R de départ, date réelle,
comptes, droits, espace, producteurs, inventaire réellement figé et ancre séparée. Pour chaque
externe, indiquer rang, rôle, référence source, taille, empreinte, mode de restitution et référence
cible. Faire viser même la liste vide par Exploitation et Données avec référence et UTC.
Toute dépendance absente, mutable ou non attribuée arrête la préparation.

Après 8b, M1 et contrôle de la sonde, relire A. Valider `o07_confirmed` sur le plan exact.
Deux clients, 60 s de chauffe, 300 s de mesure, un seul départ à +60 s de mesure, drainage.
Noter écart réel, début et fin de copie, UUID et ancre indépendante. Vérifier le lot fermé,
transférer intégralement sous le même UUID, revérifier avec **la même ancre** et comparer
les octets. Chronométrer chaque étape séparément. Écrire et relire B ensuite. En cas d’écart,
isoler, préserver et appliquer R0, sans redéclenchement. Garder trois fiches indépendantes.
Le classement des C-n relève toujours de R3, y compris si les deux vérifications réussissent.
