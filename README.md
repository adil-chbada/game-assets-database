# Kawakib

A world that works as a database of 3D models. One planet per style; walk in, look, compare, pick, take out.

Version 1.6.0 — **651 entries** (**57 modular kits** with ~4,905 pieces, **42 playable places**, **10 planets**, **33 procedural sounds**, **118 semantic tags**, **27 origin lines**, **59 multiverse concepts**). Open the folder in Godot 4.8 and press play (with automatic Software-GPU Auto-Guard on llvmpipe/low-end systems), or browse in any browser with live 3D GLB preview, in-browser version compare, 1-click ZIP pack export, shareable URLs, and Perf Dashboard via `python3 tools/serve_catalog.py` ([docs/catalog.html](docs/catalog.html)).

## Keys

| Key | What it does |
|---|---|
| W A S D (Z Q S D on a French keyboard), arrows | walk or drive |
| Shift, Space | run / jump (handbrake when driving) |
| Mouse, wheel | turn and zoom camera |
| V | 3rd person or top-down view |
| Tab | toggle planet minimap & zone teleport |
| F | pick the model (or kit piece) in front of you |
| E | details, history, licence, tags |
| Y | Model Tree, Origin Lines & Multiverse Matrix (Style × Era) |
| U | Activity Timeline (Added & Updated models with Original / Before / After versions) |
| C | Multi-Version & 3-Way Compare (Original \| Previous \| Improved) + UV Checker, Bone X-Ray, 360° Turntable Strip, Safe Prune, Treadmill & Draws |
| G | crowd stress test: live FPS/VRAM/draw graphs |
| T | become character, drive car, browse/compose kit prefabs in 3D, or enter a Place |
| N, R | next clip; customize body/hair/wear/weapon (or cycle car paint) |
| H, K, B (inside Places) | toggle roof, spawn/clear live test foes, show spawn beacons |
| X, Z, P (inside Places) | Sandbox Mode: drop picked prop, undo, save customized level `.tscn` |
| Arrows/R/Enter/Z (in Kit Composer) | 1 m Grid-Snap Prefab Composer: move, rotate 90°, stamp, undo, export `.tscn` |
| P (on Stage) | Photo Booth PNG screenshot |
| L | model library with `#tag` chips, sort, Collections & VRAM Budget Meter, 1:1 Lineup, Starter Packs, export |
| M | travel between planets |
| O, Esc | settings: Arabic/English toggle, quality, sound, FPS |

## Developer & AI Agent Tools

- **CLI Importer, Cast Builder & Exporters (`library_tools/take.py`)**: `--tags`, `--query`, `--query-pieces`, `--pack <genre> [style]`, `--cast "<1-sentence game prompt>"`, `--ready-actor <id...>` (drop-in `CharacterBody3D`/`StaticBody3D` + collider + `Hurtbox` + `play_state()` script), `--export-sprites <id> [--dirs 4|8] [--size 128]` (animated PNG spritesheet + JSON atlas), `--tree <id>`, `--swap <id> --to-style|--to-era`, `--concepts`, `--timeline`, `--wizard`, `--start third|top|first|side|drive|rpg|survival|tower_defense|stealth`, and cross-engine `--format glb|threejs|unity`.
- **Native MCP Server (`tools/kawakib_mcp.py`)**: Zero-dependency **14-tool** stdio MCP server for AI coding agents including `build_game_cast` (see `library_tools/AGENT_GUIDE.md`).
- **Cross-Rig Animation Bank (`tools/retarget_clips.py`)**: Lists shared-rig animation banks, audits missing clips, and transfers bone/node clips non-destructively across same-line characters.
- **Godot 4 Editor Dock Plugin v2 (`addons/kawakib/`)**: Browse, inspect Timeline & Tree/Swap, import, and 1-click drop into your active 3D scene.
- **QA, Regression & Versioning Pipeline (`tools/verify_all.sh`, `tools/perf_regression.py`, `tools/model_versions.py`, `tools/visual_qa_sheets.gd`)**: Rebuilds `tags.json`, `piece_tags.json`, `lineage.json`, `timeline.json`, `docs/perf_dashboard.json`, `docs/MODELS.md`, `docs/catalog.html`, and validates all 651 entries (0 errors, 0 warnings).

## Where things are

- `model_library/<kind>/<id>/`: `<id>.tscn` ready to use, `<id>.glb`, textures, `model.json` (history, licence, clips and walking speeds, triangles, video memory), `original/` untouched.
- `planets/*.json`: one file per planet. Style, eras, sky, sun, ground, plants, where models stand. A new planet is a new file, plus its name in `planets/index.json`. It takes every model of its `style` and `eras`, or only the ids listed in `only`. `winter.json` was made from `cartoon.json` this way, without code: other colours, snow on the trees (`snow`), flakes (`petals`).
- `world/`, `ui/`, `shaders/`: the world itself.
- `tools/`: `make_scenes.gd` (ready scenes), `measure_vram.gd`, `thumbs.tscn` (pictures of the list), `check_models.gd` (is every file and licence there), `walk_test.tscn` (do feet slide), `audit.tscn` (looks for the weak models), `sheets.tscn` (a strip of pictures per model), `peek.tscn` (looks at any GLB before it enters), `table.py` (writes `docs/MODELS.md`), `build.sh`.
- `library_tools/`: `take.py` takes models, places, kits or a small starter game out of the library, `GUIDE.md` explains it. `library_tools/pipeline/`: the Python scripts that made the library from the downloaded files. They are here to be read: their paths point to the computer where they ran.
- `tools/android/`: the phone build. `tools/pack_android.gd` makes the light files, `build.sh` packs them. The signing key is not in this folder, make your own.
- `docs/LOOP_LOG.md`: what was tested and fixed, round by round.

## Adding a model

1. Make `model_library/<kind>/<id>/` with `<id>.glb` in metres, facing +Z, and copy a `model.json` from a neighbour and fill it in.
2. Add the path to `model_library/index.json`.
3. Let Godot import, then run `make_scenes.gd`, `measure_vram.gd` and `thumbs.tscn` for that id.

Clips share names: idle, walk, walk_fast, run, sprint, jump_start, jump_air, jump_land, talk, wave, dance, sit, punch, attack, hit, death... Animals: idle, graze, walk, trot, run.
