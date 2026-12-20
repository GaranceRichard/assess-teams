# T2 — Deux pairs et deux modes de service

[TEC-03.3/4](../../mep-034/transport.md) · [Contrat](../../../architecture/http-security.md) · [Banc](banc.md)

## Conditions et premier témoin

L’exploitant arrête le cycle et réserve les ports de la copie P0 isolée. Vérifier d’abord
les deux démarrages ordinaires, les écoutes et les flux du [guide 034](../../mep-034/transport.md).
Garder le frontal TLS à origine fixe. Une écriture HTTP ne contient jamais de données d’accès.
Distinguer absence d’écoute HTTP publique, rejet du frontal et décision applicative.
**Ne jamais exposer Waitress.** Exiger la boucle locale Windows, le seul pair HTTP approuvé
127.0.0.1, un second pair local 127.0.0.2 hors confiance et les autorisations D03–D05.
Si le second bind est impossible ou si la politique diffère, bloquer le montage.
Aucune extension de confiance, de réseau ou de droits pour le rendre possible.

Pour isoler les phases, sous identité API dans une console dédiée, reprendre la configuration,
les variables du [guide §5](../../../operations/installation-guide.md) et le Python privé admis.
Les commandes suivantes enveloppent temporairement le WSGI du clone avec un relevé de quatre
champs sans changer la requête. Elles emploient les options du premier plan puis la fonction
du cycle, sans enregistrer de tâche. Conserver la sortie privée sous ACL, transcrire uniquement
les quatre champs autorisés dans l’ordre des appels. Ne pas exporter les diagnostics bruts.

```powershell
$env:ASSESS_CONFIG_FILE = $configuration
$env:DJANGO_SETTINGS_MODULE = 'config.settings_production'
$scripts = Join-Path $release 'package/scripts'
$wsgiPort = [int](Read-Host 'Port API P0 libre')
$mode = Read-Host 'pose puis cycle sur nouvelle copie'
$stop = Read-Host 'Chemin absolu du signal absent dans le temporaire privé de cette copie'
$observer = @'
import sys
from pathlib import Path
sys.path[:0] = sys.argv[1:4]
from config.wsgi import application
from django.conf import settings

addr, port = '127.0.0.1', int(sys.argv[4])
mode, stop = sys.argv[5], Path(sys.argv[6])
if list(settings.TRUSTED_PROXIES) != [addr] or stop.exists():
    raise RuntimeError('Profil de banc inattendu')

def observe(env, start):
    raw = env.get('HTTP_X_FORWARDED_PROTO')
    allowed = (None, '', 'http', 'https', 'autre', 'http, https', 'https, http')
    value = raw if raw in allowed else 'hors-carte'
    print(env['REMOTE_ADDR'], env['REQUEST_METHOD'], repr(value),
          env['wsgi.url_scheme'], flush=True)
    return application(env, start)

if mode == 'cycle':
    from operations.waitress_service import serve_wsgi
    serve_wsgi(observe, addr, port, stop)
elif mode == 'pose':
    from waitress import serve
    serve(observe, host=addr, port=port, trusted_proxy=addr,
          trusted_proxy_headers={'x-forwarded-proto'})
else:
    raise ValueError('mode')
'@
& $runtimePython -I -S -B -c $observer $backend $dependencies $scripts $wsgiPort $mode $stop
```

## Exécution sous le compte de sondage local autorisé

Dans une seconde console, reprendre les chemins et paramètres contrôlés de la copie.
Vérifier l’écoute et le PID comme en 034. Envoyer au frontal le témoin ci-dessous en HTTPS
avec curl admis par P0. Ne suivre aucune redirection. Observer en entrée WSGI le pair .1 et
`https` unique, santé 200. Arrêter le frontal avant les sondes directes, sans toucher à l’API.
Un seul appel à la fois, pas de trafic tiers. Arrêter à 5 s par sonde ou à 2 min pour la série.

```powershell
$base = Read-Host 'Origine P0 HTTPS vérifiée sans barre finale'
$wsgiPort = [int](Read-Host 'Port API P0 réservé')
& curl.exe --max-time 5 --proto '=https' -sS -o NUL -w '%{http_code}' -H 'X-Forwarded-Proto: http' "$base/api/health/"
if ($LASTEXITCODE) { throw 'Transport en échec' }
```

Après confirmation de l’arrêt du frontal, lancer ce bloc. La sortie indique pair, méthode,
Host nominal, indicateur émis, code, présence d’une corrélation, destination exacte et cookie.
Rapprocher les lignes une par une des observations WSGI et du calendrier. La santé peut
ne pas fournir de corrélation. Répéter isolément en cas d’ambiguïté de phase.

```powershell
$sondes = @'
from http.client import HTTPConnection
from urllib.parse import urlsplit
import sys

origin, port = sys.argv[1], int(sys.argv[2])
host = urlsplit(origin).netloc
for pair in ('127.0.0.1', '127.0.0.2'):
    for method, proto, name in [
        ('GET', 'https', host), ('GET', None, host), ('GET', 'http', host),
        ('POST', 'http', host), ('GET', 'autre', host), ('GET', 'http, https', host),
        ('GET', 'https, http', host), ('GET', 'https', 'absent.invalid')
    ]:
        c = HTTPConnection('127.0.0.1', port, timeout=5, source_address=(pair, 0))
        headers = {'Host': name}
        if proto is not None:
            headers['X-Forwarded-Proto'] = proto
        path = '/api/session/' if method == 'POST' else '/api/health/?lot=6'
        try:
            c.request(method, path, headers=headers)
            r = c.getresponse()
            print(pair, method, name == host, repr(proto), r.status,
                  bool(r.getheader('X-Correlation-ID')),
                  r.getheader('Location') == origin + path, bool(r.getheader('Set-Cookie')))
            r.read()
        finally:
            c.close()
'@
& $runtimePython -I -S -B -c $sondes $base $wsgiPort
if ($LASTEXITCODE) { throw 'Série incomplète' }
```

## Lecture des deux traces

| Entrée | Pose au premier plan | Cycle |
| --- | --- | --- |
| .1, GET https | WSGI https, 200 | WSGI http, indicateur https, 200 |
| .1 sans indicateur | WSGI http, absent, 400 | Même résultat |
| .1 http GET / POST | 301 exact / 400 | Même résultat |
| .1 autre ou liste dans les deux ordres | Trois 400 avant WSGI | Indicateur intact, trois 400 Django |
| .2 sans indicateur | GET 301 | GET 301 |
| .2 avec indicateur | Indicateur retiré, GET 301, POST 400 | Indicateur intact, 400 y compris GET https |
| Host invalide avec chaque pair | 400 | 400 |

Aucun cookie sur les sondes. Pour 301, exiger l’origine P0 et le chemin avec query exacts.
Un 400 sans entrée WSGI ne qualifie aucune décision Django. Une valeur multiple transmise
et acceptée par Django, un 500, une boucle ou une redirection étrangère font échouer le cas.
Tout écart de traitement amont exige une analyse du couple exact avant réemploi.

Arrêt en pose par Ctrl+C, en cycle par `New-Item -ItemType File -Path $stop` depuis la seconde
console avec le chemin réservé. Vérifier PID terminé, port libéré et état métier intact.
Retirer l’observation, fermer les consoles, rétablir les services normaux selon P0, vérifier
HTTPS, session et confinement, puis [R0](README.md). Si arrêt incertain, isoler le clone.
