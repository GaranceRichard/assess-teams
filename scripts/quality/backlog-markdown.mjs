import { readFileSync, readdirSync } from "node:fs";
import { join, posix } from "node:path";

export const idPattern = /\b[A-Z]+-\d{3}[A-Z]?\b/g;
export const ids = (text) => [...new Set(text.match(idPattern) || [])];
export const plain = (text) =>
  text
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/[*`]/g, "")
    .trim();
export const read = (root, path) =>
  readFileSync(join(root, path), "utf8")
    .replace(/^\uFEFF/, "")
    .replaceAll("\r\n", "\n");
export function markdownFiles(root, folder) {
  return readdirSync(join(root, folder), { withFileTypes: true }).flatMap(
    (entry) => {
      const path = posix.join(folder, entry.name);
      return entry.isDirectory()
        ? markdownFiles(root, path)
        : entry.name.endsWith(".md")
          ? [path]
          : [];
    },
  );
}
export function withoutCode(text) {
  let fence;
  return text
    .split("\n")
    .map((line) => {
      const marker = line.match(/^\s*(`{3,}|~{3,})/);
      if (
        marker &&
        (!fence ||
          (marker[1][0] === fence[0] && marker[1].length >= fence.length))
      ) {
        fence = fence ? undefined : marker[1];
        return "";
      }
      return fence ? "" : line;
    })
    .join("\n");
}
export function sections(text) {
  text = withoutCode(text);
  const headings = [
    ...text.matchAll(/^#{1,6}\s+([A-Z]+-\d{3}[A-Z]?)\s+[—–-]\s+(.+)$/gm),
  ];
  return headings.map((match, index) => ({
    id: match[1],
    title: match[2],
    body: text.slice(
      match.index + match[0].length,
      headings[index + 1]?.index ?? text.length,
    ),
  }));
}
export function fields(body) {
  const result = [];
  let current;
  for (const line of body.split("\n")) {
    const match = line.match(/^-\s+\*\*([^*]+?)\s*:\*\*\s*(.*)$/);
    if (match) {
      current = { label: plain(match[1]), value: match[2] };
      result.push(current);
    } else if (!line.trim() || /^(?:#{1,6}\s|[-*]\s)/.test(line)) {
      current = undefined;
    } else if (current) {
      current.value += " " + line.trim();
    }
  }
  return result.map(({ label, value }) => ({ label, value: plain(value) }));
}
export function fieldValue({ label, value }, role) {
  const roles = label.split("/").map((part) => part.trim());
  const index = roles.findIndex((part) => role.test(part));
  if (index < 0) return undefined;
  if (roles.length === 1) return value;
  const values = value.split(/\s+\/\s+/);
  return values.length === 1 ? value : (values[index] ?? "");
}
export function tables(text) {
  const result = [];
  let current;
  const lines = withoutCode(text).split("\n");
  const cellsFor = (line) =>
    line
      .trim()
      .replace(/^\||\|$/g, "")
      .split(/(?<!\\)\|/)
      .map(plain);
  const separator = (line) =>
    line?.includes("|") &&
    cellsFor(line).every((cell) => /^:?-+:?$/.test(cell));
  for (let index = 0; index < lines.length; index++) {
    const line = lines[index];
    if (!line.includes("|")) {
      current = undefined;
      continue;
    }
    if (separator(line)) continue;
    const cells = cellsFor(line);
    if (!current) {
      if (!separator(lines[index + 1])) continue;
      current = { headers: cells, rows: [] };
      result.push(current);
    } else {
      current.rows.push(
        Object.fromEntries(
          current.headers.map((header, i) => [header, cells[i] ?? ""]),
        ),
      );
    }
  }
  return result;
}
export function tableRows(text, header) {
  return tables(text)
    .filter(({ headers }) => headers.includes(header))
    .flatMap(({ rows }) => rows);
}
