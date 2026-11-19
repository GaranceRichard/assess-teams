import {
  fields,
  fieldValue,
  ids,
  markdownFiles,
  read,
  sections,
  tableRows,
} from "./backlog-markdown.mjs";

export function parseSource(text, path) {
  const epics = [],
    features = [],
    pbis = [];
  const parts = sections(text);
  const preamble = text
    .split(/^#{1,6}\s/m)
    .slice(0, 2)
    .join(" ");
  let epic = ids(preamble).find((id) => id.startsWith("EPIC-"));
  for (const part of parts) {
    const entry = { ...part, path, dependencies: [] };
    const reference = [...part.body.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)].some(
      ([, label, target]) =>
        ids(label).includes(part.id) ||
        target.includes(`#${part.id.toLowerCase()}--`),
    );
    const data = fields(part.body);
    entry.dependencies = ids(
      data
        .map((field) => fieldValue(field, /^Dépendances/))
        .filter((value) => value !== undefined)
        .join(" "),
    );
    if (part.id.startsWith("EPIC-")) {
      epic = part.id;
      if (!reference) epics.push(entry);
    } else if (part.id.startsWith("FEAT-")) {
      if (!reference) features.push({ ...entry, parent: epic });
    } else {
      const parentValues = data
        .map((field) => fieldValue(field, /Feature parente/))
        .filter((value) => value !== undefined);
      entry.parents = ids(
        parentValues.map((value) => value.split("(")[0]).join(" "),
      ).filter((id) => id.startsWith("FEAT-"));
      const identity = data.find(
        (field) => fieldValue(field, /^Identifiant/) !== undefined,
      );
      entry.identities = identity
        ? ids(fieldValue(identity, /^Identifiant/)).filter(
            (id) => !id.startsWith("FEAT-") && !id.startsWith("EPIC-"),
          )
        : [];
      pbis.push({ ...entry, parent: entry.parents[0] });
    }
  }
  return { epics, features, pbis };
}

export function loadBacklog(root) {
  const documents = new Map();
  const get = (path) => {
    if (!documents.has(path)) documents.set(path, read(root, path));
    return documents.get(path);
  };
  const sources = markdownFiles(root, "docs/backlog/source");
  const active = sources.filter(
    (path) => !/\/(07[0-7]-|mep-041-historique)/.test(path),
  );
  const epics = [],
    features = [],
    pbis = [];
  for (const path of active) {
    const parsed = parseSource(get(path), path);
    epics.push(...parsed.epics);
    features.push(...parsed.features);
    pbis.push(...parsed.pbis);
  }
  const registryPaths = [
    "pbis.md",
    "mess-e01.md",
    "mess-e02.md",
    "mess-e03.md",
    "mess-e04.md",
  ].map((name) => `docs/backlog/tracking/${name}`);
  const registry = registryPaths.flatMap((path) =>
    tableRows(get(path), "Statut").map((row) => {
      const identity = row.PBI ?? row["PBI et source"] ?? "";
      return {
        id: ids(identity)[0],
        title: identity,
        parent: ids(row["Feature parente"] || "")[0],
        status: row.Statut,
        date: row["Date de réalisation"],
        path,
      };
    }),
  );
  const historical = new Set(
    sources
      .filter((path) => !active.includes(path))
      .flatMap((path) => sections(get(path)).map(({ id }) => id)),
  );
  for (const name of [
    "mess-historique.md",
    "mess-doublons-historique.md",
    "mess-jalon.md",
  ]) {
    const path = `docs/backlog/tracking/${name}`;
    for (const { id } of sections(get(path)))
      if (!pbis.some((pbi) => pbi.id === id)) historical.add(id);
  }
  for (const path of markdownFiles(root, "docs/backlog")) get(path);
  for (const path of [
    "docs/backlog/synthese.md",
    "docs/backlog/tracking/pre-mep-view.md",
    "README.md",
    "docs/backlog/README.md",
    "docs/backlog/planning/pre-mep.md",
    "docs/backlog/planning/mess-dependances.md",
  ])
    get(path);
  return { epics, features, pbis, registry, historical, documents };
}
