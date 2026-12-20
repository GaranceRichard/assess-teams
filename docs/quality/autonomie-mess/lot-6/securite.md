# H1 et T1–T6 — Recette de sécurité

[Entrée et R0](README.md) · [Protocole 034](../../mep-034/protocole.md) ·
[Matrice des verdicts](../../mep-034/matrice.md) · [Accès et neuf familles](../../mep-034/acces.md) ·
[Commandes de transport](../../mep-034/transport.md)

## H1 · Appel réel, une cause à la fois

Le testeur utilise l’origine HTTPS exacte du clone admis et un profil vierge par rôle.
Reprendre le bloc `Invoke-RecetteHttp` et l’ouverture TEC-04 du transport 034. Avant tout appel
de droit, vérifier le témoin de session 200, l’ID, le rôle, le jeton renouvelé et une mutation
autorisée du même profil. Aucun profil H2 actif. En Réseau ou dans le client natif, relever
méthode, route expurgée, code, motif métier, UTC et corrélation si présente. Comparer le Log
et la relecture E2. Ne jamais exporter les en-têtes, contenus privés ou une trace HAR.

Choisir une seule opération ci-dessous sur sa copie, après ouverture de la session 034.
`$run` et `$question` sont les ID du run et de la question **source** de son snapshot.
Sur C/D commencé, 1 et 2. Adapter le dictionnaire avant l’essai. A2 et A3 emploient leurs propres
ID dans la carte de révision. Les exemples ne s’enchaînent pas dans une même session.

```powershell
$auth = @{ Origin = $base; Csrf = $csrf }
$action = Read-Host 'lecture, note, hors-borne, finalisation ou palette-invalide'
if ($action -ne 'palette-invalide') {
    $run = [int](Read-Host 'Run confirmé sur cette copie')
    $detail = "/api/evaluations/$run/"
}
if ($action -in 'note','hors-borne') {
    $question = [int](Read-Host 'Question source confirmée')
}
$resultat = switch ($action) {
    'lecture' { Invoke-RecetteHttp $detail }
    'note' { Invoke-RecetteHttp "$($detail)responses/$question/" -Method PUT @auth -Body @{score=0} }
    'hors-borne' { Invoke-RecetteHttp "$($detail)responses/$question/" -Method PUT @auth -Body @{score=11} }
    'finalisation' { Invoke-RecetteHttp "$($detail)finalize/" -Method POST @auth }
    'palette-invalide' { Invoke-RecetteHttp '/api/session/' -Method PATCH @auth -Body @{interface_palette='absent'} }
    default { throw 'Action inconnue' }
}
$resultat | Select-Object Status,Correlation
```

Coach assigné sur G3 partiel, lecture 200, note valide 204, hors borne et finalisation incomplète
400 séparés. Même finalisation Viewer 403, autre Coach 404. Palette invalide 400, valeur inchangée.
Pour F15 sous Admin, choisir lecture avec le run du point initial, vérifier identité, version et
lignée puis saisir les trois ID dans l’ordre du snapshot. Pour A2 ne modifier que la première note.

```powershell
$cas = Read-Host 'A3 ou A2'
if ($cas -notin 'A3','A2' -or $action -ne 'lecture' -or $resultat.Status -ne 200) {
    throw 'Carte ou lecture invalide'
}
$notes = if ($cas -eq 'A3') { 5,9,8 } else { 1,10,7 }
$questions = @(($resultat.Content | ConvertFrom-Json).questions | Sort-Object index)
$initial = if ($cas -eq 'A3') { '6,9,8' } else { '0,10,7' }
if (($questions.score -join ',') -ne $initial) { throw 'État initial divergent' }
$reponses = foreach ($i in 0..2) {
    $id = [int](Read-Host "ID source du bordereau au rang $($i+1)")
    if ($id -ne $questions[$i].question_id) { throw 'Question divergente' }
    @{question_id=$id; score=$notes[$i]}
}
$revision = Invoke-RecetteHttp "$($detail)revision/" -Method PUT @auth -Body @{answers=$reponses}
$revision | Select-Object Status,Correlation
```

A3 200 ou A2 400 selon [F15](ux.md). Pour MEP-068 A2, garder la preuve de l’origine atteinte
et du premier appel en échec, puis les témoins après rétablissement selon le [protocole 068](../../mep-068/protocole.md).
Aucun rejeu automatique d’une mutation incertaine.

## Transport et configuration

| Carte | Exécution par identité | Preuve et point d’arrêt |
| --- | --- | --- |
| T1 · 03.1/2/5 | PKI et réseau, navigateur neuf, DNS et SAN du clone, chaîne, validité UTC, protocoles, confiance sous le compte client. Suivre les sondes 034, santé 200 et session anonyme 403. Puis trois profils indépendants, racine inconnue, expiration, SAN différent. | HSTS 31536000, API private/no-store. Pour chacun, refus exact du client avant session, même origine et retour nominal entre essais. Sans exception TLS. Renouveler puis exercer la révocation selon D04, mesurer arrêt → O01, vérifier l’ancien certificat selon politique. Bloquer si profils ou observation manquent. |
| T2 · 03.3/4 | Opérateurs réseau et API, [deux pairs](deux-pairs.md). Tester écrasement au frontal puis isoler les deux modes. | Relever adresse réelle, protocole reçu et schéma, première frontière, 301 exact ou 400, zéro cookie. Un TCP fermé atteste seulement la fermeture. |
| T3 · 04.1/2 | Admin G-A, exécuter les blocs TEC-04 de 034. Nouveau profil, session 403, login 200, renouvellement CSRF, PATCH 200 et restauration. | Cookies Secure, SameSite Lax, chemin racine, domaine absent, HttpOnly pour session seule. Vérifier aussi suppression. Terminer par logout 204 puis 403. |
| T4 · 05.1–3 | Exploitant, frontal, API, workers, lecteur et utilisateur ordinaire. Relever identité, groupes et ACL effectives avec la fiche 034, vérifier fichiers privés, ancêtres, artefacts et diagnostics. | Nominal `check --deploy` 0, seules W005/W021 admises. Ni lecture de secret par un tiers ni écriture hors mandat. Appliquer les variantes ci-dessous. |

**T3, cinq lignes par session.** À partir de la couleur initiale, viser la même alternative.
Jeton absent avec Origin local, malformé avec Origin local, valide avec Origin étranger donnent
chacun 403. Sans Origin, jeton valide et Referer local 200, restaurer avant le Referer étranger 403.
Après chaque refus vérifier session 200, identité et palette inchangées. Si le client filtre une
variation, la bloquer. Ne jamais attribuer un 403 CSRF au rôle.

**T4, huit configurations indépendantes.** Sur copie arrêtée, suivre TEC-05 du transport 034.
Retirer la référence à la clé, puis sur d’autres copies essayer fichier manquant, valeur faible,
origine HTTP, réseau /0, double TLS SMTP, rétention finie d’activité, source historique concurrente.
Pour chacune, consigner une ligne par entrée avec le même sélecteur, `check --deploy`, API premier
plan, puis [les trois passes](../../mep-034/smtp.md). Attendre refus non nul avant effet pour chacune,
indiquer premier diagnostic sûr, zéro processus persistant, écoute, migration, écriture ou remise.
Couper si démarrage inattendu. Rétablir le nominal entre variantes. Sous visa distinct effectuer
la rotation sur clone sain. Exiger anciennes sessions et liens inutilisables, nouvelle connexion
et remise contrôlée, historique intact. Conserver la nouvelle clé approuvée à R0.

## Accès et isolation

- **T5 · 06.1–3.** Appliquer les commandes 034 Accès. Quatre rôles, anonyme, invité, inactif et
  inconnu. Produit 200 actif, même 401 pour les refus d’identité. Formulaire Django exige staff.
  Basic technique sur jar neuve 401 sans authentification, 403 rôle métier, 201 global sans
  privilège Django du créé. Séparer compte et origine, relever seuils effectifs, UTC initiale,
  Retry-After et fin de fenêtre. 429 y compris avec bon secret, aucune prolongation, reprise 200.
  Comparer le nombre d’échecs avant seuil avec et sans requête privée de CSRF. Le 403 ne consomme
  pas d’échec. Vérifier le partage selon [le contrat](../../../architecture/login-security.md).
  Pour chaque champ interdit de la fiche tester invitation puis édition, 400 atomique. Après
  changement Coach → Viewer, ancienne session, Évaluations 403 et Results autorisés. Dernier
  Admin selon F3, deux puis trois Admins actifs au départ, un actif minimum après les gestes autorisés.
- **T6 · 07.1–5/13.1.** Dupliquer la ligne suivante pour chacune des neuf familles de la
  [fiche Accès](../../mep-034/acces.md). Identités, organisations/membres, équipes, modèles/questions,
  planning et suggestions, passations, Results, Pilotage/Dashboard, journaux. Refaire les références
  indirectes une à une avec les mêmes paramètres. Suivre les pages sur l’origine autorisée seulement.

`famille | acteur | local | Beta sous Beta | Beta sous Alpha | absent | mixte | compte/pages | champs | effet durable | pièce`

Vérifier 403 de capacité, cible cachée 404 comme inconnue, référence interdite 400 ou 404 selon
contrat et filtre étranger vide 200. Aucune sélection partielle même globale sur mélange Results.
Déplacer Coach puis Viewer vers Beta sur copies distinctes sans reconnexion. Relire liens, assignations,
noms masqués et snapshots préservés. Échéance du Coach devenu étranger sans avance ni nouvelle passation.
Distinguer retrait d’équipe et retrait d’organisation. Vérifier archives, suggestions, origines F5,
Swagger et schéma sans données métier, reçus et sauvegardes sous droits OS. Toute fuite échoue.
[Journal et conservation](../../mep-034/journaux.md) · [R0](README.md).
