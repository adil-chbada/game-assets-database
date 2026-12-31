import fs from "node:fs";
import path from "node:path";

let CACHE = null;
function loadData() {
  if (!CACHE) CACHE = JSON.parse(fs.readFileSync(path.join(process.cwd(), "api", "_data", "materials_index.json"), "utf8"));
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
  const q = String(req.query?.q || "").toLowerCase().trim();
  const db = loadData();
  const hits = db.materials.filter((m) => !q || `${m.id} ${m.name}`.toLowerCase().includes(q));
  res.status(200).json({ version: db.version, total: hits.length, materials: hits });
}
