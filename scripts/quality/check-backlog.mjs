import { fileURLToPath } from "node:url";
import { resolve } from "node:path";
import { loadBacklog } from "./backlog-model.mjs";
import { checkStructure } from "./backlog-structure.mjs";
import { checkViews, metrics } from "./backlog-views.mjs";

export function checkBacklog(root) {
  const model = loadBacklog(root);
  return {
    model,
    errors: [...checkStructure(model, root), ...checkViews(model)],
  };
}
if (
  process.argv[1] &&
  resolve(process.argv[1]) === fileURLToPath(import.meta.url)
) {
  try {
    const root = resolve(
      process.argv[2] || fileURLToPath(new URL("../..", import.meta.url)),
    );
    const { model, errors } = checkBacklog(root);
    for (const error of errors) console.error(`[FAIL backlog] ${error}`);
    const values = metrics(model);
    if (!errors.length)
      console.log(
        `[PASS backlog] ${model.pbis.length} PBI actifs, ${values["PBIs réalisés"]} réalisés ; parents, dépendances, vues et références cohérents.`,
      );
    console.log(
      "[REVUE backlog] Critères/refus, code, résultats, publication et annonces README exigent une revue sémantique explicite ; aucun statut déduit du code.",
    );
    process.exitCode = errors.length ? 1 : 0;
  } catch (error) {
    console.error(`[FAIL backlog] ${error.message}`);
    process.exitCode = 1;
  }
}
