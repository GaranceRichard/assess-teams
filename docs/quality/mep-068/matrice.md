# MEP-068 — Matrice des critères, scénarios et preuves

[Protocole et ouverture](protocole.md) · [Trame de PV](pv.md) ·
[F18](../../backlog/source/mess/f18.md) · [TEC-02](../technical-acceptance-installation.md#tec-02).

Relever pour chaque pièce le candidat, le clone, la variante, la source, l’heure UTC et la référence
protégée. Les témoins métier exercent les ressources locales et leurs API dans les rôles déjà prévus.
Préparer les étapes et attendus exacts depuis les FON retenus, selon les capacités effectivement
livrées. Le jeu initial provient des écrans et des données fictives P0/G.

## A — Nominal, autonomie hors Internet

| Critère | Scénario sur l’installation qualifiée MEP-032 | Preuve attendue |
| --- | --- | --- |
| A0 — Candidat et coupure effective | Comparer P0 et le PV MEP-032. Ouvrir avec blocage actif sur clone et client. Faire valider par l’exploitation les moyens de mesure et les témoins de filtrage et de visibilité, côté client et côté serveur, avant les actions du candidat. | SHA/version/manifestes, identité de cible, référence PV et TEC-17, règles effectives, résultat et trace des témoins positifs et négatifs pour chaque côté, plage UTC et visa exploitation. |
| A1 — Frontend, statiques et documentation | Depuis le profil froid, charger connexion, lien profond et mentions légales. Vérifier bundles et fragments, CSS, polices/images utilisées, statiques admin/DRF, Swagger UI et schéma OpenAPI. Recharger après redémarrage. | Résultats de chargement effectif et de rendu. Origines, codes HTTP, erreurs et initiateurs tirés du navigateur, rapprochés des logs. Ressources nécessaires servies localement, y compris celles chargées à la demande. |
| A2 — Parcours et accès par rôle | FON-01, témoins FON-03/05/06/07, FON-10/11/12 et FON-14/16/17. Connexion et espaces des rôles prévus (Superadmin, Admin, Coach, Viewer). Exercer un geste d’administration et relire le Journal, planifier puis saisir et finaliser une évaluation sous les rôles autorisés, consulter résultats et pilotage selon le rôle. | Observations écran/API, lecture et écriture relue avec identifiants fictifs. Tableau de correspondance entre rôle, geste, attendu du FON, résultat et pièce. |
| A3 — Caddy et Waitress | Suivre le démarrage, le statut, le diagnostic MEP-025 et le redémarrage MEP-063. Contrôler HTTPS, Health (statut et base OK), routage et lecture/écriture sur SQLite locale. | Rapports horodatés, sondes HTTP, PID/listeners et tâches, codes, confiance TLS attestée et relecture métier après redémarrage. |
| A4 — Trois passes et opérations locales | Observer sur le même SQLite la tâche d’échéance sur un cas G-N réellement dû et les deux commandes de remise. Exercer le diagnostic, la consultation des journaux et des files et la relecture après redémarrage. Corréler les effets SMTP avec I2. | Codes et heures du Planificateur pour chacune des trois passes, état des tâches, planning, passation et file avant/après, logs expurgés. Un prochain départ planifié ou un code 0 seul ne démontre pas l’effet attendu. |
| A5 — Absence de requêtes Internet | Corréler navigateur, journaux hôte, filtrage/résolution et relais pertinents jusqu’à la dernière relecture. Rapporter les tentatives même bloquées et les éventuelles ressources externes requises. | Collecte complète, bornes UTC, pièces par source, destinations et attribution. Seuil TEC-02 de zéro requête ou tentative Internet du candidat et zéro dépendance externe nécessaire. |
| A6 — État final | Appliquer R0 et contrôler l’état sûr des processus, tâches, données et files, en gardant l’isolement jusqu’à la décision d’exploitation. | Comparaison avant/après, visa et références des journaux. En cas de remise incertaine, rapprochement au relais avant toute action sur le message. |

## I — Nominal, communications internes

| Critère | Scénario sous blocage Internet | Preuve attendue |
| --- | --- | --- |
| I1 — Chemins internes | Exercer l’accès HTTPS depuis le client de recette et les services internes autorisés utiles au profil, dont résolution DNS et temps/PKI selon configuration. | Destination, service, port, résultat et preuve de maintien du filtrage Internet. Rapprochement avec la liste approuvée, y compris les intermédiaires. |
| I2 — SMTP interne, nominal TEC-11 | Inviter et demander une récupération sur les comptes fictifs, déclencher l’échéance due via le cycle et observer les remises générale et de récupération. Vérifier les effets propres à l’échéance et les messages attendus dans les boîtes internes. | Identifiants fictifs des objets et files avant/après, heures et codes des passes, corrélation protégée avec `Message-ID`, acceptation par le relais approuvé et constat en boîte. Un succès métier ou `sent` seul ne prouve pas la livraison finale. |
| I3 — Confinement | Rapprocher la collecte avec A5. Vérifier l’usage des seuls flux internes approuvés et le routage interne des messages d’essai. | Traces de connexion et journaux du relais, règles approuvées, absence de transit Internet pour les messages de recette et absence d’événement externe inexpliqué. |

## R — Cas de refus

| Variante | Déclencheur et contrôle | Verdict et pièce |
| --- | --- | --- |
| R1 — Dépendance externe | CDN, téléchargement ou service externe nécessaire, ou tentative Internet du candidat même bloquée. Observer l’anomalie sur la remise intacte. Arrêter l’étape impactée et conserver le diagnostic réel. | Nominal **Échoué** si le défaut est observé. Relever parcours, destination, initiateur, logs/règle, effet observé et absence de téléchargement, remplacement d’asset ou contournement. Soumettre la divergence à décision produit. |
| R2 — Preuve insuffisante | Témoin non observable côté client ou côté serveur, source manquante, fenêtre lacunaire ou attribution/routage indécidable. Contrôler à l’ouverture puis à la lecture des pièces. | Variante **Bloquée** avant lancement si le dispositif est incomplet. Si l’exécution a eu lieu, constat **Échoué** pour la preuve exigée, avec source, intervalle et contrôle affectés. Aucun verdict conforme. |

Préparer le contrôle des décisions R1/R2 à partir du dossier réel et des pièces présentées à la revue.
Un constat de refus documente le défaut ou la pièce manquante. Il ne permet pas de conclure
« conforme » pour le nominal. Aucun ajout de CDN au candidat, téléchargement d’essai ou ouverture
Internet n’est nécessaire à cette vérification. Tous les PV restent à produire.

## Preuves réutilisées

- [MEP-032](../mep-032/matrice.md#preuves-acquises-réutilisées) fournit les acquis de pose, la synthèse
  des refus et le modèle. Son futur PV conforme sera une pièce d’entrée A0. Le compteur de pose
  n’observe pas la fenêtre d’usage.
- [Frontend local MEP-058](../../operations/frontend-distribution/qualification.md) et
  [diagnostic MEP-025](../../operations/installation-diagnostic.md) fournissent les interfaces et les
  preuves de banc. A1/A3 vérifient les ressources réellement servies par la remise retenue.
- [MEP-063](../../operations/installation-cycle.md#preuves-et-limites-de-qualification) documente le
  cycle et ses codes sur banc. A3/A4/I2 demandent les observations du cycle réel sur la cible isolée.
- [MEP-030](../functional-acceptance.md) et [MEP-031](../technical-acceptance.md) fournissent
  scénarios, jeux et règles de preuve. Les clôtures acquises portent sur leurs cahiers.
