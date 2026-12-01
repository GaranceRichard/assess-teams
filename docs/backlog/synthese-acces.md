# Matrices CRUD réellement protégées par le backend

[Retour à la synthèse](synthese.md).


| Objet | `Superadmin` | `Admin` | `Coach` | `Viewer` |
| --- | --- | --- | --- | --- |
| Organisation | CRUD global | lecture/mise à jour de son organisation | aucun endpoint Organisation | aucun endpoint Organisation |
| Équipe | création/liste/mise à jour/archivage global | mêmes actions dans son organisation | liste active et détail actif/archivé affectés, organisation courante et compte actif (C04) | aucun endpoint Équipes ; contexte autorisé dans Results seulement |
| Utilisateur | liste/édition/désactivation/réactivation hors soi-même | Coach/Viewer de son organisation | Viewers de son organisation, fonction inchangée | refus |
| Modèle/planification | gestion globale | gestion dans son organisation | aucune gestion | aucune gestion |
| Passation | accès global, complétion et révision | mêmes actions dans son organisation | ses assignations dans son organisation ; complétions read-only | refus |
| Résultats | lecture globale | lecture organisationnelle | ses passations assignées | COMPLETED de son organisation, lecture seule |
| Dashboard | profil personnel, activité globale contextualisée | profil, activité organisationnelle | profil, activité assignée | profil, activité COMPLETED organisationnelle sans auteurs ni administration |
| Pilotage | lecture d’une organisation choisie | lecture de son organisation imposée | refus | refus |
| Journaux | lecture globale | lecture de son organisation | refus | refus |
