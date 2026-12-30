---
name: kawakib-model-improver
description: >-
  Non-destructive audit, improvement, and version-comparison workflow for Kawakib 3D models
  (/data/code/devit/kawakib). Always archives the previous active version into history/<id>_v<N>.glb
  before modifying a model, records exact before/after metrics in model.json["versions"], enables
  side-by-side 2-way and 3-way comparison (Original | Previous | Improved) inside Kawakib's CompareView,
  and supports safely pruning old versions once verified.
---

# Kawakib Model Improver (Safe Multi-Version Upgrade Workflow)

Use this skill whenever auditing, fixing, optimizing, or upgrading any 3D model, kit, or place inside `/data/code/devit/kawakib`.

## Golden Rule: Never Overwrite Without Archiving!

Before editing ANY model's `.glb` or `.tscn`:
1. **Preserve Original (`v0`)** in `original/` (never modify or delete `original/` unless the user explicitly prunes it).
2. **Archive the current active version (`vN`)** into `<model_dir>/history/<id>_v<N>.glb` via `tools/model_versions.py archive <id>`.
3. **Write the improved active version (`vN+1`)** to `<model_dir>/<id>.glb` (and update `<id>.tscn` if needed).
4. **Commit the new version entry** to `model.json["versions"]` with bilingual Darija/Arabic + technical `changes[]` and exact verified stats (`tris`, `verts`, `bones`, `surfaces`, `vram`, `height`).
5. **Re-import and verify** in Godot 4.8 headless (`tools/check_models.gd` + `tools/deep_audit_all.gd`).
6. **Let the user compare** `v0 (Original)` vs `vN (Previous)` vs `vN+1 (Improved)` side-by-side (2-way or **3-Way** mode) in Kawakib's `CompareView` (`C` key) and decide whether to keep or prune old versions (`🗑 Delete old vX` button or `tools/model_versions.py prune <id> <index>`).

---

## Step 1 — Run the Full Automated Audit

```bash
cd /data/code/devit/kawakib

# 1. Official Godot 4.8 model & set verifiers
godot --headless --path . -s tools/check_models.gd
godot --headless --path . -s tools/check_sets.gd

# 2. Deep geometry, grounding, height, UV, material, and animation-track audit
godot --headless --path . -s tools/deep_audit_all.gd
# Outputs structured JSON report to docs/model_audit_report.json
```

### Defect Checklist (Every Model Must Pass All 9)
1. **Loadability**: `.tscn` instantiates cleanly with zero `Node was modified ... but it has vanished` or missing-resource warnings.
2. **Grounding (`min_y ≈ 0.0`)**: Feet/wheels/keel rest cleanly at `Y = 0` (`|min_y| <= 0.05m` for non-flying/non-floating models).
3. **Height & Scale Accuracy**: `actual top Y` matches `model.json["height"]` within 6%.
4. **Facing & Centering**: Character/vehicle faces `+Z`, horizontally centered near `(0, 0)`, no negative scale.
5. **UVs & Materials**: Every surface has a valid material and `TEXCOORD_0` UVs (procedural models use embedded baked procedural PNG textures).
6. **Animation Loops & Tracks**: Every looping clip (`idle`, `walk`, `run`, `trot`, `swim`, `fly`, `sit`, `pistol_aim`) uses `-loop` suffix in `.glb` (so Godot imports `loop_mode = 1`) and every clip matches `model.json["clips"]` duration & loop flag.
7. **Stats & Budgets**: `versions[-1]` `tris`, `verts`, `bones`, `surfaces`, `bytes`, and `vram` match the real Godot scene; textures `<= 1024px`.
8. **Kits & Places**: Every kit has `pieces` count in `model.json`, binary `.scn` pieces (never text `.tscn` named `.scn`), `card.jpg`, and `grid.meshlib`; every place has `Walk` (`NavigationRegion3D`), `Spots` (`start`, `enemy`, `item`), and `card.jpg`.
9. **3D Thumbnail**: `ui/thumbs/<id>.webp` exists and accurately shows the active version.

---

## Step 2 — Archive, Fix, and Commit a Model Version

```bash
# Inspect current version history of a model
python3 tools/model_versions.py list speedboat

# 1. Archive active version into history/<id>_v<N>.glb (non-destructive)
python3 tools/model_versions.py archive speedboat

# 2. Apply your fix to model_library/vehicles/speedboat/speedboat.glb (and .tscn)
# ...

# 3. Record the new version entry in model.json["versions"]
python3 tools/model_versions.py commit speedboat \
  --label "النسخة 2، تحسين AI" \
  --change "تثبيت القاع فوق Y=0 وتصحيح الطول 1.90m" \
  --change "تفعيل تكرار الحركات (-loop)"

# 4. Import archived + new GLB in Godot so CompareView can load BOTH
godot --headless --path . --import

# 5. Re-verify
godot --headless --path . -s tools/check_models.gd
godot --headless --path . -s tools/deep_audit_all.gd
bash tools/verify_all.sh
```

---

## Step 3 — Compare & Prune Old Versions

- **In Kawakib 3D App**: Walk up to the model → press **`C`** (`Compare`) → pick any older version (`v0`, `v1`, `v2`...) from the dropdown or toggle **`3-Way` (`3 نسخ حدا بعض`)** to watch Original, Previous, and Improved side-by-side in lockstep!
- **Delete an old version (UI)**: Click **`🗑 محي النسخة vX / Delete old vX`** twice in CompareView.
- **Delete or restore via CLI**:
  ```bash
  # Roll back to an older version (archives current first, zero data loss)
  python3 tools/model_versions.py restore speedboat 0

  # Permanently delete an archived older version (never deletes the active latest version)
  python3 tools/model_versions.py prune speedboat 1
  ```
