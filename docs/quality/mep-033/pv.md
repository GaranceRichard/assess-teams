# MEP-033 — Trame de procès-verbal

[Protocole](protocole.md) · [Matrice](matrice.md) ·
[Verdicts MEP-030](../functional-acceptance.md#preuves-verdicts-et-sortie) ·
[Compte rendu UX MEP-067](../ux-acceptance.md#consigner-et-refuser-sans-ambiguïté).

**Préparation approuvée sur le principe le 11 décembre 2026. Aucun scénario exécuté. Ouverture bloquée.**
MEP-033 reste **Ouvert**, date **N/A**. Les champs ci-dessous sont à renseigner sur le candidat exact.

## Identifier le candidat et viser l’ouverture

| Champ | Valeur et pièce |
| --- | --- |
| PV, campagne, périmètre | Identifiant, révisions F19/MEP-030/MEP-067/matrice, variantes retenues et périmètre des acquis |
| Candidat qualifié | Version, SHA Git complet, manifeste et SHA-256, package et empreinte, rapport/run et artefact exhaustifs du SHA exact |
| Installation et cible | PV MEP-032, TEC-17, admission I01 et attestation I03, PV MEP-068 du même candidat, hôte/clone et filiation, OS/navigateur, configuration/migrations expurgées, dates UTC et fuseaux, `as_of_date` |
| Politique destructive | Décision A/R01–R09, clôture ORG-004 et CA09, preuve déployée sur ce candidat, migration `journals.0011`, références S01–S11 et contrôles d’effectivité. Écart ou limitation éventuelle avec décision produit et preuve d’application |
| Identités et jeux | Rôle, pseudonyme, organisation, affectation courante, contexte de session, IDs fictifs, états et références des inventaires initiaux, clone par variante mutable |
| Moyens d’exploitation | Base isolée, boîte et worker fictifs, observateur autorisé et méthode de relecture d’intégrité, point de retour, conditions de collecte des preuves et de remise en état |
| Remise et moyens hors ligne | Inventaire/empreintes et chemins des pièces locales, navigateur et HTTPS interne, collecte HTTP expurgée, états préparés et relecture en lecture seule, boîte et journal SMTP, moyens UX. Reporter la validation de chaque contrôle d’ouverture hors ligne avec son détenteur. |
| Ouverture | Date et visas recette/exploitation, condition satisfaite et preuve pour chaque ligne du protocole, ou pièce manquante, détenteur et verdict Bloqué |

## Relever les résultats par scénario et variante

Dupliquer la ligne d’observation pour chaque combinaison de scénario, rôle, variante, jeu et candidat.
Pour une lecture ou mutation refusée, préciser le code, le corps expurgé et les effets interdits recherchés.

| ID FON / S / UX · variante · rôle | UTC · clone · jeu/IDs · état initial | Action réelle · attendu · observé | Avant/après, preuve et corrélation | Verdict · anomalie ou retest |
| --- | --- | --- | --- | --- |
| | | | | |

| Contrôle d’intégrité | Avant | Après, comparaison et référence |
| --- | --- | --- |
| Identités actives/en attente, rôles, membres, affectations et sessions | | |
| Organisations, équipes actives/archivées, versions, questions et repères | | |
| Plans, dates, assignés, attentes, runs, notes, révisions, snapshots et résultats | | |
| Intention de notification, état de file et remise éventuelle, attribution à la tentative ou au worker | | |
| Journal métier, activité attendue ou absence de succès, origine, label et accès résiduel | | |
| Logs HTTP distincts, statut, date, corrélation et provenance selon le contrat | | |

| UX ID · FON/S · rôle | Candidat · état · viewport/zoom · thème/palette · interaction | Mesure et seuil / attendu · observé | Capture ou rapport · verdict · anomalie |
| --- | --- | --- | --- |
| | | | |

| Référence de preuve réutilisée | SHA, rapport, sélection, environnement et résultat | Entrées effectives et équivalence vérifiées, cas couvert, observation cible encore requise | Visa |
| --- | --- | --- | --- |
| | | | |

Ne joindre que des pièces expurgées. Référencer les pièces brutes protégées hors dépôt.
Indiquer l’horodatage, la source, l’auteur, la portée et, si applicable, l’empreinte de chaque artefact.

## Vérifier la couverture avant de conclure

| Lot | Pièces à pointer avant tout verdict conforme | État initial |
| --- | --- | --- |
| FON-01 | Connexion et session par rôle, vrais refus, restriction et reprise | Non exécuté |
| FON-02 | Récupération, changement par rôle, sessions, absence d’effet et refus du cahier | Non exécuté |
| FON-03 | Accueil scopé, événements, compteurs, préférence et refus | Non exécuté |
| FON-04 | Invitations, hiérarchie, transitions et historique, refus et notifications | Non exécuté |
| FON-05 | Création, renommage, membres, refus et observations de suppression | Non exécuté |
| FON-06 | Affectations, archivage, lectures C04/TEAM-006, refus et conservation des résultats | Non exécuté |
| FON-07 | Journal/Logs, filtres, refus, provenance et accès résiduels | Non exécuté |
| FON-17 | Verdict MEP-033. D/jeu G5, calcul des sources et agrégats, scope, lien source et variante v1/v2, refus et état persistant avant/après. | Non exécuté |
| ORG-004 | Pointer **S01, S02, S03, S04, S05, S06, S07, S08, S09, S10 et S11**, par variante et selon le mode de preuve de la matrice | Non exécuté sur cible |
| MEP-067 | Cellules administratives visées, preuves réutilisées et mesures cible restantes, écarts motivés | Non exécuté sur cible |

## Arbitrer, retester, signer

| Écart ou anomalie | Attendu, observé et preuves | Impact sur la donnée, le scope, le parcours ou le verdict | Décision produit attendue, référence et date | Blocage, responsable et suite |
| --- | --- | --- | --- | --- |
| C04 et TEAM-005/006 face au FON-06 historique | Voir écarts de la matrice et contrats publiés | Risque de faux refus pour un Coach habilité ou d’oubli de l’archive dédiée | Appliquer l’oracle C04 validé, les lectures TEAM-002/003/006 et le second refus TEAM-005 | Décision validée le 11 décembre 2026, exécution sur candidat attendue |
| ORG-004/CA09 et preuve cible | Clôture acquise, effectivité MESS à démontrer | La destruction non admissible interdit la conformité | Arbitrage A/R01–R09 et S01–S11 confirmé le 11 décembre 2026. Soumettre toute divergence réelle avec les pièces du candidat | Ouverture bloquée tant que la protection et les autres prérequis manquent |
| | | | | |

Pour tout renvoi à MEP-070, consigner le PV FON-17 signé, le critère et l’ID de pièce, la concordance
candidat/package, configuration, jeu, rôles et conditions, le visa du consommateur et tout écart.
MEP-033 porte le verdict FON-17.

| Retest ou remise en état | Candidat/clone, anomalie et décision liées | Scénarios rejoués, preuve comparée et effets résiduels | Verdict et visa UTC |
| --- | --- | --- | --- |
| | | | |

Statuts de variante disponibles **Non exécuté**, **Bloqué**, **Passé**, **Échoué**.
Une observation manquante ou non rattachable au candidat ne vaut pas preuve.
Accès indu, perte de données, suppression non admissible, scénario critique absent, preuve critique
insuffisante ou gate applicable en échec interdisent le verdict conforme.

| Conclusion | À renseigner |
| --- | --- |
| Verdict de recette | Conforme, non conforme ou bloqué. Justification, couverture réelle, anomalies restantes et restrictions approuvées avec leurs preuves |
| Pièces de sortie | Inventaire des preuves, liens vers PV amont et retests, état final / remise en état du clone |
| Validation de la préparation avant publication | Accord de principe et arbitrages du 11 décembre 2026. Joindre leur référence et les réserves liées à l’ouverture |
| Visa du PV d’exécution | Exécutant, exploitation et responsable de recette, dates UTC. Décisions produit référencées et transmission des résultats au jalon MEP-035 |
