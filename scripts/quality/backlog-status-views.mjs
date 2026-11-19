import { ids, tables } from "./backlog-markdown.mjs";
import { equalSet } from "./backlog-metrics.mjs";

export function checkStatusViews(model, path, text) {
  const errors = [];
  const registry = new Map(model.registry.map((entry) => [entry.id, entry]));
  const source = new Map(model.pbis.map((entry) => [entry.id, entry]));
  const seen = new Set();
  const pbiRows = tables(text)
    .filter(
      ({ headers }) =>
        headers.includes("PBI") || headers.includes("PBI et source"),
    )
    .filter(
      ({ headers }) =>
        headers.includes("Statut") || headers.includes("Statut / date"),
    );
  if (
    /synthese\.md$/.test(path) &&
    pbiRows.some(({ headers }) => !headers.includes("Date de réalisation"))
  )
    errors.push(`${path}: colonne Date de réalisation manquante`);
  for (const { rows } of pbiRows)
    for (const row of rows) {
      const id = ids(row.PBI ?? row["PBI et source"])[0],
        canonical = registry.get(id);
      if (seen.has(id)) errors.push(`${path}: ${id} dupliqué dans la vue`);
      seen.add(id);
      if (!canonical) {
        errors.push(`${path}: ${id} sans PBI actif (historique ou inconnu)`);
        continue;
      }
      const state = row.Statut ?? row["Statut / date"].split(/\s+[—–]\s+/)[0];
      if (state !== canonical.status)
        errors.push(
          `${path}: ${id} statut ${state}, canonique ${canonical.status}`,
        );
      const date =
        row["Statut / date"]?.split(/\s+[—–]\s+/)[1]?.split(" ;")[0] ??
        row["Date de réalisation"];
      if (
        (Object.hasOwn(row, "Statut / date") ||
          Object.hasOwn(row, "Date de réalisation")) &&
        date !== canonical.date
      )
        errors.push(`${path}: ${id} date ${date}, canonique ${canonical.date}`);
      if (
        Object.hasOwn(row, "Prérequis PBI") &&
        !equalSet(ids(row["Prérequis PBI"]), source.get(id)?.dependencies || [])
      )
        errors.push(`${path}: ${id} dépendances différentes de la source`);
    }
  if (/synthese\.md$|pre-mep-view\.md$/.test(path)) {
    const expected = model.registry.filter(({ id }) =>
      /pre-mep-view/.test(path)
        ? id.startsWith("MEP-")
        : !id.startsWith("MEP-"),
    );
    for (const { id } of expected)
      if (!seen.has(id)) errors.push(`${path}: ${id} absent de la vue`);
  }
  return errors;
}
