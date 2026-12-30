import fs from "node:fs";
import path from "node:path";

let CACHE = null;
function loadData() {
  if (!CACHE) {
    const dir = path.join(process.cwd(), "api", "_data");
    CACHE = {
      lineage: JSON.parse(fs.readFileSync(path.join(dir, "lineage.json"), "utf8")),
      models: JSON.parse(fs.readFileSync(path.join(dir, "tags.json"), "utf8")).models,
    };
  }
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
  const { id = "", to_style = "", to_era = "" } = req.query || {};
  const { lineage, models } = loadData();
  if (!id || !lineage.nodes[id]) {
    return res.status(404).json({ error: "Unknown model id", example: "/api/lineage?id=medieval_knight&to_style=anime" });
  }
  const node = lineage.nodes[id];
  const twins = new Set([...(node.same_line || [])]);
  for (const c of node.concepts || []) {
    for (const m of lineage.concepts[c]?.members || []) twins.add(m);
  }
  twins.delete(id);
  const swap_matches = [...twins]
    .map((x) => models[x])
    .filter((m) => m && (!to_style || m.style === to_style) && (!to_era || m.era === to_era))
    .slice(0, 12);

  res.status(200).json({ version: "2.0.0", id, node, line: lineage.lines[node.line] || null, swap_matches });
}
