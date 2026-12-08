# MEP-024 — Assemblage autonome REF-WIN-01

## Arbitrages produit du 7 décembre 2026

Le responsable produit accepte l’audit de périmètre. Il refuse la remise d’un checkout complet
sur la cible MESS et approuve un lot minimal d’outillage, inventorié et lié au SHA du candidat.
Le second environnement Python sur cible n’est pas approuvé en l’état. L’étude doit privilégier
le CPython privé fourni et admis par le MESS et conserver les contrôles préalables à son admission.
Si un second Python s’avère indispensable, présenter la nécessité démontrée et soumettre son
usage à décision produit avant toute pérennisation.

Caddy, Waitress, le Planificateur Windows et le drainage sont conservés. Docker peut servir
ponctuellement à une qualification. L’installation et l’exploitation MESS demeurent indépendantes
de Docker, Node/npm, Vite et d’Internet. La reconstruction locale de CPython reste abandonnée.

## Plan minimal de consolidation MEP-024 — soumis à décision produit

Plan approuvé. Le [dossier de réalisation](tooling.md) fixe le delta et les preuves de la consolidation.

1. **Fermer l’inventaire de remise.** Lister les points d’entrée publiés et leurs dépendances
   d’exécution exactes pour vérifier, préparer, poser, initialiser, diagnostiquer et piloter le cycle.
   Partir des scripts distribution réellement appelés, du vérificateur PowerShell, des lanceurs
   d’exploitation et des modules, schémas et métadonnées déjà livrés. Réutiliser les fichiers
   du package quand ils suffisent. Rattacher les fichiers du lot, leurs tailles et leurs SHA-256
   au SHA source et au manifeste reçu par un canal de confiance. Conserver le contrôle par une
   copie fiable du vérificateur. Exclure les métadonnées Git, outils de fabrication et de test,
   venv de développement, caches et fichiers privés.
2. **Étudier la séquence avec un seul Python sur cible.** Avant toute exécution de CPython,
   conserver le contrôle PowerShell de l’intégrité du package et du lot, puis les contrôles
   statiques du dossier d’admission, du chemin privé, de l’inventaire exact, des empreintes
   et de l’architecture PE. La sonde isolée existante reste la première exécution autorisée,
   après ces contrôles statiques. Poursuivre avec les outils Python uniquement après succès
   de la sonde ABI, GIL et chemins d’import. Le plan préparatoire indépendant reste possible
   sur le poste de préparation. Vérifier les contrôles du préflight qui doivent aussi réussir
   sur la cible avant l’admission et préserver leur ordre, leurs refus et l’absence d’écriture
   destructive. Si nécessaire, étudier la couverture minimale en PowerShell pour ces seuls
   contrôles, en évitant de dupliquer le contrat applicatif.
3. **Lever la dépendance circulaire de démarrage.** Le préflight Python actuel importe Django
   et le validateur JSON avant la pose. La vérification et la pose des wheels utilisent pip et
   son module intégré de lecture des métadonnées. Étudier un amorçage depuis les seuls fichiers
   authentifiés de la remise, exécuté sous le runtime admis et isolé du Python système.
   Vérifier si un pip local et inventorié dans le lot peut conserver les pins, empreintes,
   contrôles de compatibilité et refus réseau existants sans imposer pip ou ensurepip au runtime
   fourni. Si le préflight ou l’amorçage empêche cette séquence, documenter le refus reproductible,
   l’ordre nécessaire des contrôles et les options essayées. Soumettre alors les versions, la
   provenance, la durée d’usage et les conditions de retrait du second environnement envisagé.
4. **Consolider les interfaces de remise après accord.** Limiter le changement MEP-024 à
   la sélection, au manifeste, à la vérification et à la manière d’invoquer les outils depuis
   le lot. Décrire les prérequis par étape, notamment le rôle du runtime privé et de l’outillage.
   Aligner les instructions concernées une fois la séquence retenue. Conserver les contrats
   fonctionnels et les preuves existantes. Préserver les chantiers MEP-026 et MEP-027.
   Le réassemblage du candidat final suivra les critères MEP-024 et consommera les outils
   effectivement livrés au SHA.

**Vérification proposée pour le changement futur.** Contrôler l’inventaire et l’intégrité
sur une copie isolée sans checkout ni Python global. Exercer le refus d’un outil absent,
altéré ou issu d’un autre SHA, le refus sans admission valide avant exécution du runtime,
puis les points d’entrée réels avec les dépendances locales et le réseau Internet indisponible.
Cibler les changements de chemin et d’amorçage, puis appliquer les gates du diff réel.
Réutiliser les preuves acquises lorsque leurs entrées effectives restent identiques.
I01, I03 et les PV du candidat exact restent attachés à leurs critères existants.

**État de la décision.** Les arbitrages de périmètre ci-dessus sont acquis. Le plan de
consolidation a été approuvé après cette consignation. Sa mise en œuvre a démarré après
les publications de MEP-026 et MEP-027. Les clôtures fonctionnelles et les preuves publiées conservent leur portée.
La revue documentaire situe le plan chez MEP-024 et laisse la vitrine produit inchangée
tant que la procédure d’installation exposée reste celle publiée.

## Préparation du changement — runtime fourni par le MESS

- Périmètre : adapter le manifeste MEP-024 et les vérificateurs à un prérequis CPython privé provisionné hors de l’archive.
- Objectif : assembler et vérifier les octets applicatifs indépendamment de la disponibilité du runtime MESS.
- Effets attendus : vérifier avant installation le dossier d’admission authentifié, les fichiers exacts et les caractéristiques du runtime déclaré.
- Risques : exécution d’un binaire avant vérification, substitution des DLL ou découverte d’un Python global, confusion entre préparation et qualification.
- Vérification : exercer l’assemblage, l’intégrité des sous-artefacts existants et les refus runtime absent, incompatible, altéré ou sans admission.
- Fichier : `scripts/distribution/package_common.py`
- Fichier : `scripts/distribution/package_assemble.py`
- Fichier : `scripts/distribution/package_verify.py`
- Fichier : `scripts/distribution/verify-package.ps1`
- Fichier : `scripts/distribution/test_package.py`
- Fichier : `scripts/distribution/test_package_refusals.py`
- Fichier : `scripts/distribution/test_package_runtime.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`


## Préparation du changement — 2026-11-19

- Périmètre : prolonger les outils de distribution pour assembler le backend public, le frontend normal MEP-058, les quinze wheels MEP-059, Caddy et leurs notices depuis un SHA propre.
- Objectif : produire un artefact réel vérifiable après copie, sans inventer un runtime corrigé ni une installation déjà qualifiée.
- Effets attendus : générer un candidat incomplet marqué REFUSED, un manifeste exhaustif et une archive ; refuser sa remise comme distribution installable tant que I01 reste ouverte.
- Risques : préserver les acquis et droits tiers, exclure données privées et secrets, refuser provenance divergente, démo, ressources externes, runtime non qualifié et fichiers altérés.
- Vérification : tests ciblés sur vrais candidats jetables, contrats des sous-artefacts, rapprochement des entrées de production et vérification indépendante PowerShell ; gates du dépôt et CI exacts.
- Fichier : `scripts/distribution/package_common.py`
- Fichier : `scripts/distribution/package_sources.py`
- Fichier : `scripts/distribution/package_inputs.py`
- Fichier : `scripts/distribution/package_caddy.py`
- Fichier : `scripts/distribution/package_verify.py`
- Fichier : `scripts/distribution/package_components.py`
- Fichier : `scripts/distribution/package_assemble.py`
- Fichier : `scripts/distribution/verify-package.ps1`
- Fichier : `scripts/distribution/test_package.py`
- Fichier : `scripts/distribution/test_package_refusals.py`
- Fichier : `scripts/distribution/test_python_wheelhouse.py`

Ce préalable est écrit avant le code. Les statuts et dates canoniques restent inchangés.
Aucun moteur de sélection CI, outil d'installation, service ou compilation CPython n'entre dans ce lot.

## Plan de validation par impact

Le domaine modifié est l'assemblage. Ses entrées démontrées sont le backend public MEP-021,
le frontend et Swagger MEP-058, les wheels et notices MEP-059, Caddy MEP-057 et LICENSE/NOTICE.
Tests du composant : assemblage réel, intégrité après copie, mutations rescellées, sources sales
et refus du runtime. Intégrations : vérificateurs MEP-058/059 réutilisés, schéma/migrations/commandes
rapprochés du Git source, notices Caddy contrôlées. Aucun contrat HTTP, modèle ou parcours métier
n'est modifié ; pas de nouveau test E2E métier nécessaire au feedback. Le navigateur MEP-058 est
rejoué si ses entrées effectives changent. Le plan obligatoire du pré-push reste indépendant,
conservateur pour ces nouveaux scripts ; ses validations et la CI ne sont jamais dispensées.

## Contrat de sécurité

L’arbitrage du 2 décembre 2026 confie le runtime au MESS, dans un répertoire
local privé à l’application. Le package format 2 déclare ce prérequis et
peut être assemblé indépendamment de sa disponibilité. Le format 1
historique reste vérifiable pour son intégrité. Le précontrôle vérifie le
dossier d’admission authentifié séparément, les octets du runtime, son ABI
et ses chemins privés avant l’installation. I01 et I03 restent ouvertes.

Les fichiers applicatifs proviennent des blobs Git du SHA déclaré. Les
arbres frontend et wheelhouse sont vérifiés avant inclusion et après copie.
Les chemins de sortie doivent être absents. Liens, secrets évidents, données
et fichiers privés sont refusés. Un SHA-256 externe transmis par un canal
de confiance est requis pour le manifeste applicatif et le dossier runtime.

Le frontend est reconstruit par `frontend-artifact.mjs` depuis le même SHA, en réutilisant les
sorties Swagger qualifiées sans relancer leur compilation si leurs entrées sont identiques.
Les empreintes détaillées des entrées de ce sous-artefact doivent correspondre au checkout propre.
Caddy est conservé avec son SBOM, les 148 notices originales de modules et la licence Go.

## Limites

L’archive applicative préparée ne prouve ni installation ni qualification de la cible.
La qualification Windows Server/MESS (I03), les services, l'installation, SQLite initiale et la
reprise restent aux PBI propriétaires. I02 est traitée exclusivement pour les octets Swagger
reconstruits ; le précompilé historique reste refusé.

## Ajustement préalable après le premier assemblage réel

Le premier candidat a été refusé par le scanner : trois package.json sont les preuves
juridiques MEP-058 conservées dans legal/, et quatre libellés UI Swagger ressemblent à
des affectations dans le JavaScript minifié. Avant correction de package_common.py et
extension de test_package.py : distinguer une propriété/affectation d'un libellé cité,
et autoriser uniquement les métadonnées sous les notices frontend déjà vérifiées.
Vérification : régression des libellés publics, metadata légale et vraie affectation
secrète fictive ; fichiers privés et package.json hors legal restent refusés.

[Reconstruction et vérification](protocol.md) · [Preuves, critères et limites](qualification.md).

## Préparation du durcissement final des reçus

La revue du manifeste demande un rapprochement explicite des deux reçus inclus et du
payload frontend, ainsi que des URLs Caddy avec les tables canoniques. package_verify.py
et package_caddy.py seront renforcés avant publication ; test_package_refusals.py exercera
un reçu divergent et une origine Caddy inventée sur copies rescellées du candidat réel.
Le SHA externe demeure l'ancre de confiance après transport, sans risque accepté.

## Préparation du changement — assertions des refus Windows (MEP-063)

- Périmètre : adapter les assertions de trois tests du précontrôle MEP-024 aux sorties Windows.
- Objectif : vérifier le motif sémantique même lorsque PowerShell replie la ligne d’erreur à la largeur de sa console.
- Effets attendus : chaque scénario conserve son motif exact et vérifie que le refus sort avec le code 1.
- Risques : une assertion trop permissive pourrait passer sur un diagnostic ou un code de sortie erroné.
- Vérification : reproduire les trois échecs dans le worktree dédié puis rejouer le fichier de tests et le gate bloquant sur le candidat.
- Fichier : `scripts/distribution/test_package_runtime.py`

Le pré-push initial a reproduit les trois échecs après un retour à la ligne
entre les mots du motif. La correction se limite au test et normalise les
espaces de stderr avant de comparer les mots. Le vérificateur et ses motifs
de refus demeurent ceux du package publié.

Les trois tests corrigés passent sous Windows dans le même worktree.
