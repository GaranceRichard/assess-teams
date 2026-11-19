import { fileURLToPath } from "node:url";
import { loadBacklog } from "../backlog-model.mjs";
export const root = fileURLToPath(new URL("../../..", import.meta.url));
export function fixture() {
  return {
    epics: [
      { id: "EPIC-001", title: "Domaine", dependencies: [], path: "source.md" },
    ],
    features: [
      {
        id: "FEAT-001",
        title: "Capacité",
        parent: "EPIC-001",
        dependencies: [],
        path: "source.md",
      },
      {
        id: "FEAT-002",
        title: "À raffiner",
        parent: "EPIC-001",
        dependencies: [],
        path: "source.md",
      },
    ],
    pbis: [
      {
        id: "ITEM-001",
        title: "Premier",
        parent: "FEAT-001",
        parents: ["FEAT-001"],
        identities: ["ITEM-001"],
        dependencies: [],
        path: "source.md",
      },
      {
        id: "ITEM-002",
        title: "Second",
        parent: "FEAT-001",
        parents: ["FEAT-001"],
        identities: ["ITEM-002"],
        dependencies: ["ITEM-001"],
        path: "source.md",
      },
    ],
    registry: [
      {
        id: "ITEM-001",
        title: "ITEM-001 — Premier",
        parent: "FEAT-001",
        status: "Réalisé",
        date: "2026-11-19",
        path: "registry.md",
      },
      {
        id: "ITEM-002",
        title: "ITEM-002 — Second",
        parent: "FEAT-001",
        status: "Ouvert",
        date: "N/A",
        path: "registry.md",
      },
    ],
    historical: new Set(["OLD-001", "MEP-041", "FEAT-042"]),
    documents: new Map(),
  };
}
export function current() {
  return loadBacklog(root);
}
