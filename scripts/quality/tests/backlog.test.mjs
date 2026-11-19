import { parseSource } from "../backlog-model.mjs";
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { checkStructure } from "../backlog-structure.mjs";
import { sections, tables } from "../backlog-markdown.mjs";
import { fixture, current, root } from "./backlog-fixtures.mjs";

test("accepte une implémentation ouverte, une Feature non raffinée et un acquis historique", () => {
  const model = fixture();
  model.pbis[1].body = "Implémentation publiée, qualification à approuver";
  model.pbis[1].dependencies.push("OLD-001");
  model.documents.set(
    "README.md",
    "Produit sans copie complète du backlog. Historique OLD-001.",
  );
  assert.deepEqual(checkStructure(model), []);
});

test("référence documentaire ou preuve absente donne le chemin exact", () => {
  const model = fixture();
  model.documents.set("README.md", "[preuve](preuve-inexistante.md)");
  assert.match(
    checkStructure(model, root).join("\n"),
    /README.md: référence absente preuve-inexistante.md/,
  );
});
test("les vraies sources ne confondent pas extensions et doublons", () => {
  const model = current();
  assert.equal(model.pbis.length, model.registry.length);
  assert.deepEqual(checkStructure(model, root), []);
});
test("parsing sans dépendance à l'ordre des colonnes ou aux niveaux de titre", () => {
  assert.equal(
    sections("### ITEM-001 — Premier\nTexte\n# ITEM-002 — Second").length,
    2,
  );
  assert.deepEqual(
    tables("| Date | Statut |\n| --- | --- |\n| N/A | Ouvert |\n")[0].rows,
    [{ Date: "N/A", Statut: "Ouvert" }],
  );
});
test("l'entrée CLI bloque les sources illisibles avec un diagnostic explicite", () => {
  const result = spawnSync(
    process.execPath,
    ["scripts/quality/check-backlog.mjs", "inexistant"],
    { cwd: root, encoding: "utf8" },
  );
  assert.equal(result.status, 1);
  assert.match(result.stderr, /FAIL backlog/);
});
test("ignore les exemples de titres et de tableaux dans un bloc de code", () => {
  assert.equal(
    sections("```md\n# ITEM-999 — Exemple\n```\n## ITEM-001 — Réel")[0].id,
    "ITEM-001",
  );
  assert.deepEqual(
    tables(
      "~~~md\n| PBI | Statut |\n| --- | --- |\n| ITEM-999 | Réalisé |\n~~~",
    ),
    [],
  );
});
test("accepte les tables Markdown sans barres extérieures", () => {
  assert.deepEqual(
    tables("PBI | Statut\n--- | ---\nITEM-001 | Ouvert")[0].rows,
    [{ PBI: "ITEM-001", Statut: "Ouvert" }],
  );
});
function parsedItem(metadata) {
  const source = `# EPIC-001 — Domaine
## FEAT-001 — Capacité
### ITEM-001 — Élément
${metadata}`;
  return parseSource(source, "source.md").pbis[0];
}
test("métadonnées : conserve les dépendances sur plusieurs lignes", () => {
  const item = parsedItem(`- **Feature parente :** FEAT-001 (portefeuille
  FEAT-002 et FEAT-003).
- **Dépendances :** ITEM-002,
  ITEM-003,
  ITEM-004.`);
  assert.deepEqual(item.dependencies, ["ITEM-002", "ITEM-003", "ITEM-004"]);
  assert.deepEqual(item.parents, ["FEAT-001"]);
});
test("métadonnées : une preuve citée ne devient pas un prérequis", () => {
  const item = parsedItem(
    "- **Dépendances / priorité / preuves :** ITEM-002 / P1 / [ITEM-999](preuve.md).",
  );
  assert.deepEqual(item.dependencies, ["ITEM-002"]);
});
test("métadonnées : lit l'identifiant explicite même après le parent", () => {
  const item = parsedItem(
    "- **Feature parente / Identifiant :** FEAT-001 / ITEM-009.",
  );
  assert.deepEqual(item.identities, ["ITEM-009"]);
});
test("métadonnées : refuse un Identifiant manquant au lieu de le déduire du titre", () => {
  const model = fixture();
  const item = parsedItem("- **Feature parente :** FEAT-001.");
  model.pbis[0] = { ...item, title: model.pbis[0].title };
  assert.match(
    checkStructure(model).join("\n"),
    /ITEM-001: champ Identifiant absent/,
  );
});
