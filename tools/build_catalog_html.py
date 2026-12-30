#!/usr/bin/env python3
"""Generates a standalone, zero-backend searchable HTML5 catalog + Interactive Model Tree
& Multiverse Matrix at docs/catalog.html powered by model_library/tags.json,
model_library/lineage.json, and ui/thumbs/*.webp.
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
OUT = os.path.join(ROOT, "docs", "catalog.html")


def main() -> None:
    tj = json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8"))
    lj_path = os.path.join(ML, "lineage.json")
    lj = json.load(open(lj_path, encoding="utf-8")) if os.path.isfile(lj_path) else {"lines": {}, "concepts": {}, "nodes": {}, "relations": {}}
    tl_path = os.path.join(ML, "timeline.json")
    tl_raw = json.load(open(tl_path, encoding="utf-8")) if os.path.isfile(tl_path) else {"days": [], "events": [], "latest_date": ""}
    perf_path = os.path.join(ROOT, "docs", "perf_dashboard.json")
    perf_raw = json.load(open(perf_path, encoding="utf-8")) if os.path.isfile(perf_path) else {"latest": {}, "history": []}
    # Gather on-disk version GLB paths per model for in-browser 3D Version Compare
    ver_files = {}
    for mid, m in tj["models"].items():
        if m["kind"] in ("kits", "places"):
            continue
        mdir = os.path.join(ML, m["path"])
        mj = os.path.join(mdir, "model.json")
        if not os.path.isfile(mj):
            continue
        md = json.load(open(mj, encoding="utf-8"))
        vlist = []
        for v in md.get("versions", []):
            rel = str(v.get("file", ""))
            if rel and os.path.isfile(os.path.join(mdir, rel)):
                vlist.append({"v": int(round(float(v.get("v", 0)))), "l": str(v.get("label", "")), "f": f"{m['path']}/{rel}"})
        if len(vlist) > 1:
            ver_files[mid] = vlist
    tl_compact = {
        "latest_date": tl_raw.get("latest_date", ""),
        "days": tl_raw.get("days", []),
        "events": [
            {
                "t": e["type"][0], # 'a' or 'u'
                "d": e["date"],
                "id": e["id"],
                "v": e["version"],
                "vi": e.get("ver_idx", 0),
                "l": e["label"],
                "c": e.get("changes", [])[:2],
                "tr": e.get("tris", 0),
                "pt": e.get("prev_tris", 0),
                "vr": e.get("vram_mb", 0),
                "pv": e.get("prev_vram_mb", 0),
                "vc": [[c["v"], c["label"], c["tris"], c["vram_mb"], 1 if c["on_disk"] else 0] for c in e.get("versions_chain", [])],
            }
            for e in tl_raw.get("events", [])[:400]
        ],
    }
    compact = {
        "version": tj["version"],
        "taxonomy": tj["taxonomy"],
        "models": [
            {
                "id": mid,
                "path": m["path"],
                "name_en": m["name_en"],
                "name_ar": m["name_ar"],
                "kind": m["kind"],
                "style": m["style"],
                "era": m["era"],
                "tris": m["tris"],
                "vram": m["vram_mb"],
                "h": m["height"],
                "lic": m["licence"],
                "clips": m["clips"],
                "tags": m["tags"],
                "pieces": m.get("pieces_count", 0),
            }
            for mid, m in sorted(tj["models"].items())
        ],
    }
    data_js = json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
    lineage_js = json.dumps(lj, ensure_ascii=False, separators=(",", ":"))
    timeline_js = json.dumps(tl_compact, ensure_ascii=False, separators=(",", ":"))
    perf_js = json.dumps(perf_raw, ensure_ascii=False, separators=(",", ":"))
    verfiles_js = json.dumps(ver_files, ensure_ascii=False, separators=(",", ":"))
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Kawakib 3D Catalog & Model Lineage Tree ({len(compact["models"])} Models)</title>
<style>
  :root {{ --bg:#0b111d; --panel:#131c2e; --card:#182338; --line:#273552; --txt:#f0f4fa; --soft:#99a8c2; --acc:#e8b45a; --good:#5fd38a; --cyan:#62c8f5; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--txt); }}
  header {{ position:sticky; top:0; z-index:20; background:rgba(11,17,29,.95); backdrop-filter:blur(10px); border-bottom:1px solid var(--line); padding:14px 20px; }}
  .row {{ display:flex; gap:8px; flex-wrap:wrap; align-items:center; }}
  h1 {{ margin:0; font-size:20px; letter-spacing:.2px; }}
  .badge {{ background:var(--card); border:1px solid var(--line); border-radius:999px; padding:4px 10px; font-size:12px; color:var(--soft); }}
  .badge.good {{ border-color:var(--good); color:var(--good); }}
  .badge.acc {{ border-color:var(--acc); color:var(--acc); }}
  input, select, button {{ background:var(--card); color:var(--txt); border:1px solid var(--line); border-radius:8px; padding:7px 11px; font-size:13px; }}
  input {{ flex:1; min-width:220px; }}
  button {{ cursor:pointer; }}
  button.primary {{ background:var(--acc); color:#0b111d; border-color:var(--acc); font-weight:700; }}
  button.chip {{ border-radius:999px; padding:4px 10px; font-size:12px; }}
  button.chip.active {{ background:var(--acc); color:#0b111d; border-color:var(--acc); font-weight:700; }}
  main {{ padding:16px 20px 90px; max-width:1440px; margin:0 auto; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(230px,1fr)); gap:12px; margin-top:12px; }}
  .card {{ background:var(--card); border:1px solid var(--line); border-radius:12px; overflow:hidden; display:flex; flex-direction:column; transition:border-color .15s; }}
  .card.picked {{ border-color:var(--good); box-shadow:0 0 0 1px var(--good); }}
  .thumb {{ width:100%; height:142px; object-fit:contain; background:#0f1726; }}
  .body {{ padding:10px; display:flex; flex-direction:column; gap:5px; flex:1; }}
  .title {{ font-weight:700; font-size:14px; display:flex; justify-content:space-between; gap:6px; }}
  .ar {{ color:var(--soft); font-size:12px; direction:rtl; }}
  .meta {{ font-size:12px; color:var(--soft); }}
  .tags {{ display:flex; flex-wrap:wrap; gap:4px; margin-top:2px; }}
  .tag {{ font-size:10px; padding:2px 6px; border-radius:6px; background:#0f182a; color:#b8c7e0; }}
  .actions {{ display:flex; gap:6px; margin-top:auto; padding-top:8px; }}
  .actions button {{ flex:1; padding:6px; font-size:12px; }}
  .dock {{ position:fixed; bottom:0; left:0; right:0; z-index:25; background:rgba(19,28,46,.97); border-top:1px solid var(--line); padding:10px 20px; display:flex; gap:10px; align-items:center; flex-wrap:wrap; }}
  .dock code {{ flex:1; min-width:260px; background:#0b111d; border:1px solid var(--line); padding:7px 10px; border-radius:8px; font-size:12px; overflow:auto; white-space:nowrap; }}
  /* Multiverse Matrix & Origin Trees */
  .matrix-table {{ width:100%; border-collapse:separate; border-spacing:8px; margin-top:12px; }}
  .matrix-table th {{ text-align:left; padding:8px 10px; color:var(--acc); font-size:13px; border-bottom:1px solid var(--line); }}
  .matrix-table td {{ vertical-align:top; background:var(--card); border:1px solid var(--line); border-radius:10px; padding:8px; min-width:180px; }}
  .matrix-table td.empty {{ opacity:.45; text-align:center; vertical-align:middle; }}
  .mini-chip {{ display:inline-flex; align-items:center; gap:6px; background:#0f182a; border:1px solid var(--line); border-radius:8px; padding:4px 8px; margin:3px; font-size:12px; cursor:pointer; color:var(--txt); }}
  .mini-chip:hover {{ border-color:var(--acc); }}
  .mini-chip img {{ width:24px; height:24px; object-fit:contain; border-radius:4px; background:#0b111d; }}
  .tree-branch {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:10px 12px; margin-bottom:8px; }}
  .tree-children {{ margin-left:22px; margin-top:6px; padding-left:12px; border-left:2px solid var(--acc); display:flex; flex-wrap:wrap; gap:6px; }}
  /* Modal */
  .modal-bg {{ position:fixed; inset:0; z-index:40; background:rgba(4,8,15,.82); backdrop-filter:blur(6px); display:none; align-items:center; justify-content:center; padding:18px; }}
  .modal-bg.open {{ display:flex; }}
  .modal {{ background:var(--panel); border:1px solid var(--line); border-radius:14px; width:min(1040px,100%); max-height:90vh; display:flex; flex-direction:column; overflow:hidden; }}
  .modal-head {{ padding:12px 16px; border-bottom:1px solid var(--line); display:flex; justify-content:space-between; align-items:center; gap:8px; }}
  .modal-body {{ padding:16px; overflow:auto; display:flex; flex-direction:column; gap:14px; }}
  .sec-h {{ font-size:14px; font-weight:700; color:var(--acc); margin:0 0 6px; }}
  .chain {{ display:flex; flex-wrap:wrap; align-items:center; gap:8px; }}
  .node-card {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:8px; width:136px; text-align:center; cursor:pointer; }}
  .node-card:hover {{ border-color:var(--acc); }}
  .node-card.current {{ border-color:var(--good); background:rgba(95,211,138,.12); cursor:default; }}
  .node-card img {{ width:100%; height:72px; object-fit:contain; background:#0f1726; border-radius:6px; }}
  .node-card .nm {{ font-size:12px; font-weight:700; margin-top:4px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
  .node-card .sub {{ font-size:10px; color:var(--soft); }}
  .ver-pill {{ background:#0f182a; border:1px solid var(--line); border-radius:8px; padding:5px 9px; font-size:12px; }}
  .ver-pill.latest {{ border-color:var(--good); color:var(--good); }}
  .tl-day {{ background:rgba(232,180,90,.14); border:1px solid var(--acc); border-radius:10px; padding:8px 12px; margin:14px 0 8px; font-weight:700; color:var(--acc); }}
  .tl-item {{ display:flex; gap:12px; align-items:center; background:var(--card); border:1px solid var(--line); border-left:4px solid var(--cyan); border-radius:10px; padding:9px 12px; margin-bottom:7px; }}
  .tl-item.upd {{ border-left-color:var(--good); }}
  .tl-item img {{ width:58px; height:58px; object-fit:contain; background:#0f1726; border-radius:8px; }}
</style>
</head>
<body>
<header>
  <div class="row" style="justify-content:space-between;margin-bottom:10px;">
    <div class="row">
      <h1>Kawakib 3D Catalog</h1>
      <span class="badge" id="stats"></span>
      <button id="tabCatalog" class="primary" onclick="setView('catalog')">Catalog</button>
      <button id="tabTimeline" onclick="setView('timeline')">⏱ Timeline</button>
      <button id="tabMatrix" onclick="setView('matrix')">Multiverse Matrix</button>
      <button id="tabLines" onclick="setView('lines')">Origin Trees</button>
      <button id="tabPerf" onclick="setView('perf')">📊 Perf</button>
      <a href="/play/" style="display:inline-flex;align-items:center;gap:6px;padding:7px 12px;border-radius:8px;background:linear-gradient(135deg,#22c55e,#16a34a);color:#041109;font-weight:700;text-decoration:none;font-size:13px;" title="Launch full Godot 4.8 3D World & Simulation in browser">▶ Play 3D World</a>
    </div>
    <div class="row">
      <button id="langBtn" onclick="toggleLang()">🌐 عربي</button>
      <button onclick="sharePackUrl()">🔗 Share URL</button>
      <button onclick="clearPicks()">Clear picks</button>
      <button class="primary" onclick="downloadZipPack()">⬇ ZIP Pack</button>
      <button onclick="copyCmd('godot')">Copy Godot</button>
    </div>
  </div>
  <div id="catalogControls">
    <div class="row">
      <input id="q" placeholder="Search by English/Arabic name, ID, clip, or tag (e.g. zombie, drivable, boss, anime)..." />
      <select id="style"><option value="">All Styles</option><option>realistic</option><option>cartoon</option><option>anime</option></select>
      <select id="kind"><option value="">All Kinds</option><option>people</option><option>animals</option><option>creatures</option><option>machines</option><option>vehicles</option><option>props</option><option>buildings</option><option>nature</option><option>kits</option><option>places</option></select>
      <select id="era"><option value="">All Eras</option><option>past</option><option>present</option><option>future</option><option>any</option></select>
      <select id="sort"><option value="id">Sort: Name</option><option value="vram">VRAM ↑</option><option value="tris">Tris ↑</option><option value="clips">Clips ↓</option></select>
      <button id="onlyPicked" onclick="togglePickedOnly()">Picked Only</button>
    </div>
    <div class="row" id="chips" style="margin-top:8px;"></div>
  </div>
</header>
<main>
  <div id="viewCatalog"><div class="grid" id="grid"></div></div>
  <div id="viewTimeline" style="display:none;"></div>
  <div id="viewMatrix" style="display:none;"></div>
  <div id="viewLines" style="display:none;"></div>
  <div id="viewPerf" style="display:none;"></div>
</main>
<div class="dock" id="dock" style="display:none;">
  <strong id="pickCount"></strong>
  <span class="badge good" id="vramBudget"></span>
  <code id="cmdPreview"></code>
  <button class="primary" onclick="copyCmd('godot')">Copy Godot</button>
  <button onclick="copyCmd('threejs')">Copy Three.js</button>
  <button onclick="copyCmd('unity')">Copy Unity</button>
</div>
<div class="modal-bg" id="viewerModal" onclick="if(event.target===this)closeViewer()">
  <div class="modal" style="width:min(880px,100%);">
    <div class="modal-head">
      <strong id="viewerTitle">3D Preview</strong>
      <div class="row">
        <select id="viewerVer" onchange="switchViewerVersion(this.value)" style="display:none;"></select>
        <button id="viewerCmpBtn" onclick="toggleViewerCompare()" style="display:none;">Side-by-Side</button>
        <select id="viewerClip" onchange="selectViewerClip(this.value)" style="display:none;"></select>
        <button id="viewerWireBtn" onclick="toggleViewerWire()">Wireframe</button>
        <button id="viewerSpinBtn" class="primary" onclick="toggleViewerSpin()">Auto-Spin</button>
        <button onclick="closeViewer()">Close (Esc)</button>
      </div>
    </div>
    <div style="position:relative;height:520px;background:#090f1b;">
      <canvas id="viewerCanvas" style="width:100%;height:100%;display:block;"></canvas>
      <div id="viewerMsg" style="position:absolute;inset:0;display:none;align-items:center;justify-content:center;text-align:center;padding:24px;background:rgba(9,15,27,.86);color:var(--soft);font-size:14px;"></div>
    </div>
  </div>
</div>
<div class="modal-bg" id="treeModal" onclick="if(event.target===this)closeTree()">
  <div class="modal">
    <div class="modal-head">
      <div class="row">
        <strong id="treeTitle">Model Tree</strong>
        <button id="treeBackBtn" style="display:none;" onclick="treeBack()">‹ Back</button>
      </div>
      <button onclick="closeTree()">Close (Esc)</button>
    </div>
    <div class="modal-body" id="treeBody"></div>
  </div>
</div>
<script>
const DATA = {data_js};
const LINEAGE = {lineage_js};
const TIMELINE = {timeline_js};
const PERF = {perf_js};
const VERFILES = {verfiles_js};
const BY_ID = Object.fromEntries(DATA.models.map(m => [m.id, m]));
const IS_LOCAL = location.protocol === "file:" || location.hostname === "127.0.0.1" || location.hostname === "localhost";
const ASSET_BASE = IS_LOCAL ? "../model_library/" : "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/model_library/";
const THUMB_BASE = (location.pathname.startsWith("/docs/") || location.protocol === "file:") ? "../ui/thumbs/" : "/ui/thumbs/";
const QUICK = ["zombie","horror","rpg","racing","scifi","drivable","boss","playable_map","modular_kit","mobile_friendly","cc0"];
let activeTag = "", pickedOnly = false, currentView = "catalog", uiLang = "en";
let selectedConcept = "zombie_undead", selectedLine = "rocketbox_humanoids";
let tlType = "all", tlDate = "", tlQuery = "";
const picks = new Set();
// Auto-restore shareable URL picks (#picks=id1,id2,...)
if (location.hash.startsWith("#picks=")) {{
  decodeURIComponent(location.hash.slice(7)).split(",").forEach(id => {{ if (BY_ID[id]) picks.add(id); }});
}}
const treeHistory = [];
let currentTreeId = "";

const $ = (id) => document.getElementById(id);
const chipsEl = $("chips");
QUICK.forEach(t => {{
  const b = document.createElement("button");
  b.className = "chip"; b.textContent = "#" + t;
  b.onclick = () => {{ activeTag = activeTag === t ? "" : t; renderChips(); render(); }};
  b.dataset.tag = t; chipsEl.appendChild(b);
}});
function renderChips() {{ [...chipsEl.children].forEach(b => b.classList.toggle("active", b.dataset.tag === activeTag)); }}
function setView(v) {{
  currentView = v;
  ["catalog","timeline","matrix","lines","perf"].forEach(k => {{
    $("view" + k[0].toUpperCase() + k.slice(1)).style.display = k === v ? "block" : "none";
    $("tab" + k[0].toUpperCase() + k.slice(1)).classList.toggle("primary", k === v);
  }});
  $("catalogControls").style.display = v === "catalog" ? "block" : "none";
  if (v === "timeline") renderTimeline();
  else if (v === "matrix") renderMatrix();
  else if (v === "lines") renderLines();
  else if (v === "perf") renderPerf();
  else render();
}}
function toggleLang() {{
  uiLang = uiLang === "en" ? "ar" : "en";
  document.body.dir = uiLang === "ar" ? "rtl" : "ltr";
  $("langBtn").textContent = uiLang === "ar" ? "🌐 EN" : "🌐 عربي";
  $("tabCatalog").textContent = uiLang === "ar" ? "المكتبة" : "Catalog";
  $("tabTimeline").textContent = uiLang === "ar" ? "⏱ الخط الزمني" : "⏱ Timeline";
  $("tabMatrix").textContent = uiLang === "ar" ? "مصفوفة العوالم" : "Multiverse Matrix";
  $("tabLines").textContent = uiLang === "ar" ? "أشجار الأصول" : "Origin Trees";
  $("tabPerf").textContent = uiLang === "ar" ? "📊 الأداء" : "📊 Perf";
  render();
}}
function sharePackUrl() {{
  if (!picks.size) {{ alert("Pick at least one model first!"); return; }}
  const url = location.origin + location.pathname + "#picks=" + encodeURIComponent([...picks].join(","));
  location.hash = "picks=" + encodeURIComponent([...picks].join(","));
  navigator.clipboard.writeText(url);
  alert("Copied shareable pack URL (" + picks.size + " models)!");
}}
// Minimal pure-JS store-only ZIP builder (zero dependencies) for 1-click browser GLB pack download
function makeZipBlob(files) {{
  const enc = new TextEncoder(), crcT = new Uint32Array(256);
  for (let i = 0; i < 256; i++) {{ let c = i; for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1); crcT[i] = c; }}
  const crc32 = (b) => {{ let c = -1; for (let i = 0; i < b.length; i++) c = crcT[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ -1) >>> 0; }};
  const locals = [], centrals = []; let off = 0;
  files.forEach(f => {{
    const nm = enc.encode(f.name), dt = f.data instanceof Uint8Array ? f.data : enc.encode(f.data), cr = crc32(dt);
    const lh = new ArrayBuffer(30), lv = new DataView(lh);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint32(14, cr, true);
    lv.setUint32(18, dt.length, true); lv.setUint32(22, dt.length, true); lv.setUint16(26, nm.length, true);
    locals.push(new Uint8Array(lh), nm, dt);
    const ch = new ArrayBuffer(46), cv = new DataView(ch);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint32(16, cr, true);
    cv.setUint32(20, dt.length, true); cv.setUint32(24, dt.length, true); cv.setUint16(28, nm.length, true); cv.setUint32(42, off, true);
    centrals.push(new Uint8Array(ch), nm);
    off += 30 + nm.length + dt.length;
  }});
  const cSize = centrals.reduce((s, a) => s + a.length, 0);
  const eocd = new ArrayBuffer(22), ev = new DataView(eocd);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, files.length, true); ev.setUint16(10, files.length, true);
  ev.setUint32(12, cSize, true); ev.setUint32(16, off, true);
  return new Blob([...locals, ...centrals, new Uint8Array(eocd)], {{ type: "application/zip" }});
}}
async function downloadZipPack() {{
  if (!picks.size) {{ alert("Pick at least one model first!"); return; }}
  if (location.protocol === "file:") {{ alert("Run `python3 tools/serve_catalog.py` so the browser can fetch .glb files for ZIP download!"); return; }}
  const files = [], manifest = {{ generated_by: "Kawakib Browser Studio v1.6", models: [] }}, credits = ["# Kawakib Asset Credits\\n"];
  for (const id of picks) {{
    const m = BY_ID[id]; if (!m || m.kind === "kits" || m.kind === "places") continue;
    const res = await fetch(`${{ASSET_BASE}}${{m.path}}/${{id}}.glb`);
    if (res.ok) {{
      files.push({{ name: `${{id}}/${{id}}.glb`, data: new Uint8Array(await res.arrayBuffer()) }});
      manifest.models.push(m);
      credits.push(`- **${{m.name_en}}** (${{id}}): ${{m.lic}}`);
    }}
  }}
  files.push({{ name: "manifest.json", data: JSON.stringify(manifest, null, 2) }});
  files.push({{ name: "CREDITS.md", data: credits.join("\\n") }});
  const a = document.createElement("a");
  a.href = URL.createObjectURL(makeZipBlob(files));
  a.download = `kawakib-pack-${{picks.size}}.zip`;
  a.click();
}}
function renderPerf() {{
  const s = PERF.latest || {{}};
  const hist = (PERF.history || []).slice().reverse();
  const cards = [
    ["Total Entries", s.total_entries || 0],
    ["Standalone 3D", s.standalone_models || 0],
    ["Animated", s.animated_models || 0],
    ["Avg Tris", (s.avg_tris || 0).toLocaleString()],
    ["Avg VRAM", (s.avg_vram_mb || 0) + " MB"],
    ["Multi-Version", s.multi_version_models || 0],
    ["Archived History", s.models_with_archived_history || 0],
    ["Regressions", (s.regressions || []).length],
  ].map(([k,v]) => `<div class="card" style="padding:12px;"><div class="meta">${{k}}</div><div style="font-size:22px;font-weight:700;color:var(--acc);">${{v}}</div></div>`).join("");
  const heavy = (s.heaviest_vram || []).map(x => `<tr><td>${{chipHtml(x.id, x.kind)}}</td><td>${{x.vram_mb}} MB</td><td>${{x.tris.toLocaleString()}}</td></tr>`).join("");
  const hrows = hist.map(h => `<tr><td>v${{h.version}}</td><td>${{h.timestamp}}</td><td>${{h.total_entries}}</td><td>${{h.avg_tris}}</td><td>${{h.avg_vram_mb}} MB</td><td>${{(h.regressions||[]).length ? "⚠ " + h.regressions.join("; ") : "✓ Clean"}}</td></tr>`).join("");
  $("viewPerf").innerHTML = `
    <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(160px,1fr));">${{cards}}</div>
    <h3 style="color:var(--acc);margin-top:18px;">Snapshot & Regression History</h3>
    <table class="matrix-table"><thead><tr><th>Version</th><th>Timestamp</th><th>Entries</th><th>Avg Tris</th><th>Avg VRAM</th><th>Status</th></tr></thead><tbody>${{hrows}}</tbody></table>
    <h3 style="color:var(--acc);margin-top:18px;">Heaviest VRAM Models</h3>
    <table class="matrix-table"><thead><tr><th>Model</th><th>VRAM</th><th>Tris</th></tr></thead><tbody>${{heavy}}</tbody></table>`;
}}
function togglePickedOnly() {{ pickedOnly = !pickedOnly; $("onlyPicked").classList.toggle("primary", pickedOnly); render(); }}
function togglePick(id) {{ if (picks.has(id)) picks.delete(id); else picks.add(id); updateDock(); if (currentView === "catalog") render(); if (currentTreeId === id) renderTreeBody(id); }}
function clearPicks() {{ picks.clear(); updateDock(); render(); }}
function buildCmd(fmt) {{
  const ids = [...picks].join(" ");
  if (fmt === "godot") return `python3 library_tools/take.py /path/to/godot_project ${{ids}}`;
  return `python3 library_tools/take.py /path/to/assets --format ${{fmt}} ${{ids}}`;
}}
function copyCmd(fmt) {{ if (!picks.size) {{ alert("Pick at least one model first!"); return; }} navigator.clipboard.writeText(buildCmd(fmt)); }}
function updateDock() {{
  const d = $("dock");
  d.style.display = picks.size ? "flex" : "none";
  $("pickCount").textContent = picks.size + " picked";
  let vram = 0, tris = 0;
  picks.forEach(id => {{ const m = BY_ID[id]; if (m) {{ vram += m.vram; tris += m.tris; }} }});
  $("vramBudget").textContent = `${{vram.toFixed(1)}} MB VRAM · ${{tris.toLocaleString()}} tris`;
  $("cmdPreview").textContent = buildCmd("godot");
}}
function chipHtml(id, extra="") {{
  const m = BY_ID[id]; if (!m) return "";
  return `<span class="mini-chip" onclick="openTree('${{id}}')"><img loading="lazy" src="${{THUMB_BASE}}${{id}}.webp" alt=""/><span>${{m.name_en}}${{extra ? " · " + extra : ""}}</span></span>`;
}}
function nodeCardHtml(id, sub, isCur=false) {{
  const m = BY_ID[id]; if (!m) return "";
  return `<div class="node-card ${{isCur ? "current" : ""}}" onclick="${{isCur ? "" : `openTree('${{id}}')`}}">
    <img loading="lazy" src="${{THUMB_BASE}}${{id}}.webp" alt="${{m.name_en}}" />
    <div class="nm">${{m.name_en}}</div>
    <div class="sub">${{sub}}</div>
  </div>`;
}}
function relLabel(rel) {{
  const r = (LINEAGE.relations || {{}})[rel];
  return r ? `${{r.en}} · ${{r.ar}}` : rel;
}}
function openTree(id, record=true) {{
  if (!BY_ID[id]) return;
  if (record && currentTreeId && currentTreeId !== id) treeHistory.push(currentTreeId);
  currentTreeId = id;
  $("treeBackBtn").style.display = treeHistory.length ? "inline-block" : "none";
  $("treeModal").classList.add("open");
  renderTreeBody(id);
}}
function treeBack() {{ if (!treeHistory.length) return; openTree(treeHistory.pop(), false); }}
function closeTree() {{ $("treeModal").classList.remove("open"); currentTreeId = ""; treeHistory.length = 0; }}
document.addEventListener("keydown", e => {{ if (e.key === "Escape") {{ closeTree(); closeViewer(); }} }});

// ---- Live Three.js 3D GLB Viewer (ESM via CDN when served over HTTP) ----
let _vState = {{ active: false, raf: 0, spin: true, wire: false, compare: false, id: "", glbRel: "", renderer: null, scene: null, camera: null, controls: null, mixer: null, actions: {{}}, root: null, clock: null }};
async function openViewer(id, customRel="", sideBySide=false) {{
  const m = BY_ID[id]; if (!m || m.kind === "kits" || m.kind === "places") return;
  _vState.id = id;
  _vState.compare = sideBySide;
  const vlist = VERFILES[id] || [];
  const vsel = $("viewerVer");
  const cbtn = $("viewerCmpBtn");
  if (vlist.length > 1) {{
    vsel.style.display = "inline-block";
    cbtn.style.display = "inline-block";
    cbtn.classList.toggle("primary", sideBySide);
    vsel.innerHTML = vlist.map(v => `<option value="${{v.f}}" ${{(customRel ? v.f===customRel : v.f.endsWith("/"+id+".glb"))?"selected":""}}>v${{v.v}}: ${{v.l}}</option>`).join("");
  }} else {{
    vsel.style.display = "none"; cbtn.style.display = "none";
  }}
  _vState.glbRel = customRel || `${{m.path}}/${{id}}.glb`;
  $("viewerTitle").textContent = `${{m.name_en}} (${{m.name_ar}}) — ${{sideBySide ? "Side-by-Side 3D Version Compare" : "Live 3D GLB Preview"}}`;
  $("viewerModal").classList.add("open");
  const msg = $("viewerMsg");
  if (location.protocol === "file:") {{
    msg.style.display = "flex";
    msg.innerHTML = `<div><strong>Local HTTP server needed for browser GLB streaming</strong><br/><br/>Run <code>python3 tools/serve_catalog.py</code> and open <code>http://127.0.0.1:8765/docs/catalog.html</code> for instant interactive 3D preview & Version Compare!</div>`;
    return;
  }}
  msg.style.display = "flex"; msg.textContent = "Loading 3D model...";
  try {{
    const THREE = await import("https://esm.sh/three@0.170.0");
    const {{ OrbitControls }} = await import("https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js");
    const {{ GLTFLoader }} = await import("https://esm.sh/three@0.170.0/examples/jsm/loaders/GLTFLoader.js");
    const canvas = $("viewerCanvas");
    if (!_vState.renderer) {{
      _vState.renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: false }});
      _vState.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      _vState.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      _vState.scene = new THREE.Scene();
      _vState.scene.background = new THREE.Color(0x0c1424);
      _vState.camera = new THREE.PerspectiveCamera(35, canvas.clientWidth / 520, 0.05, 200);
      _vState.controls = new OrbitControls(_vState.camera, canvas);
      _vState.controls.enableDamping = true;
      _vState.scene.add(new THREE.HemisphereLight(0xdce8ff, 0x222c3c, 1.3));
      const dl = new THREE.DirectionalLight(0xfff4e0, 2.0); dl.position.set(4, 7, 5); _vState.scene.add(dl);
      const grid = new THREE.GridHelper(10, 10, 0x334766, 0x1b273b); _vState.scene.add(grid);
      _vState.clock = new THREE.Clock();
    }}
    _vState.renderer.setSize(canvas.clientWidth || 840, 520, false);
    _vState.camera.aspect = (canvas.clientWidth || 840) / 520;
    _vState.camera.updateProjectionMatrix();
    if (_vState.root) {{ _vState.scene.remove(_vState.root); _vState.root = null; }}
    _vState.mixer = null; _vState.actions = {{}};
    const loader = new GLTFLoader();
    loader.setCrossOrigin("anonymous");
    const gltf = await loader.loadAsync(`${{ASSET_BASE}}${{_vState.glbRel}}`);
    const group = new THREE.Group();
    if (sideBySide && vlist.length > 1) {{
      const prevGltf = await loader.loadAsync(`${{ASSET_BASE}}${{vlist[vlist.length - 2].f}}`);
      const b0 = new THREE.Box3().setFromObject(gltf.scene);
      const gap = Math.max(b0.getSize(new THREE.Vector3()).x * 0.7 + 0.5, 0.9);
      prevGltf.scene.position.x = -gap;
      gltf.scene.position.x = gap;
      group.add(prevGltf.scene);
      group.add(gltf.scene);
    }} else {{
      group.add(gltf.scene);
    }}
    _vState.root = group;
    _vState.scene.add(_vState.root);
    const box = new THREE.Box3().setFromObject(_vState.root);
    const ctr = box.getCenter(new THREE.Vector3());
    const sz = box.getSize(new THREE.Vector3());
    const dist = Math.max(sz.length() * 1.45, 1.2);
    _vState.camera.position.set(ctr.x + dist * 0.55, ctr.y + dist * 0.35, ctr.z + dist * 0.95);
    _vState.controls.target.copy(ctr);
    _vState.controls.update();
    const csel = $("viewerClip");
    csel.innerHTML = "";
    if (gltf.animations && gltf.animations.length) {{
      _vState.mixer = new THREE.AnimationMixer(_vState.root);
      gltf.animations.forEach((clip, i) => {{
        const act = _vState.mixer.clipAction(clip);
        _vState.actions[clip.name] = act;
        const o = document.createElement("option"); o.value = clip.name; o.textContent = clip.name.replace(/-loop$/, "");
        csel.appendChild(o);
        if (i === 0) act.play();
      }});
      csel.style.display = "inline-block";
    }} else {{
      csel.style.display = "none";
    }}
    applyViewerWire();
    msg.style.display = "none";
    _vState.active = true;
    const tick = () => {{
      if (!_vState.active) return;
      _vState.raf = requestAnimationFrame(tick);
      const dt = _vState.clock.getDelta();
      if (_vState.mixer) _vState.mixer.update(dt);
      if (_vState.spin && _vState.root) _vState.root.rotation.y += dt * 0.5;
      _vState.controls.update();
      _vState.renderer.render(_vState.scene, _vState.camera);
    }};
    cancelAnimationFrame(_vState.raf);
    tick();
  }} catch (err) {{
    msg.style.display = "flex";
    msg.textContent = "3D preview error: " + err;
  }}
}}
function selectViewerClip(name) {{
  Object.values(_vState.actions).forEach(a => a.stop());
  if (_vState.actions[name]) _vState.actions[name].reset().play();
}}
function applyViewerWire() {{
  if (!_vState.root) return;
  _vState.root.traverse(o => {{ if (o.isMesh && o.material) {{ const ms = Array.isArray(o.material) ? o.material : [o.material]; ms.forEach(mat => mat.wireframe = _vState.wire); }} }});
}}
function toggleViewerWire() {{ _vState.wire = !_vState.wire; $("viewerWireBtn").classList.toggle("primary", _vState.wire); applyViewerWire(); }}
function toggleViewerSpin() {{ _vState.spin = !_vState.spin; $("viewerSpinBtn").classList.toggle("primary", _vState.spin); }}
function switchViewerVersion(rel) {{ if (_vState.id) openViewer(_vState.id, rel, false); }}
function toggleViewerCompare() {{ if (_vState.id) openViewer(_vState.id, "", !_vState.compare); }}
function closeViewer() {{ _vState.active = false; cancelAnimationFrame(_vState.raf); $("viewerModal").classList.remove("open"); }}

function renderTreeBody(id) {{
  const m = BY_ID[id];
  const n = (LINEAGE.nodes || {{}})[id] || {{}};
  const line = (LINEAGE.lines || {{}})[n.line] || null;
  $("treeTitle").textContent = `${{m.name_en}} (${{m.name_ar}}) — Model Tree & Multiverse`;
  let html = `
    <div class="row" style="justify-content:space-between;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;">
      <div class="row" style="gap:12px;">
        <img src="${{THUMB_BASE}}${{id}}.webp" style="width:88px;height:88px;object-fit:contain;background:#0f1726;border-radius:8px;" />
        <div>
          <div style="font-size:17px;font-weight:700;">${{m.name_en}} <span class="ar">${{m.name_ar}}</span></div>
          <div class="meta">${{id}} · ${{m.kind}} · ${{m.style}} · ${{m.era}} · ${{m.h}}m · ${{m.tris.toLocaleString()}} tris · ${{m.vram}} MB · ${{m.clips.length}} clips</div>
          <div class="row" style="margin-top:6px;">
            ${{line ? `<span class="badge ${{line.rig_shared ? "good" : "acc"}}">Origin Line: ${{line.name_en}}${{line.rig_shared ? " · Shared Rig ✓" : ""}}</span>` : ""}}
            ${{(n.concepts || []).map(c => `<span class="badge">${{(LINEAGE.concepts[c] || {{}}).name_en || c}}</span>`).join("")}}
          </div>
        </div>
      </div>
      <div class="row">
        <button class="${{picks.has(id) ? "primary" : ""}}" onclick="togglePick('${{id}}')">${{picks.has(id) ? "Picked ✓" : "Pick"}}</button>
        <button onclick="navigator.clipboard.writeText('python3 library_tools/take.py --tree ${{id}}')">Copy --tree</button>
      </div>
    </div>`;

  // 1. Direct Ancestry Branch
  html += `<div><div class="sec-h">1. Origin & Direct Derivations (الشجرة والأصل)</div><div class="chain">`;
  if (line) html += `<button onclick="closeTree();selectedLine='${{line.id}}';setView('lines')">🌲 ${{line.name_en}} (${{line.count}})</button><span>→</span>`;
  if (n.parent) html += nodeCardHtml(n.parent, "Parent") + `<span class="badge acc">${{relLabel(n.parent_rel)}} →</span>`;
  html += nodeCardHtml(id, "★ Current", true);
  if ((n.children || []).length) {{
    html += `<span>→</span>` + n.children.map(ch => nodeCardHtml(ch.id, relLabel(ch.rel))).join("");
  }}
  html += `</div>`;
  if ((n.versions || []).length > 1) {{
    html += `<div class="row" style="margin-top:8px;"><span class="meta">Versions:</span>` +
      n.versions.map((v, i) => `<span class="ver-pill ${{i === n.versions.length - 1 ? "latest" : ""}}">${{v.label}} (${{v.tris.toLocaleString()}} tris · ${{v.vram_mb}} MB)</span>`).join("<span>→</span>") + `</div>`;
  }}
  if ((n.assembled_from || []).length) {{
    html += `<div style="margin-top:8px;"><span class="meta">Assembled from (${{n.assembled_from.length}}):</span><div>${{n.assembled_from.slice(0,20).map(x => chipHtml(x)).join("")}}</div></div>`;
  }}
  if ((n.used_in_places || []).length) {{
    html += `<div style="margin-top:8px;"><span class="meta">Used in places (${{n.used_in_places.length}}):</span><div>${{n.used_in_places.map(x => chipHtml(x)).join("")}}</div></div>`;
  }}
  html += `</div>`;

  // 2. Cross-World / Style Twins
  const cs = n.cross_style || {{}};
  html += `<div><div class="sec-h">2. Same Meaning in Other Worlds / Styles (نفس المعنى في عالم آخر)</div>`;
  if (!Object.keys(cs).length) html += `<div class="meta">Only exists in ${{m.style}} style currently.</div>`;
  else {{
    ["realistic","cartoon","anime"].forEach(st => {{
      if (!cs[st]) return;
      html += `<div class="meta" style="margin:6px 0 4px;color:var(--cyan);font-weight:700;">${{st.toUpperCase()}}</div><div class="chain">${{cs[st].map(x => nodeCardHtml(x, `${{BY_ID[x].style}} · ${{BY_ID[x].era}}`)).join("")}}</div>`;
    }});
  }}
  html += `</div>`;

  // 3. Cross-Era Evolution
  const ce = n.cross_era || {{}};
  html += `<div><div class="sec-h">3. Same Meaning Across Time Eras (عبر الحقب الزمنية)</div>`;
  if (!Object.keys(ce).length) html += `<div class="meta">No counterparts in other time eras yet.</div>`;
  else {{
    ["past","present","future"].forEach(er => {{
      if (!ce[er]) return;
      html += `<div class="meta" style="margin:6px 0 4px;color:var(--cyan);font-weight:700;">${{er.toUpperCase()}}</div><div class="chain">${{ce[er].map(x => nodeCardHtml(x, `${{BY_ID[x].style}} · ${{BY_ID[x].era}}`)).join("")}}</div>`;
    }});
  }}
  html += `</div>`;

  // 4. Same-Line Siblings
  const sibs = n.same_line || [];
  html += `<div><div class="sec-h">4. Same-Line Siblings (نفس السلسلة / ${{sibs.length}})</div><div>${{sibs.map(x => chipHtml(x, BY_ID[x]?.era)).join("")}}</div></div>`;
  $("treeBody").innerHTML = html;
}}

function renderTimeline() {{
  const daysMap = Object.fromEntries((TIMELINE.days || []).map(d => [d.date, d]));
  const latest = TIMELINE.latest_date || "";
  const q = tlQuery.trim().toLowerCase();
  const list = (TIMELINE.events || []).filter(e => {{
    if (tlType === "added" && e.t !== "a") return false;
    if (tlType === "updated" && e.t !== "u") return false;
    if (tlType === "latest" && e.d !== latest) return false;
    if (tlDate && e.d !== tlDate) return false;
    if (q) {{
      const m = BY_ID[e.id] || {{}};
      const hay = (e.id + " " + (m.name_en||"") + " " + (m.name_ar||"") + " " + e.l + " " + e.c.join(" ")).toLowerCase();
      if (!hay.includes(q)) return false;
    }}
    return true;
  }});
  const dayOpts = `<option value="">All Dates</option>` + (TIMELINE.days || []).map(d => `<option value="${{d.date}}" ${{tlDate===d.date?"selected":""}}>${{d.date}} (+${{d.added}} added · 🔧${{d.updated}} updated)</option>`).join("");
  let html = `<div class="row" style="margin-bottom:10px;">
    <button class="${{tlType==='all'?'primary':''}}" onclick="tlType='all';tlDate='';renderTimeline()">All</button>
    <button class="${{tlType==='latest'?'primary':''}}" onclick="tlType='latest';tlDate='${{latest}}';renderTimeline()">⚡ Latest (${{latest}})</button>
    <button class="${{tlType==='updated'?'primary':''}}" onclick="tlType='updated';renderTimeline()">🔧 Updated</button>
    <button class="${{tlType==='added'?'primary':''}}" onclick="tlType='added';renderTimeline()">✨ Added</button>
    <select onchange="tlDate=this.value;if(tlType==='latest'&&tlDate!=='${{latest}}')tlType='all';renderTimeline()">${{dayOpts}}</select>
    <input placeholder="Filter timeline by model or change..." value="${{tlQuery.replace(/"/g,'&quot;')}}" oninput="tlQuery=this.value;renderTimeline()" />
    <span class="badge">${{list.length}} events shown</span>
  </div>`;
  let curDay = "";
  list.slice(0, 180).forEach(e => {{
    if (e.d !== curDay) {{
      curDay = e.d;
      const dy = daysMap[curDay] || {{added:0,updated:0}};
      html += `<div class="tl-day">📅 ${{curDay}} &nbsp;·&nbsp; +${{dy.added}} added &nbsp;·&nbsp; 🔧 ${{dy.updated}} updated</div>`;
    }}
    const m = BY_ID[e.id] || {{name_en:e.id, name_ar:"", style:"", era:"", kind:""}};
    const isUpd = e.t === "u";
    const delta = isUpd ? `${{e.pt.toLocaleString()}}→${{e.tr.toLocaleString()}} tris · ${{e.pv}}→${{e.vr}} MB` : `${{e.tr.toLocaleString()}} tris · ${{e.vr}} MB`;
    const vc = e.vc || [];
    const strip = vc.map((c, idx) => {{
      let role = idx === 0 && vc.length > 1 ? "Original · الأصلية" : (isUpd && idx === e.vi - 1 ? "Before · قبل" : (isUpd && idx === e.vi ? "After · بعد" : (!isUpd && idx === 0 ? "New · جديد" : (idx === vc.length - 1 ? "Current · الحالية" : "v"+c[0]))));
      const cls = idx === e.vi ? "ver-pill latest" : "ver-pill";
      return `<span class="${{cls}}">${{role}} v${{c[0]}} (${{c[2].toLocaleString()}}t · ${{c[3]}}MB${{c[4]?"":" · —"}})</span>`;
    }}).join("<span>→</span>");
    html += `<div class="tl-item ${{isUpd ? 'upd' : ''}}">
      <img loading="lazy" src="${{THUMB_BASE}}${{e.id}}.webp" alt=""/>
      <div style="flex:1;">
        <div>
          <span class="badge ${{isUpd ? 'good' : 'acc'}}">${{isUpd ? '🔧 UPDATED v'+e.v : '✨ NEW'}}</span>
          <strong>${{m.name_en}}</strong> <span class="ar">${{m.name_ar}}</span> <span class="meta">(${{e.id}})</span>
        </div>
        <div class="meta">${{m.kind}} · ${{m.style}} · ${{m.era}} · ${{e.l}} · ${{delta}}</div>
        ${{strip ? `<div class="row" style="margin-top:5px;gap:5px;">${{strip}}</div>` : ""}}
        ${{e.c.length ? `<div style="font-size:12px;margin-top:4px;">${{e.c.map(x => "• " + x).join(" &nbsp; ")}}</div>` : ""}}
      </div>
      <div class="row">
        <button onclick="openTree('${{e.id}}')">🌳 Tree</button>
        <button class="${{picks.has(e.id)?'primary':''}}" onclick="togglePick('${{e.id}}');renderTimeline()">${{picks.has(e.id)?'Picked ✓':'Pick'}}</button>
      </div>
    </div>`;
  }});
  $("viewTimeline").innerHTML = html;
}}

function renderMatrix() {{
  const concepts = Object.values(LINEAGE.concepts || {{}}).sort((a,b) => b.count - a.count);
  if (!LINEAGE.concepts[selectedConcept] && concepts.length) selectedConcept = concepts[0].id;
  const c = LINEAGE.concepts[selectedConcept];
  const opts = concepts.map(x => `<option value="${{x.id}}" ${{x.id===selectedConcept?"selected":""}}>${{x.name_en}} — ${{x.name_ar}} (${{x.count}})</option>`).join("");
  const eras = ["past","present","future","any"].filter(er => er !== "any" || ["realistic","cartoon","anime"].some(st => ((c.matrix[st]||{{}})[er]||[]).length));
  let rows = eras.map(er => `<tr><th style="width:100px;">${{er.toUpperCase()}}</th>` + ["realistic","cartoon","anime"].map(st => {{
    const list = ((c.matrix[st] || {{}})[er] || []);
    if (!list.length) return `<td class="empty">—</td>`;
    return `<td>${{list.slice(0,12).map(id => chipHtml(id)).join("")}}${{list.length > 12 ? `<span class="meta">+${{list.length-12}} more</span>` : ""}}</td>`;
  }}).join("") + `</tr>`).join("");
  $("viewMatrix").innerHTML = `
    <div class="row" style="margin-bottom:10px;">
      <strong>Concept / Archetype:</strong>
      <select onchange="selectedConcept=this.value;renderMatrix()">${{opts}}</select>
      <span class="meta">Click any model to inspect its Lineage Tree & Multiverse links.</span>
    </div>
    <table class="matrix-table">
      <thead><tr><th>ERA \\ STYLE</th><th>REALISTIC · واقعي</th><th>CARTOON · كرتون</th><th>ANIME · أنمي</th></tr></thead>
      <tbody>${{rows}}</tbody>
    </table>`;
}}

function renderLines() {{
  const lines = Object.values(LINEAGE.lines || {{}}).sort((a,b) => b.count - a.count);
  if (!LINEAGE.lines[selectedLine] && lines.length) selectedLine = lines[0].id;
  const li = LINEAGE.lines[selectedLine];
  const opts = lines.map(x => `<option value="${{x.id}}" ${{x.id===selectedLine?"selected":""}}>${{x.name_en}} — ${{x.name_ar}} (${{x.count}})${{x.rig_shared ? " ★ Shared Rig" : ""}}</option>`).join("");
  const roots = [...li.roots].sort((a,b) => (((LINEAGE.nodes[b]||{{}}).children||[]).length - ((LINEAGE.nodes[a]||{{}}).children||[]).length) || a.localeCompare(b));
  const branches = roots.map(rid => {{
    const chs = (LINEAGE.nodes[rid] || {{}}).children || [];
    return `<div class="tree-branch">
      ${{chipHtml(rid, `${{BY_ID[rid]?.style}} · ${{BY_ID[rid]?.era}}`)}}
      ${{chs.length ? `<div class="tree-children">${{chs.map(ch => chipHtml(ch.id, relLabel(ch.rel))).join("")}}</div>` : ""}}
    </div>`;
  }}).join("");
  $("viewLines").innerHTML = `
    <div class="row" style="margin-bottom:12px;">
      <strong>Origin Line:</strong>
      <select onchange="selectedLine=this.value;renderLines()">${{opts}}</select>
      <span class="badge ${{li.rig_shared ? "good" : ""}}">${{li.count}} models · ${{li.rig_shared ? "Shared Skeleton Rig (Animations Swappable) ✓" : "Origin Family"}}</span>
    </div>
    ${{branches}}`;
}}

function render() {{
  const q = $("q").value.trim().toLowerCase().split(/\\s+/).filter(Boolean);
  const st = $("style").value, kd = $("kind").value, er = $("era").value, so = $("sort").value;
  let list = DATA.models.filter(m => {{
    if (st && m.style !== st) return false;
    if (kd && m.kind !== kd) return false;
    if (er && m.era !== er) return false;
    if (activeTag && !m.tags.includes(activeTag)) return false;
    if (pickedOnly && !picks.has(m.id)) return false;
    if (q.length) {{
      const hay = (m.id + " " + m.name_en + " " + m.name_ar + " " + m.tags.join(" ") + " " + m.clips.join(" ")).toLowerCase();
      if (!q.every(w => hay.includes(w))) return false;
    }}
    return true;
  }});
  if (so === "vram") list.sort((a,b) => a.vram - b.vram);
  else if (so === "tris") list.sort((a,b) => a.tris - b.tris);
  else if (so === "clips") list.sort((a,b) => b.clips.length - a.clips.length);
  $("stats").textContent = `${{list.length}} / ${{DATA.models.length}} models · v${{DATA.version}}`;
  const grid = $("grid");
  grid.innerHTML = "";
  const frag = document.createDocumentFragment();
  list.slice(0, 240).forEach(m => {{
    const card = document.createElement("div");
    card.className = "card" + (picks.has(m.id) ? " picked" : "");
    const extra = m.pieces ? `${{m.pieces}} pcs` : `${{m.clips.length}} clips`;
    const ln = (LINEAGE.nodes || {{}})[m.id];
    const kids = ln && ln.children ? ln.children.length : 0;
    card.innerHTML = `
      <img class="thumb" loading="lazy" src="${{THUMB_BASE}}${{m.id}}.webp" alt="${{m.name_en}}" />
      <div class="body">
        <div class="title"><span>${{m.name_en}}</span><span style="color:var(--soft);font-size:11px">${{m.h}}m</span></div>
        <div class="ar">${{m.name_ar}}</div>
        <div class="meta">${{m.id}} · ${{m.style}} · ${{m.era}} · ${{m.tris.toLocaleString()}} tris · ${{m.vram}} MB · ${{extra}}</div>
        <div class="tags">${{m.tags.slice(0,5).map(t => `<span class="tag">#${{t}}</span>`).join("")}}${{kids ? `<span class="tag" style="color:var(--good)">+${{kids}} derived</span>` : ""}}</div>
        <div class="actions">
          <button class="${{picks.has(m.id) ? "primary" : ""}}" onclick="togglePick('${{m.id}}')">${{picks.has(m.id) ? "Picked ✓" : "Pick"}}</button>
          ${{(m.kind !== "kits" && m.kind !== "places") ? `<button onclick="openViewer('${{m.id}}')">👁 3D</button>` : ""}}
          <button onclick="openTree('${{m.id}}')">🌳</button>
          <button onclick="navigator.clipboard.writeText('${{m.id}}')">ID</button>
        </div>
      </div>`;
    frag.appendChild(card);
  }});
  grid.appendChild(frag);
}}
["q","style","kind","era","sort"].forEach(id => $(id).addEventListener("input", render));
updateDock();
render();
</script>
</body>
</html>
"""
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Generated standalone HTML catalog: docs/catalog.html ({os.path.getsize(OUT)/1024:.1f} KB, {len(compact['models'])} models, lineage embedded)")


if __name__ == "__main__":
    main()
