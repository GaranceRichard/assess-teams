import test from "node:test";
import assert from "node:assert/strict";
import { checkStructure } from "../backlog-structure.mjs";
import { fixture } from "./backlog-fixtures.mjs";

for (const [name, mutate, expected] of [
  ["doublon PBI", (m) => m.pbis.push(m.pbis[0]), /dupliqué ITEM-001/],
  ["doublon Epic", (m) => m.epics.push(m.epics[0]), /dupliqué EPIC-001/],
  [
    "doublon Feature",
    (m) => m.features.push(m.features[0]),
    /dupliqué FEAT-001/,
  ],
  [
    "doublon registre",
    (m) => m.registry.push(m.registry[0]),
    /dupliqué ITEM-001/,
  ],
  ["parent manquant", (m) => (m.pbis[0].parent = undefined), /parent inconnu/],
  [
    "double parent",
    (m) => m.pbis[0].parents.push("FEAT-002"),
    /un seul parent/,
  ],
  [
    "parent Epic absent",
    (m) => (m.features[0].parent = "EPIC-999"),
    /parent inconnu EPIC-999/,
  ],
  [
    "rattachement divergent",
    (m) => (m.registry[0].parent = "FEAT-002"),
    /source FEAT-001/,
  ],
  [
    "identité divergente",
    (m) => (m.pbis[0].identities = ["ITEM-009"]),
    /Identifiant contradictoire/,
  ],
  [
    "libellé divergent",
    (m) => (m.registry[0].title = "ITEM-001 — Autre"),
    /libellé différent/,
  ],
  ["source manquante", (m) => m.pbis.pop(), /sans source active/],
  ["suivi manquant", (m) => m.registry.pop(), /entrée canonique manquante/],
  ["statut inconnu", (m) => (m.registry[0].status = "Fini"), /statut inconnu/],
  [
    "date prématurée",
    (m) => (m.registry[1].date = "2026-11-19"),
    /incompatible avec Ouvert/,
  ],
  [
    "date absente",
    (m) => (m.registry[0].date = "N/A"),
    /incompatible avec Réalisé/,
  ],
  [
    "date impossible",
    (m) => (m.registry[0].date = "2026-02-30"),
    /incompatible/,
  ],
  [
    "dépendance inconnue",
    (m) => (m.pbis[0].dependencies = ["ITEM-999"]),
    /dépendance inconnue/,
  ],
  [
    "alias archivé actif",
    (m) => (m.pbis[0].dependencies = ["MEP-041"]),
    /inactive MEP-041/,
  ],
  [
    "Feature archivée active",
    (m) => (m.pbis[0].dependencies = ["FEAT-042"]),
    /inactive FEAT-042/,
  ],
  [
    "auto-dépendance",
    (m) => (m.pbis[0].dependencies = ["ITEM-001"]),
    /Cycle.*ITEM-001 -> ITEM-001/,
  ],
  [
    "cycle transitif",
    (m) => (m.pbis[0].dependencies = ["ITEM-002"]),
    /Cycle.*ITEM-002/,
  ],
])
  test(`refuse ${name}`, () => {
    const model = fixture();
    mutate(model);
    assert.match(checkStructure(model).join("\n"), expected);
  });
