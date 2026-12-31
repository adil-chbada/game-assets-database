import fs from "node:fs";
import path from "node:path";

let CACHE = null;
function loadData() {
  if (!CACHE) {
    const dir = path.join(process.cwd(), "api", "_data");
    CACHE = {
      cfg: JSON.parse(fs.readFileSync(path.join(dir, "kawakib.config.json"), "utf8")),
      vis: JSON.parse(fs.readFileSync(path.join(dir, "visual_index.json"), "utf8")),
      models: JSON.parse(fs.readFileSync(path.join(dir, "tags.json"), "utf8")).models,
    };
  }
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
  const { id = "", limit = "8" } = req.query || {};
  const { cfg, vis, models } = loadData();
  const qv = vis.vectors?.[id];
  if (!qv) return res.status(404).json({ error: "Unknown model id", example: "/api/similar?id=medieval_knight" });
  const lim = Math.min(30, Math.max(1, Number(limit) || 8));
  const scored = [];
  for (const [mid, v] of Object.entries(vis.vectors)) {
    if (mid === id) continue;
    let dot = 0;
    for (let i = 0; i < qv.length; i++) dot += qv[i] * v[i];
    scored.push([dot, mid]);
  }
  scored.sort((a, b) => b[0] - a[0]);
  const matches = scored.slice(0, lim).map(([sim, mid]) => ({
    id: mid,
    similarity: Number(sim.toFixed(3)),
    ...(models[mid] || {}),
    thumb_url: `${cfg.site_url}/ui/thumbs/${mid}.webp`,
  }));
  res.status(200).json({ version: cfg.version, source: id, matches });
}
