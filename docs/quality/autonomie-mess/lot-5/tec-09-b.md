# TEC-09 — Visa demandé pour deux ordres du lot 5

[Ordres et oracles](ordres.md) · [Matrice 071](../../mep-071/matrice.md) · [Backlog](../../../backlog/planning/mess-10-residuel.md)

## Préparation du changement — option B du 29 décembre 2026

- Périmètre : Recette instrumente uniquement les pairs du kit 071 pour double_finalize et commit_rollback sur clones fictifs autorisés.
- Objectif : établir les deux lectures complètes avant écriture et identifier les effets présents dans la transaction avant son annulation.
- Effets attendus : ordonner par acquittements les faits corrélés et confronter chaque résultat aux projections indépendantes et aux oracles 040.
- Risques : confondre tentative et succès, déplacer la contention, exposer des données ou accepter un mauvais acteur et un rollback sans Journal.
- Vérification : tester le refus des traces incomplètes et des écarts durables puis les deux conflits Django sur fichier avec délais et protections de production.
- Fichier : `scripts/recette_mep071/actions.py`
- Fichier : `scripts/recette_mep071/bundle.py`
- Fichier : `scripts/recette_mep071/scenarios.py`
- Fichier : `scripts/recette_mep071/tec09.py`
- Fichier : `scripts/recette_mep071/tec09_boundaries.py`
- Fichier : `scripts/recette_mep071/tec09_effects.py`
- Fichier : `scripts/recette_mep071/test_tec09.py`

Le responsable produit autorise la réalisation de ces deux priorités et du socle nécessaire.
Les 6–9 h marginales et 18–27 h de socle complet sont les estimations initiales, sans
plafond prescrit. Aucun autre ordre B, aucun changement du candidat ni du contrat de recette.
Arrêter au premier repère manquant, à toute dérive de protection ou impossibilité de retrait.
Rouvrir en cas de changement de code, réglage, entrée ou environnement pertinent.

Le plan part des contrôles de l’observateur, du pilote, des oracles et du manifeste.
Les dépendances sont les pairs bornés, la session avec CSRF, les vues, la passation,
la copie de version, le Journal, SQLite et l’inspection du kit. Intégration sur clones
neufs, témoins historiques, contre-épreuves et contrôle hors checkout. Aucun parcours
navigateur ni changement du schéma ou de l’API. Le pré-push et la CI appliquent néanmoins
le plan conservateur des scripts de validation. Le visa produit et le PV cible restent distincts.
