# Cartes par rôle et état de départ

[Feuille et arrêt communs](README.md) · [Points et identifiants](../lot-4/bordereau.md) ·
[Constitution](../lot-4/constitution.md) · [Historique et calendrier](../lot-4/historique.md) ·
[Lectures E1–E3](../lot-4/lectures.md) · [Appels H1](securite.md)

Ouvrir un relevé par variante des matrices liées, y compris chaque rôle et refus. Choisir un point
**antérieur** au geste. Si l’objet existe déjà au gel, le reconstituer sur copie neuve en s’arrêtant
juste avant sa création. Les ID de C/D sont des exemples. Faire confirmer chaque correspondance
par le détenteur du jeu. L’exploitant prépare les copies, le titulaire du rôle agit, un lecteur
habilité contrôle le résultat en dehors de la réponse testée. Chaque refus conserve l’état métier
sauf effet explicitement attendu. Isoler les journaux HTTP, compteurs de sécurité et activités métier.

## Administration et traces

Dérouler les gestes de la [matrice 033](../../mep-033/matrice.md), y compris ses décisions C04 et CA09.

| Besoin / ligne | Départ, acteur et geste | Oracle et contre-épreuve |
| --- | --- | --- |
| F1 · 01–02 | G0, quatre profils, connecter, recharger, sortir. Viewer dans deux sessions, demander et consommer la récupération. Changer ensuite le secret personnel de chaque rôle. | 200 puis session 403 à la sortie. Récupération 202 générique, remise au seul compte actif, pas de connexion automatique, deux anciennes sessions invalidées. Changement personnel conserve seulement la courante. Mauvais secret actuel, confirmation différente, secret trop court, lien consommé ou réellement expiré donnent 400 séparément. Attendre l’expiration réelle. Seuil et reprise par T5, remise par M1. |
| F2 · 03, 16c | G3 complété puis révisé, compter avant Dashboard et profil. Superadmin global, Admin local, Coach assigné, Viewer local. Choisir Bleu, naviguer, reconnecter et changer de mode. | Au plus dix événements avec sources, auteurs cachés au Viewer, compteur personnel Admin/Coach, aucune attente créée. Anonyme 403, filtre Beta sans fuite. Un autre compte garde sa palette. Vrai PATCH invalide 400 par H1, rollback UX sur 500 par H2. |
| F3 · 04–05 | G0 avant invitation, Superadmin invite un Admin détaché, Admin invite un Viewer, Coach édite son courriel. Activer, désactiver et réactiver, répéter. Créer Gamma avec Admin et Coach libres, renommer puis retirer le Coach connecté. | Même ID, une activité par transition, session désactivée refusée, scope retiré au prochain appel. Comptes, notes et auteur préservés. Admin créateur 403, Beta 404, membre déjà pris, Superadmin membre, retrait d’un pair par Admin ou absence de dernier Admin actif 400 sans changement partiel. Vérifier les deux effectifs T5. |
| F4 · 05/07 | Autorisation destructive spécifique, migration `journals.0011`, clones S01–06/08–09/11. Superadmin sur Gamma libre, puis une dépendance par copie et graphe mixte. | Appliquer le tableau ci-dessous. Comparer adhésions, versions, plans, runs, réponses, intentions et activités aux inventaires E1–3. |
| F5 · S07, 034 07.4/13.1 | Renommer, supprimer la cible libre puis créer une homonyme. Superadmin filtre Journal et Logs par origine, ancien Admin détaché puis rattaché ailleurs refait les lectures. | FK vide, ID d’origine et nom au moment du fait conservés, aucune fusion, traces supprimées réservées au global. Origine historique inconnue reste inconnue. Origine non garantie encore attachée bloque la suppression sur témoin négatif séparé. |
| F6 · S10 | Joindre l’[index des 22 cas](../lot-5/tec-08-s10.md#f6--index-des-22-cas-s10), par environnement, ordre, détenteur de l’écriture et effet relu. | Équipe 201 puis DELETE 400, sens inverse 204 puis 404. Appliquer les oracles propres à intention, plan, run, Log et double DELETE. Vérifier provenance et FK. Le 500 historique sur démarrage reste circonscrit à son cas. Une course cible supplémentaire requiert décision, le kit 071 ne l’exécute pas. |
| F7 · 06–07 | G1 et G6, archiver, paginer sur plus de 20 éléments visibles, retirer le Coach affecté en session. Admin puis Superadmin croisent Du/Au inclusifs, acteur, équipe, modèle, statut et organisation. | Coach courant affecté limité à `id,name,organization_id,is_active` même sur détail archivé, retrait effectif au prochain appel. Édition archive 404, second DELETE 400. Compte filtré avant pagination, ordre décroissant des journaux, filtre Beta local vide, statut 999 refusé 400. Coach/Viewer refusés 403 aux journaux. |

### Contrôles de suppression

1. S11 puis S01. Lire la confirmation CA09, annuler sans appel, confirmer avec double clic.
   Exiger un DELETE, 204, une activité `ORGANIZATION_DELETED`, comptes et autres rattachements
   préservés. Si une dépendance apparaît après ouverture, attendre 400 et conserver la ligne.
2. S02/03 équipe active, archivée seule puis avec complétion. S04 famille seule et versions
   brouillon, validée, archivée. S05 quatre modes avec et sans assigné, plan seul puis attente.
   S06 partiel puis révisé. S09 graphe mixte. Chaque 400 laisse tout le graphe intact.
   Rattacher les [preuves de politique et rollback](../../../backlog/planning/realisation-org-004/preuves.md).
3. S07. Sur copies distinctes, lien direct puis indirect bloquants même pour `pending`, `sending`,
   `retry`, `sent`, `failed`, `unknown`, `cancelled`. Une intention uniquement personnelle au compte
   conservé ne bloque pas seule. Distinguer preuve de politique et observation du clone par état.
4. S08. Anonyme et trois rôles non globaux 403 sans inventaire. Global sur absent 404.
   Rapprocher la [fiche des journaux](../../mep-034/journaux.md) avant R0.

## Modèles, planning et notation

Reprendre la [matrice 069](../../mep-069/matrice.md) et les [passes autorisées](../../mep-034/smtp.md)
pour les seules cellules de remise. Suspendre les autres consommateurs.

| Besoin / ligne | Départ, acteur et geste | Oracle et contre-épreuve |
| --- | --- | --- |
| F8 · 08–09 | G2 Admin et global, réordonner par édition et recréation, valider, copier et modifier le repère 5. Préparer v1 en attente, partielle, complète non finalisée et révisée. Archiver explicitement ou par validation v2. | Vide, repère répété ou 11 et édition validée 400. Nouveaux ID, lignées conservées, aucun run copié. v1 lisible [5,null], « Partagé ». Reprise démarrée et finalisation acquise 200 idempotents, démarrage vierge et nouvelles écritures autorisées par rôle 400 `evaluation_archived` selon PASS-003. Nouveau planning v1 404. v2 [null,null] utilisable. |
| F9 · 10 | G1/G2, R7 initial et calendrier J4. Admin planifie immédiat, fixe, mensuel et trimestriel, change date et responsable, supprime avant démarrage, replanifie après complétion. | Auto-affectation globale 201, Admin vers Superadmin et global vers autre global 404 sur paires libres. Doublon actif 400. Pour 31 janvier traité le 28 février hors année bissextile, 31 mars ou 30 avril, une occurrence due, une intention et une remise, aucun rattrapage. |
| F10 · 10, 034 11.4 | G-N historique avant et NOTIF provenance avant. Exploitant effectue deux passes successives par file sur ancien et nouvel archivage, origine déplacée ou ambiguë. | Plan actif traité une fois, futur intact. Zéro avance, réaffectation, tentative ou remise protégée. Relire ID, état, prochaine tentative et compteur y compris pending, retry et terminaux. Distinguer les deux admissibles des dix protégées du point NOTIF. |
| F11 · 10 | Constituer vingt actives et une archivée. Admin et global ouvrent les suggestions puis remplacent un choix. Autre copie, doublon au milieu de trois équipes. | Coach éligible du snapshot même si Admin a finalisé. Sans historique admissible, vide sans repli. Archive absente. Vingt POST séquentiels 201. Autre copie 201/400/201, corriger le modèle du seul refus, un POST et bilan 3/0. Si réponse perdue, relire avant décision. |
| F12 · 11 | G3 vierge, Coach assigné, choisir 5 puis 0, reprendre, changer en 6 puis 10. Autre run pour 7, clavier, souris et toucher. [UX-07/08](ux.md). | [null,null] puis [5,null] puis [5,0]. Aucun PUT au focus ou Entrée sans choix. 7 reprend le repère 5. Finalisation partielle, 11, 2,5 ou question étrangère 400, non assigné 404, Viewer 403. H2 sur note valide, conservation puis 204 et GET. |
| F13 · 12–13 | G3 avant finalisation, Coach puis suppléance Admin/global sur copies. Finaliser deux fois [0,10], réviser intégralement vers [1,9]. Autre copie, désactiver/réactiver le responsable du partiel. | Deux 200 de finalisation, un événement. Conserver assigné, auteur effectif et date initiale, isoler réviseur et date. Note ordinaire après clôture et révision vide 400, révision Coach 403. Mutation Admin 400 tant que `requires_reassignment`, même après réactivation. Réaffecter explicitement, retrouver assigné historique et notes. |

[Suite F14–F18 et grille UX](ux.md)
