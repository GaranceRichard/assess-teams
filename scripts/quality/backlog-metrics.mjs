import { ids } from "./backlog-markdown.mjs";

export function metrics(model, registry = model.registry) {
  const statuses = (status) =>
    registry.filter((entry) => entry.status === status).length;
  const refined = new Set(model.pbis.map(({ parent }) => parent)).size;
  const done = statuses("Réalisé"),
    count = registry.length;
  return {
    "Nombre d’Epics": model.epics.length,
    "Nombre de Features": model.features.length,
    "Features raffinées": refined,
    "Features non raffinées": model.features.length - refined,
    "Nombre total de PBIs": count,
    "PBIs ouverts": statuses("Ouvert"),
    "PBIs en cours": statuses("En cours"),
    "PBIs bloqués": statuses("Bloqué"),
    "PBIs non réalisés": count - done,
    "PBIs réalisés": done,
    "Avancement global": count
      ? `${Math.round((done / count) * 100)} %`
      : "N/A",
  };
}
export const percent = (done, count) =>
  count ? `${Math.round((done / count) * 100)} %` : "N/A";
export const equalSet = (a, b) =>
  a.length === b.length && a.every((item) => b.includes(item));
export function featureIds(text) {
  const expanded = text.replace(
    /FEAT-(\d{3})`?\s+à\s+`?FEAT-(\d{3})/g,
    (_, start, end) => {
      const from = Number(start),
        to = Number(end);
      if (to < from || to - from > 200) return "intervalle invalide";
      return Array.from(
        { length: to - from + 1 },
        (_, i) => `FEAT-${String(from + i).padStart(3, "0")}`,
      ).join(" ");
    },
  );
  return ids(expanded).filter((id) => id.startsWith("FEAT-"));
}
