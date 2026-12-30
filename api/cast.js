import fs from "node:fs";
import path from "node:path";

const RAW = "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/model_library/";
let CACHE = null;
function loadModels() {
  if (!CACHE) {
    const tags = JSON.parse(fs.readFileSync(path.join(process.cwd(), "api", "_data", "tags.json"), "utf8"));
    CACHE = Object.values(tags.models);
  }
  return CACHE;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  const prompt = String(req.query?.prompt || "").trim();
  if (!prompt) return res.status(400).json({ error: "Provide ?prompt=..." });
  const low = prompt.toLowerCase();
  const budgetMatch = low.match(/under\s+(\d+(?:\.\d+)?)\s*mb/);
  const budget = Number(req.query?.budget) || (budgetMatch ? Number(budgetMatch[1]) : 25);
  const style = low.includes("anime") ? "anime" : /cartoon|cozy|farm|stylized/.test(low) ? "cartoon" : "realistic";
  const era = /cyber|scifi|sci-fi|future|neon|space/.test(low) ? "future" : /medieval|moroccan|medina|riad|souk|castle|dungeon|past/.test(low) ? "past" : "present";

  const models = loadModels();
  const used = new Set();
  let vram = 0;
  const pick = (kind, kw, maxN) => {
    const out = [];
    const cand = models
      .filter((m) => m.kind === kind && !used.has(m.id))
      .map((m) => {
        let s = (m.style === style ? 8 : 0) + (m.era === era ? 5 : 0);
        const hay = `${m.id} ${(m.tags || []).join(" ")}`.toLowerCase();
        for (const k of kw) if (hay.includes(k)) s += 6;
        if ((m.clips || []).length) s += 2;
        return { m, s };
      })
      .sort((a, b) => b.s - a.s || (a.m.vram_mb || 0) - (b.m.vram_mb || 0));
    for (const { m } of cand) {
      if (out.length >= maxN) break;
      if (vram + (m.vram_mb || 0) <= budget) {
        used.add(m.id);
        vram += m.vram_mb || 0;
        out.push({ id: m.id, name_en: m.name_en, vram_mb: m.vram_mb, glb_url: m.kind === "kits" || m.kind === "places" ? null : `${RAW}${m.path}/${m.id}.glb` });
      }
    }
    return out;
  };

  const kw = low.split(/[^a-z0-9]+/).filter((w) => w.length >= 3);
  const cast = {
    hero: pick("people", ["hero", ...kw], 1),
    enemies: pick("creatures", ["enemy", "zombie", "monster", ...kw], 2),
    boss: pick("creatures", ["boss", ...kw], 1),
    vehicles: pick("vehicles", ["drivable", ...kw], 1),
    props: pick("props", kw, 3),
    places: pick("places", kw, 1),
  };
  res.status(200).json({
    version: "2.0.0",
    prompt,
    parsed: { style, era, vram_budget_mb: budget },
    total_vram_mb: Number(vram.toFixed(2)),
    within_budget: vram <= budget,
    cast,
  });
}
