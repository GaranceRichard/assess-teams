# MEP-070 — Trame du procès-verbal de recette

**Non exécuté. Ouverture bloquée.** Cette trame reste à renseigner sur le candidat exact après levée des prérequis. **MEP-070 reste Ouvert, date N/A.**

[Protocole et décisions](protocole.md) · [Matrice des cas et des preuves](matrice.md) · [DoD](../definition-of-done.md) · [Registre canonique](../../backlog/tracking/mess-e04.md).

## Identification et ouverture de la campagne

| Champ | À renseigner avant exécution |
| --- | --- |
| Responsable / exploitant / Produit | Responsables, visas, date et fenêtre prévues en UTC, fuseaux backend et navigateur |
| Candidat et installation | Version, SHA Git complet, manifeste et SHA-256, référence de remise/empreinte, qualification exhaustive et artefact du même SHA, cible et identité de l’installation, schéma et migrations |
| Prérequis | Références du PV MEP-032 et du PV conforme MEP-068 sur l’installation identifiée, pièces I01/I03, présence des acquis F19 et décisions produit du 11 décembre 2026 |
| Environnement des variantes | Navigateur/version, viewport CSS, zoom réel, mode, palette, clavier/tactile, clone et preuve de filiation, simulation et condition de remise en état |
| Jeux et comptes | Référence et empreinte de l’inventaire fictif figé, correspondance alias/IDs, rôles et affectations sur Alpha/Beta, date D et inventaire rangé par clone |
| Aptitude locale | Référence de la remise documentaire, équipement et accès de collecte hors ligne, lecture indépendante SQLite sur copie, restauration des clones et incidents simulés approuvés |
| Références réutilisées | Pour chaque pièce, scénario couvert, SHA, environnement, entrées, portée, référence/empreinte et justification de l’équivalence |
| Blocage d’ouverture | Pièce manquante, responsable, conséquence sur la campagne et condition de reprise |

## Exécution et résultats

Dupliquer une ligne de résultat pour chaque variante, rôle et condition requise. Renseigner l’observé avant le verdict. Les champs de preuve renvoient à des pièces identifiées dans l’index.

| Cas | Acteur, jeu/état, heure UTC | Attendu (matrice) | Observé base / API / UI ou refus | Pièces et anomalie/retest | Verdict actuel |
| --- | --- | --- | --- | --- | --- |
| 14a–b | — | Radar courant, comparaison exacte et refus hors périmètre | — | — | Non exécuté |
| 15a, 15d | — | Archives, lignée, zéro/absence et refus incompatibles | — | — | Non exécuté |
| 15b1 | — | Analyse conserve Graphique ou Données détaillées et retrouve le critère | — | — | Non exécuté |
| 15b2 | — | Ouverture directe depuis radar, clé ou tableau en Dans le temps / Graphique | — | — | Non exécuté |
| 15c nominal | — | A3/v2 admissible, 6 → 5, A=2→0→5, B=8→7. Mêmes cinq observations, ID, rang, auteur et date de complétion stables. Réviseur, date et activité distincts | — | — | Non exécuté |
| 15c refus | — | A2/v1 archivée, 400 `evaluation_archived`, notes et provenance intactes, A=2→0→6, aucune activité de révision ajoutée | — | — | Non exécuté |
| 16a–c | — | Consultation par rôle, Dashboard, refus et immuabilité | — | — | Non exécuté |
| 17a–c | — | Critères Pilotage dont contextualisation vers Results, avec référence au verdict source MEP-033 | — | — | Non exécuté |
| 18a–b | — | Retrait d’accès, vide, chargement, incident simulé, réessai | — | — | Non exécuté |
| UX applicables | — | Mesures MEP-067 et relectures décrites dans la matrice | — | — | Non exécuté |

### Rapprochement des données

Répéter ce relevé par axe/série ou observation, y compris une cellule absente et un zéro mesuré. Pour Dashboard ou Pilotage, inscrire le fait ou l’échéance à la place de l’axe et rapprocher les champs correspondants. Pour un refus, joindre le code et le corps expurgé, les données absentes, le contexte autorisé de comparaison et, si applicable, la relecture avant/après.

| Cas, rôle, alias et IDs | Faits persistés figés | Réponse API observée | Restitution observée | Concordance et preuve |
| --- | --- | --- | --- | --- |
| — | Organisation/famille/équipe, version/run, ordre/texte/lignée, score ou absence, date initiale UTC et éventuelle révision | Méthode/URL expurgée, code, champs, provenance, date et score/null/absence | Graphique, légende, données détaillées ou contexte, texte et date locale, état visible | Écart ou concordance, référence des pièces |

### Index des pièces

| Référence | Cas, rôle, variante | Contenu et bornes | Emplacement / empreinte | Limites |
| --- | --- | --- | --- | --- |
| — | — | Export expurgé en lecture seule, requête/réponse, capture, mesure ou vidéo | — | SHA, entrées et environnement des preuves reprises, couverture réelle et simulation éventuelle |

### Écarts, décisions et retests

| Référence | Cas / attendu / observé | Gravité, impact et responsable | Décision produit ou référence d’anomalie | Retest sur SHA exact et preuve |
| --- | --- | --- | --- | --- |
| — | — | — | — | — |

Pour chaque réutilisation FON-17, inscrire le PV MEP-033, son verdict, le SHA, les conditions concordantes et la pièce exacte pour le critère couvert dans MEP-070. Conserver la conclusion propre à MEP-070. Pour une divergence, joindre les passages contradictoires et le verdict empêché. Consigner attente, décision explicite et référence. Rejouer sur le candidat retenu les cas affectés par une correction et tracer les autres preuves réutilisables selon leurs entrées effectives.

## Conclusion et signatures

- **Conforme** exige toutes les variantes critiques exécutées, leurs preuves concordantes, les refus métier attendus, les contrôles UX applicables et la DoD. Un vrai refus constaté conformément au contrat peut donner un scénario conforme.
- **Non conforme** s’applique notamment si une donnée hors scope est divulguée, si une absence devient zéro, si des observations incompatibles sont comparées ou si un résultat/provenance est trompeur.
- **Bloqué** s’applique si un prérequis manque, une divergence empêche de fixer l’attendu ou un scénario critique manque d’exécution ou de preuve. **Non exécuté** décrit la présente préparation.
- Renseigner synthèse, anomalies ouvertes et retestées, points DoD applicables, motifs des non-applicables et visa du responsable de recette, de l’exploitation et de Produit. Reporter la décision dans le suivi selon sa gouvernance. Le GO MESS fait l’objet de MEP-035.
