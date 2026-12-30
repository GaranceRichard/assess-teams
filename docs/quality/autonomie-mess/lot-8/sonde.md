# C6 · Fiche de collecte et contre-lecture

[Série du banc](mesures.md) · [Conditions, gestes et limites](supervision.md)

## Collecte côté client

Extrait autonome du geste de banc. Le pilote privé est borné à 900 départs, arrêté par
un fichier sentinelle après le relevé final. Cet exemple utilise un nombre fixé de créneaux.
Dans une console indépendante, renseigner depuis P0 la CA, l’IPv4 autorisée, le nom DNS
du certificat et le port du frontal. Ne pas sonder le port API directement. Utiliser
l’interpréteur admis sur le poste de mesure. Consigner heure de début, fin et éventuel
arrêt anticipé. Enregistrer le bloc dans `sonde-c6.py` dans l’espace privé de l’opérateur.

```python
import datetime
import http.client
import json
import socket
import ssl
import sys
import time

ca, address, host, port, count = sys.argv[1:]
context = ssl.create_default_context(cafile=ca)
path = "/api/health/"


def measure():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as connection:
        connection.settimeout(0.8)
        connection.connect((address, int(port)))
        with context.wrap_socket(connection, server_hostname=host) as tls:
            request = f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nConnection: close\r\n\r\n"
            tls.sendall(request.encode("ascii"))
            with http.client.HTTPResponse(tls) as reply:
                reply.begin()
                if reply.status != 200:
                    return str(reply.status)
                if reply.headers.get_content_type() != "application/json":
                    return "media"
                body = reply.read(4097)
                if len(body) > 4096 or json.loads(body) != {"status": "ok", "database": "ok"}:
                    return "body"
                return "ok"


start = time.monotonic_ns()
for index in range(int(count)):
    delay = start + index * 10**9 - time.monotonic_ns()
    if delay <= -(10**9):
        print(index, "gap", flush=True)
        continue
    time.sleep(max(0, delay / 10**9))
    utc = datetime.datetime.now(datetime.UTC).isoformat(timespec="milliseconds")
    before = time.monotonic_ns() - start
    try:
        result = measure()
    except (OSError, ValueError, http.client.HTTPException) as error:
        result = type(error).__name__
    after = time.monotonic_ns() - start
    print(index, utc, before // 1000, after // 1000, result, flush=True)
```

```powershell
if (Test-Path -LiteralPath $sortie) { throw 'Releve deja present' }
& $python -I -S -B .\sonde-c6.py $ca $ipv4 $nomDns $port $nombre |
    Out-File -FilePath $sortie -Encoding ascii -NoClobber
if ($LASTEXITCODE -ne 0) { throw 'Sonde interrompue' }
Get-FileHash -Algorithm SHA256 -LiteralPath $sortie
```

## Contre-lecture du seul épisode publié

Le second bloc lit le fichier de 89 lignes. Pour une autre série, fixer sa longueur attendue
d’après le journal de départ et de fin. Conserver les incidents de collecte. Les échéances
sont relatives à l’origine monotone, UTC sert au rapprochement des autres sources.
Sur plusieurs épisodes, séparer les plages contiguës d’échec avant de calculer les bornes.

```python
from math import ceil
from pathlib import Path
import sys

rows = Path(sys.argv[1]).read_text(encoding="ascii").splitlines()
if len(rows) != 89:
    raise ValueError("série tronquée ou prolongée")
groups = {}
calls = []
for index, row in enumerate(rows):
    number, utc, start, end, outcome = row.split()
    a, b = int(start), int(end)
    if int(number) != index or a // 10**6 != index or b < a:
        raise ValueError("trou ou temps invalide")
    if calls and a < calls[-1][1]:
        raise ValueError("chevauchement")
    groups.setdefault(outcome, []).append(b - a)
    calls.append((a, b, outcome))

failures = [i for i, call in enumerate(calls) if call[2] != "ok"]
if not failures or failures[0] == 0 or failures[-1] == len(calls) - 1:
    raise ValueError("épisode non borné ou absent")
first, last = failures[0], failures[-1]
if len(failures) != last - first + 1:
    raise ValueError("plusieurs épisodes")
for outcome, values in groups.items():
    values.sort()
    n = len(values)
    print(outcome, n, values[ceil(n / 2) - 1], values[ceil(0.95 * n) - 1], values[-1])
print(first, last, calls[last][0] - calls[first][1], calls[last + 1][1] - calls[first - 1][0])
```

Attendre les trois classes et les durées de la [synthèse](supervision.md) en microsecondes.
La dernière ligne doit donner `8 18 9194155 12801004`. La suppression d’un départ,
la substitution d’un créneau par `gap` ou une série sans retour ne donnent pas de conclusion.
