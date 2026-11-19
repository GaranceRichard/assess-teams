import { ids, tableRows } from "./backlog-markdown.mjs";
import { equalSet, featureIds, percent } from "./backlog-metrics.mjs";

export function checkAggregateViews(model, path, text) {
  const errors = [];
  const registry = new Map(model.registry.map((entry) => [entry.id, entry]));
  const epicRows = tableRows(text, "Epic");
  if (/synthese\.md$/.test(path))
    for (const { id } of model.epics) {
      for (const header of ["Features", "Features raffinées"]) {
        if (
          epicRows.filter(
            (row) => ids(row.Epic)[0] === id && Object.hasOwn(row, header),
          ).length !== 1
        )
          errors.push(`${path}: ${id} ligne ${header} absente ou dupliquée`);
      }
    }
  if (/pre-mep-view\.md$/.test(path))
    for (const { id } of model.features.filter((entry) =>
      entry.path?.includes("/mess/"),
    )) {
      if (
        epicRows.filter((row) =>
          ids(row["Feature / capacité"] || "").includes(id),
        ).length !== 1
      )
        errors.push(`${path}: ${id} capacité absente ou dupliquée`);
    }
  for (const row of epicRows) {
    const epic = ids(row.Epic)[0];
    if (!model.epics.some(({ id }) => id === epic))
      errors.push(`${path}: Epic inconnu ${epic}`);
    const features = model.features.filter(({ parent }) => parent === epic);
    const children = model.pbis.filter(({ parent }) =>
      features.some(({ id }) => id === parent),
    );
    const done = children.filter(
      ({ id }) => registry.get(id)?.status === "Réalisé",
    ).length;
    const expected = {
      Features: features.length,
      PBI: children.length,
      Réalisés: done,
      Avancement: percent(done, children.length),
    };
    if (Object.hasOwn(row, "Feature / capacité")) {
      const feature = ids(row["Feature / capacité"]).find((id) =>
        id.startsWith("FEAT-"),
      );
      const entries = model.pbis.filter(({ parent }) => parent === feature);
      const complete = entries.filter(
        ({ id }) => registry.get(id)?.status === "Réalisé",
      ).length;
      if (
        !features.some(({ id }) => id === feature) ||
        row["Réalisés / PBI"] !== `${complete} / ${entries.length}` ||
        row.Avancement !== percent(complete, entries.length)
      )
        errors.push(`${path}: ${feature} parent ou avancement incohérent`);
    } else if (Object.hasOwn(row, "Features raffinées")) {
      const refined = features
        .filter(({ id }) => children.some(({ parent }) => parent === id))
        .map(({ id }) => id);
      const unrefined = features
        .filter(({ id }) => !refined.includes(id))
        .map(({ id }) => id);
      if (
        !equalSet(featureIds(row["Features raffinées"]), refined) ||
        !equalSet(featureIds(row["Features non raffinées"]), unrefined)
      )
        errors.push(`${path}: ${epic} raffinement incohérent`);
    } else
      for (const [key, value] of Object.entries(expected)) {
        if (Object.hasOwn(row, key) && row[key] !== String(value))
          errors.push(`${path}: ${epic} ${key}=${row[key]}, attendu ${value}`);
      }
  }
  for (const row of tableRows(text, "Périmètre"))
    if (row.Périmètre.startsWith("MESS actif")) {
      const mess = model.registry.filter(({ id }) => id.startsWith("MEP-"));
      const count = (status) =>
        mess.filter((entry) => entry.status === status).length;
      const expected = {
        PBI: mess.length,
        Réalisés: count("Réalisé"),
        Ouverts: count("Ouvert"),
        "En cours": count("En cours"),
        Bloqués: count("Bloqué"),
        Avancement: percent(count("Réalisé"), mess.length),
      };
      for (const [key, value] of Object.entries(expected))
        if (row[key] !== String(value))
          errors.push(`${path}: MESS ${key}=${row[key]}, attendu ${value}`);
    }
  return errors;
}
