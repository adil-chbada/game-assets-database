---
name: kawakib-dev
description: >-
  Maintain, debug, extend, and QA-test the Kawakib Godot 4.8 project (/data/code/devit/kawakib).
  Use when adding new 3D models, planets, places, kits, shaders, or UI features to Kawakib,
  fixing model/planet/export bugs, or running Kawakib's validation and build pipeline.
---

# Kawakib Development & QA Runbook

Kawakib is a Godot 4.8 3D asset database & interactive planet explorer (`project.godot`, `world/`, `ui/`, `shaders/`, `planets/`, `model_library/`, `tools/`, `library_tools/`).

---

## 1. Fast Verification (Run After Any Change)

Always run the bundled static verifier first (takes < 2 seconds):

```bash
python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py
```

To also execute Godot 4.8 headless checks (`check_models.gd`, `check_sets.gd`, and `audit.tscn`):

```bash
python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py --godot
```

Individual headless Godot tools:
```bash
godot --headless --path . -s tools/check_models.gd           # verifies metadata, tris, surfaces, bones, heights, clips
godot --headless --path . -s tools/check_sets.gd             # verifies kits, places, navmesh reachability, spawn facing
godot --headless --path . res://tools/audit.tscn             # writes docs/audit.json (weight, VRAM, LOD, snaps, ground)
godot --headless --path . res://tools/walk_test.tscn         # checks foot sliding against model.json clip speeds
godot --headless --path . -s tools/make_scenes.gd            # rebuilds <id>.tscn from GLB + shared shaders
godot --headless --path . -s tools/measure_vram.gd           # writes exact VRAM numbers into model.json
godot --headless --path . res://tools/thumbs.tscn            # renders ui/thumbs/<id>.webp
python3 tools/table.py                                       # regenerates docs/MODELS.md
```

---

## 2. Adding a New Model

1. Place `<id>.glb` (in **metres**, feet at `Y = 0`, facing **`+Z`**, textures beside it) in `model_library/<kind>/<id>/`.
   - Valid kinds: `people`, `animals`, `creatures`, `machines`, `vehicles`, `props`, `buildings`, `nature`, `kits`, `places`.
   - Humanoids must use Godot's `SkeletonProfileHumanoid` bone names (`Hips`, `Spine`, `Chest`, `Head`, `RightHand`, `LeftHand`, etc.) so `look.gd` and `LibraryHold` work automatically.
   - Standard clip names:
     - **People**: `idle`, `walk`, `walk_fast`, `run`, `sprint`, `jump_start`, `jump_air`, `jump_land`, `attack`, `punch`, `hit`, `death`, `pistol_aim`, `pistol_idle`, `pistol_shoot`, `sit`, `talk`, `wave`, `dance`.
     - **Animals**: `idle`, `walk`, `trot`, `run`, `graze`/`peck`, `attack`/`bite`, `hit`, `death`.
2. Copy a neighboring `model.json` and fill in `id`, `name_ar`, `name_en`, `kind`, `style` (`realistic`|`cartoon`|`anime`), `era` (`past`|`present`|`future`|`any`), `origin`, `author`, `source`, `source_page`, `licence`, `licence_url`, `commercial: true`, `credit_required`, `credit_text`, `verdict`, `downloaded`.
3. Add `"<kind>/<id>"` to `model_library/index.json`.
4. Import and build derived artifacts:
   ```bash
   godot --headless --path . --import
   godot --headless --path . -s tools/make_scenes.gd -- <id>
   godot --headless --path . -s tools/measure_vram.gd -- <id>
   godot --headless --path . res://tools/thumbs.tscn -- <id>
   python3 tools/build_tags.py
   python3 tools/table.py
   ```
5. Validate against budgets (`tools/audit.gd`):
   - `people`: ≤ 10k tris, ≤ 5.5 MB VRAM (`people/anime`: ≤ 13.5k, ≤ 7.5 MB)
   - `creatures`: ≤ 6k tris, ≤ 1.0 MB (`creatures/realistic`: ≤ 2.8 MB)
   - `animals`: ≤ 4k tris, ≤ 2.0 MB · `machines`: ≤ 8.5k tris, ≤ 2.0 MB
   - `nature`: ≤ 8k tris, ≤ 3.5 MB · `props`: ≤ 6k tris, ≤ 3.5 MB
   - `vehicles`: ≤ 18k tris, ≤ 6.5 MB · `buildings`: ≤ 15k tris, ≤ 9.0 MB

---

## 3. Adding or Polishing a Planet

1. Create or edit `planets/<id>.json` and register `<id>` in `planets/index.json`.
2. Selection rules (`world/library.gd:lives_on()`):
   - Use `only: [...]` for an explicit list of IDs, `only_kinds: [...]` for kind-only planets, or `style` + `eras` + optional `groups` / `not_groups` / `not_ids`.
3. Environment & Scatter:
   - `scatter[]` accepts either a standalone model id (`"toon_pine"`) OR a kit piece (`"sea_floor/coral_branch_red"`).
   - `air[]` entries must match an existing WAV in `sounds/<name>.wav` (`wind`, `wind_dry`, `birds`, `night`, `space`, `underwater`).
   - Always check `simple` lighting multipliers so WebGL2 / `gl_compatibility` (browser + mobile) looks balanced.
4. Run `python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py` to guarantee zero dangling IDs or missing sounds.

---

## 4. Architecture & UI Conventions

- **UI language**: Primary interface is Moroccan Darija / Arabic (`LAYOUT_DIRECTION_RTL` in `ui/hud.gd`), wrapping numbers and Latin identifiers with `UiKit.ltr(...)`.
- **Single-file HUD**: `ui/hud.gd` constructs all panels via `UiKit` helpers (`ui/ui_kit.gd`); avoid breaking touch responsiveness (`TouchPad` + `_fit()` content scaling) or web/mobile compatibility (`gl_compatibility` renderer).
- **Performance discipline**:
  - Never allocate/duplicate materials or write `user://*.json` on every slider drag tick (`value_changed` previews, `drag_ended` saves).
  - Never call `load()` inside per-frame or footstep hot paths (`sound.gd` preloads steps; `main.gd` marks roamers only when selection/picks change).
  - Always restore `get_viewport().debug_draw = Viewport.DEBUG_DRAW_DISABLED` when leaving `Stage`.
- **Exporter parity**: Any new field saved in `Lib.looks` (like `wear` / `hold`) must be applied in `model_library/shared/look.gd`, exported in `world/exporter.gd` (with accurate `sum.bytes` and `CREDITS.md`), and supported by `library_tools/take.py`.
