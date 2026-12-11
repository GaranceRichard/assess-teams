# MEP-069 — Trame de PV de recette

**Préparation approuvée sur le principe le 11 décembre 2026. Tous les essais sont Non exécutés.**
MEP-069 est **Ouvert**, date **N/A**, selon le [registre canonique](../../backlog/tracking/mess-e04.md).
Ouverture de la recette qualifiante conditionnée par les pièces du [protocole](protocole.md),
dont MEP-068 et le candidat exact installé. Aucun verdict de recette à ce stade.

## Décision de préparation

| Élément | Relevé ou décision à renseigner |
| --- | --- |
| Visa produit | Approbation de principe et publication documentaire autorisée le 11 décembre 2026 après resynchronisation et contrôles applicables. |
| Cohérence | F19, FON-08–13, UX applicables, contrats livrés et exclusions, exigences DoD |
| Arbitrages approuvés | Séquences G3 propres à FON-11/12/13. Auto-affectation du seul Superadmin acteur et refus 404 selon R7. Lecture historique préservée, mutations refusées selon PASS-003. Dispositif de recette hors ligne à confirmer sur le candidat installé. |
| Contrôles documentaires | Périmètre du diff, liens et ancres, limite de 200 lignes, résultats du gate documentaire, revue d’impact |
| Écarts ultérieurs | Pour tout nouvel écart, renseigner décideur, date, cellules et incidence sur l’ouverture ou le verdict. |

Renseigner l’ouverture et le verdict de l’exécution lorsque les preuves sont disponibles.

## Ouverture et identité de l’exécution

| Champ | À renseigner |
| --- | --- |
| Session | Responsable, opérateurs, dates/heures avec fuseau, identifiant de campagne et emplacement protégé des preuves |
| Candidat installé | Version, SHA complet, identifiant du package, empreinte SHA-256, manifeste, PV MEP-032 et correspondance avec le PV MEP-068 |
| Prérequis | Références d’acceptation et date de vérification F19, décision d’ouverture et pièces d’admission I01/I03 selon MEP-032/068 |
| Environnement | Instance isolée, identifiant du clone, configuration expurgée, date de référence backend et fuseau navigateur |
| Moyens | Relais, boîte et worker, navigateur/version, périphérique tactile ou émulation, taille, zoom, thèmes et palettes |
| Inventaire | Comptes fictifs et rôles, organisations, équipes, familles, versions, questions/lignées, plannings, occurrences, runs et intentions. Référence de l’inventaire et des états initiaux. |
| Décision d’ouverture | Bloquée à la préparation · décision et pièces à joindre pour chaque condition applicable |

### Contrôle local des moyens avant exécution

| Moyen | Pièce ou contrôle à renseigner | Détenteur / état / cellules bloquées |
| --- | --- | --- |
| Dossier hors ligne | Identifiant de la copie, révisions, annexes et vérification des liens ou du sommaire local | |
| Navigateur et refus API | HTTPS interne, profils, schéma local, édition et envoi avec session et CSRF | |
| Clones et calendrier | Inventaire, date de référence, échéances dues, intentions protégées et témoin actif | |
| Traces de provenance et SMTP | Tâches `due` et `notifications`, relevés en lecture seule, état de file, relais et boîte | |
| Refus simulés et UX | Moyen local de simuler les deux refus, dispositif tactile, captures et mesures | |

## Relevé des passages

Utiliser les états de MEP-030 **Non exécuté**, **Bloqué**, **Passé**, **Échoué**. Décliner chaque
ligne selon ses actions, variantes, rôles et refus de la [matrice](matrice.md), en conservant
les références aux fiches du cahier. Une ligne de synthèse reste incomplète tant que ses cas
obligatoires n’ont pas de relevé. Joindre une ligne de détail pour chaque passage.

| Référence | Cas à rapprocher des relevés | État initial |
| --- | --- | --- |
| FON-08 | Brouillon, questions/index, repères, validation, immutabilité et périmètres | Non exécuté |
| FON-09 | Copie et activation v2, comparaison snapshots, historique v1, refus et idempotence PASS-003 | Non exécuté |
| FON-10 | Quatre modes, modification/suppression, récurrences, replanification, notifications et refus | Non exécuté |
| FON-10 · PLAN-002 | Échéances archivées et témoin actif, comparaison des dates, attentes et intentions | Non exécuté |
| FON-10 · NOTIF-002 | Protection des intentions persistées, provenance et témoin admissible | Non exécuté |
| FON-10 · PLAN-005 | Sélection, propositions, affectations, vingt créations unitaires, refus partiel corrigé et permissions | Non exécuté |
| FON-11 | Saisie explicite, sauvegarde, reprise, notation incomplète, droits, valeurs invalides et simulation | Non exécuté |
| FON-12 | Finalisation, relance idempotente, verrouillage, suppléance, rôles et Journal | Non exécuté |
| FON-13 | Révision, refus, responsabilité suspendue et réaffectation explicite | Non exécuté |
| MEP-067 | Cellules UX applicables, dont clavier, tactile et thèmes | Non exécuté |

| ID du cahier / variante / horodatage | Rôle, clone, IDs | Attendu / observé, code et motif | Avant / après / relecture | Preuve UX et environnement | État, anomalie et lien du rejeu |
| --- | --- | --- | --- | --- | --- |
| À renseigner | | | | | |

Pour un refus, joindre le corps expurgé et l’état relu avec l’acteur habilité. Pour toute
simulation, mentionner son déclenchement et la distinguer du contrôle HTTP réel. Pour un cas
bloqué ou non exécuté, donner le motif, la pièce manquante et l’incidence sur le verdict.
Rattacher une preuve réutilisée à son SHA, environnement, cas couvert et limite d’application.

### Comparaison des données et de la provenance

| Cas / ID / champ ou compteur | Avant | Après action | Après rechargement ou nouvelle requête GET | Variation attendue / observée et référence |
| --- | --- | --- | --- | --- |
| Version / famille / questions et lignées, textes, index, repères | | | | |
| Planning / équipe / assigné / échéance / cadence / occurrences | | | | |
| Run / état / version exacte / assigné historique et réponses ordonnées | | | | |
| Auteur/date de complétion et dernier réviseur/date | | | | |
| Intention / provenance / état et tentatives / preuve relais | | | | |
| Activité Journal / motif / auteur / compteurs et IDs | | | | |

## Verdict cible et signatures

| Point de décision | Exigence de preuve |
| --- | --- |
| Cycle nominal | Planification, passation, reprise, finalisation, révision et relecture des versions et de la provenance |
| Notation incomplète | Geste implicite sans écriture et finalisation incomplète refusée, avec état du run et Journal préservés |
| Modification interdite | Refus d’écriture sur version ou passation protégée et comparaison d’intégrité, permissions vérifiées |
| Régression critique | Une note implicite, une saisie perdue, une provenance altérée ou un parcours critique non exécuté interdit **Conforme** |
| Anomalies et divergences | Référence du cas, gravité, preuve, décision produit et rejeu sur candidat identifié si requis |
| Conclusion | À renseigner après exécution et revue DoD. Le responsable de recette et le responsable produit datent et référencent leur décision. |

Le PV de MEP-069 documente le verdict de ce lot. La décision de GO MESS relève de MEP-035.
