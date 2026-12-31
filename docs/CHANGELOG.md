# Kawakib Changelog

## v2.6.0 (2026-12-31) — Wave 7: Premium Sculpted 3D Models, 4 Playable 3D Maps, 512px PBR Materials & CC0 SFX

### 20 Premium Sculpted PBR 3-Map Models (`tools/make_wave7_models.py` → 720 Models)
- Built with bespoke 256×256 patterned PBR 3-Map textures (12 procedural material shaders: `plate_armor`, `gold_filigree`, `zellige`, `stone_ashlar`, `wood_planks`, `fabric_weave`, `carbon_fiber`, `neon_circuit`, `bark`, `foliage`, `leather`, `glow_rune`) and smooth-normal sculpted 3D geometry primitives (`lathe_geom`, `bevel_box_geom`, `arch_geom`, `torus_geom`, `curved_blade_geom`, `galleon_hull_geom`, `billowing_sail_geom`, `pagoda_roof_geom`), batched by material to minimize draw calls.
- **Heroes & Bosses (6)**: `royal_paladin` (8 clips), `moroccan_assassin` (8 clips), `cyber_samurai` (8 clips), `shadow_necromancer` (7 clips), `ancient_sand_colossus` (5 clips), `crimson_oni_warlord` (5 clips).
- **Vehicles & Mounts (4)**: `rally_desert_buggy`, `royal_galleon_ship`, `cyber_hypercar`, `armored_warhorse` (4 clips).
- **Landmarks & Architecture (5)**: `moroccan_grand_riad`, `gothic_cathedral_spire`, `cyberpunk_neon_tower`, `japanese_pagoda_temple`, `medieval_windmill` (animated spinning lattice sails).
- **Nature & Interactive Props (5)**: `ancient_banyan_tree`, `sakura_blossom_tree`, `enchanted_alchemist_table`, `hologram_war_table` (counter-rotating animated hologram rings), `golden_throne_chair`.

### 4 Premium Playable 3D Maps / Places (`tools/places_wave7.gd` → 46 Playable Places, 724 Total Entries!)
- **`place_grand_riad`**: Sunlit Grand Moroccan Palace Courtyard paved with 512px terracotta & Fez zellige tiles, Berber carpet runners, horseshoe arches, central fountain, souk stalls, brass lanterns, colliders & baked `NavigationMesh`.
- **`place_neon_tokyo`**: Rain-slicked Cyberpunk Tokyo night avenue with reflective wet-asphalt puddles, neon cyan/magenta skyscrapers, Japanese pagoda shrine, Torii gate, hypercar, mecha bike, ramen stalls & sakura trees.
- **`place_frozen_fortress`**: Arctic glacial outpost with powder snow, crystal ice courtyard, alpine firs, expedition rally buggy, snowmobile, cozy campfire & sci-fi cryo station.
- **`place_haunted_abbey`**: Moonlit Gothic Cathedral Spire & abbey courtyard with mossy dungeon cobble, obsidian lava ritual diamond, crimson velvet runner, crypts, enchanted alchemist table & spike traps.

### 12 Seamless 512×512 PBR 3-Map Materials (`132 → 144`) & 12 Synthesized CC0 44.1kHz SFX (`33 → 45`)
- **Materials (`tools/make_wave7_resources.py`)**: `moroccan_zellige_blue`, `moroccan_terracotta_tile`, `carved_cedar_wood`, `hammered_brass_gold`, `cyberpunk_neon_grid`, `wet_asphalt_puddle`, `arctic_glacier_ice`, `fresh_powder_snow`, `mossy_dungeon_cobble`, `volcanic_obsidian_lava`, `woven_berber_carpet`, `royal_velvet_crimson`.
- **Sounds (`sounds/`)**: `sword_clash`, `magic_cast`, `boss_roar`, `portal_hum`, `chest_open`, `level_up`, `laser_blast`, `trap_snap`, `wind_desert`, `rain_loop`, `horse_gallop`, `ui_chime`.

---

## v2.5.0 (2026-12-31) — Wave 6: 700 Models, 100% Grade A/A+, Modular Studio v4, Remote MCP & Medina Shadows

### 9 High-Value Content Packs (+37 PBR 3-Map Models → 700 Total Entries!) & Building Remaster
- **Cartoon Buildings Pack (6)**: `cartoon_bakery`, `cartoon_tavern`, `cartoon_cottage`, `cartoon_police_hq`, `cartoon_lighthouse`, `cartoon_clock_tower`
- **Anime Expansion Pack (6)**: `anime_spirit_fox`, `anime_spirit_owl`, `anime_mecha_bike`, `anime_torii_gate`, `anime_ramen_stall`, `anime_mana_crystal`
- **Moroccan / MENA Heritage Pack (5)**: `moroccan_minaret_tower`, `moroccan_kasbah_gate`, `moroccan_tagine_pot`, `moroccan_spice_cones`, `desert_camel`
- **Winter/Arctic (4)**, **Sci-Fi/Space Station (4)**, **Horror/Graveyard (4)**, **Beach/Pirate (3)**, **Arena Obstacles (2)**, **Interactive Mechanisms (3)**
- **5 B-Grade Buildings Remastered (`tools/remaster_b_buildings.py`)**: `factory_hall`, `factory_office`, `apart_rose`, `apart_white`, `apart_brick` archived to `history/` and rebuilt as sleek PBR 3-Map models + slim `<1 KB` `.tscn` scenes (**27.6 MB** plain-text bloat reclaimed; **0 B/C grades** across all 700 models!).

### Modular Studio v4, Showcase Game, Remote MCP & 8 Architectural Refactors
- **Modular `web/` Studio v4 (`web/index.html`, `web/styles.css`, `web/app.js`)**: Replaced the monolithic 1.15 MB inline HTML with lazy-loaded JSONs, true **IntersectionObserver Infinite Scroll** across all 700 models (fixing the 240-card cap), **🎨 132 PBR Materials** tab (`/api/materials`), **🔊 33 CC0 Sounds** tab (`/api/sounds`), **⚡ Interactive API Docs Playground**, **📜 Commercial Safety Certificate & Credits Packager** (`CREDITS.html` + `CREDITS.tscn`), and `/play/?model=<id>` deep linking (`world/main.gd`).
- **Playable 3D Showcase Game (`web/medina-shadows/index.html`)**: Playable browser game built 100% from Kawakib Moroccan Pack models streamed live from GitHub Raw.
- **Zero-Clone Remote MCP Package (`packages/kawakib-mcp/`)**: Tiny Bun MCP server querying live Vercel `/api/*` endpoints and downloading only requested `.glb`/`.wav` assets.
- **Clean Architecture**: Centralized `kawakib.config.json` & shared `model_library/cast_rules.json`, unified CLI (`tools/kawakib.py`), modularized `ui/kit_panel.gd`, `ui/collections_panel.gd`, `library_tools/exporters.py`, and 1-command `tools/release.sh`.

---

## v2.0.0 (2026-12-30) — Wave 5: AI-Native 3D Platform (All 20 Platform Upgrades)

### AI, Level Generation & Visual Intelligence
- **1-Sentence Playable Level Generator (`tools/build_level.py`, `take.py --build-level`, MCP `generate_playable_level`)**: Turns natural-language prompts into ready-to-play Godot 4.8 `.tscn` levels with lighting, navmesh, hero, guards, boss, props, and getaway vehicles.
- **Visual Similarity Search (`tools/visual_search.py`, `model_library/visual_index.json`, MCP `find_similar_visual`)**: 52-dim palette + silhouette embeddings across all 663 models supporting model-to-model and external image queries.
- **1-Click Procedural PBR Reskinning Studio (`tools/reskin_model.py`, `take.py --reskin`, MCP `reskin_model`)**: 7 PBR themes (`desert_camo`, `cyberpunk_neon`, `rusted_apocalypse`, `moroccan_zellige`, `arctic_frost`, `royal_gold`, `shadow_stealth`) with non-destructive `history/` archiving.
- **Automated Quality Score (`0–100`, `A+`–`C`) & Upgrade Queue (`tools/score_quality.py`, `docs/quality_scores.json`, MCP `get_quality_report`)**: Grades all 663 models and prioritizes improvement candidates.
- **MCP Server v2.0.0 (`tools/kawakib_mcp.py`)**: Expanded to **18 native stdio MCP tools**.

### Multi-Engine Pipelines, Ingest, LODs & Content Expansion
- **12 Wave 5 Signature Models (`tools/make_wave5_assets.py` → 663 entries)**: Moroccan/MENA Pack (`moroccan_riad_arch`, `zellige_fountain`, `souk_carpet_stall`, `mint_tea_set`), Boss Arena Monsters (`desert_djinn_boss`, `mecha_dragon_boss`, `frost_titan_boss`), Cozy Farming (`crop_wheat_patch`, `crop_pumpkin_patch`, `greenhouse_shed`), and FPS Reloadable Weapons (`fps_tactical_rifle`, `fps_sci_fi_plasma`).
- **Universal Model Ingestor (`tools/ingest_model.py`)**, **Auto-LOD Pyramid (`tools/generate_lods.py`, `--with-lods`)**, **Safe Repo Diet (`tools/optimize_repo_diet.py`)**, **Ragdoll & Hitbox Profile (`--ragdoll`)**, **Smart Audio & VFX Juice (`--with-juice`)**, **Multi-Engine Prefab Exporters (`--format unity|unreal|blender|r3f`)**, **On-Demand Cloud Exporter (`world/exporter.gd`, `tools/build_win.sh --lite`)**, **Live Engine Bridge (`tools/engine_bridge.py`)**, and **Automated MP4/GIF Demo Reel Exporter (`tools/make_demo_reel.py`)**.

### Web Studio v3, Vercel REST/OpenAPI API & CI/CD
- **Browser Studio v3 (`docs/catalog.html`, `https://game-assets-database.vercel.app`)**: Added In-Browser Three.js Debug & Stress Lab (Wireframe, Bone X-Ray, UV Checker, 1 m Ruler, Treadmill, WASD Arena, 1×–100× Crowd FPS HUD, 360° PNG Strip), **1:1 Multi-Model Stage**, **4,905 Modular Kit Pieces Browser**, **Visually Similar** strip, **Quality Grade badges**, **⚡ Send to Engine**, Saved Collections, Issue Flagging & Community PR Submission.
- **Serverless REST + OpenAPI 3.1 API (`api/search.js`, `api/cast.js`, `api/lineage.js`, `api/pieces.js`, `api/similar.js`, `api/openapi.js`)** + **GitHub Actions CI (`.github/workflows/ci.yml`)**.

---

## v1.6.0 (2026-12-30) — Wave 4: Studio Pro, Organic v4, Spritesheets, Cast Builder & Prefab Composer

### Engine & 3D Studio Pro
- **Instant Software-GPU Auto-Guard (`world/planet.gd`, `world/main.gd`)**: Detects `llvmpipe`/software renderers immediately at boot, switches to Light Mode (`quality = 0`, disables MSAA, caps visibility distance), and displays a clear toast banner.
- **CompareView Pro Overlays (`world/stage.gd`, `world/compare.gd`, `ui/hud.gd`)**: Added live animated **Skeleton X-Ray (`Bones`)**, procedural 8×8 **UV Checkerboard (`UV Grid`)**, and **360° 8-Angle Turntable PNG Strip (`360° Strip`)** exporter.
- **Grid-Snap Prefab Composer inside `KitView` (`world/kit_view.gd`)**: Assemble multi-piece structures on a 1 m grid (`X/Z/Y` cursor, `R` 90° rotate, `Enter` stamp, `Z` undo) and export directly to `user://prefabs/<kit>_prefab_<ts>.tscn`.

### Asset Quality, Retargeting & 2D/3D Exporters
- **Organic Smooth Meshes (`v4`, `tools/upgrade_organic_v4.py`)**: Upgraded 8 flagship heroes, bosses & vehicles (`medieval_knight`, `anime_zombie`, `medina_merchant`, `stone_golem`, `werewolf`, `hoverbike`, `speedboat`, `car_police`) with Midpoint Subdivision + Laplacian organic rounding + smooth normals + `jump`/`cheer` motion clips (archiving previous versions in `history/`).
- **Cross-Rig Animation Bank & Clip Retargeter (`tools/retarget_clips.py`)**: Inspect all 8 shared-rig animation banks (`list-banks`, `audit`) and transfer matching bone/node clips non-destructively (`transfer <src> <dst> --clip <name>`).
- **Auto-Collider & Animation Controller Wrapper (`take.py --ready-actor`)**: Generates drop-in `<id>_actor.tscn` + `<id>_actor.gd` with exact `CapsuleShape3D`/`BoxShape3D` collider, `Area3D` Hurtbox, and speed-matched `play_state()`.
- **3D-to-2D Animated Spritesheet Baker (`tools/bake_sprites.gd`, `take.py --export-sprites`)**: Bakes 4-way or 8-way directional animated PNG spritesheets + JSON frame atlas from any 3D model.

### AI & Browser Studio Portal v2
- **1-Sentence AI Game Cast Builder (`take.py --cast`, MCP `build_game_cast` — 14 MCP tools total)**: Turns any natural-language pitch into a style/era/VRAM-budgeted cast + ready `take.py --ready-actor` & `--start` commands.
- **Browser Studio Portal v2 (`docs/catalog.html`)**: Added **In-Browser 3D Version Switcher & Side-by-Side Compare**, **1-Click ZIP Pack Download** (pure client-side ZIP), **Shareable Pack URLs (`#picks=...`)**, **Arabic/Darija ↔ English UI Toggle**, and **📊 Perf & Quality Regression Dashboard** (`tools/perf_regression.py` → `docs/perf_dashboard.json`).

---

## v1.5.0 (2026-12-30) — Wave 3: Lineage Multiverse, 3-Way Compare, Activity Timeline, PBR 3-Maps & Studio Pro

### Lineage, Timeline & Multi-Version Comparison
- **Model Tree & Multiverse Graph (`Y` key, `ui/lineage_panel.gd`, `model_library/lineage.json`)**: Maps all 651 entries across 27 Origin Lines (with Shared-Rig compatibility flags), 59 Semantic Concepts (Style × Era Multiverse Matrix), 77+ Parent→Child derivation edges, Place assembly links, and 1-click **1:1 Family / Worlds / Eras Lineup**.
- **Activity Timeline (`U` key, `ui/timeline_panel.gd`, `model_library/timeline.json`)**: Chronological feed of all newly added models and version updates with full **Original (`v0`) → Before (`v_prev`) → After (`v_new`) / New** version tracks, live filters, and 1-click **3-Way / Before↔After / Orig↔Now** comparison.
- **Non-Destructive Multi-Version History & 3-Way Compare (`C` key, `tools/model_versions.py`, `kawakib-model-improver` skill)**: Always archives previous versions into `history/<id>_v<N>.glb`, compares any archived version or **3-Way (Original | Previous | Improved)** in lockstep, and lets you safely prune old versions from UI or CLI.

### New Multiverse Gap-Filler Assets & Visual Quality (+16 PBR 3-Map Models → 651 Total, 0 Errors / 0 Warnings)
- **Anime Expansion (6)**: `anime_zombie`, `anime_knight`, `anime_samurai`, `anime_cyber_trooper`, `anime_katana`, `anime_blaster` (and expanded `planets/anime.json` to Past/Present/Future + Props).
- **Realistic Future / Sci-Fi (5)**: `hoverbike`, `scifi_rover`, `scifi_shuttle`, `plasma_rifle`, `energy_blade`.
- **Realistic Past / Medina & Medieval (5)**: `wooden_cart`, `medina_stall`, `brass_lantern`, `medieval_knight`, `medieval_archer`.
- **PBR 3-Map Upgrade (`v2 → v3`)**: Upgraded 34 Wave 1 & Wave 2 models with embedded Sobel Normal + MetallicRoughness PBR maps (with `v1` & `v2` preserved in `history/` for 3-Way comparison).
- **Real 3D Studio Thumbnails & 4-Angle Visual QA Sheets (`tools/visual_qa_sheets.gd`)**: Rendered real 3D WebP thumbnails for all 50 Wave 1/2/3 models + Front/Side/Back/3/4 QA contact sheets in `docs/qa_sheets/`.
- **Zero-Warning Budget Compliance**: Tuned Godot hardware LOD bias (`0.72`) across all 30 high-detail legacy buildings/ships/cliffs (`tools/optimize_godot_assets.gd`) → **0 errors, 0 warnings** across all 651 entries.

### Web, Editor & Sandbox Power Features
- **Live 3D GLB Viewer in `docs/catalog.html`**: Added 1-click interactive Three.js 3D Preview modal (orbit camera, animation clip switcher, wireframe, auto-spin) + live VRAM/tris dock meter + `tools/serve_catalog.py`.
- **Godot Editor Dock Plugin v2 (`addons/kawakib/dock.gd`)**: Added **Timeline**, **Model Tree & Style/Era Swap**, and **1-Click Drop into Active 3D Scene**.
- **Named Collections & Live VRAM/Disk Budget Meter (`Collections` in Library)** + **In-App Place Sandbox Mode (`X` drop prop, `Z` undo, `P` export `.tscn` to `user://sandbox/`)**.
- **CLI & MCP v1.5.0 (13 tools)**: Added `take.py --tree / --swap / --concepts / --timeline` and MCP `get_model_lineage`, `find_equivalent`, `get_timeline`.

---

## v1.4.0 (2026-12-30) — Wave 2: 3D Studio, Cross-Engine Export & Full Style/Era Coverage

### New 3D Explorer & Studio Tools
- **1:1 Multi-Model Scale Lineup Stage (`LineupView`)**: Place 2–6 picked models side by side with a 1 m background height grid, play/pause toggle, draw-call highlight, and photo capture.
- **Animation Treadmill & Clip Chain Blender**: Scrolling 1 m studio floor (`stage_floor.gdshader`) synced to `clip.speed` plus 1-click clip sequence playback (`idle → walk → run → attack → hit → death`).
- **Planet Minimap & Zone Teleport (`Tab`)**: Live top-down radar showing player heading, models, picked highlights, travel pad, and 1-click zone teleport buttons.
- **Material & Draw-Call Inspector**: Highlight every surface/draw call in distinct flat colors + live surface roughness/metallic summary on Stage.
- **Photo Booth (`P`)**: 1-click PNG viewport capture into `user://photos/`.

### New 3D Models, Places & Kits (+20 UV-Textured Assets → 635 Total)
- **Realistic Historical / Medina People (4)**: `medina_merchant`, `desert_nomad`, `medina_guard`, `medina_craftsman`.
- **Realistic Sci-Fi & Future (4)**: `scifi_trooper`, `real_drone`, `real_turret`, and playable `place_lab`.
- **RPG Boss & Creature Variety (5)**: `giant_spider`, `stone_golem`, `werewolf`, `necromancer_lich`, `mimic_chest`.
- **Anime Places & Props (3)**: `place_anime_cafe`, `place_anime_station`, and `kits/anime_props` (10 pieces).
- **Watercraft, Aircraft & Rail (4)**: `speedboat`, `fishing_boat`, `prop_plane`, `metro_train`.
- **Optimization**: Downscaled oversized textures on `bench_street`, `fire_escape`, `street_lamp`, `tree_olive`, `tree_savanna`, `burnt`, `ship_large`, `ship_medium` and tuned LOD bias across 11 high-draw scenes (`tools/optimize_godot_assets.gd`).

### Cross-Engine, AI & Developer Ecosystem
- **Cross-Engine Export**: `take.py <out> --format glb|threejs|unity <ids...>` exports standalone `.glb` + textures + `manifest.json` + `CREDITS.md` (+ `load_kawakib.ts` / `UNITY_IMPORT.md`).
- **Standalone HTML5 Catalog**: `docs/catalog.html` (generated by `tools/build_catalog_html.py`) for instant zero-backend browsing and command copying.
- **MCP Server v2 (`tools/kawakib_mcp.py`)**: 10 native MCP tools including `search_natural_language`, `scaffold_starter_game`, `export_raw_glb`, and `get_thumbnail_path`.
- **4 New Playable Starter Genres**: `--start rpg`, `--start survival`, `--start tower_defense`, and `--start stealth` (9 starter templates total).

---

## v1.3.0 (2026-12-30) — Wave 1: Semantic Tags, Bug Fixes & Core Content Expansion

- Fixed `library_tools/take.py` path resolution, `tools/audit.gd` multi-kind budgets, `compare.gd` older-version comparison, `main.gd` web download retry/subtitle/perf issues, `hud.gd` library pick scroll reset, `look.gd` slider material caching, `exporter.gd` byte count/kit credits, `planet.gd` 10-planet sky neighbours, `sound.gd` step preloading, and starter edge cases.
- Added **Live Wear & Weapon Try-On** (`R`), **Animation Dropdown/Speed/Scrubber**, **Studio/Noon/Sunset/Night Lighting**, **Wireframe & 1 m Bounds Ruler**, **Interactive Kit Piece Browser (`KitView`)**, **Planet Car Driving**, **Place Playtest (`H`/`K`/`B`)**, **Library Tag Chips & Starter Packs**, and **Arabic/Darija ↔ English Toggle**.
- Added **19 new Wave 1 entries** (`monster_yeti`, `polar_bear`, `penguin`, `anime_slime`, `anime_demon`, `anime_shiba`, `anime_kei_car`, `anime_scooter`, `sea_turtle`, `jellyfish`, `sea_crab`, `scuba_diver`, `car_police`, `car_ambulance`, `car_fire_truck`, `motorcycle`, `helicopter`, `kits/interactive`), animated `fish_tall`, polished `sea.json` with `sea_floor` corals & `underwater.wav`, and generated 14 new zero-license SFX WAVs.
- Built **Semantic Tags System** (`tags.json` + `piece_tags.json`), `take.py --tags / --query / --query-pieces / --pack / --wizard`, **Godot 4 Editor Dock Plugin** (`addons/kawakib/`), **One-Command QA Pipeline** (`tools/verify_all.sh`), and 3 AI Agent skills (`kawakib-library`, `kawakib-asset-finder`, `kawakib-dev`).
