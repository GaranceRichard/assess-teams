# MESS 1.0 — Décisions à rendre avant la répétition

[Travail restant et charges](../../backlog/planning/mess-10-residuel.md) ·
[Chemin critique](plan-realisation.md#ordre-et-capacité) · [Sortie attendue](criteres-sortie.md)

**Mise à jour du 29 décembre 2026.** La [première tranche de C](r3-option-c.md) est étudiée.
La couverture transactionnelle manque toujours pour R3. Le choix de version pour F3 reste ouvert.
Ces deux points empêchent aujourd’hui une répétition complète. La publication de cette analyse
ne lance ni prototype, ni campagne, ni modification du protocole.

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
(+2–4 j-p à viser séparément). Les trois captures sous charge et leurs contrôles restent dus.

## R3 — Peut-on attribuer chaque transaction à la copie ?

Le [constat du lot 1](lot-1-capture.md) reste déterminant. Pour la séquence 5 → 9 → 0, la copie à 9
et la source à 0 ne donnent ni le rang global des validations ni le sort d’une autre écriture écrasée.
Un PUT sans réponse a pu réussir. Le Log est écrit séparément. Le repère +60 s déclenche O07,
la copie s’étend sur un intervalle. Un point G-R restauré prouve une filiation. Les barrières
de TEC-09 imposent un ordre à des pairs de test. Aucun de ces témoins ne situe à lui seul les C-n
de la charge HTTPS. R3 désigne ici le besoin transversal de TEC-14/15, pour les **trois** répétitions.

| Choix | Faisabilité et charge supplémentaire | Impact architectural, risque et conséquence |
| --- | --- | --- |
| Garder l’existant | Immédiat, 0 j-p. Conserver exclusions certaines, appels, états et incertitudes. | Aucun changement. Deux histoires compatibles suffisent à bloquer R3 et le verdict nominal de reprise. |
| C en deux décisions | [Étude rendue](r3-option-c.md), arrêt recommandé. [Estimation du lot 1](lot-1.md) de 11–18 j-p dont 2–3 pour vérifier la couverture, puis 9–15 pour réaliser et vérifier si admissible. Six fenêtres en plus. | Observation temporaire locale hors base, sur clone seulement. Suppose des points d’observation accessibles dans le cycle authentifié. Risque de modifier la contention ou de perdre le retour de commit. Une réussite reste à démontrer. |
| Historique durable dans chaque transaction | Envisageable uniquement avec changement d’architecture. Hors mandat. Ordre de grandeur de cadrage 3–5 j-p, réalisation à réestimer après conception. | Schéma, chemins d’écriture, confidentialité, rétention, sauvegarde et performance à requalifier. Un nouvel écrivain de traces séparé ne garantirait pas l’atomicité. Écarter cette voie sous les décisions actuelles. |
| Réduire la preuve à des états observables | Rédaction et revue estimées 1–2 j-p si le produit rouvre explicitement le contrat. | Sans effet sur le runtime. Perte de garantie sur écrasements, ordre, provenance et mesure de perte. Exigerait révision de 031, 072, PV et sortie. Inacceptable au contrat courant. |

**Mandat produit du 29 décembre 2026.** Seule la faisabilité sur pièces a été autorisée.
La [carte de couverture](r3-couverture.md) établit que les pairs de B ne couvrent ni Waitress
ni les trois commandes du cycle authentifié. Certaines validations sont implicites.
L’[étude de C](r3-option-c.md) recommande l’arrêt à cette frontière. **R3 reste bloqué.**
Le produit peut maintenir ce constat ou rouvrir le dossier sur preuve d’un accès admissible,
exhaustif et réversible. Aucune préparation technique, réalisation ou campagne autorisée.
Les tolérances proposées et les 9–15 j-p conditionnels exigent un visa distinct.

**Seconde tranche si acceptée.** Sur clones équivalents, relier la prise d’écriture réussie,
la mutation et ses effets à chaque commit ou rollback effectif, y compris les annulations internes.
Comparer les préfixes compatibles avec les bornes élargies et l’état vérifié, puis relire la restauration.
Exiger un rang et une classification uniques par C-n, y compris « inclus puis écrasé ».
Éprouver réécriture identique, réponse perdue, rollback et trace trouée. Plusieurs solutions bloquent,
aucune exige investigation, un effet partiel avéré échoue. Aucun rejeu pour lever un doute.
Appliquer les [trois comparaisons appariées](lot-1.md#protocole-proposé-pour-vérifier-lincidence-sans-exécution-dans-ce-lot)
sans/avec observation, à charge égale. Arrêter si latences, erreurs, BUSY, drainage ou durée O07
sont perturbés au-delà des tolérances approuvées ou si l’effet reste indécidable. Vérifier le retrait.
Aucun rang transféré d’un essai à l’autre, aucune garantie C11 déduite.

## R10 — Quelle paire peut démontrer TEC-16 F3 ?

La [recherche historique close](lot-3/f3.md) exclut le départ pré-`journals.0011`, antérieur aux
capacités de distribution et de reprise requises. La dernière migration sur la base examinée reste
`757c129`. La [paire de banc](lot-3/tec-16.md) `1cd9e46` → `a18a011` partage le même graphe.
Le [visa O08 R1](mandat-o08.md#visa-produit-du-15-décembre-2026) lève la contrainte de montage
sur banc avec un seul Python privé en lecture seule. L’écart authentique manque toujours.

| Choix | Faisabilité et charge | Impact et risque |
| --- | --- | --- |
| Attendre la prochaine évolution nécessaire, recommandé par défaut | 0 j-p de nouvelle recherche. Délai inconnu, puis 2–4 j-p pour le montage et la preuve après disponibilité des deux remises. | Conserve le chemin de production. F3 reste bloqué sans date. Préparer le nominal à graphe égal indépendamment. |
| Avancer une évolution métier déjà justifiée | Possible seulement si le produit identifie et accepte un besoin réel. Prévoir 1–2 j-p de sélection et étude de compatibilité, puis devis du changement et 2–4 j-p de preuve. Aucun besoin de ce type présumé. | Nouveau candidat, migrations, filiation, compatibilité O06 et retour, requalification des preuves touchées. Peut allonger le délai. Aucune migration de circonstance ni rétroportage fictif. |
| Reporter F3 hors de 1.0 | 1–2 j-p de révision documentaire si la portée est formellement rouverte. Aucune preuve produite. | Sans changement applicatif. Risque résiduel de compatibilité non exercée. Décision explicite sur 031, 072, PV, sortie et obligation à la première évolution réelle. Le report ne vaut jamais un succès. |

**Décision F3 à consigner.** Confirmer l’attente ou nommer l’évolution et son responsable.
Si le délai prime, statuer séparément sur la portée de la remise. Sans évolution ni révision admise,
seule une remise partielle identifiée comme telle peut être présentée pour revue.

Distribution vérifie filiation, packages, ancres, reçus, qualification exacte, migrations appliquées
et schémas réellement différents, compatibilité de marche avant et admission du runtime unique.
Produire deux copies fermées par leurs propres O07/O08. Selon la [matrice 072](../mep-072/matrice.md),
avec le diagnostic et les ancres de la précédente, seul le chemin SQLite varie. Témoin ancien
jusqu’aux contrôles compte et workers, code 30 possible ensuite si arrêté. Sur la nouvelle base,
contrôles 10/11/12/20 franchis puis **21 avant HTTPS**, empreintes à froid inchangées,
aucun démarrage de l’ancienne version. Un autre refus ne conclut pas. Le témoin à table vide
de TEC-15 F3 vérifie O08. Le mauvais point F5 vérifie la provenance. Le nominal vérifie le retour
065 après O06. Aucun ne remplace cette comparaison, qui peut se faire avant les trois retours.

## Lot 5 — Quels compléments financer ?

Le [visa A](lot-5/README.md) conserve les oracles MEP-010, les 21 ordres MEP-040 sur deux
environnements et les 22 cas S10. Les trois témoins partiels du kit ne sont pas les trois ordres
sans ajout. Les montants suivants sont marginaux, en heures, hors répétition et qualification cible.

| Décision séparée | Proposition et critère de sortie | Charge additionnelle |
| --- | --- | --- |
| 08-B | Établir la rencontre réelle du verrou à 200 ms. Si les signaux ne suffisent pas, opposer un départ tardif qui doit être refusé. | 3–5 h si nécessaire |
| 08-D | Mutualiser avec `commit_rollback` si même action, Journal écrit puis rollback intégral au commit. | 0 si commun, sinon 2–3 h sur socle B |
| 08-E | Rapprocher les deux relectures du correctif visé et le témoin de libération. | 5a soldé par la remise définitive v1.0.2. Ne pas ajouter les 7–12 h historiques. |
| 08-F | Retenir la vraie commande due sous verrou borné L3, sortie non nulle, `CommandError`, aucun callback ni rejeu. | 3–5 h après disponibilité du verrou |
| 08-E/F | Éprouver les douze combinaisons. Si des pauses restent indémontrables, séparer sommeil, barrière et budget de 6 s. | 4–7 h communes puis 1–2 h par combinaison non résolue |
| 08-G/H | Rapprocher l’unique acceptation via M3 et les gardes internes via 010. Identifier les branches simulées. | Inclus en 7c et 5b |
| F6 | Conserver S10 et contrôler la concordance du candidat. Si deux courses équipe/DELETE sur cible sont exigées, vérifier les deux sens, sans orphelin. | 0 par défaut. Sur pairs B, 1–2 j-p communs et 1–1,5 par sens, soit 3–5 j-p pour les deux |

**TEC-09.** Garder les 21 dossiers. Proposer les trois passages `stale_score`, `stale_copy`
et `writer_timeout` sans instrumentation supplémentaire, sous les conditions de leur fiche.
Pour chacun des 18 autres, vérifier d’abord le manque sur le candidat. Le [tableau par ordre](lot-5/ordres.md) fait foi pour l’oracle, le
fait manquant et le coût. Soumettre en premier `double_finalize` (4–6 h) pour les deux lectures
avant toute écriture et `commit_rollback` (2–3 h) pour l’annulation après Journal. Une fois les points communs définis, les familles passation, versions et dernier Admin sont indépendantes.
Une lecture absente ou inversée doit être rejetée. Aucune autorisation globale par famille.

Les 18 ajouts représentent 31–50 h, plus un seul socle de 18–27 h à ajuster selon sélection,
soit **49–77 h (7–11 j-p)** au complet. Ne pas additionner les deux priorités à ce total.
Si seules ces deux priorités sont retenues pour commencer, compter 6–9 h marginales,
soit 24–36 h avec le socle entier avant ajustement.
Si le produit écarte un ajout, consigner la preuve équivalente ou laisser l’ordre ouvert.
Les [détails TEC-08 et S10](lot-5/tec-08-s10.md) précisent les conditions de chaque coût.

Pour chaque arbitrage, inscrire au dossier propriétaire date, décideur, variante, option retenue,
fait exigé, preuve admise, plafond de charge, responsable, critère d’arrêt et condition de réouverture.
La réalisation de B et de C reste non engagée. Les critères de sortie sont inchangés.
