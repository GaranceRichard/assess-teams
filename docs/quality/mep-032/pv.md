# MEP-032 — Trame de PV horodaté

Fiche à dupliquer pour chaque variante de TEC-01, avec référence au préalable candidat TEC-17. [Protocole](protocole.md) · [Matrice](matrice.md) · [P0, G, R0 et verdicts](../technical-acceptance-protocol.md).

## Identification et décision d’ouverture

| Champ | À renseigner lors de la campagne |
| --- | --- |
| PV, campagne, variante | Identifiant du PV, `TEC-01`, N / R1–R5 / A1–A2, scénario et critères couverts |
| Date et intervenants | Début/fin UTC et fuseau cible, exécutant habilité, responsable de recette, observateur, relecteur et autorité d’incident |
| Candidat | Version, SHA Git complet, référence de remise, manifeste et SHA-256, ZIP/SHA-256/taille si utilisé, origine ou empreinte du vérificateur, références et versions du schéma/migrations |
| TEC-17 | Conclusion CI exacte, URL/ID du run exhaustif, provenance, référence/empreinte de `qualification.json`, rapprochement au candidat, décision de franchissement du contrôle |
| Hôte / état initial | Clone identifié, attestation vierge, OS/édition/build/CPU/RAM, volumes, capacité requise et disponible, services/PID/tâches/ports, SQLite, configuration, comptes et données au départ |
| I01 | Autorité et décision authentifiée, runtime/version/ABI/GIL/SQLite/TLS/fuseau, racine privée, empreinte indépendante du dossier et référence d’inventaire, résultat du précontrôle |
| Configuration et habilitations | Référence expurgée du JSON v1, origine/hosts/pairs, chemins et SQLite, identité d’exécution de `plan --prepare` et droits de préparation observés, ACL d’initialisation et d’exploitation vérifiées sous chaque identité effective, attestation de remise privée des secrets |
| Réseau et PKI | Fenêtre de blocage Internet, règles/point de mesure, outil/version, flux internes autorisés, certificats et chaîne reconnus, résolution et temps internes |
| Jeux, mesures et décisions | G-A si nominal, références d’identifiants fictifs, paramètres/instruments, variante et injection autorisée, décision produit sur tout écart de procédure |
| Ouverture | Autorisée ou bloquée, pièce manquante et responsable, date UTC et visa recette |

## Journal des actions et résultats

| UTC | Critère | Action et entrée expurgée | Attendu / seuil | Observé, valeur et code processus/HTTP | Pièce |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

Pour le nominal, renseigner toutes les lignes N0–N6, les durées, l’état des comptes et migrations,
les résultats de chaque sonde et la preuve d’autonomie. Pour un refus, renseigner le relevé ci-dessous dès que la protection effective bloque la variante.

| Champ du refus | Observation |
| --- | --- |
| Défaut constaté ou injecté, identité effective | |
| Frontière ayant refusé (p. ex. vérificateur PowerShell avant le plan Python) | |
| Code retour effectif, ou sans objet pour un constat sans commande | |
| Motif ou diagnostic expurgé | |
| Effets interdits recherchés et éléments de comparaison avant/après | |

| Contrôle avant/après | Avant | Après | Écart autorisé ? | Pièce |
| --- | --- | --- | --- | --- |
| Package, version posée et destinations | | | | |
| Configuration, statiques et ACL | | | | |
| SQLite, migrations, comptes et données fictives | | | | |
| Processus, tâches, réseau et entrées privées | | | | |

## Pièces, anomalies et clôture

| Pièce | Nature, source, horodatage et corrélation | Référence protégée / empreinte si applicable |
| --- | --- | --- |
| | | |

| Anomalie | Écart, impact et stade | Blocage et décision requise | Responsable et reprise |
| --- | --- | --- | --- |
| | | | |

Faire attester R0 et l’état sûr final, ou documenter l’isolement et la conservation du clone. Référencer
les pièces expurgées, sans stocker les secrets, données privées, traces brutes sensibles ni leurs empreintes.

| Décision | À renseigner |
| --- | --- |
| Verdict de la variante | Non exécuté / Bloqué / Passé / Échoué |
| Justification | Critères satisfaits, contrôles manquants, refus observé, absence d’effet interdit, réserves et références |
| Remise en état | Résultat R0, vérification/signataire, UTC |
| Conclusion MEP-032 | Conformité à considérer après nominal et refus requis démontrés, pièces complètes et anomalies bloquantes traitées |
| Visas | Exploitant, responsable de recette et relecteur, dates UTC, référence de la décision |

La trame est vierge. Les constats de préparation et les blocages d’ouverture figurent dans le protocole.
