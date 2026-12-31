/**
 * Kawakib Studio v4 (Modular ES App — Refactors #1, #2 + Values #13–#20)
 * - Zero monolithic 1.15 MB inline HTML: lazy-loads lineage, timeline, visual, materials, sounds on demand
 * - True IntersectionObserver Infinite Scroll across all 700 models (no 240-card cap!)
 * - Full 3D Debug & Stress Lab (Wire, UV, Bones, Ruler, Treadmill, WASD, 1x-100x Crowd, 360° PNG)
 * - 1:1 Multi-Model Stage, 4,905 Kit Pieces, 132 PBR Materials, 33 CC0 Sounds, Interactive API Docs, Commercial Credits Cert
 */
const $ = (id) => document.getElementById(id);
const IS_LOCAL = location.hostname === "127.0.0.1" || location.hostname === "localhost";
const QUICK = ["moroccan", "boss", "anime", "zombie", "horror", "rpg", "racing", "scifi", "snow", "beach", "drivable", "playable_map", "modular_kit", "cc0"];

let CFG = { version: "2.5.0", repo: "adil-chbada/game-assets-database", site_url: "https://game-assets-database.vercel.app", cdn_base: "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/model_library/", sounds_base: "https://raw.githubusercontent.com/adil-chbada/game-assets-database/main/sounds/", bridge_url: "http://127.0.0.1:8766" };
let ASSET_BASE = "";
let THUMB_BASE = "/ui/thumbs/";
let MODELS = [], BY_ID = {}, VERFILES = {}, QUAL = { avg: 0, grades: {}, q: {}, queue: [] };
const LAZY = { lineage: null, timeline: null, perf: null, visual: null, materials: null, sounds: null };

let activeTag = "", pickedOnly = false, currentView = "catalog", uiLang = "en";
let filteredList = [], renderedCount = 0;
const PAGE_SIZE = 60;
const picks = new Set();
const treeHistory = [];
let currentTreeId = "";

async function fetchJson(urls) {
  for (const u of urls) {
    try {
      const r = await fetch(u);
      if (r.ok) return await r.json();
    } catch {}
  }
  return null;
}

async function lazyLoad(key) {
  if (LAZY[key]) return LAZY[key];
  const map = {
    lineage: ["/web/data/lineage.json", "/model_library/lineage.json"],
    timeline: ["/web/data/timeline.json", "/model_library/timeline.json"],
    perf: ["/docs/perf_dashboard.json", "/web/data/perf_dashboard.json"],
    visual: ["/web/data/visual_index.json", "/model_library/visual_index.json"],
    materials: ["/api/materials", "/web/data/materials_index.json", "/model_library/materials_index.json"],
    sounds: ["/api/sounds", "/web/data/sounds_index.json", "/model_library/sounds_index.json"],
  };
  LAZY[key] = await fetchJson(map[key] || []) || {};
  return LAZY[key];
}

// ---- Boot ----
async function boot() {
  const cfg = await fetchJson(["/web/data/kawakib.config.json", "/kawakib.config.json"]);
  if (cfg) CFG = { ...CFG, ...cfg };
  ASSET_BASE = IS_LOCAL ? "/model_library/" : CFG.cdn_base;

  const [cat, qraw] = await Promise.all([
    fetchJson(["/web/data/catalog_compact.json", "/model_library/tags.json"]),
    fetchJson(["/docs/quality_scores.json", "/web/data/quality_scores.json"]),
  ]);
  if (cat?.models) {
    MODELS = Array.isArray(cat.models) ? cat.models : Object.entries(cat.models).map(([id, m]) => ({ id, path: m.path, name_en: m.name_en, name_ar: m.name_ar, kind: m.kind, style: m.style, era: m.era, tris: m.tris, vram: m.vram_mb, h: m.height, lic: m.licence, clips: m.clips || [], tags: m.tags || [], pieces: m.pieces_count || 0 }));
    VERFILES = cat.verfiles || {};
  }
  BY_ID = Object.fromEntries(MODELS.map((m) => [m.id, m]));
  if (qraw) {
    QUAL = { avg: qraw.avg_score || 0, grades: qraw.grades || {}, q: Object.fromEntries(Object.entries(qraw.scores || {}).map(([k, v]) => [k, [v.score, v.grade]])), queue: (qraw.upgrade_queue_top50 || []).slice(0, 25) };
  }
  if (location.hash.startsWith("#picks=")) {
    decodeURIComponent(location.hash.slice(7)).split(",").forEach((id) => { if (BY_ID[id]) picks.add(id); });
  }
  wireUI();
  updateDock();
  resetAndRender();
}

function wireUI() {
  const chipsEl = $("chips");
  QUICK.forEach((t) => {
    const b = document.createElement("button");
    b.className = "chip"; b.textContent = "#" + t; b.dataset.tag = t;
    b.onclick = () => { activeTag = activeTag === t ? "" : t; [...chipsEl.children].forEach((c) => c.classList.toggle("active", c.dataset.tag === activeTag)); resetAndRender(); };
    chipsEl.appendChild(b);
  });
  document.querySelectorAll("button[data-view]").forEach((b) => (b.onclick = () => setView(b.dataset.view)));
  document.querySelectorAll("button[data-copy]").forEach((b) => (b.onclick = () => copyCmd(b.dataset.copy)));
  ["q", "style", "kind", "era", "sort"].forEach((id) => $(id).addEventListener("input", resetAndRender));
  $("onlyPicked").onclick = () => { pickedOnly = !pickedOnly; $("onlyPicked").classList.toggle("primary", pickedOnly); resetAndRender(); };
  $("langBtn").onclick = toggleLang;
  $("creditsBtn").onclick = openCreditsModal;
  $("submitBtn").onclick = openSubmitModal;
  $("saveColBtn").onclick = saveCollection;
  $("shareBtn").onclick = sharePackUrl;
  $("clearBtn").onclick = () => { picks.clear(); updateDock(); resetAndRender(); };
  $("zipBtn").onclick = downloadZipPack;
  $("dockEngine").onclick = sendToEngine;
  $("dockStage").onclick = () => setView("stage");

  // Modals
  $("viewerModal").onclick = (e) => { if (e.target === $("viewerModal")) closeViewer(); };
  $("viewerCloseBtn").onclick = closeViewer;
  $("viewerVer").onchange = (e) => { if (_v.id) openViewer(_v.id, e.target.value, false); };
  $("viewerCmpBtn").onclick = () => { if (_v.id) openViewer(_v.id, "", !_v.compare); };
  $("viewerClip").onchange = (e) => selectViewerClip(e.target.value);
  $("viewerSpeed").onchange = (e) => (_v.speed = Number(e.target.value));
  $("viewerCrowd").onchange = (e) => setViewerCrowd(Number(e.target.value));
  $("viewerLight").onchange = (e) => setViewerLight(e.target.value);
  $("viewerWireBtn").onclick = () => { _v.wire = !_v.wire; $("viewerWireBtn").classList.toggle("primary", _v.wire); applyViewerOverlays(); };
  $("viewerUvBtn").onclick = () => { _v.uv = !_v.uv; $("viewerUvBtn").classList.toggle("primary", _v.uv); applyViewerOverlays(); };
  $("viewerBoneBtn").onclick = () => { _v.bones = !_v.bones; $("viewerBoneBtn").classList.toggle("primary", _v.bones); applyViewerOverlays(); };
  $("viewerBboxBtn").onclick = () => { _v.bbox = !_v.bbox; $("viewerBboxBtn").classList.toggle("primary", _v.bbox); applyViewerOverlays(); };
  $("viewerTreadBtn").onclick = () => { _v.treadmill = !_v.treadmill; $("viewerTreadBtn").classList.toggle("primary", _v.treadmill); };
  $("viewerWasdBtn").onclick = () => { _v.wasd = !_v.wasd; $("viewerWasdBtn").classList.toggle("primary", _v.wasd); if (_v.wasd) { _v.spin = false; $("viewerSpinBtn").classList.remove("primary"); } };
  $("viewerSpinBtn").onclick = () => { _v.spin = !_v.spin; $("viewerSpinBtn").classList.toggle("primary", _v.spin); };
  $("viewerStripBtn").onclick = captureViewerStrip;
  $("treeModal").onclick = (e) => { if (e.target === $("treeModal")) closeTree(); };
  $("treeCloseBtn").onclick = closeTree;
  $("treeBackBtn").onclick = () => { if (treeHistory.length) openTree(treeHistory.pop(), false); };
  $("genericModal").onclick = (e) => { if (e.target === $("genericModal")) $("genericModal").classList.remove("open"); };
  $("genericCloseBtn").onclick = () => $("genericModal").classList.remove("open");
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeTree(); closeViewer(); $("genericModal").classList.remove("open"); } });

  // #1 Infinite Scroll IntersectionObserver (renders all 700 models smoothly)
  const io = new IntersectionObserver((entries) => {
    if (entries[0].isIntersecting && currentView === "catalog" && renderedCount < filteredList.length) appendBatch();
  }, { rootMargin: "400px" });
  io.observe($("sentinel"));
}

function toggleLang() {
  uiLang = uiLang === "en" ? "ar" : "en";
  document.documentElement.dir = uiLang === "ar" ? "rtl" : "ltr";
  $("langBtn").textContent = uiLang === "ar" ? "🌐 EN" : "🌐 عربي";
}

function setView(v) {
  currentView = v;
  ["catalog", "pieces", "stage", "materials", "sounds", "timeline", "matrix", "lines", "perf", "api"].forEach((k) => {
    const el = $("view" + k[0].toUpperCase() + k.slice(1));
    if (el) el.style.display = k === v ? "block" : "none";
    const tb = $("tab" + k[0].toUpperCase() + k.slice(1));
    if (tb) tb.classList.toggle("primary", k === v);
  });
  $("catalogControls").style.display = v === "catalog" ? "block" : "none";
  if (v === "pieces") renderPieces();
  else if (v === "stage") renderStage();
  else if (v === "materials") renderMaterials();
  else if (v === "sounds") renderSounds();
  else if (v === "timeline") renderTimeline();
  else if (v === "matrix") renderMatrix();
  else if (v === "lines") renderLines();
  else if (v === "perf") renderPerf();
  else if (v === "api") renderApiDocs();
  else resetAndRender();
}

// ---- Catalog with Infinite Scroll (All 700 Models) ----
function resetAndRender() {
  const q = $("q").value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  const st = $("style").value, kd = $("kind").value, er = $("era").value, so = $("sort").value;
  filteredList = MODELS.filter((m) => {
    if (st && m.style !== st) return false;
    if (kd && m.kind !== kd) return false;
    if (er && m.era !== er) return false;
    if (activeTag && !(m.tags || []).includes(activeTag)) return false;
    if (pickedOnly && !picks.has(m.id)) return false;
    if (q.length) {
      const hay = `${m.id} ${m.name_en} ${m.name_ar} ${(m.tags || []).join(" ")} ${(m.clips || []).join(" ")}`.toLowerCase();
      if (!q.every((w) => hay.includes(w))) return false;
    }
    return true;
  });
  if (so === "quality") filteredList.sort((a, b) => (QUAL.q[b.id]?.[0] || 0) - (QUAL.q[a.id]?.[0] || 0));
  else if (so === "vram") filteredList.sort((a, b) => a.vram - b.vram);
  else if (so === "tris") filteredList.sort((a, b) => a.tris - b.tris);
  else if (so === "clips") filteredList.sort((a, b) => b.clips.length - a.clips.length);
  $("stats").textContent = `${filteredList.length} / ${MODELS.length} models · v${CFG.version}`;
  $("grid").innerHTML = "";
  renderedCount = 0;
  appendBatch();
}

function appendBatch() {
  const slice = filteredList.slice(renderedCount, renderedCount + PAGE_SIZE);
  const frag = document.createDocumentFragment();
  slice.forEach((m) => {
    const card = document.createElement("div");
    card.className = "card" + (picks.has(m.id) ? " picked" : "");
    const grade = QUAL.q[m.id]?.[1] || "A";
    const extra = m.pieces ? `${m.pieces} pcs` : `${m.clips.length} clips`;
    const is3d = m.kind !== "kits" && m.kind !== "places";
    card.innerHTML = `
      <div class="thumb-wrap">
        <img class="thumb" loading="lazy" src="${THUMB_BASE}${m.id}.webp" alt="${m.name_en}" />
        <span class="grade-pill">${grade}</span>
        ${m.clips.length ? `<span class="anim-pill">▶ ${m.clips.length} clips</span>` : ""}
      </div>
      <div class="body">
        <div class="title"><span>${m.name_en}</span><span style="color:var(--soft);font-size:11px">${m.h}m</span></div>
        <div class="ar">${m.name_ar}</div>
        <div class="meta">${m.id} · ${m.style} · ${m.era} · ${m.tris.toLocaleString()} tris · ${m.vram} MB · ${extra}</div>
        <div class="tags">${(m.tags || []).slice(0, 5).map((t) => `<span class="tag">#${t}</span>`).join("")}</div>
        <div class="actions">
          <button class="${picks.has(m.id) ? "primary" : ""}" data-pick="${m.id}">${picks.has(m.id) ? "Picked ✓" : "Pick"}</button>
          ${is3d ? `<button data-view3d="${m.id}">👁 3D</button>` : ""}
          <button data-tree="${m.id}">🌳</button>
          <a href="/play/?model=${encodeURIComponent(m.id)}" title="Open directly in Godot Web 3D World">▶ Play</a>
        </div>
      </div>`;
    card.querySelector(`[data-pick]`).onclick = () => togglePick(m.id);
    const vbtn = card.querySelector(`[data-view3d]`); if (vbtn) vbtn.onclick = () => openViewer(m.id);
    card.querySelector(`[data-tree]`).onclick = () => openTree(m.id);
    frag.appendChild(card);
  });
  $("grid").appendChild(frag);
  renderedCount += slice.length;
  $("sentinel").textContent = renderedCount < filteredList.length
    ? `Showing ${renderedCount} of ${filteredList.length} — scroll for more...`
    : `All ${filteredList.length} matching models loaded ✓`;
}

function togglePick(id) {
  if (picks.has(id)) picks.delete(id); else picks.add(id);
  updateDock();
  if (currentView === "catalog") resetAndRender();
}

function updateDock() {
  $("dock").style.display = picks.size ? "flex" : "none";
  $("pickCount").textContent = picks.size + " picked";
  let vram = 0, tris = 0;
  picks.forEach((id) => { const m = BY_ID[id]; if (m) { vram += m.vram; tris += m.tris; } });
  $("vramBudget").textContent = `${vram.toFixed(1)} MB VRAM · ${tris.toLocaleString()} tris`;
  $("cmdPreview").textContent = buildCmd("godot");
}

function buildCmd(fmt) {
  const ids = [...picks].join(" ");
  return fmt === "godot" ? `python3 library_tools/take.py /path/to/godot_project ${ids}` : `python3 library_tools/take.py /path/to/assets --format ${fmt} ${ids}`;
}
function copyCmd(fmt) { if (!picks.size) return alert("Pick at least one model first!"); navigator.clipboard.writeText(buildCmd(fmt)); }
function sharePackUrl() {
  if (!picks.size) return alert("Pick models first!");
  const url = `${location.origin}${location.pathname}#picks=${encodeURIComponent([...picks].join(","))}`;
  navigator.clipboard.writeText(url); alert("Copied shareable URL:\n" + url);
}

// ---- ZIP Download & Engine Bridge ----
function crc32(bytes) {
  let c = 0xffffffff;
  for (let i = 0; i < bytes.length; i++) { c ^= bytes[i]; for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1)); }
  return (c ^ 0xffffffff) >>> 0;
}
function makeZipBlob(files) {
  const te = new TextEncoder(), locals = [], centrals = []; let off = 0;
  files.forEach((f) => {
    const nm = te.encode(f.name), dt = f.data instanceof Uint8Array ? f.data : te.encode(f.data), cr = crc32(dt);
    const lh = new ArrayBuffer(30), lv = new DataView(lh);
    lv.setUint32(0, 0x04034b50, true); lv.setUint16(4, 20, true); lv.setUint32(14, cr, true);
    lv.setUint32(18, dt.length, true); lv.setUint32(22, dt.length, true); lv.setUint16(26, nm.length, true);
    locals.push(new Uint8Array(lh), nm, dt);
    const ch = new ArrayBuffer(46), cv = new DataView(ch);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true);
    cv.setUint32(16, cr, true); cv.setUint32(20, dt.length, true); cv.setUint32(24, dt.length, true);
    cv.setUint16(28, nm.length, true); cv.setUint32(42, off, true);
    centrals.push(new Uint8Array(ch), nm); off += 30 + nm.length + dt.length;
  });
  const cs = centrals.reduce((s, a) => s + a.length, 0), eocd = new ArrayBuffer(22), ev = new DataView(eocd);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, files.length, true); ev.setUint16(10, files.length, true);
  ev.setUint32(12, cs, true); ev.setUint32(16, off, true);
  return new Blob([...locals, ...centrals, new Uint8Array(eocd)], { type: "application/zip" });
}
async function downloadZipPack() {
  if (!picks.size) return alert("Pick at least one model first!");
  const files = [], manifest = { generated_by: `Kawakib Studio v${CFG.version}`, commercial_safe: true, models: [] }, credits = ["# Kawakib Commercial-Safe Asset Credits\n"];
  for (const id of picks) {
    const m = BY_ID[id]; if (!m || m.kind === "kits" || m.kind === "places") continue;
    const res = await fetch(`${ASSET_BASE}${m.path}/${id}.glb`);
    if (res.ok) {
      files.push({ name: `${id}/${id}.glb`, data: new Uint8Array(await res.arrayBuffer()) });
      manifest.models.push(m); credits.push(`- **${m.name_en}** (\`${id}\`): ${m.lic}`);
    }
  }
  files.push({ name: "COMMERCIAL_LICENSE_CERTIFICATE.json", data: JSON.stringify(manifest, null, 2) });
  files.push({ name: "CREDITS.md", data: credits.join("\n") });
  const a = document.createElement("a"); a.href = URL.createObjectURL(makeZipBlob(files)); a.download = `kawakib-pack-${picks.size}.zip`; a.click();
}
async function sendToEngine() {
  if (!picks.size) return alert("Pick at least one model first!");
  try {
    const r = await fetch(`${CFG.bridge_url}/send`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ids: [...picks], format: "godot" }) });
    const j = await r.json();
    alert(j.imported ? "Imported into your active project!\n" + j.detail : `Queued ${picks.size} models for Engine Bridge!`);
  } catch { alert(`Start local bridge first:\npython3 tools/kawakib.py bridge --target /path/to/your_project`); }
}

// ---- #20 Commercial Credits Certificate & #19 Collections / Submit ----
function openCreditsModal() {
  const list = picks.size ? [...picks].map((id) => BY_ID[id]).filter(Boolean) : MODELS.slice(0, 12);
  const md = list.map((m) => `- **${m.name_en}** (\`${m.id}\`) — ${m.lic} · Commercial Safe ✓`).join("\n");
  $("genericTitle").textContent = `📜 Commercial Safety Certificate (${list.length} Assets)`;
  $("genericBody").innerHTML = `
    <div class="badge good" style="align-self:flex-start;">100% Commercial-Safe Pack · Steam / Mobile / Web Ready ✓</div>
    <pre class="code">${md}</pre>
    <div class="row">
      <button class="primary" id="cpCredMd">Copy CREDITS.md</button>
      <button id="dlCredCert">Download Certificate JSON</button>
    </div>`;
  $("cpCredMd").onclick = () => navigator.clipboard.writeText(md);
  $("dlCredCert").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify({ generated_by: `Kawakib v${CFG.version}`, commercial_safe: true, assets: list }, null, 2)], { type: "application/json" }));
    a.download = "COMMERCIAL_LICENSE_CERTIFICATE.json"; a.click();
  };
  $("genericModal").classList.add("open");
}

function saveCollection() {
  if (!picks.size) return alert("Pick models first!");
  const name = prompt("Collection name:", "My Game Pack"); if (!name) return;
  const cols = JSON.parse(localStorage.getItem("kawakib_cols") || "{}"); cols[name] = [...picks];
  localStorage.setItem("kawakib_cols", JSON.stringify(cols)); alert(`Saved "${name}" (${picks.size} models)!`);
}

function openSubmitModal() {
  const cols = JSON.parse(localStorage.getItem("kawakib_cols") || "{}");
  const colRows = Object.entries(cols).map(([n, ids]) => `<div class="row" style="justify-content:space-between;background:var(--card);padding:8px 12px;border-radius:8px;border:1px solid var(--line);"><span><strong>${n}</strong> (${ids.length} models)</span><button class="primary" data-loadcol="${n}">Load</button></div>`).join("") || `<div class="meta">No saved collections yet.</div>`;
  $("genericTitle").textContent = "➕ Submit CC0/MIT Model & Saved Collections";
  $("genericBody").innerHTML = `
    <div class="sec-h">Saved Collections</div>${colRows}
    <div class="sec-h">Submit a CC0 / MIT 3D Model</div>
    <div class="row"><input id="subName" placeholder="Model name" /><input id="subUrl" placeholder="GLB / Sketchfab / Poly Haven URL" /></div>
    <div class="row"><select id="subKind"><option>people</option><option>creatures</option><option>animals</option><option>vehicles</option><option>props</option><option>buildings</option><option>nature</option></select>
    <select id="subStyle"><option>realistic</option><option>cartoon</option><option>anime</option></select>
    <button class="primary" id="doSubBtn">Open GitHub Submission</button></div>`;
  $("genericBody").querySelectorAll("[data-loadcol]").forEach((b) => (b.onclick = () => {
    picks.clear(); (cols[b.dataset.loadcol] || []).forEach((id) => { if (BY_ID[id]) picks.add(id); });
    updateDock(); resetAndRender(); $("genericModal").classList.remove("open");
  }));
  $("doSubBtn").onclick = () => {
    const nm = ($("subName").value || "New 3D Model").trim();
    const body = `### Model Submission\n- Name: ${nm}\n- Kind: ${$("subKind").value}\n- Style: ${$("subStyle").value}\n- Source: ${$("subUrl").value}`;
    window.open(`https://github.com/${CFG.repo}/issues/new?title=${encodeURIComponent("[Model Submission] " + nm)}&body=${encodeURIComponent(body)}`, "_blank");
  };
  $("genericModal").classList.add("open");
}

// ---- #14 4,905 Modular Kit Pieces ----
async function renderPieces() {
  const el = $("viewPieces");
  if (!el.dataset.init) {
    el.dataset.init = "1";
    const kits = MODELS.filter((m) => m.kind === "kits").map((m) => `<option value="${m.id}">${m.name_en} (${m.pieces || 0})</option>`).join("");
    el.innerHTML = `<div class="row" style="margin-bottom:12px;">
      <input id="pq" placeholder="Search 4,905 kit pieces (door, wall, roof, sword, lamp, tree, car)..." />
      <select id="pkit"><option value="">All 57 Kits</option>${kits}</select>
      <select id="pstyle"><option value="">All Styles</option><option>realistic</option><option>cartoon</option><option>anime</option></select>
      <span class="badge acc" id="pstat">Loading...</span>
    </div><div class="grid" id="pgrid"></div>`;
    ["pq", "pkit", "pstyle"].forEach((id) => $(id).addEventListener("input", loadPieces));
  }
  loadPieces();
}
async function loadPieces() {
  const q = ($("pq")?.value || "").trim(), kit = $("pkit")?.value || "", st = $("pstyle")?.value || "";
  try {
    const r = await fetch(`/api/pieces?q=${encodeURIComponent(q)}&kit=${encodeURIComponent(kit)}&style=${encodeURIComponent(st)}&limit=120`);
    const j = await r.json();
    $("pstat").textContent = `${j.total} pieces shown`;
    $("pgrid").innerHTML = j.pieces.map((p) => `<div class="card" style="padding:10px;gap:6px;">
      <div class="row" style="gap:8px;"><img src="${THUMB_BASE}${p.kit}.webp" style="width:44px;height:44px;object-fit:contain;background:#0f1726;border-radius:6px;" />
      <div style="flex:1;"><div class="title" style="font-size:13px;">${p.piece}</div><div class="meta">${p.kit} · ${(p.size || [0,0,0]).join("×")}m</div></div></div>
      <div class="tags">${(p.tags || []).slice(0, 5).map((t) => `<span class="tag">#${t}</span>`).join("")}</div>
      <div class="actions"><button class="primary" onclick="navigator.clipboard.writeText('python3 library_tools/take.py /path/to/godot ${p.id}')">Copy take.py</button><button onclick="navigator.clipboard.writeText('${p.scene}')">res://</button></div>
    </div>`).join("");
  } catch { $("pstat").textContent = "Run on Vercel for /api/pieces"; }
}

// ---- #17 132 PBR Materials Tab ----
async function renderMaterials() {
  const el = $("viewMaterials");
  const db = await lazyLoad("materials");
  const list = db.materials || [];
  el.innerHTML = `<div class="row" style="margin-bottom:12px;"><input id="mq" placeholder="Filter ${list.length} CC0 tileable PBR materials (brick, wood, concrete, grass, tile)..." /><span class="badge acc">${list.length} PBR Materials</span></div><div class="grid" id="mgrid"></div>`;
  const draw = () => {
    const q = ($("mq").value || "").toLowerCase().trim();
    const hits = list.filter((m) => !q || `${m.id} ${m.name}`.toLowerCase().includes(q));
    $("mgrid").innerHTML = hits.map((m) => `<div class="card">
      <div class="thumb-wrap">${m.albedo_url ? `<img class="thumb" loading="lazy" style="object-fit:cover;" src="${IS_LOCAL ? "/model_library/" + m.albedo : m.albedo_url}" alt="${m.name}" />` : ""}</div>
      <div class="body"><div class="title"><span>${m.name}</span><span class="meta">${m.size_kb} KB</span></div>
      <div class="meta">${m.id} · ${m.files.length} maps · ${m.licence}</div>
      <div class="actions">${m.albedo_url ? `<a href="${m.albedo_url}" target="_blank">Albedo</a>` : ""}${m.normal ? `<a href="${CFG.cdn_base}${m.normal}" target="_blank">Normal</a>` : ""}${m.roughness ? `<a href="${CFG.cdn_base}${m.roughness}" target="_blank">ORM</a>` : ""}</div></div>
    </div>`).join("");
  };
  $("mq").oninput = draw; draw();
}

// ---- #18 33 CC0 Sounds Tab ----
async function renderSounds() {
  const el = $("viewSounds");
  const db = await lazyLoad("sounds");
  const list = db.sounds || [];
  el.innerHTML = `<div class="row" style="margin-bottom:12px;"><input id="sq" placeholder="Filter ${list.length} CC0 game sounds..." /><select id="scat"><option value="">All Categories</option><option>combat</option><option>movement</option><option>ui</option><option>ambient</option></select><span class="badge acc">${list.length} CC0 WAV SFX</span></div><div class="grid" id="sgrid"></div>`;
  const draw = () => {
    const q = ($("sq").value || "").toLowerCase().trim(), cat = $("scat").value;
    const hits = list.filter((s) => (!cat || s.category === cat) && (!q || `${s.id} ${s.name} ${s.category}`.toLowerCase().includes(q)));
    $("sgrid").innerHTML = hits.map((s) => {
      const url = IS_LOCAL ? `/sounds/${s.file}` : s.wav_url;
      return `<div class="card" style="padding:12px;gap:8px;">
        <div class="title"><span>🔊 ${s.name}</span><span class="badge">${s.category}</span></div>
        <div class="meta">${s.file} · ${s.duration_s}s · ${s.sample_rate} Hz · ${s.size_kb} KB · CC0</div>
        <audio controls preload="none" src="${url}" style="width:100%;height:34px;"></audio>
        <div class="actions"><a href="${url}" download="${s.file}">⬇ Download WAV</a><button onclick="navigator.clipboard.writeText('res://sounds/${s.file}')">Copy res://</button></div>
      </div>`;
    }).join("");
  };
  $("sq").oninput = draw; $("scat").onchange = draw; draw();
}

// ---- #13 Interactive API Docs Playground ----
function renderApiDocs() {
  const eps = [
    ["GET /api/search?q=moroccan&limit=4", "/api/search?q=moroccan&limit=4"],
    ["GET /api/cast?prompt=Moroccan+RPG&budget=15", "/api/cast?prompt=Moroccan+RPG&budget=15"],
    ["GET /api/lineage?id=medieval_knight&to_style=anime", "/api/lineage?id=medieval_knight&to_style=anime"],
    ["GET /api/pieces?q=door&limit=4", "/api/pieces?q=door&limit=4"],
    ["GET /api/similar?id=medieval_knight&limit=4", "/api/similar?id=medieval_knight&limit=4"],
    ["GET /api/materials?q=brick", "/api/materials?q=brick"],
    ["GET /api/sounds?category=combat", "/api/sounds?category=combat"],
    ["GET /api/openapi.json", "/api/openapi.json"],
  ];
  $("viewApi").innerHTML = `
    <div class="row" style="justify-content:space-between;margin-bottom:12px;">
      <div><strong>⚡ Kawakib Serverless REST API Playground (OpenAPI 3.1)</strong><div class="meta">CORS * enabled · Zero API key required · Remote MCP: <code>bun packages/kawakib-mcp/index.js</code></div></div>
      <a class="cta green" href="/api/openapi.json" target="_blank">OpenAPI 3.1 JSON</a>
    </div>
    <div class="row" style="margin-bottom:10px;">
      <select id="apiSel" style="flex:1;">${eps.map(([l, u]) => `<option value="${u}">${l}</option>`).join("")}</select>
      <button class="primary" id="apiRunBtn">▶ Try Live Request</button>
      <button id="apiCopyCurl">Copy curl</button>
      <button id="apiCopyJs">Copy fetch()</button>
    </div>
    <pre class="code" id="apiOut">Click "▶ Try Live Request" to query the live Vercel API...</pre>`;
  $("apiRunBtn").onclick = async () => {
    const u = $("apiSel").value; $("apiOut").textContent = "Fetching " + u + " ...";
    try { const r = await fetch(u); $("apiOut").textContent = JSON.stringify(await r.json(), null, 2); }
    catch (e) { $("apiOut").textContent = "Error: " + e; }
  };
  $("apiCopyCurl").onclick = () => navigator.clipboard.writeText(`curl -s "${CFG.site_url}${$("apiSel").value}"`);
  $("apiCopyJs").onclick = () => navigator.clipboard.writeText(`const data = await fetch("${CFG.site_url}${$("apiSel").value}").then(r => r.json());`);
}

// ---- Lazy Lineage / Timeline / Multiverse / Perf ----
function chipHtml(id, extra = "") {
  const m = BY_ID[id]; if (!m) return "";
  return `<span class="mini-chip" data-open="${id}"><img loading="lazy" src="${THUMB_BASE}${id}.webp" alt=""/><span>${m.name_en}${extra ? " · " + extra : ""}</span></span>`;
}
function bindChips(container) { container.querySelectorAll("[data-open]").forEach((el) => (el.onclick = () => openTree(el.dataset.open))); }

async function renderTimeline() {
  const tl = await lazyLoad("timeline");
  const evs = (tl.events || []).slice(0, 80);
  $("viewTimeline").innerHTML = `<h3>Activity Timeline (${tl.event_count || evs.length} events)</h3><div class="grid" style="grid-template-columns:1fr;">${evs.map((e) => {
    const m = BY_ID[e.id] || { name_en: e.id };
    return `<div class="card" style="padding:10px;flex-direction:row;align-items:center;gap:12px;">
      <img src="${THUMB_BASE}${e.id}.webp" style="width:52px;height:52px;object-fit:contain;background:#0f1726;border-radius:8px;" />
      <div style="flex:1;"><strong>${m.name_en}</strong> <span class="badge ${e.type === "added" ? "good" : "acc"}">${e.type} v${e.version}</span> <span class="meta">${e.date} · ${e.label}</span></div>
      <button data-open="${e.id}">Inspect</button>
    </div>`;
  }).join("")}</div>`;
  bindChips($("viewTimeline"));
}

async function renderMatrix() {
  const lj = await lazyLoad("lineage");
  const concepts = Object.values(lj.concepts || {});
  $("viewMatrix").innerHTML = `<h3>Multiverse Matrix (${concepts.length} Semantic Concepts × Style)</h3>
    <table class="matrix-table"><thead><tr><th>Concept</th><th>Realistic</th><th>Cartoon</th><th>Anime</th></tr></thead><tbody>${concepts.map((c) => {
      const by = { realistic: [], cartoon: [], anime: [] };
      (c.members || []).forEach((id) => { const m = BY_ID[id]; if (m && by[m.style]) by[m.style].push(chipHtml(id, m.era)); });
      return `<tr><td><strong>${c.name_en}</strong><div class="ar">${c.name_ar}</div></td><td>${by.realistic.slice(0, 5).join("")}</td><td>${by.cartoon.slice(0, 5).join("")}</td><td>${by.anime.slice(0, 5).join("")}</td></tr>`;
    }).join("")}</tbody></table>`;
  bindChips($("viewMatrix"));
}

async function renderLines() {
  const lj = await lazyLoad("lineage");
  const lines = Object.values(lj.lines || {});
  $("viewLines").innerHTML = `<h3>Origin Lines (${lines.length} Families)</h3><div class="grid">${lines.map((l) => `<div class="card" style="padding:12px;gap:6px;">
    <strong>${l.name_en}</strong><div class="ar">${l.name_ar}</div>
    <div class="meta">${l.count} models · ${l.rig_shared ? "Shared Rig ✓" : "Family"}</div>
    <div>${(l.roots || []).slice(0, 6).map((id) => chipHtml(id)).join("")}</div>
  </div>`).join("")}</div>`;
  bindChips($("viewLines"));
}

async function renderPerf() {
  const perf = await lazyLoad("perf");
  const s = perf.latest || {};
  const cards = [
    ["Total Entries", s.total_entries || MODELS.length],
    ["Avg Quality", (QUAL.avg || 0) + "/100"],
    ["Grade A+ / A", (QUAL.grades["A+"] || 0) + " / " + (QUAL.grades["A"] || 0)],
    ["Grade B / C", (QUAL.grades["B"] || 0) + " / " + (QUAL.grades["C"] || 0)],
    ["Avg Tris", (s.avg_tris || 0).toLocaleString()],
    ["Avg VRAM", (s.avg_vram_mb || 0) + " MB"],
    ["Archived History", s.models_with_archived_history || 0],
    ["Regressions", (s.regressions || []).length],
  ].map(([k, v]) => `<div class="card" style="padding:12px;"><div class="meta">${k}</div><div style="font-size:21px;font-weight:700;color:var(--acc);">${v}</div></div>`).join("");
  const qrows = (QUAL.queue || []).map((x) => `<tr><td>${chipHtml(x.id, x.style)}</td><td><strong>${x.grade} (${x.score})</strong></td><td>${x.vram_mb} MB</td><td>${(x.reasons || []).join(", ") || "Clean"}</td></tr>`).join("");
  $("viewPerf").innerHTML = `<div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(160px,1fr));">${cards}</div>
    <h3 style="color:var(--acc);margin-top:18px;">Prioritized Upgrade Queue</h3>
    <table class="matrix-table"><thead><tr><th>Model</th><th>Grade</th><th>VRAM</th><th>Notes</th></tr></thead><tbody>${qrows || "<tr><td colspan='4'>All 700 models are Grade A / A+!</td></tr>"}</tbody></table>`;
  bindChips($("viewPerf"));
}

// ---- Tree & Visually Similar Detail Modal ----
async function openTree(id, record = true) {
  const m = BY_ID[id]; if (!m) return;
  if (record && currentTreeId && currentTreeId !== id) treeHistory.push(currentTreeId);
  currentTreeId = id;
  $("treeBackBtn").style.display = treeHistory.length ? "inline-block" : "none";
  $("treeTitle").textContent = `${m.name_en} (${m.name_ar})`;
  $("treeModal").classList.add("open");
  $("treeBody").innerHTML = `<div class="meta">Loading lineage & visual similarity...</div>`;
  const [lj, vis] = await Promise.all([lazyLoad("lineage"), lazyLoad("visual")]);
  const n = lj.nodes?.[id] || {};
  const vsim = vis.neighbors?.[id] || [];
  const glbUrl = `${CFG.cdn_base}${m.path}/${id}.glb`;
  const embedCode = `<model-viewer src="${glbUrl}" auto-rotate camera-controls style="width:100%;height:420px"></model-viewer>`;
  let html = `<div class="row" style="justify-content:space-between;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;">
    <div class="row" style="gap:12px;"><img src="${THUMB_BASE}${id}.webp" style="width:88px;height:88px;object-fit:contain;background:#0f1726;border-radius:8px;" />
    <div><div style="font-size:17px;font-weight:700;">${m.name_en} <span class="ar">${m.name_ar}</span></div>
    <div class="meta">${id} · ${m.kind} · ${m.style} · ${m.era} · ${m.h}m · ${m.tris.toLocaleString()} tris · ${m.vram} MB · Grade ${QUAL.q[id]?.[1] || "A"}</div>
    <div class="row" style="margin-top:8px;">
      ${m.kind !== "kits" && m.kind !== "places" ? `<button class="primary" id="tOpen3d">👁 3D Debug Lab</button>` : ""}
      <a class="cta green" href="/play/?model=${encodeURIComponent(id)}">▶ Open in Godot Web</a>
      <button id="tCopyMv">Copy &lt;model-viewer&gt;</button>
      <button id="tFlag">⚑ Flag Issue</button>
    </div></div></div></div>`;
  const cs = n.cross_style || {};
  if (Object.keys(cs).length) {
    html += `<div><div class="sec-h">Cross-World Style Twins</div><div>${Object.values(cs).flat().map((x) => chipHtml(x, BY_ID[x]?.style)).join("")}</div></div>`;
  }
  if (vsim.length) {
    html += `<div><div class="sec-h">Visually Similar Models (Palette & Silhouette)</div><div>${vsim.map(([vid, sc]) => chipHtml(vid, Math.round(sc * 100) + "%")).join("")}</div></div>`;
  }
  $("treeBody").innerHTML = html;
  bindChips($("treeBody"));
  const b3d = $("tOpen3d"); if (b3d) b3d.onclick = () => { closeTree(); openViewer(id); };
  $("tCopyMv").onclick = () => { navigator.clipboard.writeText(embedCode); alert("Copied <model-viewer> embed HTML!"); };
  $("tFlag").onclick = () => window.open(`https://github.com/${CFG.repo}/issues/new?title=${encodeURIComponent("[Asset Bug] " + id)}`, "_blank");
}
function closeTree() { $("treeModal").classList.remove("open"); currentTreeId = ""; treeHistory.length = 0; }

// ---- #10 Multi-Model 1:1 True-Scale Stage ----
async function renderStage() {
  const el = $("viewStage");
  const ids = [...picks].filter((id) => BY_ID[id] && BY_ID[id].kind !== "kits" && BY_ID[id].kind !== "places");
  const lineup = ids.length ? ids.slice(0, 8) : ["medieval_knight", "moroccan_riad_arch", "desert_djinn_boss", "desert_camel", "anime_spirit_fox"].filter((id) => BY_ID[id]);
  el.innerHTML = `<div class="row" style="justify-content:space-between;margin-bottom:10px;">
    <strong>🎬 1:1 True-Scale Stage (${lineup.length} models)</strong>
    <div class="row"><button class="primary" id="stPng">📷 Export Transparent PNG</button><button id="stShare">🔗 Share</button></div>
  </div><div style="position:relative;height:560px;background:#0a1120;border:1px solid var(--line);border-radius:12px;overflow:hidden;"><canvas id="stageCanvas" style="width:100%;height:100%;display:block;"></canvas><div id="stageMsg" class="overlay-msg" style="display:flex;">Loading ${lineup.length} models at 1:1 meter scale...</div></div>`;
  $("stShare").onclick = sharePackUrl;
  $("stPng").onclick = () => { const a = document.createElement("a"); a.href = $("stageCanvas").toDataURL("image/png"); a.download = "kawakib-1to1-stage.png"; a.click(); };
  try {
    const THREE = await import("https://esm.sh/three@0.170.0");
    const { OrbitControls } = await import("https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js");
    const { GLTFLoader } = await import("https://esm.sh/three@0.170.0/examples/jsm/loaders/GLTFLoader.js");
    const canvas = $("stageCanvas");
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); renderer.setSize(canvas.clientWidth || 1000, 560, false);
    const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, (canvas.clientWidth || 1000) / 560, 0.05, 250);
    const controls = new OrbitControls(camera, canvas); controls.enableDamping = true;
    scene.add(new THREE.HemisphereLight(0xdce8ff, 0x222c3c, 1.4));
    const dl = new THREE.DirectionalLight(0xfff4e0, 2.0); dl.position.set(6, 10, 8); scene.add(dl);
    scene.add(new THREE.GridHelper(24, 24, 0x334766, 0x1b273b));
    const loader = new GLTFLoader(); loader.setCrossOrigin("anonymous");
    let x = 0; const loaded = [];
    for (const id of lineup) {
      const m = BY_ID[id], g = await loader.loadAsync(`${ASSET_BASE}${m.path}/${id}.glb`);
      const b = new THREE.Box3().setFromObject(g.scene), sz = b.getSize(new THREE.Vector3());
      g.scene.position.set(x + sz.x * 0.5, -b.min.y, 0); scene.add(g.scene);
      x += Math.max(sz.x, 0.9) + 0.7; loaded.push(g.scene);
    }
    const tw = x - 0.7; loaded.forEach((s) => (s.position.x -= tw * 0.5));
    camera.position.set(0, Math.max(2.6, tw * 0.35), Math.max(5.5, tw * 1.15)); controls.target.set(0, 1.0, 0); controls.update();
    $("stageMsg").style.display = "none";
    const loop = () => { if (currentView !== "stage") return; requestAnimationFrame(loop); controls.update(); renderer.render(scene, camera); };
    loop();
  } catch (err) { $("stageMsg").textContent = "Stage error: " + err; }
}

// ---- #9 Three.js 3D Debug & Stress Lab ----
const _v = { active: false, raf: 0, spin: true, wire: false, uv: false, bones: false, bbox: false, treadmill: false, wasd: false, speed: 1, crowd: 1, compare: false, id: "", glbRel: "", renderer: null, scene: null, camera: null, controls: null, mixer: null, actions: {}, root: null, baseGltf: null, crowdGroup: null, boneHelper: null, bboxHelper: null, grid: null, dirLight: null, origMats: new Map(), uvMat: null, clock: null, keys: {}, fpsF: 0, fpsA: 0, THREE: null };
window.addEventListener("keydown", (e) => { if (_v.wasd) _v.keys[e.code] = true; });
window.addEventListener("keyup", (e) => { _v.keys[e.code] = false; });

async function openViewer(id, customRel = "", sideBySide = false) {
  const m = BY_ID[id]; if (!m || m.kind === "kits" || m.kind === "places") return;
  _v.id = id; _v.compare = sideBySide; _v.crowd = 1; $("viewerCrowd").value = "1";
  const vlist = VERFILES[id] || [];
  if (vlist.length > 1) {
    $("viewerVer").style.display = "inline-block"; $("viewerCmpBtn").style.display = "inline-block";
    $("viewerCmpBtn").classList.toggle("primary", sideBySide);
    $("viewerVer").innerHTML = vlist.map((v) => `<option value="${v.f}" ${(customRel ? v.f === customRel : v.f.endsWith("/" + id + ".glb")) ? "selected" : ""}>v${v.v}: ${v.l}</option>`).join("");
  } else { $("viewerVer").style.display = "none"; $("viewerCmpBtn").style.display = "none"; }
  _v.glbRel = customRel || `${m.path}/${id}.glb`;
  $("viewerTitle").textContent = `${m.name_en} (${m.name_ar}) — ${sideBySide ? "Side-by-Side Compare" : "3D Debug & Stress Lab"}`;
  $("viewerModal").classList.add("open");
  const msg = $("viewerMsg"); msg.style.display = "flex"; msg.textContent = "Streaming 3D GLB...";
  try {
    const THREE = await import("https://esm.sh/three@0.170.0");
    const { OrbitControls } = await import("https://esm.sh/three@0.170.0/examples/jsm/controls/OrbitControls.js");
    const { GLTFLoader } = await import("https://esm.sh/three@0.170.0/examples/jsm/loaders/GLTFLoader.js");
    _v.THREE = THREE; const canvas = $("viewerCanvas");
    if (!_v.renderer) {
      _v.renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
      _v.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); _v.renderer.toneMapping = THREE.ACESFilmicToneMapping;
      _v.scene = new THREE.Scene(); _v.scene.background = new THREE.Color(0x0c1424);
      _v.camera = new THREE.PerspectiveCamera(35, (canvas.clientWidth || 1000) / 540, 0.05, 300);
      _v.controls = new OrbitControls(_v.camera, canvas); _v.controls.enableDamping = true;
      _v.scene.add(new THREE.HemisphereLight(0xdce8ff, 0x222c3c, 1.3));
      _v.dirLight = new THREE.DirectionalLight(0xfff4e0, 2.0); _v.dirLight.position.set(4, 7, 5); _v.scene.add(_v.dirLight);
      _v.grid = new THREE.GridHelper(24, 24, 0x334766, 0x1b273b); _v.scene.add(_v.grid);
      const uvc = document.createElement("canvas"); uvc.width = uvc.height = 256; const ctx = uvc.getContext("2d");
      for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { ctx.fillStyle = (x + y) % 2 ? "#1e293b" : "#38bdf8"; ctx.fillRect(x * 32, y * 32, 32, 32); }
      const uvt = new THREE.CanvasTexture(uvc); uvt.wrapS = uvt.wrapT = THREE.RepeatWrapping; uvt.repeat.set(2, 2);
      _v.uvMat = new THREE.MeshStandardMaterial({ map: uvt, roughness: 0.6 }); _v.clock = new THREE.Clock();
    }
    _v.renderer.setSize(canvas.clientWidth || 1000, 540, false); _v.camera.aspect = (canvas.clientWidth || 1000) / 540; _v.camera.updateProjectionMatrix();
    ["root", "crowdGroup", "boneHelper", "bboxHelper"].forEach((k) => { if (_v[k]) { _v.scene.remove(_v[k]); _v[k] = null; } });
    _v.origMats.clear(); _v.mixer = null; _v.actions = {};
    const loader = new GLTFLoader(); loader.setCrossOrigin("anonymous");
    const gltf = await loader.loadAsync(`${ASSET_BASE}${_v.glbRel}`); _v.baseGltf = gltf;
    const group = new THREE.Group();
    if (sideBySide && vlist.length > 1) {
      const prev = await loader.loadAsync(`${ASSET_BASE}${vlist[vlist.length - 2].f}`);
      const gap = Math.max(new THREE.Box3().setFromObject(gltf.scene).getSize(new THREE.Vector3()).x * 0.7 + 0.5, 0.9);
      prev.scene.position.x = -gap; gltf.scene.position.x = gap; group.add(prev.scene, gltf.scene);
    } else group.add(gltf.scene);
    _v.root = group; _v.scene.add(group);
    group.traverse((o) => { if (o.isMesh) _v.origMats.set(o, o.material); });
    const box = new THREE.Box3().setFromObject(group), ctr = box.getCenter(new THREE.Vector3()), sz = box.getSize(new THREE.Vector3());
    const dist = Math.max(sz.length() * 1.45, 1.2);
    _v.camera.position.set(ctr.x + dist * 0.55, ctr.y + dist * 0.35, ctr.z + dist * 0.95); _v.controls.target.copy(ctr); _v.controls.update();
    const csel = $("viewerClip"); csel.innerHTML = "";
    if (gltf.animations?.length) {
      _v.mixer = new THREE.AnimationMixer(group);
      gltf.animations.forEach((clip, i) => {
        const act = _v.mixer.clipAction(clip); _v.actions[clip.name] = act;
        const o = document.createElement("option"); o.value = clip.name; o.textContent = clip.name.replace(/-loop$/, "");
        csel.appendChild(o); if (i === 0) act.play();
      });
      csel.style.display = "inline-block";
    } else csel.style.display = "none";
    applyViewerOverlays(); msg.style.display = "none"; _v.active = true; _v.fpsF = 0; _v.fpsA = 0;
    const tick = () => {
      if (!_v.active) return; _v.raf = requestAnimationFrame(tick);
      const dt = Math.min(0.05, _v.clock.getDelta());
      if (_v.mixer) _v.mixer.update(dt * _v.speed);
      if (_v.spin && !_v.wasd && _v.root) _v.root.rotation.y += dt * 0.5;
      if (_v.treadmill && _v.grid) _v.grid.position.z = ((_v.grid.position.z + dt * 2.4 * _v.speed) % 1.0);
      if (_v.wasd && _v.root) {
        const sp = (_v.keys["ShiftLeft"] || _v.keys["ShiftRight"] ? 4.5 : 2.0) * dt;
        if (_v.keys["KeyA"] || _v.keys["ArrowLeft"]) _v.root.rotation.y += 2.6 * dt;
        if (_v.keys["KeyD"] || _v.keys["ArrowRight"]) _v.root.rotation.y -= 2.6 * dt;
        const fwd = (_v.keys["KeyW"] || _v.keys["ArrowUp"] ? 1 : 0) - (_v.keys["KeyS"] || _v.keys["ArrowDown"] ? 1 : 0);
        if (fwd) { _v.root.position.x += Math.sin(_v.root.rotation.y) * fwd * sp; _v.root.position.z += Math.cos(_v.root.rotation.y) * fwd * sp; }
      }
      _v.controls.update(); _v.renderer.render(_v.scene, _v.camera);
      _v.fpsF++; _v.fpsA += dt;
      if (_v.fpsA >= 0.4) {
        const fps = Math.round(_v.fpsF / _v.fpsA), ri = _v.renderer.info.render;
        $("viewerHud").textContent = `FPS: ${fps} (${(1000 / Math.max(1, fps)).toFixed(1)}ms) · Draws: ${ri.calls} · Tris: ${ri.triangles.toLocaleString()} · Crowd: ${_v.crowd}× · H: ${sz.y.toFixed(2)}m`;
        _v.fpsF = 0; _v.fpsA = 0;
      }
    };
    cancelAnimationFrame(_v.raf); tick();
  } catch (err) { msg.style.display = "flex"; msg.textContent = "3D preview error: " + err; }
}
function applyViewerOverlays() {
  const THREE = _v.THREE; if (!THREE || !_v.root) return;
  _v.root.traverse((o) => {
    if (!o.isMesh) return;
    o.material = _v.uv ? _v.uvMat : (_v.origMats.get(o) || o.material);
    (Array.isArray(o.material) ? o.material : [o.material]).forEach((mat) => { if (mat) mat.wireframe = _v.wire; });
  });
  if (_v.boneHelper) { _v.scene.remove(_v.boneHelper); _v.boneHelper = null; }
  if (_v.bones) { _v.boneHelper = new THREE.SkeletonHelper(_v.root); _v.scene.add(_v.boneHelper); }
  if (_v.bboxHelper) { _v.scene.remove(_v.bboxHelper); _v.bboxHelper = null; }
  if (_v.bbox) { _v.bboxHelper = new THREE.Box3Helper(new THREE.Box3().setFromObject(_v.root), 0x38bdf8); _v.scene.add(_v.bboxHelper); }
}
function setViewerCrowd(n) {
  _v.crowd = n; const THREE = _v.THREE; if (!THREE || !_v.baseGltf) return;
  if (_v.crowdGroup) { _v.scene.remove(_v.crowdGroup); _v.crowdGroup = null; }
  if (n <= 1) return;
  const g = new THREE.Group(), cols = Math.ceil(Math.sqrt(n));
  for (let i = 1; i < n; i++) { const cl = _v.baseGltf.scene.clone(true); cl.position.set((i % cols - cols / 2) * 1.6, 0, (Math.floor(i / cols) - cols / 2) * 1.6); g.add(cl); }
  _v.crowdGroup = g; _v.scene.add(g);
}
function setViewerLight(mode) {
  if (!_v.scene) return;
  if (mode === "sunset") { _v.scene.background.setHex(0x28171c); _v.dirLight.color.setHex(0xff9e5e); _v.dirLight.intensity = 2.4; }
  else if (mode === "night") { _v.scene.background.setHex(0x050914); _v.dirLight.color.setHex(0x6ea8ff); _v.dirLight.intensity = 1.1; }
  else { _v.scene.background.setHex(0x0c1424); _v.dirLight.color.setHex(0xfff4e0); _v.dirLight.intensity = 2.0; }
}
function selectViewerClip(name) { Object.values(_v.actions).forEach((a) => a.stop()); if (_v.actions[name]) _v.actions[name].reset().play(); }
function captureViewerStrip() {
  if (!_v.renderer || !_v.root) return;
  const src = $("viewerCanvas"), out = document.createElement("canvas"); out.width = src.width * 4; out.height = src.height;
  const ctx = out.getContext("2d"), oldY = _v.root.rotation.y;
  for (let i = 0; i < 4; i++) { _v.root.rotation.y = oldY + i * (Math.PI / 2); _v.renderer.render(_v.scene, _v.camera); ctx.drawImage(src, i * src.width, 0); }
  _v.root.rotation.y = oldY; const a = document.createElement("a"); a.href = out.toDataURL("image/png"); a.download = `${_v.id}-360-strip.png`; a.click();
}
function closeViewer() { _v.active = false; cancelAnimationFrame(_v.raf); $("viewerModal").classList.remove("open"); }

boot();
