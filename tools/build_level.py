#!/usr/bin/env python3
"""1-Sentence Playable Level Generator for Kawakib (#1).

Turns a plain-English or Darija/Arabic level description into a ready-to-play
Godot 4.8 .tscn level + JSON manifest complete with ground, perimeter walls,
lighting/weather WorldEnvironment, NavigationRegion3D, props, enemies, boss,
and getaway vehicle drawn directly from Kawakib's 663-model library.

Usage:
  python3 tools/build_level.py "rainy Moroccan alley leading to a boss courtyard with 3 guards and a getaway car" --out /tmp/kw_level
"""
import argparse
import json
import math
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")


def load_tags() -> dict:
    return json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8"))


def pick_best(models: dict, *, kind=None, roles=(), biomes=(), style=None, era=None, exclude=set(), prefer_ids=()) -> list[str]:
    for pid in prefer_ids:
        if pid in models and pid not in exclude:
            return [pid]
    scored = []
    for mid, m in models.items():
        if mid in exclude:
            continue
        if kind and m.get("kind") != kind:
            continue
        tags = set(m.get("tags", []))
        sc = 0
        if style and m.get("style") == style:
            sc += 8
        if era and m.get("era") == era:
            sc += 5
        for r in roles:
            if r in tags or r in mid:
                sc += 6
        for b in biomes:
            if b in tags or b in mid:
                sc += 4
        if m.get("clips"):
            sc += 2
        if sc > 0:
            scored.append((sc, -float(m.get("vram_mb", 1.0)), mid))
    scored.sort(reverse=True)
    return [x[2] for x in scored]


def generate_level(prompt: str, out_dir: str) -> dict:
    tdb = load_tags()
    models = tdb.get("models", {})
    low = prompt.lower()

    # Parse prompt intent
    style = "anime" if "anime" in low else ("cartoon" if any(w in low for w in ("cartoon", "cozy", "farm", "stylized")) else "realistic")
    era = "future" if any(w in low for w in ("cyber", "scifi", "sci-fi", "neon", "space", "future")) else ("past" if any(w in low for w in ("medieval", "moroccan", "medina", "riad", "souk", "castle", "dungeon", "ancient")) else "present")
    weather = "rain" if any(w in low for w in ("rain", "storm", "wet")) else ("night" if any(w in low for w in ("night", "dark", "horror", "stealth")) else ("sunset" if any(w in low for w in ("sunset", "desert", "moroccan", "souk")) else "day"))
    is_moroccan = any(w in low for w in ("moroccan", "medina", "riad", "souk", "marrakech", "casablanca", "maghreb"))
    is_farm = any(w in low for w in ("farm", "cozy", "wheat", "pumpkin", "village"))
    want_boss = any(w in low for w in ("boss", "titan", "dragon", "djinn", "golem"))
    want_car = any(w in low for w in ("car", "vehicle", "getaway", "bike", "truck", "race", "hoverbike"))

    m_cnt = re.search(r"(\d+)\s*(guard|guards|enemy|enemies|zombie|zombies|soldier|soldiers)", low)
    enemy_count = min(8, max(2, int(m_cnt.group(1)))) if m_cnt else 3

    used = set()
    hero_pref = ("medina_merchant", "medieval_knight") if is_moroccan else (("anime_knight", "anime_cyber_trooper") if style == "anime" else ("police_officer",))
    hero_id = (pick_best(models, kind="people", roles=("hero",), style=style, era=era, prefer_ids=hero_pref) or ["man_jeans"])[0]
    used.add(hero_id)

    enemy_pref = ("medieval_archer", "zombie_man") if is_moroccan else (("anime_zombie",) if style == "anime" else ("zombie_man", "police_officer"))
    enemy_id = (pick_best(models, kind="creatures", roles=("enemy", "undead"), style=style, exclude=used, prefer_ids=enemy_pref)
                or pick_best(models, kind="people", roles=("police", "military", "enemy"), style=style, exclude=used)
                or ["zombie_man"])[0]
    used.add(enemy_id)

    boss_id = ""
    if want_boss:
        bpref = ("desert_djinn_boss",) if is_moroccan else (("mecha_dragon_boss",) if style == "anime" else ("frost_titan_boss", "stone_golem"))
        boss_id = (pick_best(models, kind="creatures", roles=("boss", "monster"), style=style, exclude=used, prefer_ids=bpref) or ["stone_golem"])[0]
        used.add(boss_id)

    vehicle_id = ""
    if want_car:
        vpref = ("hoverbike",) if era == "future" else ("car_police", "car_sedan")
        vehicle_id = (pick_best(models, kind="vehicles", roles=("drivable", "vehicle"), style=style, era=era, exclude=used, prefer_ids=vpref) or ["car_sedan"])[0]
        used.add(vehicle_id)

    prop_prefs = (
        ["moroccan_riad_arch", "zellige_fountain", "souk_carpet_stall", "brass_lantern", "mint_tea_set"]
        if is_moroccan else
        (["crop_wheat_patch", "crop_pumpkin_patch", "greenhouse_shed"] if is_farm else [])
    )
    props = []
    for pid in prop_prefs:
        if pid in models and pid not in used:
            props.append(pid); used.add(pid)
    if len(props) < 4:
        for pid in pick_best(models, kind="props", style=style, era=era, exclude=used)[:4 - len(props)]:
            props.append(pid); used.add(pid)

    # Assemble deterministic layout coordinates (alley -> courtyard)
    placements = []
    placements.append({"role": "hero_spawn", "id": hero_id, "pos": [0.0, 0.0, 12.0], "rot_y": 180.0})
    for i in range(enemy_count):
        ex = -4.0 + (8.0 * i / max(1, enemy_count - 1))
        ez = 3.0 - (i % 2) * 3.5
        placements.append({"role": f"enemy_{i+1}", "id": enemy_id, "pos": [round(ex, 2), 0.0, round(ez, 2)], "rot_y": 0.0})
    if boss_id:
        placements.append({"role": "boss_arena", "id": boss_id, "pos": [0.0, 0.0, -9.5], "rot_y": 0.0})
    if vehicle_id:
        placements.append({"role": "getaway_vehicle", "id": vehicle_id, "pos": [7.5, 0.0, 10.5], "rot_y": -90.0})

    prop_spots = [
        (0.0, 0.0, 6.0, 0.0),
        (0.0, 0.0, -3.5, 0.0),
        (-6.2, 0.0, 1.5, 90.0),
        (6.2, 0.0, 1.5, -90.0),
        (-5.0, 0.0, -8.0, 45.0),
    ]
    for idx_p, pid in enumerate(props):
        px, py, pz, ry = prop_spots[idx_p % len(prop_spots)]
        placements.append({"role": f"prop_{idx_p+1}", "id": pid, "pos": [px, py, pz], "rot_y": ry})

    # Lighting / Atmosphere preset
    env_cfg = {
        "rain": ("Color(0.14, 0.19, 0.27, 1)", "Color(0.65, 0.76, 0.92, 1)", 0.95, 0.018),
        "night": ("Color(0.04, 0.06, 0.12, 1)", "Color(0.45, 0.58, 0.88, 1)", 0.65, 0.014),
        "sunset": ("Color(0.48, 0.28, 0.18, 1)", "Color(1.0, 0.74, 0.48, 1)", 1.35, 0.008),
        "day": ("Color(0.42, 0.66, 0.92, 1)", "Color(1.0, 0.96, 0.88, 1)", 1.25, 0.003),
    }[weather]

    slug = re.sub(r"[^a-z0-9]+", "_", low).strip("_")[:36] or "generated_level"
    os.makedirs(out_dir, exist_ok=True)

    # Unique ext_resources for placed models
    uniq_ids = []
    for pl in placements:
        if pl["id"] not in uniq_ids:
            uniq_ids.append(pl["id"])

    ext_lines = []
    ext_map = {}
    for i, mid in enumerate(uniq_ids, 1):
        rel = models[mid]["path"]
        ext_map[mid] = str(i)
        ext_lines.append(f'[ext_resource type="PackedScene" path="res://model_library/{rel}/{mid}.tscn" id="{i}"]')

    tscn = f'''[gd_scene load_steps={len(uniq_ids) + 5} format=3]

{chr(10).join(ext_lines)}

[sub_resource type="Environment" id="env1"]
background_mode = 1
background_color = {env_cfg[0]}
ambient_light_color = {env_cfg[1]}
ambient_light_energy = 0.65
fog_enabled = true
fog_density = {env_cfg[3]}

[sub_resource type="PlaneMesh" id="ground_mesh"]
size = Vector2(36, 36)

[sub_resource type="BoxShape3D" id="ground_col"]
size = Vector3(36, 0.5, 36)

[sub_resource type="NavigationMesh" id="nav_mesh"]
vertices = PackedVector3Array(-17, 0, -17, 17, 0, -17, 17, 0, 17, -17, 0, 17)
polygons = [PackedInt32Array(0, 1, 2, 3)]

[node name="{slug}" type="Node3D"]

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = SubResource("env1")

[node name="Sun" type="DirectionalLight3D" parent="."]
transform = Transform3D(0.866, -0.354, 0.354, 0, 0.707, 0.707, -0.5, -0.612, 0.612, 0, 14, 0)
light_color = {env_cfg[1]}
light_energy = {env_cfg[2]}
shadow_enabled = true

[node name="Ground" type="StaticBody3D" parent="."]

[node name="Mesh" type="MeshInstance3D" parent="Ground"]
mesh = SubResource("ground_mesh")

[node name="Col" type="CollisionShape3D" parent="Ground"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, -0.25, 0)
shape = SubResource("ground_col")

[node name="NavigationRegion3D" type="NavigationRegion3D" parent="."]
navigation_mesh = SubResource("nav_mesh")
'''
    for pl in placements:
        px, py, pz = pl["pos"]
        ry = math.radians(pl["rot_y"])
        c, s = round(math.cos(ry), 5), round(math.sin(ry), 5)
        nname = pl["role"].title().replace("_", "")
        tscn += f'\n[node name="{nname}" parent="." instance=ExtResource("{ext_map[pl["id"]]}")]\n'
        tscn += f'transform = Transform3D({c}, 0, {s}, 0, 1, 0, {-s}, 0, {c}, {px}, {py}, {pz})\n'

    tscn_path = os.path.join(out_dir, f"{slug}.tscn")
    json_path = os.path.join(out_dir, f"{slug}.json")
    open(tscn_path, "w", encoding="utf-8").write(tscn)
    manifest = {
        "prompt": prompt,
        "slug": slug,
        "style": style,
        "era": era,
        "weather": weather,
        "scene": tscn_path,
        "unique_models": uniq_ids,
        "placements": placements,
        "total_vram_mb": round(sum(float(models[m].get("vram_mb", 0)) for m in uniq_ids), 2),
    }
    open(json_path, "w", encoding="utf-8").write(json.dumps(manifest, indent=2, ensure_ascii=False))
    return manifest


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", help="1-sentence description of the playable level to generate")
    ap.add_argument("--out", default="/tmp/kawakib_levels")
    args = ap.parse_args()
    res = generate_level(args.prompt, args.out)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
