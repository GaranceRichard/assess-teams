import test from "node:test";
import assert from "node:assert/strict";
import { checkViews } from "../backlog-views.mjs";
import { fixture, current } from "./backlog-fixtures.mjs";

function view(text, path = "README.md") {
  const model = fixture();
  model.documents.set(path, text);
  return model;
}
test("README sans registre ni indicateur et réalisation documentaire acceptés", () => {
  const model = view(
    "Produit documenté ; aucune modification technique publique.",
  );
  assert.deepEqual(checkViews(model), []);
});
test("vue valide avec colonnes réordonnées et date explicite", () => {
  assert.deepEqual(
    checkViews(
      view(
        "| Date de réalisation | PBI | Statut |\n| --- | --- | --- |\n| N/A | ITEM-002 — Second | Ouvert |",
      ),
    ),
    [],
  );
});
for (const [name, text, expected] of [
  [
    "statut contradictoire",
    "| PBI | Statut |\n| --- | --- |\n| ITEM-002 | Réalisé |",
    /ITEM-002 statut Réalisé, canonique Ouvert/,
  ],
  [
    "date contradictoire",
    "| PBI | Statut / date |\n| --- | --- |\n| ITEM-002 | Ouvert — 2026-11-19 |",
    /ITEM-002 date 2026-11-19, canonique N\/A/,
  ],
  [
    "date manquante",
    "| PBI | Statut / date |\n| --- | --- |\n| ITEM-002 | Ouvert |",
    /date undefined/,
  ],
  [
    "historique présenté actif",
    "| PBI | Statut |\n| --- | --- |\n| OLD-001 | Réalisé |",
    /OLD-001 sans PBI actif/,
  ],
  [
    "doublon de vue",
    "| PBI | Statut |\n| --- | --- |\n| ITEM-002 | Ouvert |\n| ITEM-002 | Ouvert |",
    /ITEM-002 dupliqué/,
  ],
  [
    "indicateur README faux",
    "| Indicateur | Valeur |\n| --- | --- |\n| Nombre total de PBIs | 3 |",
    /attendu 2/,
  ],
  [
    "dépendance divergente",
    "| PBI | Statut | Prérequis PBI |\n| --- | --- | --- |\n| ITEM-002 | Ouvert | aucune |",
    /dépendances différentes/,
  ],
  [
    "agrégat Epic faux",
    "| Epic | PBI | Réalisés | Avancement |\n| --- | --- | --- | --- |\n| EPIC-001 | 3 | 2 | 100 % |",
    /EPIC-001 PBI=3, attendu 2/,
  ],
  [
    "raffinement faux",
    "| Epic | Features raffinées | Features non raffinées |\n| --- | --- | --- |\n| EPIC-001 | FEAT-001, FEAT-002 | aucune |",
    /raffinement incohérent/,
  ],
])
  test(`refuse ${name}`, () =>
    assert.match(checkViews(view(text)).join("\n"), expected));

test("vues et agrégats réels concordent, archives et GO exclus", () =>
  assert.deepEqual(checkViews(current()), []));
for (const [name, mutate, expected] of [
  [
    "compteur global",
    (m) =>
      m.documents.set(
        "docs/backlog/synthese.md",
        m.documents
          .get("docs/backlog/synthese.md")
          .replace(/(\| PBIs réalisés \|) \d+/, "$1 999"),
      ),
    /PBIs réalisés=999/,
  ],
  [
    "table globale supprimée",
    (m) => m.documents.set("docs/backlog/synthese.md", "# Synthèse"),
    /indicateur absent/,
  ],
  [
    "capacité MESS omise",
    (m) => m.documents.set("docs/backlog/tracking/pre-mep-view.md", "# Vue"),
    /capacité absente/,
  ],
  [
    "PBI MESS omis",
    (m) => m.documents.set("docs/backlog/tracking/pre-mep-view.md", "# Vue"),
    /absent de la vue/,
  ],
  [
    "avancement capacité",
    (m) =>
      m.documents.set(
        "docs/backlog/tracking/pre-mep-view.md",
        m.documents
          .get("docs/backlog/tracking/pre-mep-view.md")
          .replace("5 / 5", "4 / 5"),
      ),
    /FEAT-049 parent ou avancement/,
  ],
])
  test(`refuse ${name} dans les documents réels`, () => {
    const model = current();
    mutate(model);
    assert.match(checkViews(model).join("\n"), expected);
  });
test("refuse une date canonique explicite erronée sans date dans la prose", () => {
  const model = view(
    "| PBI | Statut | Date de réalisation | Preuve |\n| --- | --- | --- | --- |\n| ITEM-001 | Réalisé | 2026-11-18 | Qualification passée | ",
  );
  assert.match(
    checkViews(model).join("\n"),
    /ITEM-001 date 2026-11-18, canonique 2026-11-19/,
  );
});
test("refuse une Epic inconnue même avec des indicateurs nuls", () => {
  const model = view(
    "| Epic | PBI | Réalisés | Avancement |\n| --- | --- | --- | --- |\n| EPIC-999 | 0 | 0 | N/A |",
  );
  assert.match(checkViews(model).join("\n"), /Epic inconnu EPIC-999/);
});
test("refuse la suppression de la colonne des dates en synthèse", () => {
  const model = current();
  model.documents.set(
    "docs/backlog/synthese.md",
    model.documents
      .get("docs/backlog/synthese.md")
      .replace("| Date de réalisation ", ""),
  );
  assert.match(
    checkViews(model).join("\n"),
    /colonne Date de réalisation manquante/,
  );
});
