# MEP-034 — Trame de procès-verbal

Préparation documentaire. Toutes les variantes de la [matrice](matrice.md) sont **Non exécuté**. MEP-034 est **Ouvert**, date **N/A**. I01 et I03 sont ouvertes. La décision du 12 décembre 2026 autorise la publication documentaire. Les réserves TLS/proxy, SMTP et purge restent [à lever avant les variantes concernées](protocole.md#moyens-et-décision-produit). Reprendre une fiche ci-dessous par variante, y compris si une entrée manque ou si l’exécution est interrompue.

## En-tête de campagne à renseigner

| Champ | Saisie |
| --- | --- |
| Campagne, lieu, fenêtre UTC, exploitant et relecteur | |
| Décision de publication documentaire | Autorisation produit du 12 décembre 2026 |
| Visa d’ouverture de la campagne | |
| TLS/proxy, SMTP et purge. Pour chacun, moyen MESS attesté, instrument ou procédure projet remis, propriétaire, pièce et état de la réserve | |
| Références MEP-032/068, dérogations explicites et limites de toute preuve réutilisée | |
| Candidat/version/SHA Git complet, run et artefact de qualification, remise/manifeste, tailles et empreintes SHA-256 | |
| Admission I01 et dossier de cible I03, machine et clones, OS/build, runtime/SQLite, schéma et migrations | |
| Entrées D03–D09, identité de service, configuration expurgée, instruments/versions, fenêtre et écarts d’horloge | |
| Habilitations, règles de flux, relais isolé, autorité de conservation, références de sauvegarde/restauration et R0 | |
| Registre protégé des preuves, contrôle d’accès, durée approuvée et responsable de conservation | |

## Fiche à dupliquer par TEC et variante

| Champ | Saisie |
| --- | --- |
| Identifiant de la matrice, contrat, nominal de contrôle et refus attendu | |
| Clone, jeu fictif/alias, rôle, session, IDs autorisés et date UTC | |
| État avant et preuves liées, préconditions/visas, base et paramètres effectifs | |
| Action unique, commande/route/méthode/paramètres expurgés, instrument, instant de début et de fin | |
| Frontière effective de refus ou d’admission, statut/code retour, diagnostic/Retry-After/état de file selon variante | |
| Attendu et seuil contractuel, mesures et résultats réellement observés | |
| État après, delta métier et delta technique, absence d’effet interdit, vérification du témoin positif | |
| Pièces expurgées, corrélations, UUID du reçu ou alias Message-ID si applicable, empreintes des artefacts non sensibles | |
| Écart, impact, décision, responsable et référence de retest | |
| R0 appliqué, intégrité et contrôle de reprise, clone libéré/isolé, signature et date UTC | |
| Verdict Non exécuté / Bloqué / Passé / Échoué | |

## Règles de décision et de preuve

- **Non exécuté** correspond à la préparation ou à une variante qui n’a pas démarré. **Bloqué** constate un prérequis, une autorisation, une preuve de contrôle ou un moyen indispensable manquant à l’ouverture d’une campagne. Nommer le détenteur et les conditions de reprise.
- **Passé** exige la concordance avec l’attendu, la frontière correcte, les pièces vérifiables, les comparaisons et R0. Une preuve acquise est citée avec son origine, son SHA et ses limites.
- **Échoué** consigne notamment une fuite, une mutation interdite, une purge hors contrat, un faux succès SMTP ou une remise en état non démontrée après incident. Suspendre l’action et isoler le clone en cas de doute sur l’intégrité ou le confinement.
- Retirer valeurs de cookies, en-têtes sensibles, certificats privés, jetons, liens signés, adresses réelles, secrets et corps bruts HTTP/SMTP. La preuve technique d’un refus peut comprendre statut, attributs sans valeurs, dates UTC, identifiants fictifs et corrélation. Les archives de données, certificats privés et entrées de configuration restent dans le périmètre privé.
- Pour un écart retesté, conserver le premier verdict et lier le nouveau PV. Relever la correction approuvée, le SHA exact, le nominal rejoué, le refus initial et son delta. Une acceptation SMTP confirmée prouve la prise en charge par le relais. La réception finale ou la lecture exigent leurs propres observations.

Rapprocher le résultat de tous les TEC, les variantes bloquées, les écarts ouverts, les restrictions d’usage et l’attestation R0. La conclusion globale relève du responsable de recette et de la décision produit selon [F20](../../backlog/source/mess/f20.md) et [MEP-031](../technical-acceptance-protocol.md#preuve-et-verdict).
