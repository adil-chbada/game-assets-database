import fs from "node:fs";
import path from "node:path";

let CACHE = null;
function loadPieces() {
  if (!CACHE) {
    CACHE = Object.entries(JSON.parse(fs.readFileSync(path.join(process.cwd(), "api", "_data", "piece_tags.json"), "utf8")).pieces);
  }
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
  const { q = "", kit = "", tag = "", style = "", limit = "50" } = req.query || {};
  const ql = String(q).toLowerCase().trim();
  const kl = String(kit).toLowerCase().trim();
  const tl = String(tag).toLowerCase().trim();
  const lim = Math.min(200, Math.max(1, Number(limit) || 50));

  const hits = [];
  for (const [spec, p] of loadPieces()) {
    if (kl && p.kit !== kl) continue;
    if (style && p.style !== style) continue;
    if (tl && !(p.tags || []).includes(tl)) continue;
    if (ql && !`${spec} ${(p.tags || []).join(" ")}`.toLowerCase().includes(ql)) continue;
    hits.push({ id: spec, ...p });
    if (hits.length >= lim) break;
  }
  res.status(200).json({ version: "2.0.0", total: hits.length, pieces: hits });
}
