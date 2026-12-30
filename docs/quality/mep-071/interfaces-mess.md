# MEP-071 — Interfaces communes et inventaire d’autonomie MESS

[Revue de la remise v1.0.0](revue-v1.0.0.md) · [Guide hors ligne](guide-remise.md).
Chaque consommateur désigne son candidat, son clone ou sa copie fermée, ses
organisations autorisées et ses critères dans P0. L’inspection commune
intervient sur une copie cohérente O07 vérifiée ou sur un clone autorisé.
Les comparaisons avant/après conservent les identifiants et la provenance
du lot. L’autorisation applicable, les ACL et les preuves restent propres
à la campagne.

## Commandes et formats réutilisables

Préparer `$permitArgs`, `$runtimeArgs`, `$backend` et le lanceur
`Invoke-Recette071` selon le guide de remise. Chaque `--evidence` désigne
un dossier neuf. Code 0 pour commande aboutie, 1 pour refus ou défaut,
130 pour arrêt clavier. Une commande aboutie est une pièce d’observation.

```powershell
Invoke-Recette071 inspect @permitArgs --backend $backend --full --evidence avant
Invoke-Recette071 settings @permitArgs @runtimeArgs --evidence configuration
Invoke-Recette071 observe @permitArgs --plan observation.json --minutes 10 --evidence sondes
Invoke-Recette071 load @permitArgs @runtimeArgs --plan charge.json --series 1 --level 2 --rep-ref --evidence rep-ref
```

- **`inspect`** produit `inspection.json`. Sélection fixe par ID
  d’organisation. Relations d’équipes et membres, rôles et activation,
  familles et versions, plans et occurrences, passations et provenance,
  notes et lignées, Journal métier et intentions liées. Les libellés et
  repères sont comparables par empreinte. Les files sont agrégées par état
  avec dates. Le filtre par organisations ne restitue pas l’identité d’un
  membre sorti du périmètre. Le mode autonome n’expose pas de requête libre
  ni d’argument de corrélation pour les Logs HTTP.
- **`settings`** produit `settings.json` sur deux connexions Django en
  lecture seule au fichier exact du clone. **`observe`** produit une
  série UTC de sondes et de mesures locales dans `events.jsonl`.
  Les codes de tâches et les files aident à situer un incident. Ils
  n’attestent ni la soumission SMTP ni le commit d’une mutation.
- **`load --rep-ref`** requiert un clone fictif, deux Coachs et
  `o07_confirmed: true` dans le plan. `window.json` donne les bornes
  monotones. Le collecteur publie `o07_started` avec le décalage réel,
  `o07_completed` avec le code, et les sorties `o07.txt` et
  `o07.stderr`. `o07-copy.jsonl` borne la copie et `o07-reconciliation.json`
  fournit le rapprochement avec le registre `calls.json`, les notes durables
  et les logs corrélés persistés. Conserver le lot fermé, le manifeste et vérifier avec
  [O07](../../operations/sqlite-backup.md#exécuter-o07). Le déclenchement à
  +60 s n’identifie pas le point exact de la capture SQLite.

## Réemploi par dossier et besoins à consolider

| Consommateur | Interface et pièces exploitables après vérification de la remise | Besoin non couvert à reporter |
| --- | --- | --- |
| [MEP-033](../mep-033/protocole.md#remettre-et-vérifier-le-dossier-hors-ligne-au-mess) | `inspect --full` sur les copies fermées O07 d’avant/après. Rapprocher `members`, `users`, `teams`, `schedules`, `runs`, `notes`, `journal` et `intentions` pour S05/S09 et FON-17, selon les IDs des jeux. | Rapprochement par les accès autorisés pour l’identité sortie du périmètre, les Logs HTTP et les témoins propres aux dépendances, à la suppression et à S10. L’injecteur de concurrence du lot n’exécute pas S10. |
| [MEP-069](../mep-069/protocole.md#comparaison-et-persistance) | `inspect` avant/après sur clones ou copies fermées, en recoupant `runs`, `questions` et `notes` pour FON-09, puis `schedules`, `intentions` et `journal` pour PLAN-002/NOTIF-002. `observe` relève la tâche et l’évolution des comptes de file. | Boîte et relais attestent les acceptations. Les origines anciennes hors des champs projetés demandent une relecture protégée complémentaire à partir d’un clone préparé. |
| [MEP-070](../mep-070/protocole.md#exécuter-et-rapprocher-les-preuves) | `inspect` sur copie fermée O07 comme source indépendante des réponses Results. Extraire par ID l’état de passation, la version exacte, les scores, lignées et dates avant/après révision/refus. | Fiche d’oracle Results pour les textes/repères, ordres et comparaisons fines, preuves de navigateur/UX et moyen approuvé pour le vrai 500 de FON-16b. Le générateur n’est pas un client de recette Results généraliste. |
| [MEP-072](../mep-072/pv.md#consolidation-de-lautonomie-avant-remise) | `load --rep-ref`, bornes, traces et commande O07 à deux Coachs. `inspect --full` sur source/clone et copie fermée du lot, avec vérification d’intégrité/FK et recoupement des scores/provenances. O07 fournit les preuves propres au schéma et aux migrations. | La v1.0.1 approuvée trace la disposition des mutations en vol et le rapprochement O07. Documenter les effets observés et indécidables selon [R3](../autonomie-mess/arbitrages.md), sans attribution exhaustive. O08, montée de version et rollback suivent leurs procédures propriétaires. |
| [MEP-034](../mep-034/protocole.md#moyens-et-décision-produit) · réemploi possible | `inspect` et `observe` pour intégrité, états et sondes. Les variantes `smtp_busy` et `stop_smtp` ciblent après acceptation, sous autorisation distincte, avec des clones/provenances propres. | Le dossier MEP-034 conserve ses moyens de transport, filtrage, refus SMTP 4xx/5xx et avant soumission, vérification du relais et variants de purge. Aucun de ces montages supplémentaires n’est fourni par MEP-071. |

Cet inventaire rattache les besoins résiduels aux dossiers consommateurs
et à la [consolidation de la remise MESS](../mep-072/pv.md#consolidation-de-lautonomie-avant-remise).
Le responsable produit a approuvé la remise corrigée. I01, I03 et C11
restent à traiter par leurs détenteurs. [Preuves et remise v1.0.1](validation-banc.md#autorisation-et-remise-v101).
