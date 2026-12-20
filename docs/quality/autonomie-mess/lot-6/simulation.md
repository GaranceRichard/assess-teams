# H2 — Intercepter une opération sur le frontal du clone

[Entrée et R0](README.md) · [Pose au premier plan](../../../operations/installation-guide.md) ·
[UX](ux.md) · [Observation WSGI](deux-pairs.md) · [Démonstration](banc.md)

## Préparer

Le responsable frontal pilote Caddy, le testeur garde son navigateur ouvert sur le clone P0.
Réserver une fenêtre de deux minutes par règle, chronométrée du lancement à l’arrêt, et une
console de retrait. D3 autorise le profil, D4 le client et ses outils. Aucun autre trafic.
Sans retrait immédiat possible, bloquer l’essai. Interdire ces profils sur une instance courante.

1. Sur copie saine vérifier certificat, santé, session, CSRF et gestes témoins. Pour la note,
   G3 commencé, Coach A, run 1, deuxième question source 2, [5,null]. Pour la palette,
   Admin Alpha Vert. Pour les listes, relever l’URL effective, paramètres compris.
   Utiliser une copie jumelle pour le succès mutateur initial. Relever E1–3 et les traces
   de transmission sous les droits P0. En l’absence de trace d’entrée employer le mode
   cycle observé de T2. Aucun cookie, contenu ou en-tête privé dans les preuves.
2. Conserver l’empreinte du Caddyfile nominal. Hors release, sous ACL du frontal, préparer
   une copie privée du fichier de la section 5 du guide. Conserver les chemins absolus,
   l’unique site HTTPS, la liaison restreinte, `admin off`, `auto_https off`, les protocoles,
   les chemins statiques, le certificat et la clé. Ajouter `persist_config off` au bloc global.
   Remplacer seulement le contenu du `handle @backend` par le bloc suivant. Adapter le port
   à l’amont d’origine. Inscrire une seule ligne de la table de paramètres par fichier.

```caddyfile
route {
    @lot6 {
        method PATCH
        path /api/session/
    }
    header @lot6 X-Recette-L6 simulation
    header @lot6 Cache-Control "private, no-store"
    header @lot6 Strict-Transport-Security "max-age=31536000"
    respond @lot6 "{}" 500
    reverse_proxy 127.0.0.1:19447
}
```

| Profil | method | path, ID réels du gel | Ligne supplémentaire dans @lot6 | Code |
| --- | --- | --- | --- | --- |
| Couleur | PATCH | `/api/session/` | aucune | 500 |
| Note | PUT | `/api/evaluations/1/responses/2/` | aucune | 400 |
| Results, liste | GET | `/api/results/families/` | `query organization_id=1` | 500 |
| Utilisateurs | GET | `/api/admin/users/` | `query page=1` | 500 |
| Results, changement v2 vers v1 | GET | `/api/results/families/1/` | `query evaluation_id=1` | 500 |

La dernière variante emploie les ID de G4 confirmés, sur copie dédiée. Vérifier la requête
exacte au nominal. Le filtre de query teste le paramètre indiqué, il accepte aussi des paramètres
supplémentaires. Interdire toute autre navigation et tout autre client dans la fenêtre.
Ne pas employer de joker de chemin ni transformer une réponse après transmission.

## Armer, observer et retirer

Dans la console du frontal, reprendre `$caddy` et `$caddyfile` du guide. Faire relire les différences
par le second acteur. Lancer uniquement après validation réussie et arrêt contrôlé du seul frontal
nominal. Laisser l’API saine. Fermer par Ctrl+C après le geste ou au plus tard à la borne.

```powershell
$profil = Read-Host 'Chemin absolu du profil privé relu'
& $caddy validate --config $profil --adapter caddyfile
if ($LASTEXITCODE) { throw 'Profil refusé' }
& $caddy run --config $profil --adapter caddyfile
```

- Dans Réseau, désactiver le cache. Pour le retard, sélectionner temporairement une latence
  de 1 500 ms dans le seul contexte de test, sans coupure. Cette option ralentit aussi les autres
  requêtes du contexte. Chronométrer la requête visée et observer le chargement avant sa réponse.
  Pour la course 15d, sans règle 500, ralentir la première lecture, rétablir le débit et changer
  de sélection. Prouver l’ordre des réponses ou l’annulation. Bloquer la variante tardive si cet
  ordre n’est pas obtenu. Un délai réseau seul ne simule pas une réponse HTTP d’erreur.
- Encadrer l’appel par deux GET session 200 non marqués visibles en entrée WSGI. Entre ces témoins,
  exiger le code prévu et `X-Recette-L6: simulation` dans Réseau, **aucune transmission de
  l’opération** à WSGI, aucune mutation durable ni activité de succès. Distinguer les lectures
  auxiliaires. Un cache, une panne DNS ou une erreur de certificat invalide l’essai.
- Couleur. Choisir Bleu, observer l’application immédiate, le blocage des choix concurrents,
  l’alerte puis Vert restauré. Note. Choisir explicitement 0, essayer Échap puis Fermer pendant
  l’envoi et après refus. Garder la saisie, aucune annonce de succès. Vérifier les valeurs
  initiales par GET indépendant. Pour Results et Utilisateurs, relever cadre, chargement,
  erreur accessible et absence de données périmées.
- Retirer la latence, arrêter le profil, vérifier PID et écoute libérés. Sans fermer la page
  de saisie, vérifier l’empreinte initiale puis relancer le frontal du guide avec le fichier nominal.
  Refaire santé et GET session sans marque. Bleu doit persister après PATCH 200, rétablir Vert.
  Cliquer « Réessayer la sauvegarde » une seule fois, PUT 204 puis GET [5,0].
  Recharger les listes, vérifier 200 sans marque et contenu attendu. Sur G4 choisir à nouveau
  v1 et contrôler A2/B1. Contrôler E1–3 et l’absence de règle, retirer la copie privée puis R0.
- En cas d’interruption avant ce retour, garder le filtrage et fermer les entrées. Identifier
  le PID du profil, l’arrêter, vérifier les écoutes et rétablir la référence approuvée.
  Si l’effet est inconnu ne pas rejouer la mutation. Isoler et rapprocher la copie du point initial.
