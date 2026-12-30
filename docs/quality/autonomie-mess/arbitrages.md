# MESS 1.0 — Arbitrages de qualification

[Travail restant et charges](../../backlog/planning/mess-10-residuel.md) ·
[Chemin critique](plan-realisation.md#ordre-et-capacité) · [Sortie attendue](criteres-sortie.md)

## Préparation et mandat du 30 décembre 2026

Acter les décisions Produit sur la remise autonome à l’architecte organique du MESS.
Aligner le cahier 031, les recettes 071/072, la reprise, les critères de sortie et le backlog.
Préserver les visas, les preuves et les refus applicables. Distinguer une limite de mesure
d’une incohérence et un report d’un succès. Vérifier ces frontières, les dépendances, les liens
et le devis après réconciliation du visa TEC-09. Périmètre documentaire uniquement.

## R2 — Couverture du lot fermé et du package

**Décision Produit du 29 décembre 2026.** L’[inventaire du lot 8](lot-8/inventaire.md),
publié à `029da5f`, retrouve 231 des 233 sources Python et JSON du backend dans O07.
La couverture de restauration des deux autres, `backend/health/__init__.py` et
`backend/health/views.py`, est acceptée par conservation dans le package exact authentifié.
Cette décision n’exige aucune extension d’O07 ni engagement de l’option D pour ces fichiers.

Distribution contrôle la disponibilité du package pour la reprise, son intégrité et sa
concordance avec la pose et le point sélectionné (SHA, manifestes et empreintes des deux fichiers).
Exploitation et Données visent la liste d’externes de chaque instance avant capture, même vide.
Suspendre si le package manque, si sa vérification échoue ou si la concordance ne peut être établie.
Si un externe obligatoire est découvert et que le déclencheur 071 ne le transmet pas, suspendre
R2 et rouvrir l’arbitrage sur sa transmission ordonnée. L’option D reste conditionnelle dans ce cas
(+2–4 j-p à viser séparément). Les trois captures sous charge restent au protocole du site.

## R3 — Intégrité et restauration effective

**Décision Produit du 30 décembre 2026.** Retirer de MESS 1.0 la reconstitution exhaustive
de l’ordre des commits et le classement de chaque transaction concurrente C-n par rapport à O07.
L’[exemple 5 → 9 → 0](lot-1-capture.md) admet plusieurs histoires. Une réponse perdue peut
cacher un succès. Le Log, la réponse HTTP et le déclenchement à +60 s ne datent pas le commit.
Les [écrivains du cycle](r3-couverture.md) incluent Waitress et des validations implicites
hors de portée des pairs de test. L’[étude de C](r3-option-c.md) est close. **Option C non engagée**,
aucune sonde de plus, aucune modification de SQLite, des transactions, de la journalisation ou des droits.

Appliquer le [contrat 031](../technical-acceptance-recovery.md) et le [PV 072](../mep-072/pv.md)
à chaque point exercé. Rapprocher les appels et effets observables, la source, le lot fermé puis
le clone réellement restauré. Vérifier intégrité, clés étrangères, schéma, provenance, métier,
Journal, intentions, fichiers, services et files. Exiger A complet, B absent, et U absent au retour.
Tout effet partiel, perte non autorisée ou divergence inexpliquée échoue. L’impossibilité de
vérifier un invariant requis bloque. L’ordre seul indéterminé se consigne sans bloquer la reprise.

Mesurer la durée effective et l’écart au dernier jalon validé retrouvé, avec fenêtre et incertitude.
Lister absences établies et effets externes, séparer les écritures non attribuables ou écrasées.
Impossible d’en déduire le dernier commit global, le volume exact perdu, une perte nulle ou un RPO
garanti. Une exigence C11 applicable non démontrable reste sans verdict favorable.

## R10 — Report de TEC-16 F3

La [recherche historique close](lot-3/f3.md) exclut le départ pré-`journals.0011`, antérieur aux
capacités de distribution et de reprise requises. La dernière migration sur la base examinée reste
`757c129`. La [paire de banc](lot-3/tec-16.md) `1cd9e46` → `a18a011` partage le même graphe.
Le [visa O08 R1](mandat-o08.md#visa-produit-du-15-décembre-2026) lève la contrainte de montage
sur banc avec un seul Python privé en lecture seule. L’écart authentique manque toujours.

**Décision Produit du 30 décembre 2026.** Reporter uniquement TEC-16 F3, non exécuté, sans
succès acquis. Le refus de l’ancien code face au nouveau schéma reste à démontrer.
Distribution doit obtenir et joindre le PV concluant **avant de livrer la première évolution
réelle du schéma**, y compris si elle intervient avant le gel prévu. Sans preuve, bloquer
cette livraison. Aucune migration artificielle. Conserver toutes les gardes et les autres refus.

Distribution vérifie filiation, packages, ancres, reçus, qualification exacte, migrations appliquées
et schémas réellement différents, compatibilité de marche avant et admission du runtime unique.
Produire deux copies fermées par leurs propres O07/O08. Selon la [matrice 072](../mep-072/matrice.md),
avec le diagnostic et les ancres de la précédente, seul le chemin SQLite varie. Témoin ancien
jusqu’aux contrôles compte et workers, code 30 possible ensuite si arrêté. Sur la nouvelle base,
contrôles 10/11/12/20 franchis puis **21 avant HTTPS**, empreintes à froid inchangées,
aucun démarrage de l’ancienne version. Un autre refus ne conclut pas. Le témoin à table vide
de TEC-15 F3 vérifie O08. Le mauvais point F5 vérifie la provenance. Le nominal vérifie le retour
065 après O06. Aucun ne remplace cette comparaison, qui peut se faire avant les trois retours.

## TEC-09 — Portée de la preuve de concurrence

**Décision Produit du 30 décembre 2026.** Maintenir les protections et tous les tests de
non-régression, dont les [21 ordres MEP-040 dans deux environnements](lot-5/README.md).
Les rapprochements portent sur le candidat et les entrées réelles. Une preuve historique ne
donne aucun verdict sur site. Le [visa des deux compléments](lot-5/tec-09-b.md#visa-produit-du-30-décembre-2026)
autorise leur réemploi sur le périmètre de banc démontré. La
[remise 1.1.0](../mep-071/validation-banc.md#remise-définitive-v110) porte ces acquis et préserve leurs limites.

| Ordres | Traitement MESS 1.0 |
| --- | --- |
| `double_finalize`, `commit_rollback` | Réutiliser les deux compléments visés et conserver leurs contre-épreuves et leurs limites. Exiger les lectures avant écriture et l’unicité durable, ou l’écriture suivie du rollback intégral au commit. |
| `stale_score`, `stale_copy`, `writer_timeout` | Conserver les trois contrôles possibles sans ajout, en distinguant refus métier, source disparue et BUSY réel. |
| [Seize autres ordres](lot-5/ordres.md#reste-par-ordre-au-29-décembre-2026) | Exclure les seize compléments B et leurs extensions communes de 1.0. Conserver les oracles et tests historiques. Aucun passage instrumenté additionnel exigé du projet ou du MESS pour combler ces lacunes. |

Les seize lignes à coût marginal positif couvrent les deux courses note/finalisation, les sept
ordres de copie, validation ou édition et les sept transitions Admin. Sans observation interne
supplémentaire, un résultat plausible ne certifie ni la lecture sous verrou, ni la séquence
intermédiaire, ni l’attribution de tous les effets sur cible. Un écart d’ordonnancement propre
au site peut échapper aux essais. Aucune ligne exclue ne reçoit de succès cible. Toute régression,
double effet, atteinte au dernier Admin, perte de provenance ou effet indu du perdant reste bloquant.

## Autres moyens du lot 5

Réutiliser la [remise TEC-08 v1.0.2](../mep-071/validation-banc.md#autorisation-et-remise-v102),
les [oracles MEP-010 et les 22 cas S10](lot-5/tec-08-s10.md) et les moyens M1–3 et L1–3 visés.
Conserver les contrôles des reprises bornées, du refus au commit, du non-rejeu SMTP et de
l’intégrité référentielle. Distinguer fonction simulée, commande réelle et résultat observé.
Les options de montage chiffrées antérieurement ne sont pas des travaux de remise.
Si une preuve indispensable manque, consigner le blocage dans son périmètre, sans lancer d’outil.

## Revue de cohérence

La préparation précède la révision documentaire. Les 21 lignes de la fiche des ordres
se répartissent en cinq contrôles sur site et seize compléments exclus. Les quatre postes
du lot 9 donnent 7 à 12 j-p. L’examen croisé de 031, 071, 072 et des procédures de reprise
distingue perte non autorisée, ordre indécidable et refus de schéma reporté. Aucun statut
de recette ni succès de qualification déduit. Le contrôle documentaire ciblé a réussi.
Les visas et résultats de banc restent dans leurs dossiers propriétaires.
