# Contrôle de remise 9a–9c du 30 décembre 2026

## Préparation du changement — assemblage de la copie opérateur

- Périmètre : consolider les acquis des lots 1 à 8 depuis la base publiée 7e20361 et les [critères révisés](../criteres-sortie.md).
- Objectif : donner à l’architecte un dossier autonome, contrôlable après copie sur une cible isolée.
- Effets attendus : séparer le support, ses ancres, les pièces privées, le relevé de préparation et les décisions humaines.
- Risques : confondre SHA applicatif et documentaire, reprendre un cache incomplet, divulguer un runtime dans un point O07 ou attribuer un visa sans observation.
- Vérification : comparer les archives d’origine, la filiation et les dépendances, ouvrir les fiches et les preuves locales, contrôler les refus sur copies sacrifiées avant tout geste de pose.

Conserver la paire nominale du lot 3 et l’outillage R1 du lot 4 séparé si les entrées
concordent avec le lot 8. Vérifier les deux remises 071 selon leur fonction et les cinq
instruments du lot 7. Restreindre les essais actifs à un banc et des opérations admis,
avec l’opérateur tiers et la contre-lecture exigés. Sans prérequis, consigner l’arrêt.
Aucun transfert des décisions du banc au site. Le diff prévu porte sur les documents
de conduite, les preuves et le suivi. Contrôler liens, cohérence, secrets, limites de lignes
et gates du diff. Aucun changement des programmes, des API, de la base ou des parcours
React appelant les suites de développement ou E2E. La qualification de promotion reste en 9d.

## Résultat pour le produit

[Guide opérateur](README.md) · [Identités et authentification](bordereau.md) ·
[Relevé vierge de l’opérateur et du relecteur](passage.md)

**État initial à `647d464`**. Le [passage technique ultérieur](resultats-9c.md) documente
la levée de l’arrêt de banc et les réserves soumises au produit. Distribution conserve
la copie locale `MESS-1.0-9abc-20261230` hors Git, accès restreint au détenteur et à SYSTEM.
Le support documentaire, la zone de confiance à transmettre séparément et les pièces
de travail sont distincts. Le regroupement local chez le préparateur ne prouve pas la
réception par un canal indépendant. Le [visa 9d](visa-9d.md) est postérieur à ce constat.

## Vérifications de préparation exécutées

| Pièce ou geste | Observation sur le poste de préparation Windows | Portée |
| --- | --- | --- |
| 9a | Les huit triplets protocole, matrice et PV sont sous le même index que les fiches, les incidents et les preuves. Lecture HTML statique et textes UTF-8. Contrôle des destinations locales. | Markdown 3.8.2 sert au rendu sur le poste de préparation seulement. Aucune exécution de recette par ce contrôle. |
| 024 | Filiation Git précédente → arrivée, arbres et blobs contrôlés, 269 sources identiques entre les deux, 274 dans R1. Vérificateur PowerShell indépendant, code 0 sur les trois extractions de 698, 698 et 703 fichiers. | Ancrage du lot 3 pour la paire et du lot 4 pour le manifeste R1. Les reçus de contrôle reconstitués sont identifiés au bordereau. |
| Compatibilité | 43 fichiers de migrations identiques. Les 250 entrées comparées (migrations, santé, Python, hébergement et distribution) concordent. Vérification des trois frontends, payload commun du lot 3, inventaire Caddy, composants et licences, 15 wheels exactes, tags et transitives, 26 notices. Contrôle de confidentialité 024. | Aucun téléchargement sur cible. Les wheels cp313 et pip ne fournissent pas d’interpréteur. Aucun runtime distribué. Aucun changement de schéma appelant R10. |
| Refus 024 | Ajout d’un octet à `PREREQUISITES.txt` sur copie de l’arrivée, code 1 `Missing or altered package file`. Autre appel sur arbre sain sans runtime, code 1 `external runtime missing`. | Aucun outil de pose lancé sur la copie altérée. Aucun Python cible exécuté. |
| Préflight 060 | Plan en lecture seule depuis le candidat, exemple v1 du guide et Python de préparation. Code 0, destinations absentes et `targetQualification: pending`. | Ni préparation des répertoires ni installation. |
| 071 | ZIP, manifeste, version, sources et publication rapprochés. Les deux preuves désignent l’arrivée. Hors checkout, `verify` et `cases` donnent 0, 41 cas par kit. Sur copie v1.1.0, substitution d’`instruments.md`, code 1 `BUNDLE_FILE_SHA256`. | 31 fichiers en 1.0.2 et 34 en 1.1.0 hors manifeste. Catalogue seulement avec Python de préparation. Conserver les [preuves de la remise définitive](../../mep-071/validation-banc.md) et les permis propres à chaque clone. |
| M1–3 et L1–3 | Les cinq outils opérateur ont les octets de `d718ef4` et de `7e20361`. Empreinte de l’archive privée du lot 7 conforme. | Aucun envoi, verrou ou déclencheur de purge sur cible. |
| Qualification antérieure | Les deux artefacts GitHub retrouvés ont les empreintes exactes publiées avec la paire, runs exhaustifs réussis sur leurs SHA. | Aucune qualification ou promotion lancée pour 9d. |

## Recoupement des preuves sans nouvel essai de service

- [Lots 1 et 2](../plan-realisation.md) et [lot 5](../lot-5/README.md). Conserver limites
  de datation, oracles et tests. TEC-08 reste lié à 1.0.2. Pour TEC-09, 1.1.0 couvre
  `double_finalize` et `commit_rollback`. Les trois contrôles sans ajout sont
  `stale_score`, `stale_copy` et `writer_timeout`. Ne pas jouer le catalogue entier.
- [Lot 4](../lot-4/README.md). Contrôle des deux archives de preuve et des 39 + 21 points
  sous ACL. Vérification pour chacun de l’ancre du manifeste, de l’inventaire, de SQLite,
  des tailles et des fichiers référencés. Le G-R dérivé est dans le tableau J2, les vingt
  autres dans J3. Les soixante inventaires contiennent des entrées runtime. Aucune copie
  de ces lots dans le support. Les fichiers et les accès fictifs sont propres au banc.
- [Lot 6](../lot-6/banc.md). Même arrivée, témoins C/D, service HTTPS de boucle locale,
  CSRF 403 et succès encadrants, sessions révoquées, Viewer 403 et cloisonnement 404.
  Conserver la distinction des rejets Waitress et Django. Pour les secrets, rapprocher les
  [tests de démarrage](../../../operations/configuration/startup-validation.md) et la
  [rotation](../../../operations/configuration/startup-security.md) de la configuration admise.
  Aucune preuve d’une rotation effective ou des droits du nouveau banc par simple lecture.
- [Lot 7](../lot-7/banc.md). Même arrivée, G-J et G-N sur copies, TLS de boucle locale.
  Conserver le contrôle du curseur et du reçu de purge, la décision SMTP par intention,
  l’absence de rejeu automatique, les limites du certificat et les habilitations à renouveler.
- [Lot 8](../lot-8/reprise.md). SHA-256 de l’archive privée, trace achevée et manifeste du point
  `4587934c-59d4-40c6-bd4d-091b7fa91dd0` conformes. Les 6 198 fichiers concordent, dont
  5 571 externes pour cette mise à jour. Reçu `recovered-services-only`, source arrêtée.
  Les fichiers fermés historiques donnent les mêmes empreintes que les relevés. Les trois
  lectures SQLite en mode immuable retrouvent 56 migrations, intégrité OK et aucune violation FK.

| Lecture à froid du 29 décembre recoupée le 30 | Équipes parmi A/B/U | Activités et Logs | Notifications |
| --- | --- | --- | --- |
| Source O06 arrêtée | 5, 6, 7 | 46 et 114 | 6 à reprendre, 1 annulée, 10 envoyées |
| Clone 065 de la précédente | 5 | 44 et 104 | 7 en attente, 10 envoyées |
| Clone du nominal O08 | 5 | 44 et 104 | 7 en attente, 10 envoyées |

Pour R2, les deux fichiers hors des 231 sources O07 sont conservés dans chaque package
vérifié. Comparer avant reprise aux octets de la release capturée.

- `backend/health/__init__.py` · `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `backend/health/views.py` · `bbfc9958409d05b4570b3f0ba47376fcf57a7168909e944eaaf81d93e4b32279`

## Arrêt initial de 9c et revue documentaire de préparation

À l’assemblage, aucun permis de banc isolé, constat de coupure Internet, fenêtre ou opérateur tiers
n’a été établi pour cette copie. Les anciennes décisions sont propres à leurs points et
fenêtres. À la préparation, le passage 9c était **non exécuté**. La fiche exige la pose vierge,
la configuration effective, le diagnostic HTTPS, les droits et leurs refus, le cycle,
le contrôle des tâches et des flux, la capture, le refus sans effet, la restauration et R0.
La [fiche](passage.md) préserve les observations à produire, y compris le visa R1 avant O08.
Une relecture assistée ne constitue pas la contre-lecture humaine demandée.

La préparation a précédé l’assemblage. Revue des règles, charte, DoD, stratégie de tests,
architecture, API/OpenAPI, guides et scénarios. Le README public oriente vers le dossier.
La fiche 072 corrige la consigne de deuxième copie du runtime pour le profil partagé.
Les ZIP authentifiés restent intacts. Aucun changement du code, des migrations, des
permissions ni de l’API. La validation du diff est documentaire. Toute modification des
entrées impose la reprise des contrôles affectés avant [sortie](../criteres-sortie.md).
