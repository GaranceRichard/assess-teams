import { tableRows } from "./backlog-markdown.mjs";
import { metrics } from "./backlog-metrics.mjs";
import { checkStatusViews } from "./backlog-status-views.mjs";
import { checkAggregateViews } from "./backlog-aggregate-views.mjs";
export { metrics } from "./backlog-metrics.mjs";

export function checkViews(model) {
  const errors = [],
    allMetrics = metrics(model);
  for (const [path, text] of model.documents) {
    if (!/synthese\.md$|pre-mep-view\.md$|^README\.md$/.test(path)) continue;
    const indicators = tableRows(text, "Indicateur");
    if (/synthese\.md$/.test(path))
      for (const key of Object.keys(allMetrics)) {
        if (indicators.filter((row) => row.Indicateur === key).length !== 1)
          errors.push(`${path}: indicateur absent ou dupliqué ${key}`);
      }
    for (const row of indicators) {
      if (
        Object.hasOwn(allMetrics, row.Indicateur) &&
        row.Valeur !== String(allMetrics[row.Indicateur])
      )
        errors.push(
          `${path}: ${row.Indicateur}=${row.Valeur}, attendu ${allMetrics[row.Indicateur]}`,
        );
    }
    errors.push(
      ...checkStatusViews(model, path, text),
      ...checkAggregateViews(model, path, text),
    );
  }
  return errors;
}
