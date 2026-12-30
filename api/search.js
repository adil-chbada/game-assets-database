import fs from "node:fs";
import path from "node:path";

const RAW = "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/model_library/";
let CACHE = null;
function loadData() {
  if (!CACHE) {
    const dir = path.join(process.cwd(), "api", "_data");
    const tags = JSON.parse(fs.readFileSync(path.join(dir, "tags.json"), "utf8"));
    const qual = JSON.parse(fs.readFileSync(path.join(dir, "quality_scores.json"), "utf8"));
    CACHE = { models: Object.values(tags.models), scores: qual.scores || {} };
  }
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  res.setHeader("Cache-Control", "s-maxage=300, stale-while-revalidate=600");
  const { q = "", style = "", kind = "", era = "", tag = "", min_score = "0", max_vram = "999", limit = "30" } = req.query || {};
  const { models, scores } = loadData();
  const ql = String(q).toLowerCase().trim();
  const tl = String(tag).toLowerCase().trim();
  const minS = Number(min_score) || 0;
  const maxV = Number(max_vram) || 999;
  const lim = Math.min(200, Math.max(1, Number(limit) || 30));

  const hits = models
    .filter((m) => {
      if (style && m.style !== style) return false;
      if (kind && m.kind !== kind) return false;
      if (era && m.era !== era) return false;
      if (tl && !(m.tags || []).includes(tl)) return false;
      if (Number(m.vram_mb || 0) > maxV) return false;
      const sc = scores[m.id]?.score ?? 85;
      if (sc < minS) return false;
      if (ql) {
        const hay = `${m.id} ${m.name_en} ${m.name_ar} ${(m.tags || []).join(" ")} ${(m.clips || []).join(" ")}`.toLowerCase();
        if (!hay.includes(ql)) return false;
      }
      return true;
    })
    .slice(0, lim)
    .map((m) => ({
      ...m,
      quality: scores[m.id] || null,
      glb_url: m.kind === "kits" || m.kind === "places" ? null : `${RAW}${m.path}/${m.id}.glb`,
      thumb_url: `https://game-assets-database.vercel.app/ui/thumbs/${m.id}.webp`,
    }));

  res.status(200).json({ version: "2.0.0", total: hits.length, models: hits });
}
