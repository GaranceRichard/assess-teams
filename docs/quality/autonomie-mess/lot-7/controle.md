# L1–L3 — Comparaison indépendante des copies G-J

[Commande et reçus](purge.md) · [Cadre de lecture](../lot-4/lectures.md)

## Contrôle préalable à deux

1. Exploitation présente l’identité du clone, le point O07, le reçu d’origine, ses options et
   la décision couvrant le fichier de destination, la durée, le mode et le créneau. Données
   lit séparément la décision et compare la liste des gels. Les valeurs sensibles restent
   sous ACL. Le format de l’autorisation n’atteste pas sa portée.
2. Relever l’empreinte du fichier au repos. En l’absence de décision, ou si le relecteur
   présente l’UUID d’un autre point, fermer la fiche en refus, **sans lancer Django**.
   Attester absence de nouveau PID, empreinte identique et maintien de la suspension.
   Ouvrir une autre fiche avec les bonnes entrées. Sur reprise, viser l’UUID déjà stocké
   et sa référence initiale. Un changement impose une décision séparée, jamais une retouche.
3. Sur les seules copies saines, relever le schéma, les tables et le détail du reçu avant et
   après. Utiliser les inventaires approuvés puis comparer les deux fichiers fermés ci-dessous.
   Les décomptes seuls ne détectent pas le remplacement d’une ligne. Sur négatifs ne comparer
   que les empreintes et les projections explicitement autorisées de la [carte](purge.md).

## Lecture locale

Fournir les chemins absolus de deux copies de travail distinctes, jamais la base en service.
En l’absence de fichier auxiliaire ou d’écrivain, contrôler les empreintes selon E1.
Renseigner les ID dont la disparition est **prévue** entre les deux états avant toute
lecture du résultat. Saisir `aucun` pour simulation ou refus, `3` pour G-J pause → fin,
`1,2` pour ante → plafond 2, `1,2,3,4,5` pour ante → épuisement des cinq témoins.
Passer uniquement les deux copies de la même lignée dans le même schéma. Le lecteur habilité
compare en mémoire toutes les colonnes sans publier de valeurs. Aucun fichier créé.

```powershell
$avant = Read-Host 'Fichier de travail fermé avant'
$apres = Read-Host 'Fichier de travail fermé après'
$attendus = Read-Host 'ID à supprimer séparés par des virgules, ou aucun'
$lecture = @"
import sys, sqlite3
from pathlib import Path
from contextlib import closing, ExitStack

def require(ok, step):
    if not ok:
        raise SystemExit(step)

def read(db, query):
    return db.execute(query).fetchall()

def rows(db, table):
    name = table.replace(chr(34), chr(34)*2)
    return read(db, 'select * from '+chr(34)+name+chr(34)+' order by rowid')

left, right, ids = sys.argv[1:]
expected = [] if ids == 'aucun' else sorted(int(i) for i in ids.split(','))
require(not Path(left).samefile(right), 'same_file')
with ExitStack() as stack:
    pair = []
    for value in (left, right):
        path = Path(value).resolve(strict=True)
        require(path == Path(value), 'path')
        for suffix in ('-wal','-shm','-journal'):
            require(not Path(str(path)+suffix).exists(), 'auxiliary')
        db = stack.enter_context(closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)))
        require(read(db, 'pragma integrity_check') == [('ok',)], 'integrity')
        require(not read(db, 'pragma foreign_key_check'), 'fk')
        pair.append(db)
    a, b = pair
    schema = 'select type,name,sql from sqlite_master order by type,name'
    require(read(a,schema) == read(b,schema), 'schema')
    tables = [n for kind,n,_ in read(a,schema) if kind == 'table']
    logs = 'journals_logentry'
    receipts = 'journals_journalpurgerun'
    require(logs in tables and receipts in tables, 'missing')
    for name in tables:
        if name not in (logs, receipts):
            require(rows(a,name) == rows(b,name), 'protected')
    columns = [r[1] for r in read(a,'pragma table_info(journals_logentry)')]
    key = columns.index('id')
    original = rows(a,logs)
    removed = [r[key] for r in original if r[key] in expected]
    require(sorted(removed) == expected, 'missing_id')
    require([r for r in original if r[key] not in expected] == rows(b,logs), 'logs')
    print('concordance',len(tables)-2,'tables',len(removed),'suppression(s)')
"@
& $runtimePython -I -S -B -c $lecture $avant $apres $attendus
$LASTEXITCODE
```

Code 0 et décompte exact sont nécessaires. Tester une seconde fois en indiquant volontairement
`aucun` sur la paire pause → fin. Attendre `logs` et code non nul. Le lecteur n’écrit rien.
À l’issue, vérifier les deux empreintes inchangées et rapprocher **séparément** tous les reçus
par [inventaire à six décimales](../../mep-034/journaux.md#inventaire-en-lecture-seule).
Chaque reçu antérieur étranger à l’opération reste inchangé. Sur le reçu courant confronter
identité, référence, durée, borne, plafond, taille, curseur, compteurs, mode, statut et issue.
Vérifier à part les fichiers externes, archives et politiques de conservation correspondantes.
