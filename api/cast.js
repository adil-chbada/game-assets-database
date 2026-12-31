import fs from "node:fs";
import path from "node:path";

let CACHE = null;
function loadData() {
  if (!CACHE) {
    const dir = path.join(process.cwd(), "api", "_data");
    CACHE = {
      cfg: JSON.parse(fs.readFileSync(path.join(dir, "kawakib.config.json"), "utf8")),
      rules: JSON.parse(fs.readFileSync(path.join(dir, "cast_rules.json"), "utf8")),
      models: Object.values(JSON.parse(fs.readFileSync(path.join(dir, "tags.json"), "utf8")).models),
    };
  }
  return CACHE;
}

function matchKey(low, dict, fallback) {
  let best = fallback, bestScore = 0;
  for (const [k, words] of Object.entries(dict)) {
    const sc = words.reduce((a, w) => a + (low.includes(w) ? 1 : 0), 0);
    if (sc > bestScore) { bestScore = sc; best = k; }
  }
  return best;
}

export default function handler(req, res) {
  res.setHeader("Access-Control-Allow-Origin", "*");
  const prompt = String(req.query?.prompt || "").trim();
  if (!prompt) return res.status(400).json({ error: "Provide ?prompt=..." });
  const { cfg, rules, models } = loadData();
  const low = prompt.toLowerCase();
  const budgetMatch = low.match(/under\s+(\d+(?:\.\d+)?)\s*mb/);
  const budget = Number(req.query?.budget) || (budgetMatch ? Number(budgetMatch[1]) : 25);

  const style = matchKey(low, rules.styles, "realistic");
  const era = matchKey(low, rules.eras, "present");
  const genre = matchKey(low, rules.genres, "rpg");
  const view = rules.recommended_view[genre] || "third";
  const kw = low.split(/[^a-z0-9]+/).filter((w) => w.length >= 3);

  const used = new Set();
  let vram = 0;
  const pick = (kind, extraKw, maxN) => {
    const out = [];
    const cand = models
      .filter((m) => m.kind === kind && !used.has(m.id))
      .map((m) => {
        let s = (m.style === style ? 10 : 0) + (m.era === era ? 6 : m.era === "any" ? 2 : 0);
        const hay = `${m.id} ${m.name_en} ${(m.tags || []).join(" ")}`.toLowerCase();
        if (hay.includes(genre)) s += 5;
        for (const k of [...extraKw, ...kw]) if (hay.includes(k)) s += 6;
        if ((m.clips || []).length) s += 2;
        return { m, s };
      })
      .sort((a, b) => b.s - a.s || (a.m.vram_mb || 0) - (b.m.vram_mb || 0));
    for (const { m } of cand) {
      if (out.length >= maxN) break;
      if (vram + (m.vram_mb || 0) <= budget) {
        used.add(m.id);
        vram += m.vram_mb || 0;
        out.push({
          id: m.id, name_en: m.name_en, vram_mb: m.vram_mb,
          glb_url: m.kind === "kits" || m.kind === "places" ? null : `${cfg.cdn_base}${m.path}/${m.id}.glb`,
          thumb_url: `${cfg.site_url}/ui/thumbs/${m.id}.webp`,
        });
      }
    }
    return out;
  };

  const q = rules.role_quotas;
  const cast = {
    hero: pick("people", ["hero"], q.hero),
    npcs: pick("people", ["npc", "civilian", "merchant"], q.npcs),
    enemies: pick("creatures", ["enemy", "zombie", "monster"], q.enemies),
    boss: pick("creatures", ["boss"], q.boss),
    weapons: pick("props", ["weapon", "firearm", "melee", "rifle", "sword"], q.weapons),
    vehicles: pick("vehicles", ["drivable", "vehicle"], q.vehicles),
    buildings: pick("buildings", [genre], q.buildings),
    props: pick("props", [genre], q.props),
    places: pick("places", [genre], q.places),
    kits: pick("kits", [genre], q.kits),
  };
  res.status(200).json({
    version: cfg.version,
    prompt,
    parsed: { style, era, genre, recommended_view: view, vram_budget_mb: budget },
    total_vram_mb: Number(vram.toFixed(2)),
    within_budget: vram <= budget,
    cast,
  });
}
