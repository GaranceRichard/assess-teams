# MESS 1.0 — Travaux résiduels pour la remise autonome

[Ordre de réalisation](../../quality/autonomie-mess/plan-realisation.md) ·
[Arbitrages produit](../../quality/autonomie-mess/arbitrages.md) ·
[74 besoins, variantes et responsables](../../quality/autonomie-mess/matrice.md)

## Préparation du raffinement du 18 décembre 2026

Sur la base `7756be5`, rapprocher les décisions des lots 1 à 5, les travaux en parallèle et les seize
PBI MESS ouverts pour livrer à l’architecte les moyens d’une recette autonome. Séparer les preuves
de banc, la remise et les PV du site. Éviter de financer deux fois une preuve ou de masquer un refus.
Vérifier la couverture des besoins, les coûts, le graphe des prérequis, les liens et les contrôles
documentaires. Ce mandat de planification conserve les contrats et les statuts.

**Raffinement publié à `1f86c26`, validé par le produit le 29 décembre 2026.**

**Périmètre terminal du 30 décembre 2026.** Les [décisions Produit](../../quality/autonomie-mess/arbitrages.md)
remplacent les hypothèses de charge et de répétition du raffinement. Le projet peut désormais
consolider le lot 9 pour l’architecte organique, puis qualifier et publier le candidat MESS 1.0.
Cette révision ne lance ni exécution ni développement. Aucun PV, visa ou statut implicite.

## Ce qui sort du reste à faire

- [Lots 1 et 2](../../quality/autonomie-mess/plan-realisation.md) étudiés. Conserver leurs décisions
  et la recherche historique close. [Lot 3](../../quality/autonomie-mess/lot-3/README.md) validé sur banc,
  paire nominale, procédures et topologie disponibles. [O08 R1](../../quality/autonomie-mess/mandat-o08.md)
  permet le partage en lecture seule de l’unique Python privé admis sur banc.
- [Lot 4 clos](../../quality/autonomie-mess/lot-4/README.md) sur Windows. Réutiliser huit états,
  39 points O07 du socle, puis les 21 points dérivés autorisés, dont G-R et les vingt historiques
  restaurés chacun deux fois. Reprendre les lectures E1–E3, le reçu G-J en pause et les oracles G-N.
  Vérifier ancres, droits, schéma, identités et date D à chaque utilisation. Isoler les négatifs.
- [Lot 5 A approuvé](../../quality/autonomie-mess/lot-5/README.md). Les rapprochements historiques
  servent aux choix par ordre. La [remise définitive TEC-08 v1.0.2](../../quality/mep-071/validation-banc.md#autorisation-et-remise-v102)
  solde 5a. Le bordereau relie le ZIP final à la CI, au double assemblage, à la vérification hors
  checkout et aux trois témoins. Le [visa B sur banc](../../quality/autonomie-mess/lot-5/tec-09-b.md#visa-produit-du-30-décembre-2026)
  solde `double_finalize`, `commit_rollback` et leur socle. La [remise 1.1.0](../../quality/mep-071/validation-banc.md#remise-définitive-v110)
  permet leur réemploi. Conserver les 21 oracles et tests, et les cinq passages du périmètre
  sur site. Les seize autres compléments B restent non engagés et exclus de 1.0.
- [Lot 6 visé sur les deux poses](../../quality/autonomie-mess/lot-6/README.md). Les fiches, oracles,
  appels H1, quatre interceptions H2 avec retrait et traces T2 par mode et pair sont réutilisables
  dans leur périmètre démontré. Rattacher ces preuves au dossier, cibler les écarts de sécurité.
- [Lot 7 visé sur banc](../../quality/autonomie-mess/lot-7/README.md) sur les preuves de `d718ef4`.
  Retirer la fabrication et la démonstration des six moyens M1–M3 et L1–L3. Réutiliser le verrou
  L3 pour TEC-08 F. Les moyens restent disponibles pour les recettes concernées.
- [R3, faisabilité de C](../../quality/autonomie-mess/r3-option-c.md) remise au produit le
  29 décembre 2026. Les 2–3 j-p estimés pour cette étude sortent du reste à faire. La
  [couverture des écrivains](../../quality/autonomie-mess/r3-couverture.md) est insuffisante.
  Le contrat retient intégrité, cohérence et restauration effective. L’ordre global des C-n
  et l’option C sortent du chemin de remise.
- [Lot 8 visé sur banc](../../quality/autonomie-mess/lot-8/README.md) à partir des preuves de
  `029da5f`. Réutiliser la sonde locale, les témoins et cartes de refus et la chaîne technique
  O06/065. L’[arbitrage R2](../../quality/autonomie-mess/arbitrages.md#r2--couverture-du-lot-fermé-et-du-package)
  retient le package exact authentifié pour les deux sources de santé.
- [TEC-16 F3](../../quality/autonomie-mess/lot-3/f3.md) reste non exécuté à schéma identique.
  Report obligatoire à la première évolution réelle du schéma, avec PV concluant avant livraison.
  Maintenir le retour nominal et les autres refus, notamment TEC-15 F3.

## Reste à faire après constitution du dossier

[Entrée 9a](../../quality/autonomie-mess/lot-9/README.md) ·
[Bordereau 9b](../../quality/autonomie-mess/lot-9/bordereau.md) ·
[Contrôles et limites](../../quality/autonomie-mess/lot-9/controle.md)

Le corpus, les archives et les instruments sont réunis. L’assemblage propose le couple
du lot 3 et l’outil R1 du lot 4. Les preuves des lots 1 à 8 gardent leurs limites.
Aucun nouveau PBI. Les estimations initiales de 7 à 12 j-p couvraient les quatre étapes.
Ne pas les reporter sur le solde.

| Étape | Condition restant à satisfaire | Responsable et pièce attendue |
| --- | --- | --- |
| Blocage 9c · accès au banc | Aucun dossier d’admission et de fenêtre présenté pour ce passage isolé, ni autorisation R1 propre au nouveau point. Aucun droit hérité d’un ancien essai. | Exploitation projet et autorité du banc établissent P0, puis visent le point et le clone avant O08. |
| Blocage 9c · démonstration indépendante | Aucune observation autonome de la copie par un tiers ni contre-lecture signée. Le contrôle de préparation et les relectures historiques ne prouvent pas le cycle du destinataire. | Opérateur tiers et relecteur distinct renseignent la [fiche 9c](../../quality/autonomie-mess/lot-9/passage.md), avec pose, refus, restauration effective, incident et R0. Reprendre seulement les étapes affectées par un écart. |
| 9d · après levée des blocages | Décider du visa et du gel, vérifier le transfert indépendant des ancres, la CI et la qualification exhaustive du SHA livré avec son artefact, puis la promotion et la publication. | Produit et Distribution, 1–2 j-p de référence hors attente ou correction. Toute divergence de pièce ou preuve indispensable manquante bloque. |

Les huit recettes sur site ne conditionnent pas le passage projet. Aucune réouverture de C,
des seize extensions B ou de TEC-16 F3 à graphe inchangé. Ne pas transmettre les lots
contenant le runtime de banc. Les jeux historiques destinés au site nécessitent des points
compatibles avec l’admission correspondante et la vérification de leurs oracles.

## Suivi distinct du MESS

Les [huit PBI E03](../tracking/mess-e03.md) et [huit PBI E04](../tracking/mess-e04.md)
ouverts conservent leurs conditions de clôture et leurs dates N/A. Suivre les
[dépendances](mess-dependances.md) et les réserves I01, I03 et C11. Le MESS admet
le runtime privé avant toute installation sur son site, fournit l’environnement, les habilitations,
la PKI, le stockage et le relais, vérifie les services et fixe ses objectifs éventuels.
Il réalise ses campagnes fonctionnelles, UX, sécurité, charge et reprise sur infrastructure réelle.
Les résultats du projet n’anticipent aucune de ces qualifications. La remise logicielle
ne vaut pas GO de production. La décision relève de [MEP-035](../tracking/mess-jalon.md).

## Revue documentaire du raffinement antérieur

Le [mandat](../../quality/autonomie-mess/arbitrages.md) précède la révision de la planification,
des critères, des contrats et des PV. Revue du README, des règles, de la charte, de la DoD,
de la stratégie de tests et de l’architecture/API/OpenAPI. Aucun changement public de pose,
de code, de protection ou d’interface. Vérifier liens, cohérence, chiffrage, limites de preuve,
statuts et visas sur la base réconciliée. Pré-push et CI du SHA documentaire distincts
de la qualification du logiciel. Aucun nouvel essai de banc ou de site.
