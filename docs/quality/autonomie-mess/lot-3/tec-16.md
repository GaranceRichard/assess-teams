# Paire de référence pour le nominal TEC-16

[Entrée du dossier](README.md) · [Preuve de transfert](banc.md) · [F3 et historique](f3.md)

## Identité des deux remises approuvées pour le banc

Les révisions sont publiées sur `main`. `1cd9e46` est ancêtre de `a18a011`. Le comparatif Git
entre les deux ne présente que des fichiers Markdown. Les deux archives ont été fabriquées
depuis des checkouts propres à leurs SHA respectifs par les commandes MEP-024. Leurs reçus
portent `APPLICATION_PACKAGE_PREPARED` et `installable: false`.

| Usage et SHA Git complet | Arbre Git | Taille du ZIP et fichiers gérés |
| --- | --- | --- |
| Départ · `1cd9e46763bef70448e03968fe3c1600b889f846` | `47e1df357d083bde60c91f4cf270f4aae2fc2d94` | 50 201 503 octets, 698 fichiers |
| Arrivée · `a18a011ea5e3a68544e2f950ec882d57c1e337e8` | `d949a5f898e9dcdf6aaa77e6fc62d5430fa85ef4` | 50 201 806 octets, 698 fichiers |

### Bordereau d’empreintes hors archives

| SHA d’usage | SHA-256 du ZIP | SHA-256 du manifeste |
| --- | --- | --- |
| Départ | `1cfaf1bac505682b6d71c71ae4d634743fab460f9dd8790bbafc1382a8bcc6ce` | `dcde62e6698f9a2348fb27d8a6309e8f89bd31a462e4b7dc5d7f2a6c1f634471` |
| Arrivée | `4f2a13772c326524b1c4cd12a253266677732e1dbcc2c985864d19e045af3f1a` | `223466b1254f3615e57485c6e3ca647819ff8107ab8785f6e337592c77c75ad4` |

Vérificateur externe, tiré de la remise historiquement authentifiée et contrôlé par l’ancre
publiée du Lot 2, SHA-256 `c48f017117280a1902091e7fd86b9502247724e10a853bb19cd4c9ad12c569d6`.
Les ancres ci-dessus sont relevées à la fabrication, puis transmises séparément au contrôle
après copie. Les reçus de fabrication ont été rapprochés indépendamment des copies. Pour
la remise MESS, Distribution et le destinataire doivent convenir du canal de confiance et
y transmettre SHA, tailles et empreintes de la remise sélectionnée et du vérificateur.

### Attestations GitHub exactes

| SHA d’usage | Run exhaustif réussi et artefact `qualification` | SHA-256 du `qualification.json` extrait |
| --- | --- | --- |
| Départ | [48680909530](https://github.com/GaranceRichard/assess-teams/actions/runs/48680909530), artefact 16471299683 | `d3d146c9a97afd2f8d4ea6d2cb9ffbb1f0e173ffdf41dbc995c4e4c6bad9fd24` |
| Arrivée | [49038783161](https://github.com/GaranceRichard/assess-teams/actions/runs/49038783161), artefact 16644522550 | `43b7d189f6a64fe6d6bad9420dcbaa2a8f383a525bb129a7f11f62608e91e46b` |

Chaque run est `completed/success` sur le workflow `.github/workflows/exhaustive.yml` en
`schedule`. SHA exact, ID, provenance `github-actions` et indicateurs `success/exhaustive`
concordent avec le JSON. Le vérificateur du gate TEC-17 a accepté les deux pièces. La préparation
conserve les JSON et métadonnées de run, et ne déclenche ni promotion ni nouvelle campagne.
[Gate TEC-17](../../technical-acceptance-installation.md#tec-17).

## Matrice de compatibilité

| Remise ou couple | Contrôle acquis | Usage permis dans cette préparation et limites |
| --- | --- | --- |
| ZIP MEP-024 format 1 historiques | Trois pièces recensées au Lot 2, état `REFUSED`. | Historique d’intégrité uniquement. Mécanisme format 2 et I01 requis pour la pose. |
| `e24cf9d`, `8299bd5`, `bd24277`, deux lots 027 | Même graphe post-0011. Les vérifications et pièces exactes sont au Lot 2. O07 dans les cinq, O08 dans les quatre remises après `e24cf9d` du tableau du Lot 2. 8299bd5 et bd24277 contiennent le lanceur local, O06 et le cycle. | Réemploi des preuves dans leur portée. MEP-065 absent de ces cinq archives. Le couple de banc 065 comportait une arrivée et un lot d’outillage séparé. |
| `1cd9e46 → a18a011` | Sources et arbres liés aux manifestes. Identité des 43 fichiers de migration, des 15 wheels, du verrou, de Caddy, du pip, des 31 fichiers d’outillage distribution et des 15 outils backend concernés. Payload web commun `a27c507ecdc0a61f41ad81cb3bf5a52405c867f24865b5073df55ea4f368680f`. | Paire authentifiable de référence approuvée pour le banc nominal à graphe identique. SHA et manifestes changent. Pas d’écart de migrations pour F3. Les mêmes octets d’outillage permettent de préparer la séquence O06/O07/065. |
| O06 + O07 + 065 dans cette paire | O06, cycle Windows, O07/O08 et `rollback` avec historique, snapshot et opérations présents dans les deux arbres. `verify-package.ps1`, lanceur, pip local et outils authentifiés après copie. | O06 demande autorisation et filiation, versions/manifeste de pose et conservation du plan. MEP-065 dépend ensuite de la trace achevée et du point pré-upgrade exact. |
| Runtime et dépendances | Identité des archives wheels, pins et tags. Compatibilité de banc documentée sous CPython 3.13.17 AMD64 cp313/GIL, Django 5.2.19 et SQLite 3.50.4. | I01 doit établir l’identité, l’ABI, les imports, SQLite/TLS et les correctifs du runtime de site. Les octets historiques du banc sont refusés pour la distribution et ne constituent pas une seconde option d’exploitation. |
| MEP-071 v1.0.1 | Remise d’instrument distincte. Les contrôles `verify` et `cases` de banc sont référencés dans [banc.md](banc.md). | Tester les permis et frontières par clone, et l’intégration des fonctions Django avec le candidat et ses wheels posées avant remise de recette. |

[Inventaire du Lot 2](../lot-2-faisabilite.md#1-remises-disponibles-et-niveau-de-preuve) ·
[Protocole 065](../../../operations/installation-rollback.md) ·
[Wheelhouse](../../../operations/python-wheelhouse/qualification.md).

## Conditions restantes

1. Le projet fournit le bordereau hors ligne et le dossier exact pour la remise qui sera
   retenue par le produit. Le MESS fournit le runtime et l’admission I01, puis les chemins,
   comptes, ACL, flux et TLS du site I03. Recueillir les visas O06/O08, le budget de capacité,
   l’autorisation des trois chaînes distinctes et l’inventaire ordonné de leurs externes.
2. À la pose, contrôler la configuration et les reçus. Vérifier la compatibilité sur le
   vrai point O07 avant upgrade. O06 impose les octets de migration historiques égaux et
   un plan calculé atomique vers l’avant. Pour un graphe identique et un témoin sain déjà
   migré, le plan de migration attendu est vide. Un plan inattendu arrête l’opération.
3. Contrôler après O06 les deux identités de version, la trace achevée, le lot ancré et la
   conservation des octets de départ, puis appliquer MEP-065 à la suite autorisée. Les sondes,
   le rapprochement de la source et du clone, les essais de refus et le PV restent dus sur
   les entrées exactes. [Protocole et matrice 072](../../mep-072/matrice.md).
