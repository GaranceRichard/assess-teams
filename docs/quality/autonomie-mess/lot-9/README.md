# MESS 1.0 · Guide de la remise à l’architecte organique

**Remise projet sans autorisation de mise en service.** Commencer par le
[visa terminal et les instructions de réception](visa-9d.md), puis le [bordereau](bordereau.md).
Les [contrôles de préparation](controle.md) et le [relevé technique 9c](resultats-9c.md)
délimitent les résultats du banc. La [fiche vierge](passage.md) reste disponible pour
consigner un passage indépendant. Les [arbitrages du 30 décembre](../arbitrages.md)
prévalent sur les réserves et versions des dossiers historiques. Les preuves de banc
décrivent leurs entrées propres. Garder chaque PV institutionnel vierge jusqu’à sa recette.

## Trouver une opération sans accès au dépôt

Le support contient les textes sous `docs`, les trois ZIP sous `MEP-024`, les kits sous
`MEP-071`, les outils SMTP et purge sous `scripts/recette_lot7` et les attestations
sous `attestations`. Ouvrir `LIRE.html` depuis la copie contrôlée, ou ce fichier en UTF-8.
Les commandes sont dans les guides liés. Copier les trames hors du support en lecture seule.
Lire les fichiers Markdown d’origine pour les commandes en cas de doute de rendu.
Les références Git, CI, éditeurs, builds et tests de développement ne demandent aucune
connexion. Les procédures du présent dossier accompagnent les archives sans les modifier.

| Besoin | Marche à suivre | Exemple expurgé ou point de comparaison |
| --- | --- | --- |
| Établir P0 | [Responsables et décisions du site](../../../backlog/planning/mess-dependances.md), [prérequis](../../../operations/installation-prerequisites.md), [topologie et ACL](../lot-3/topologie.md), [P0 et R0](../../technical-acceptance-protocol.md) | [Hôte de préparation](../lot-3/banc.md) |
| Poser | [Contrôle 024](../../../operations/autonomous-package/protocol.md), [configuration v1](../../../operations/configuration/unique-examples.md), [guide 028](../../../operations/installation-guide.md), [initialisation](../../../operations/installation-database.md) | [Pose de référence](../../../operations/installation-guide-validation.md), [diagnostic 025](../../../operations/installation-diagnostic.md) |
| Exploiter | [Guide 066](../../../operations/operations-guide.md), [cycle 063](../../../operations/installation-cycle.md), [O01 à O05](../../../operations/operations-lifecycle.md), [purge](../../../operations/journal-purge.md) | [Sonde HTTPS et tâches](../lot-8/sonde.md), [mesures](../lot-8/mesures.md), [M1–3 et L1–3](../lot-7/banc.md) |
| Protéger les accès | [Rotation](../../../operations/configuration/startup-security.md), [profils](../../../architecture/role-permissions.md), [API](../../../architecture/api-permissions.md), [sondes de sécurité](../lot-6/securite.md) | [Sessions, CSRF, proxy, retraits](../lot-6/banc.md) |
| Sauvegarder et rétablir | [Inventaire R2](../lot-8/inventaire.md), [O07](../../../operations/sqlite-backup.md), [O08](../../../operations/sqlite-restore.md), [R1 sur un seul runtime](../../../operations/sqlite-restore-shared-runtime.md) | [Deux restaurations par point](../lot-4/restaurations.md), [TEC-15 F1–F6](../lot-8/refus.md) |
| Mettre à jour ou revenir | [O06](../../../operations/installation-upgrade.md), [065](../../../operations/installation-rollback.md), [conditions de reprise](../../../operations/operations-continuity.md) | [Trace et refus TEC-16](../lot-8/reprise.md), [report F3](../arbitrages.md) |
| Isoler un incident | [Arrêt, diagnostic et retour sûr](../criteres-sortie.md), [SMTP incertain](../lot-7/smtp.md), [purge interrompue](../lot-7/purge.md) | [Contrôles par étape et constat de sortie](passage.md) |

Sur l’origine HTTPS de l’instance, ouvrir `/api/schema/` et `/api/docs/` après diagnostic,
vérifier le schéma et les assets locaux dans le navigateur du profil autorisé.
Ne pas soumettre d’URL ou de schéma à un service externe. [Contrat API](../../../architecture/backend-api.md).

## Huit dossiers du MESS

Commencer par 032 puis 068. Les six autres recettes utilisent des clones isolés selon leurs
prérequis. Chercher l’identifiant de scénario dans la matrice, puis dans la fiche et le PV de la
même ligne. En sens inverse, reprendre l’ID du reçu ou du témoin, retrouver sa ligne et son
oracle avant de décider. Les trois cahiers [030](../../functional-acceptance.md),
[031](../../technical-acceptance.md) et [067](../../ux-acceptance.md) et la
[DoD](../../definition-of-done.md) précisent les exigences.

| PBI et scénarios | Protocole, comparaison et relevé vierge | Moyens et observations |
| --- | --- | --- |
| 032 · TEC-01, prérequis TEC-17 | [Protocole](../../mep-032/protocole.md) · [matrice](../../mep-032/matrice.md) · [PV](../../mep-032/pv.md) | [Paire et provenance](../lot-3/tec-16.md) |
| 068 · TEC-02, 11 et 12 | [Protocole](../../mep-068/protocole.md) · [matrice](../../mep-068/matrice.md) · [PV](../../mep-068/pv.md) | [Supervision et retrait](../lot-8/supervision.md) |
| 033 · Administration, S01–S11, Journal | [Protocole](../../mep-033/protocole.md) · [matrice](../../mep-033/matrice.md) · [PV](../../mep-033/pv.md) | [Constitution](../lot-4/constitution.md), [gestes et refus](../lot-6/parcours.md) |
| 069 · FON-08 → 10 → 11 → 12 → 13 → 09 | [Protocole](../../mep-069/protocole.md) · [matrice](../../mep-069/matrice.md) · [PV](../../mep-069/pv.md) | [Jeux et ID](../lot-4/bordereau.md), [H2 et retrait](../lot-6/simulation.md) |
| 070 · Résultats et pilotage, FON-14 à 17 | [Protocole](../../mep-070/protocole.md) · [matrice](../../mep-070/matrice.md) · [PV](../../mep-070/pv.md) | [G4/G5](../lot-4/historique.md), [comparaisons F14–18 et UX](../lot-6/ux.md) |
| 034 · Sécurité, accès et rétention | [Protocole](../../mep-034/protocole.md) · [matrice](../../mep-034/matrice.md) · [PV](../../mep-034/pv.md) | [Deux pairs](../lot-6/deux-pairs.md), [M1–3 et L1–3](../lot-7/README.md) |
| 071 · SQLite, conflits, charge | [Protocole](../../mep-071/protocole.md) · [matrice](../../mep-071/matrice.md) · [PV](../../mep-071/pv.md) | [Guide des kits](../../mep-071/guide-remise.md), [ordres](../lot-5/ordres.md), [CHG](../../../operations/operations-load-protocol.md) |
| 072 · TEC-14 à 16 | [Protocole](../../mep-072/protocole.md) · [matrice](../../mep-072/matrice.md) · [PV](../../mep-072/pv.md) | [REP](../../../operations/operations-continuity.md), [cartes et refus](../lot-8/README.md) |

Compléter par la [matrice des 74 besoins](../matrice.md), les [lectures E1–E3](../lot-4/lectures.md),
les [oracles TEC-08](../lot-5/tec-08-s10.md) et les [deux compléments TEC-09](../lot-5/tec-09-b.md).
Pour les comparaisons visuelles, voir [notation](../../mep-013/README.md),
[collections](../../mep-017/README.md), [palettes](../../mep-019/sources.md) et
[échelle de notation](../../mep-044/README.md) et [transitions](../../ux-transitions/README.md). Retrouver les captures par chemin sous les dossiers
de preuves, à thème, écran, état, dimensions et zoom identiques. Le site conserve ses propres mesures.

## Frontières de décision

- Le projet prépare les témoins historiques sous ACL. Vérifier date D, provenance, habilitations
  et schéma à chaque réemploi. Un témoin négatif reste en quarantaine. Ne jamais livrer un point
  contenant le runtime de banc. Reconstituer les jeux courants sur la pose admise.
- En 071, cinq ordres sur site seulement pour TEC-09, les 21 oracles restent disponibles.
  Aucune extension B supplémentaire. En 072, exiger intégrité et restauration effective,
  sans classement global C-n. R2 garde les deux sources de santé dans le package exact.
  TEC-16 F3 est dû avant livraison du premier vrai changement de schéma.
- I01 appartient au MESS avant toute pose sur son site, I03 à la validation de l’infrastructure
  réelle et C11 à ses autorités. Les neuf passages CHG, trois couples capture/restauration REP
  et trois retours sur sources distinctes restent au MESS. Seul [MEP-035](../../../backlog/tracking/mess-jalon.md)
  porte le GO. Le visa projet ne clôt aucune recette du site.
