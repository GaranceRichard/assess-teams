# Dossier de preuve exécuté sur banc de préparation

14 décembre 2026. Exécutions sur copies et répertoires jetables distincts du checkout et des
bancs historiques. Les contrôles hors ligne sont bornés à la fabrication, au transfert, aux
précontrôles et à la lecture du catalogue d’instruments. Aucun service ni tâche n’a été
enregistré, et aucune base ou donnée MESS n’a été utilisée.

| Vérification | Observé | Portée de la preuve |
| --- | --- | --- |
| Fabrication MEP-024 | Deux builds frontend et assemblages aux SHA exacts depuis un worktree de fabrication. Swagger issu de la remise authentifiée `bd24277` aux entrées identiques. `verify.mjs` contrôle 198 fichiers par frontend. Payload identique à la remise historique. Vérification des quinze wheels, tags, transitives et 26 notices. | Trace Vite de taille d’un bundle >500 kB, assemblages réussis. Caddy et notices réutilisés à l’identique. Aucune nouvelle qualification du candidat exécutée. |
| Transfert des ZIP | Reçus, ZIP copiés et ancres comparés, extraction dans deux destinations neuves, vérificateur PowerShell distinct avec `-IntegrityOnly`. Code 0 et 698 fichiers sur chaque archive. Les arbres Git concordent. | Empreintes exactes dans [le bordereau](tec-16.md#bordereau-dempreintes-hors-archives). Pour une copie, conserver ZIP et extraction de 145 067 734 et 145 068 685 octets respectivement, avant coûts de pose et marge. |
| Intégrité négative | Sur une troisième extraction de l’arrivée, modification de `PREREQUISITES.txt`. Vérificateur code 1, `Missing or altered package file`. | Refus d’altération, les deux copies nominales sont indépendantes du témoin. |
| Plan MEP-060 en lecture seule | `installation_plan.py` depuis le poste de préparation avec le package copié de l’arrivée, ancres exactes et JSON fictif v1. Code 0 et `targetQualification: pending`. Aucune destination ni SQLite créée. | Préflight structurel, avant préparation effective, admission et pose. L’environnement de fabrication reste hors de la remise et de l’hôte MESS. |
| Frontières install et cycle | Sur le package authentifié de l’arrivée, appels du lanceur public pour `install` et `cycle`. Chemin runtime absent, puis runtime historique présent avec dossier d’admission absent. Codes 1, messages `external runtime missing` puis `trusted runtime admission required`. Aucune base SQLite ni action de cycle. | Refus du précontrôle avant exécution d’un outil de pose ou de cycle. Les résultats positifs de pose et de cycle renvoient aux [preuves publiées](procedures.md#réemploi-des-preuves-publiées). |
| Kit MEP-071 v1.0.1 | Archive et manifeste rapprochés des ancres publiées. CPython de banc 3.13.17, ABI `cp313-win_amd64`, SQLite 3.50.4, repris du banc 027. Concordance de 30 exécutables/DLL/extensions avec MEP-057. `verify` et `cases` code 0, catalogue de 41 entrées et verdict final. Dans une extraction distincte, substitution d’`instruments.md`, code 1 `BUNDLE_FILE_SHA256`. | Compatibilité du chargement de l’instrument et de son catalogue sous 3.13.17. Les actions Django, les permis, les inspections des futurs jeux et les parcours HTTPS n’ont pas été exécutés. Le runtime de banc reste refusé pour la distribution. |
| Provenance de qualification | Deux `qualification.json` exacts téléchargés avec leurs métadonnées GitHub. Le vérificateur TEC-17 accepte les preuves. | Attestations GitHub préexistantes. Les décisions de remise, I01 et I03 restent attendues. |

[Reproduction avec les commandes existantes](procedures.md) ·
[Preuves historiques de distribution du runtime](../../../operations/distribution-inventory/runtime-i01-report.md)

## Restitution des pièces

Le dossier de préparation local `assess-teams-lot3-remises` contient par SHA le ZIP, le reçu
externe, l’arbre et les pièces frontend. `verify-package.ps1` et les attestations GitHub
figurent à part. `071-cases.txt` conserve la sortie du catalogue. Le bordereau versionné
du [couple](tec-16.md) fournit les empreintes séparément de ces ZIP. Les contrôles indépendants
utilisent l’ancre publiée du vérificateur du Lot 2. Les binaires et preuves privées restent
hors du diff Git.

## Réserves de cible

- **I01.** Admission et inventaire versionnés du runtime corrigé par l’autorité MESS, empreinte
  indépendante, compatibilité native, TLS et chemins vérifiés avant installation.
- **I03.** Validation de Windows Server 2022, pose nominale et relance du package exact, comptes
  non-admin hors session, ACL effectives et de refus, PKI, NTFS et capacités, DNS, flux, observabilité
  et relais SMTP. Vérifier l’usage à froid et les preuves N1/N2 avec deux extrémités observables.
- **C11.** Charge, rétention, objectifs de reprise et autorités au site selon les scénarios applicables.
- **Projet.** Recevoir, ancrer et préparer la remise exacte pour P0, dresser les permis et témoins,
  faire arbitrer O08 et rejouer les gestes conditionnés par les entrées exactes. Les résultats de
  banc autorisent la préparation. La qualification de recette exige ses propres PV.
