import { existsSync } from "node:fs";
import { dirname, resolve, relative } from "node:path";

export function checkStructure(model, root) {
  const errors = [];
  const groups = [model.epics, model.features, model.pbis, model.registry];
  for (const group of groups) {
    const seen = new Set();
    for (const entry of group) {
      if (!entry.id || seen.has(entry.id))
        errors.push(
          `${entry.path}: identifiant absent ou dupliqué ${entry.id}`,
        );
      seen.add(entry.id);
    }
  }
  const entities = new Map(
    [...model.epics, ...model.features, ...model.pbis].map((entry) => [
      entry.id,
      entry,
    ]),
  );
  for (const entry of [...model.features, ...model.pbis]) {
    const prefix = entry.id.startsWith("FEAT-") ? "EPIC-" : "FEAT-";
    if (!entry.parent?.startsWith(prefix) || !entities.has(entry.parent))
      errors.push(`${entry.path}: ${entry.id} parent inconnu ${entry.parent}`);
    if (entry.parents && entry.parents.length !== 1)
      errors.push(`${entry.id}: un seul parent explicite requis`);
    if (entry.identities?.length === 0)
      errors.push(`${entry.id}: champ Identifiant absent`);
    else if (
      entry.identities &&
      (entry.identities.length !== 1 || entry.identities[0] !== entry.id)
    )
      errors.push(`${entry.id}: champ Identifiant contradictoire`);
  }
  for (const pbi of model.pbis) {
    const row = model.registry.find(({ id }) => id === pbi.id);
    if (row && row.title.replace(/^.*? — /, "") !== pbi.title)
      errors.push(`${row.path}: ${pbi.id} libellé différent de la source`);
    if (!row) errors.push(`${pbi.id}: entrée canonique manquante`);
    else if (row.parent !== pbi.parent)
      errors.push(
        `${row.path}: ${pbi.id} parent ${row.parent}, source ${pbi.parent}`,
      );
  }
  for (const row of model.registry) {
    if (!model.pbis.some(({ id }) => id === row.id))
      errors.push(
        `${row.path}: ${row.id} sans source active (archive ou jalon exclus)`,
      );
    if (!["Ouvert", "En cours", "Bloqué", "Réalisé"].includes(row.status))
      errors.push(`${row.id}: statut inconnu ${row.status}`);
    const validDate =
      /^\d{4}-\d{2}-\d{2}$/.test(row.date) &&
      !Number.isNaN(Date.parse(row.date)) &&
      new Date(row.date).toISOString().slice(0, 10) === row.date;
    if (row.status === "Réalisé" ? !validDate : row.date !== "N/A")
      errors.push(
        `${row.id}: date ${row.date} incompatible avec ${row.status}`,
      );
  }
  const visiting = new Set(),
    visited = new Set();
  function visit(id, chain = []) {
    if (visiting.has(id)) {
      errors.push(`Cycle de dépendances: ${[...chain, id].join(" -> ")}`);
      return;
    }
    if (visited.has(id)) return;
    visiting.add(id);
    for (const dependency of entities.get(id)?.dependencies || []) {
      if (entities.has(dependency)) visit(dependency, [...chain, id]);
      else if (
        !model.historical.has(dependency) ||
        /^(FEAT-|MEP-041$|MEP-035$)/.test(dependency)
      )
        errors.push(`${id}: dépendance inconnue ou inactive ${dependency}`);
    }
    visiting.delete(id);
    visited.add(id);
  }
  for (const id of entities.keys()) visit(id);
  if (root)
    for (const [path, text] of model.documents) {
      for (const match of text.matchAll(/!?\[[^\]]*\]\(([^)]+)\)/g)) {
        const target = match[1].replace(/^<|>$/g, "").split("#")[0];
        if (!target || /^(?:[a-z]+:|\/\/)/i.test(target)) continue;
        let decoded;
        try {
          decoded = decodeURIComponent(target);
        } catch {
          errors.push(`${path}: lien invalide ${target}`);
          continue;
        }
        const absolute = resolve(root, dirname(path), decoded);
        if (relative(root, absolute).startsWith("..") || !existsSync(absolute))
          errors.push(`${path}: référence absente ${target}`);
      }
    }
  return errors;
}
