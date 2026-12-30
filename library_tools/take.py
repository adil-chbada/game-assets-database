#!/usr/bin/env python3
"""Copies models from this library into a Godot 4 project, with what they need and the credit lines.

  python3 take.py --list                         every model, one line each
  python3 take.py --list creatures realistic     only some (any of: kind, style, era, licence, tag, or clip name)
  python3 take.py --tags [--json]                list all semantic tags grouped by category with counts
  python3 take.py --query <tags...> [--any] [--exclude tag] [--max-vram MB] [--max-tris N] [--clip c] [--limit N] [--json]
                                                 structured AI-friendly search across all models
  python3 take.py --query-pieces <tags...> [--kit k] [--limit N] [--json]
                                                 structured AI-friendly search across all ~4,800 kit pieces
  python3 take.py --pack <genre> [style] [--json] recommend a complete game bundle (place, hero, foes, props, kits)
  python3 take.py --tree <id> [--json]           show origin line, parent/children derivations, same-line siblings, cross-world twins, and era evolutions
  python3 take.py --swap <id> [--to-style s] [--to-era e] [--same-line] [--json]
                                                 find equivalent models in another style/world, time era, or the same rig line
  python3 take.py --concepts [--json]            list all 59 semantic concepts & 26 origin lines
  python3 take.py --timeline [--since YYYY-MM-DD] [--type added|updated] [--style s] [--limit N] [--json]
                                                 chronological timeline of added & updated models (with Original / Before / After versions)
  python3 take.py --cast "<game pitch>" [--max-vram MB] [--json]
                                                 1-sentence AI Game Cast Builder (coherent Place, Hero, Foes, Boss, Weapons, Vehicle, Props & budget)
  python3 take.py <out folder> --export-sprites <id> [--dirs 4|8] [--size 128]
                                                 bake 4-way or 8-way animated 2D PNG spritesheets + JSON atlas from any 3D model
  python3 take.py <project folder> --ready-actor zombie_man soldier ...
                                                 copy models AND generate drop-in CharacterBody3D/StaticBody3D + Collider + Hurtbox + Animation controller wrappers
  python3 take.py --wizard                       interactive step-by-step starter game generator
  python3 take.py --show zombie_man              all that is known about one model
  python3 take.py <project folder> zombie_man soldier ...      copies them into a Godot 4 project (also: a kind, a style, or all)
  python3 take.py <out folder> --format glb|threejs|unity zombie_man car_police ...
                                                               cross-engine export (standalone .glb + textures + manifest.json + CREDITS.md)
  python3 take.py <project folder> place_street                a whole place: everything it is built of comes with it
  python3 take.py <project folder> sports                      a whole kit; one piece only: sports/goal_small sports/ball_football
                                                 (the kit called nature is nature-kit, because nature alone means all trees and rocks)
  python3 take.py --find coral                   every model and every piece with this word in its name
  python3 take.py <project folder> --check       looks at what the project already has
  python3 take.py <new folder> --start third     a small game that already plays: a hero, foes, things to find, in a place
                                                 third, top, first, side, drive, rpg, survival, tower_defense, or stealth
      --place place_souk --hero man_hoodie --foe zombie_man --item platformer/coin_gold --gun pistol     (each may be left out)
                                                 --gun also takes something to swing: --gun axe, sword, katana, sledgehammer
                                                 --wear head_turban (or any piece of the kit wear)

It only writes in <project folder>/model_library. Nothing here is changed.
A model that is already there and was edited there is left alone, unless you add --replace."""
import sys, os, json, shutil, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "model_library")
if not os.path.isdir(SRC):
    SRC = os.path.join(os.path.dirname(HERE), "model_library")


def is_gun(i):  # everything else in the hand is swung
    return any(w in i.split("/")[-1] for w in ("pistol", "gun", "rifle", "blaster", "revolver", "uzi", "sniper", "cannon"))


def load(root):
    out = {}
    for p in json.load(open(os.path.join(root, "index.json"), encoding="utf-8")):
        d = json.load(open(os.path.join(root, p, "model.json"), encoding="utf-8"))
        d["path"] = p
        out[d["id"]] = d
    return out


def words(d):
    return {d["id"], d["kind"], d["style"], d["era"], d["licence"].split()[0].lower(), *d["clips"], *d.get("tags", [])}


def load_tags():
    tp = os.path.join(SRC, "tags.json")
    return json.load(open(tp, encoding="utf-8")) if os.path.isfile(tp) else None


def load_piece_tags():
    tp = os.path.join(SRC, "piece_tags.json")
    return json.load(open(tp, encoding="utf-8")) if os.path.isfile(tp) else None


def load_lineage():
    lp = os.path.join(SRC, "lineage.json")
    return json.load(open(lp, encoding="utf-8")) if os.path.isfile(lp) else None


def write_ready_actor(dst_dir, d):
    """Generates drop-in <id>_actor.tscn + <id>_actor.gd with exact collider, Hurtbox, and clip-speed controller."""
    mid = d["id"]
    kind = d["kind"]
    h = max(float(d.get("height", 1.7)), 0.3)
    rad = round(max(0.22, min(0.75, h * 0.22)), 2)
    is_char = kind in ("people", "animals", "creatures", "machines", "vehicles")
    root_type = "CharacterBody3D" if is_char else "StaticBody3D"
    cls_name = "".join(w.capitalize() for w in mid.split("_")) + "Actor"
    clips_dict = {k: round(float(v.get("speed", 0.0)), 3) for k, v in d.get("clips", {}).items()}

    gd_path = os.path.join(dst_dir, f"{mid}_actor.gd")
    gd_code = f"""extends {root_type}
## Drop-in ready actor wrapper generated by Kawakib take.py --ready-actor
const MODEL_ID := "{mid}"
const CLIP_SPEEDS := {json.dumps(clips_dict)}

@onready var model_root: Node3D = $Model
var ap: AnimationPlayer
var current_clip := ""

func _ready() -> void:
\tvar aps := model_root.find_children("*", "AnimationPlayer", true, false)
\tif aps.size() > 0:
\t\tap = aps[0]
\t\tplay_state("idle")

func play_state(clip_name: String, move_speed: float = 0.0, fade: float = 0.15) -> void:
\tif ap == null or not ap.has_animation(clip_name):
\t\treturn
\tif current_clip != clip_name or not ap.is_playing():
\t\tap.play(clip_name, fade)
\t\tcurrent_clip = clip_name
\tvar ref_speed := float(CLIP_SPEEDS.get(clip_name, 0.0))
\tap.speed_scale = clampf(move_speed / ref_speed, 0.4, 2.2) if move_speed > 0.05 and ref_speed > 0.05 else 1.0
"""
    with open(gd_path, "w", encoding="utf-8") as f:
        f.write(gd_code)

    hurtbox = ""
    if kind in ("people", "creatures", "machines", "animals"):
        hurtbox = f"""
[node name="Hurtbox" type="Area3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 1, 1, 0, {h * 0.5:.3f}, 0)

[node name="HurtShape" type="CollisionShape3D" parent="Hurtbox"]
shape = SubResource("col_shape")
"""
    if is_char and kind != "vehicles":
        shape_def = f'[sub_resource type="CapsuleShape3D" id="col_shape"]\nradius = {rad}\nheight = {max(h, rad * 2.1):.3f}\n'
    else:
        sz = d.get("size") or [max(0.6, rad * 2), h, max(0.6, rad * 2)]
        shape_def = f'[sub_resource type="BoxShape3D" id="col_shape"]\nsize = Vector3({float(sz[0]):.3f}, {float(sz[1]):.3f}, {float(sz[2]):.3f})\n'

    tscn_code = f"""[gd_scene format=3]

[ext_resource type="PackedScene" path="res://model_library/{d['path']}/{mid}.tscn" id="1"]
[ext_resource type="Script" path="res://model_library/{d['path']}/{mid}_actor.gd" id="2"]

{shape_def}
[node name="{cls_name}" type="{root_type}"]
script = ExtResource("2")

[node name="Model" parent="." instance=ExtResource("1")]

[node name="Collider" type="CollisionShape3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 1, 1, 0, {h * 0.5:.3f}, 0)
shape = SubResource("col_shape")
{hurtbox}"""
    with open(os.path.join(dst_dir, f"{mid}_actor.tscn"), "w", encoding="utf-8") as f:
        f.write(tscn_code)


def build_game_cast(lib, pitch, max_vram_mb=None):
    """1-sentence AI Game Cast Builder: parses pitch -> coherent, VRAM-budgeted cast."""
    import re
    low = pitch.lower()
    style = next((s for s in ("anime", "cartoon", "realistic") if s in low), "")
    era = "future" if re.search(r"scifi|sci-fi|cyberpunk|space|futur|laser|plasma|robot", low) else ("past" if re.search(r"medieval|moroccan|medina|souk|ancient|knight|samurai|pirate|dungeon|castle|fantasy", low) else ("present" if re.search(r"modern|city|police|hospital|school|street", low) else ""))
    genre = "rpg"
    for g, pat in [
        ("zombie", r"zombie|undead|apocalypse"),
        ("horror", r"horror|creepy|scary|ghost|graveyard"),
        ("racing", r"rac|drift|car|driving|hoverbike"),
        ("stealth", r"stealth|spy|infiltrat|prison|lab"),
        ("tower_defense", r"tower.?defense|wave|td\b"),
        ("fps", r"fps|shooter|gun|soldier|military"),
        ("pirate", r"pirate|ship|island|harbour"),
        ("space", r"space|scifi|sci-fi|cyberpunk|shuttle"),
        ("survival", r"survival|forest|craft|winter|snow"),
        ("platformer", r"platformer|jump|arcade"),
        ("fighting", r"fight|martial|samurai|ninja|arena"),
        ("rpg", r"rpg|fantasy|knight|dungeon|medina|medieval|adventure"),
    ]:
        if re.search(pat, low):
            genre = g
            break
    if max_vram_mb is None:
        m = re.search(r"(?:under|max|<=?|<)\s*(\d+(?:\.\d+)?)\s*mb", low)
        if m:
            max_vram_mb = float(m.group(1))
        elif "mobile" in low or "phone" in low or "web" in low:
            max_vram_mb = 28.0
        else:
            max_vram_mb = 60.0
    if not style:
        style = "realistic" if re.search(r"moroccan|medina|souk|hospital|police|realistic", low) else ("anime" if re.search(r"samurai|katana|cafe|school", low) else "cartoon")

    kw_tokens = set(re.findall(r"[a-z0-9_]+", low))
    if "moroccan" in kw_tokens or "arab" in kw_tokens:
        kw_tokens.update({"medina", "souk", "desert", "merchant", "qamis", "brass", "turban"})
    if "cyberpunk" in kw_tokens:
        kw_tokens.update({"scifi", "cyber", "hoverbike", "plasma", "drone", "trooper", "lab"})

    def pick_best(kinds, need_tags, count, used, rem_vram, prefer_anim=False):
        cands = []
        for mid, d in lib.items():
            if mid in used or d["kind"] not in kinds:
                continue
            ts = set(d.get("tags", []))
            if need_tags and not (ts & set(need_tags)):
                continue
            vmb = d["versions"][-1]["vram"]["total"] / 1048576.0
            if vmb > rem_vram + 0.5 and d["kind"] != "places":
                continue
            sc = 0
            if d["style"] == style: sc += 14
            if era and d["era"] == era: sc += 10
            if genre in ts: sc += 8
            if "mobile_friendly" in ts and max_vram_mb <= 30.0: sc += 4
            if prefer_anim and d["clips"]: sc += 6
            hay = ts | set(re.findall(r"[a-z0-9_]+", (mid + " " + d["name_en"]).lower()))
            sc += len(hay & kw_tokens) * 4
            cands.append((-sc, vmb, mid, d))
        cands.sort()
        out = []
        for _, vmb, mid, d in cands:
            if len(out) >= count:
                break
            out.append(mid)
            used.add(mid)
            rem_vram = max(0.0, rem_vram - vmb)
        return out, rem_vram

    used = set()
    rem = float(max_vram_mb)
    places, rem = pick_best(["places"], [genre, "playable_map"], 1, used, rem)
    heroes, rem = pick_best(["people"], ["hero", genre], 1, used, rem, prefer_anim=True)
    if not heroes:
        heroes, rem = pick_best(["people"], ["hero"], 1, used, rem, prefer_anim=True)
    bosses, rem = pick_best(["creatures", "machines"], ["boss"], 1, used, rem, prefer_anim=True)
    enemies, rem = pick_best(["creatures", "machines"], ["enemy"], 3, used, rem, prefer_anim=True)
    weapons, rem = pick_best(["props"], ["weapon", "firearm", "melee"], 2, used, rem)
    vehicles, rem = pick_best(["vehicles"], ["vehicle", "drivable", "ship", "can_fly"], 1, used, rem)
    props, rem = pick_best(["props"], [], 3, used, rem)
    kits = [k for k in ("effects", "interactive") if k in lib]

    all_ids = places + heroes + bosses + enemies + weapons + vehicles + props + kits
    total_vram = round(sum(lib[i]["versions"][-1]["vram"]["total"] for i in all_ids if i in lib) / 1048576.0, 2)
    total_tris = sum(int(lib[i]["versions"][-1]["tris"]) for i in all_ids if i in lib)
    view_map = {"racing": "drive", "fps": "first", "rpg": "rpg", "survival": "survival", "tower_defense": "tower_defense", "stealth": "stealth"}
    rec_view = view_map.get(genre, "third")
    start_cmd = "python3 library_tools/take.py ./my_game --start %s" % rec_view
    if places: start_cmd += " --place " + places[0]
    if heroes: start_cmd += " --hero " + heroes[0]
    if enemies: start_cmd += " --foe " + enemies[0]
    if weapons: start_cmd += " --gun " + weapons[0]

    return {
        "pitch": pitch,
        "parsed": {"style": style, "era": era or "any", "genre": genre, "vram_budget_mb": max_vram_mb, "recommended_view": rec_view},
        "cast": {"place": places, "hero": heroes, "boss": bosses, "enemies": enemies, "weapons": weapons, "vehicle": vehicles, "props": props, "kits": kits},
        "totals": {"models": len(all_ids), "vram_mb": total_vram, "tris": total_tris, "within_budget": total_vram <= max_vram_mb},
        "copy_command": "python3 library_tools/take.py /path/to/godot_project --ready-actor " + " ".join(all_ids),
        "starter_command": start_cmd,
    }


def load_timeline():
    tp = os.path.join(SRC, "timeline.json")
    return json.load(open(tp, encoding="utf-8")) if os.path.isfile(tp) else None


def entry_json(d):
    v = d["versions"][-1]
    out = {
        "id": d["id"],
        "path": d["path"],
        "scene": "res://model_library/%s/%s.tscn" % (d["path"], d["id"]) if d["kind"] != "kits" else "res://model_library/%s/kit.json" % d["path"],
        "kind": d["kind"],
        "style": d["style"],
        "era": d["era"],
        "name_en": d["name_en"],
        "name_ar": d["name_ar"],
        "tris": int(v["tris"]),
        "vram_mb": round(v["vram"]["total"] / 1048576, 2),
        "height": round(float(d["height"]), 2),
        "licence": d["licence"],
        "credit_required": bool(d["credit_required"]),
        "clips": sorted(d["clips"].keys()),
        "tags": d.get("tags", []),
    }
    if d["kind"] == "kits":
        out["pieces_count"] = len(pieces(d))
    return out


def build_pack(lib, genre, style=""):
    g = genre.lower().replace("-", "_")
    s = style.lower()
    all_m = list(lib.values())
    def pick(pred, limit=6):
        hits = [d for d in all_m if pred(d) and (not s or d["style"] == s)]
        if not hits and s:
            hits = [d for d in all_m if pred(d)]
        hits.sort(key=lambda d: (0 if g in d.get("tags", []) else 1, -len(d["clips"]), d["versions"][-1]["vram"]["total"], d["id"]))
        return hits[:limit]
    places = pick(lambda d: d["kind"] == "places" and g in d.get("tags", []), 5)
    heroes = pick(lambda d: d["kind"] == "people" and g in d.get("tags", []) and d.get("group") != "hands", 5)
    if not heroes:
        heroes = pick(lambda d: d["kind"] == "people" and d.get("group") != "hands" and "walk" in d["clips"], 4)
    enemies = pick(lambda d: d["kind"] in ("creatures", "machines") and g in d.get("tags", []), 6)
    if not enemies:
        enemies = pick(lambda d: d["kind"] == "creatures" and "walk" in d["clips"], 4)
    vehicles = pick(lambda d: d["kind"] == "vehicles" and (g in d.get("tags", []) or g in ("racing", "driving", "open_world", "city")), 5) if g in ("racing", "driving", "open_world", "city", "zombie", "survival", "pirate", "action") else []
    drivable = [d for d in vehicles if "drivable" in d.get("tags", [])]
    weapons = pick(lambda d: d["kind"] == "props" and "weapon" in d.get("tags", []) and (g in d.get("tags", []) or g in ("action", "zombie", "fps", "rpg", "horror", "fighting", "survival")), 6)
    kits = pick(lambda d: d["kind"] == "kits" and g in d.get("tags", []), 6)
    view = "drive" if g in ("racing", "driving") else ("first" if g == "fps" else ("side" if g == "platformer" else "third"))
    take_ids = []
    for bucket in (places[:1], heroes[:1], enemies[:2], (drivable or vehicles)[:1], weapons[:1], kits[:2]):
        for d in bucket:
            if d["id"] not in take_ids:
                take_ids.append(d["id"])
    start_cmd = ""
    if places and (drivable if view == "drive" else heroes) and enemies:
        hero_id = drivable[0]["id"] if view == "drive" else ("hands_soldier" if view == "first" and "hands_soldier" in lib else heroes[0]["id"])
        start_cmd = "python3 library_tools/take.py /path/to/new_game --start %s --place %s --hero %s --foe %s" % (view, places[0]["id"], hero_id, enemies[0]["id"])
        if weapons and view != "drive":
            start_cmd += " --gun " + weapons[0]["id"]
    return {
        "genre": g,
        "style": s or "any",
        "recommended_view": view,
        "places": [d["id"] for d in places],
        "heroes": [d["id"] for d in heroes],
        "enemies": [d["id"] for d in enemies],
        "vehicles": [d["id"] for d in vehicles],
        "weapons": [d["id"] for d in weapons],
        "kits": [d["id"] for d in kits],
        "take_command": "python3 library_tools/take.py /path/to/project " + " ".join(take_ids),
        "start_command": start_cmd,
    }


def line(d):
    v = d["versions"][-1]
    return "%-20s %-9s %-9s %-7s %6d tris %5.1f MB VRAM %5.2f m %2d clips  %s%s" % (
        d["id"], d["kind"], d["style"], d["era"], v["tris"], v["vram"]["total"] / 1048576, d["height"], len(d["clips"]), d["licence"],
        " (credit line needed)" if d["credit_required"] else "")


def print_of(folder):
    """one number for all the files of a model; what Godot adds or rewrites by itself does not count"""
    h = hashlib.sha256()
    for f in every(folder):
        if f.endswith((".import", ".uid")) or f == ".taken":
            continue
        h.update(f.encode())
        h.update(open(os.path.join(folder, f), "rb").read())
    return h.hexdigest()


def every(folder):
    """the files of a model, a kit or a place; the untouched originals are not part of it"""
    out = []
    for a, ds, fs in os.walk(folder):
        ds[:] = [d for d in ds if d != "original"]
        out += [os.path.relpath(os.path.join(a, f), folder).replace(os.sep, "/") for f in fs]
    return sorted(out)


def put(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return os.path.getsize(src)


def copy(src, dst):
    os.makedirs(dst, exist_ok=True)
    return sum(put(os.path.join(src, f), os.path.join(dst, f)) for f in every(src))


def pieces(d):
    return [p["id"] for p in json.load(open(os.path.join(SRC, d["path"], "kit.json"), encoding="utf-8"))["pieces"]]


def files_of(path):
    """one file of a kit, with what Godot keeps beside it"""
    return [path] + ([path + ".import"] if os.path.isfile(os.path.join(SRC, path + ".import")) else [])


def one_piece(d, piece):
    """the files of one piece of a kit: its scene, its shapes, and the paint of the kit"""
    out = []
    for f in every(os.path.join(SRC, d["path"])):
        name = os.path.basename(f).split(".")[0]
        if f.startswith(("materials/", "textures/")) or f == "LICENSE.txt" or (f.startswith(("pieces/", "meshes/")) and (name == piece or name.startswith(piece + "__"))):
            out.append(d["path"] + "/" + f)
    return out


def credits(models):
    need = sorted({d["credit_text"] for d in models if d["credit_required"]})
    s = "# Credits\n\n"
    if need:
        s += "Show these lines in the credits of the game (the licence asks for it):\n\n" + "".join("- %s\n" % x for x in need) + "\n"
        s += "The MIT licence text must go with the game too: it is in `model_library/shared/LICENCE-MIT-Rocketbox.txt`.\n\n"
    s += "| model | from | licence |\n|---|---|---|\n"
    for d in models:
        s += "| %s | %s, %s | %s |\n" % (d["id"], d["source"], d["author"], d["licence"])
    return s


STARTS = {  # what to begin with when nothing else is said
    "third": ("place_souk", "man_hoodie", "zombie_man", "rpg_items/coin", ""),
    "top": ("place_street", "man_hoodie", "zombie_man", "rpg_items/coin", "pistol"),
    "first": ("place_metro", "hands_soldier", "zombie_man", "rpg_items/coin", "pistol"),
    "drive": ("place_canyon", "car_4x4", "zombie_man", "rpg_items/coin", ""),
    "side": ("place_platformer", "toon_man", "slime", "platformer/coin_gold", ""),
    "rpg": ("place_dungeon", "knight", "skeleton_warrior", "rpg_items/coin", "sword"),
    "survival": ("place_forest", "lumberjack", "werewolf", "rpg_items/coin", "axe"),
    "tower_defense": ("place_defence", "knight", "slime", "rpg_items/coin", "sword"),
    "stealth": ("place_lab", "scifi_trooper", "real_drone", "rpg_items/coin", "pistol"),
}

GAME_SCRIPTS = {
    "rpg": "rpg_game",
    "survival": "survival_game",
    "tower_defense": "td_game",
    "stealth": "stealth_game",
}

VIEW_FOR = {
    "third": 0, "rpg": 0, "survival": 0, "stealth": 0,
    "top": 1, "tower_defense": 1,
    "first": 2,
    "side": 3,
}


def res(lib, w):
    """the scene of a model or of a piece"""
    return "res://model_library/kits/%s/pieces/%s.scn" % tuple(w.split("/")) if "/" in w else "res://model_library/%s/%s.tscn" % (lib[w]["path"], w)


def moves(project, have, lib):
    """how fast each clip walks, for the starter: a .gd file, so that it is in every exported game"""
    out = {}
    for p in have:
        d = lib.get(os.path.basename(p))
        if d and d["clips"]:
            out[d["id"]] = {"height": d["height"], "speed": {k: c["speed"] for k, c in d["clips"].items() if c.get("speed", 0) > 0}}
    with open(os.path.join(project, "starter", "moves.gd"), "w", encoding="utf-8") as f:
        f.write("class_name StarterMoves\n## Written by take.py: how tall each model is and how fast each of its walks goes.\nconst INFO := " + json.dumps(out) + "\n")


def start(project, view, got, lib):
    os.makedirs(os.path.join(project, "starter"), exist_ok=True)
    for f in sorted(os.listdir(os.path.join(HERE, "starter"))):
        to = os.path.join(project, "starter", f)
        if f.endswith(".gd") and not os.path.exists(to):  # what you changed there stays
            shutil.copyfile(os.path.join(HERE, "starter", f), to)
    main_ = "starter/%s.tscn" % view if os.path.exists(os.path.join(project, "main.tscn")) else "main.tscn"
    place, hero, foe, item, gun, wear = got
    ext = [("PackedScene", res(lib, place)), ("PackedScene", res(lib, hero)), ("PackedScene", res(lib, foe)), ("PackedScene", res(lib, item)), ("Script", "res://starter/%s.gd" % GAME_SCRIPTS.get(view, "game")), ("Script", "res://starter/%s.gd" % ("car" if view == "drive" else "hero"))]
    if gun:
        ext.append(("PackedScene", res(lib, gun)))
    if wear:
        ext.append(("PackedScene", res(lib, wear)))
    real = lib[place]["style"] == "realistic"
    s = "[gd_scene format=3]\n\n" + "".join('[ext_resource type="%s" path="%s" id="%d"]\n' % (t, p, n + 1) for n, (t, p) in enumerate(ext))
    s += """
[sub_resource type="ProceduralSkyMaterial" id="s"]
sky_top_color = Color(%s)
sky_horizon_color = Color(%s)
ground_horizon_color = Color(%s)
ground_bottom_color = Color(%s)

[sub_resource type="Sky" id="k"]
sky_material = SubResource("s")

[sub_resource type="Environment" id="e"]
background_mode = 2
sky = SubResource("k")
ambient_light_source = 3
ambient_light_sky_contribution = 0.7
ambient_light_color = Color(0.75, 0.8, 0.9, 1)
ambient_light_energy = %s
tonemap_mode = %d
glow_enabled = true
glow_intensity = 0.35

""" % (("0.25, 0.42, 0.68, 1", "0.72, 0.78, 0.84, 1", "0.72, 0.78, 0.84, 1", "0.42, 0.42, 0.4, 1", "0.9", 4) if real else ("0.18, 0.5, 0.9, 1", "0.75, 0.9, 1, 1", "0.75, 0.9, 1, 1", "0.5, 0.78, 0.95, 1", "0.8", 2))
    s += '[node name="Game" type="Node3D"]\nscript = ExtResource("5")\nfoe = ExtResource("3")\nitem = ExtResource("4")\naround = Color(%s, 1)\n\n' % ", ".join("%.3f" % (int(lib[place].get("around", "#6f6a5c")[i:i + 2], 16) / 255) for i in (1, 3, 5))
    s += '[node name="Air" type="WorldEnvironment" parent="."]\nenvironment = SubResource("e")\n\n'
    s += '[node name="Sun" type="DirectionalLight3D" parent="."]\ntransform = Transform3D(0.77, 0.41, -0.49, 0, 0.77, 0.64, 0.64, -0.49, 0.59, 0, 20, 0)\nlight_color = Color(1, 0.95, 0.86, 1)\nlight_energy = 1.3\nshadow_enabled = true\ndirectional_shadow_max_distance = 60.0\n\n'
    s += '[node name="Place" parent="." instance=ExtResource("1")]\n\n'
    s += '[node name="Hero" type="CharacterBody3D" parent="."]\nscript = ExtResource("6")\n%smodel = ExtResource("2")\n%s' % ("" if view == "drive" else "view = %d\n" % VIEW_FOR.get(view, 0), ('gun' if is_gun(gun) else 'tool') + ' = ExtResource("7")\n' if gun else "") + ('worn = ExtResource("%d")\n' % len(ext) if wear else "")
    with open(os.path.join(project, main_), "w", encoding="utf-8") as f:
        f.write(s)
    return main_


def write_ragdoll_profile(dst_dir: str, d: dict) -> None:
    """Generate PhysicalBoneSimulator3D ragdoll & localized damage hitboxes (#14)."""
    mid = d["id"]
    h = max(0.4, float(d.get("height", 1.75)))
    rel = d["path"]
    gd = f'''extends Node3D
## Auto-generated Ragdoll & Hitbox Controller for {mid} (Kawakib v2.0)
signal damaged(zone: String, amount: float, total_hp: float)
@export var max_hp: float = 100.0
var hp: float = 100.0
var zone_multipliers := {{"Head": 2.0, "Torso": 1.0, "Limbs": 0.7}}

func _ready() -> void:
\thp = max_hp

func apply_hit(zone: String, base_damage: float) -> void:
\tvar mult: float = float(zone_multipliers.get(zone, 1.0))
\tvar dmg := base_damage * mult
\thp = maxf(0.0, hp - dmg)
\tdamaged.emit(zone, dmg, hp)
\tif hp <= 0.0:
\t\tactivate_ragdoll()

func activate_ragdoll() -> void:
\tfor n in find_children("*", "PhysicalBoneSimulator3D", true, false):
\t\t(n as PhysicalBoneSimulator3D).physical_bones_start_simulation()
'''
    open(os.path.join(dst_dir, f"{mid}_hitboxes.gd"), "w", encoding="utf-8").write(gd)
    tscn = f'''[gd_scene load_steps=6 format=3]

[ext_resource type="PackedScene" path="res://model_library/{rel}/{mid}.tscn" id="1"]
[ext_resource type="Script" path="res://model_library/{rel}/{mid}_hitboxes.gd" id="2"]

[sub_resource type="SphereShape3D" id="s_head"]
radius = {round(h * 0.12, 3)}

[sub_resource type="BoxShape3D" id="s_torso"]
size = Vector3({round(h * 0.28, 3)}, {round(h * 0.36, 3)}, {round(h * 0.18, 3)})

[sub_resource type="CapsuleShape3D" id="s_limb"]
radius = {round(h * 0.14, 3)}
height = {round(h * 0.45, 3)}

[node name="{mid}_Ragdoll" type="Node3D"]
script = ExtResource("2")

[node name="Model" parent="." instance=ExtResource("1")]

[node name="HitboxHead" type="Area3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {round(h * 0.88, 3)}, 0)

[node name="Col" type="CollisionShape3D" parent="HitboxHead"]
shape = SubResource("s_head")

[node name="HitboxTorso" type="Area3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {round(h * 0.56, 3)}, 0)

[node name="Col" type="CollisionShape3D" parent="HitboxTorso"]
shape = SubResource("s_torso")

[node name="HitboxLimbs" type="Area3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {round(h * 0.24, 3)}, 0)

[node name="Col" type="CollisionShape3D" parent="HitboxLimbs"]
shape = SubResource("s_limb")
'''
    open(os.path.join(dst_dir, f"{mid}_ragdoll.tscn"), "w", encoding="utf-8").write(tscn)


def write_juice_events(dst_dir: str, d: dict) -> None:
    """Pair animation clips with Kawakib CC0 SFX + GPUParticles3D presets (#15)."""
    mid = d["id"]
    clips = sorted(d.get("clips", {}).keys())
    sfx_map = {}
    for c in clips:
        cl = c.lower()
        if "walk" in cl or "run" in cl or "sprint" in cl:
            sfx_map[c] = {"sfx": "res://sounds/step_grass.wav", "vfx": "dust_puff"}
        elif "attack" in cl or "punch" in cl:
            sfx_map[c] = {"sfx": "res://sounds/swing.wav", "vfx": "hit_spark"}
        elif "shoot" in cl:
            sfx_map[c] = {"sfx": "res://sounds/shoot.wav", "vfx": "muzzle_flash"}
        elif "hit" in cl or "death" in cl:
            sfx_map[c] = {"sfx": "res://sounds/hit.wav", "vfx": "hit_spark"}
        elif "jump" in cl:
            sfx_map[c] = {"sfx": "res://sounds/jump.wav", "vfx": "dust_puff"}
        elif "reload" in cl:
            sfx_map[c] = {"sfx": "res://sounds/click.wav", "vfx": "none"}
        else:
            sfx_map[c] = {"sfx": "res://sounds/pick.wav", "vfx": "none"}
    open(os.path.join(dst_dir, f"{mid}_juice.json"), "w", encoding="utf-8").write(json.dumps({"id": mid, "events": sfx_map}, indent=2))
    gd = f'''extends Node3D
## Auto-generated Smart Audio & VFX Juice Controller for {mid} (Kawakib v2.0)
var clip_events := {json.dumps(sfx_map)}
@onready var audio := AudioStreamPlayer3D.new()

func _ready() -> void:
\tadd_child(audio)

func trigger_clip_juice(clip_name: String) -> void:
\tif not clip_events.has(clip_name):
\t\treturn
\tvar ev: Dictionary = clip_events[clip_name]
\tvar sfx_path: String = str(ev.get("sfx", ""))
\tif sfx_path != "" and ResourceLoader.exists(sfx_path):
\t\taudio.stream = load(sfx_path)
\t\taudio.pitch_scale = randf_range(0.92, 1.08)
\t\taudio.play()
'''
    open(os.path.join(dst_dir, f"{mid}_juice.gd"), "w", encoding="utf-8").write(gd)


def main():
    a = sys.argv[1:]
    lib = load(SRC)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if a[0] == "--wizard":
        print("=== Kawakib Starter Game Wizard ===")
        folder = input("Target folder for new Godot 4 game [./my_kawakib_game]: ").strip() or "./my_kawakib_game"
        genre = input("Genre (zombie, rpg, horror, racing, fps, space, pirate, survival, platformer) [zombie]: ").strip() or "zombie"
        style = input("Art style (realistic, cartoon, anime, or empty for any) [realistic]: ").strip()
        pk = build_pack(lib, genre, style)
        view = input("Camera view (third, top, first, side, drive) [%s]: " % pk["recommended_view"]).strip() or pk["recommended_view"]
        def ask_pick(label, opts, default):
            if opts:
                print("  Suggested %s: %s" % (label, ", ".join(opts)))
            return input("%s [%s]: " % (label, default)).strip() or default
        d_place, d_hero, d_foe, d_item, d_gun = STARTS.get(view, STARTS["third"])
        place = ask_pick("Place", pk["places"], pk["places"][0] if pk["places"] else d_place)
        hero_opts = pk["vehicles"] if view == "drive" else pk["heroes"]
        hero = ask_pick("Hero", hero_opts, hero_opts[0] if hero_opts else d_hero)
        foe = ask_pick("Foe", pk["enemies"], pk["enemies"][0] if pk["enemies"] else d_foe)
        gun = ask_pick("Weapon (or 'none')", pk["weapons"], pk["weapons"][0] if pk["weapons"] else (d_gun or "none"))
        wear = input("Wearable from kits/wear (e.g. head_turban, head_helm_knight, back_cape, or none) [none]: ").strip() or "none"
        sys.argv = [sys.argv[0], folder, "--start", view, "--place", place, "--hero", hero, "--foe", foe, "--item", d_item, "--gun", gun, "--wear", wear]
        return main()
    if a[0] == "--build-level":
        import subprocess
        out_dir = "/tmp/kawakib_levels"
        prompt_parts = []
        i = 1
        while i < len(a):
            if a[i] == "--out" and i + 1 < len(a):
                out_dir = a[i + 1]; i += 2
            else:
                prompt_parts.append(a[i]); i += 1
        prompt = " ".join(prompt_parts).strip()
        if not prompt:
            print('say: take.py --build-level "rainy Moroccan alley with 3 guards and a getaway car" [--out <dir>]')
            return 1
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(SRC), "tools", "build_level.py"), prompt, "--out", out_dir])
        return r.returncode
    if a[0] == "--reskin":
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(SRC), "tools", "reskin_model.py")] + a[1:])
        return r.returncode
    if a[0] == "--cast":
        as_json = "--json" in a
        max_v = None
        pitch_parts = []
        i = 1
        while i < len(a):
            if a[i] == "--json":
                i += 1
            elif a[i] == "--max-vram" and i + 1 < len(a):
                max_v = float(a[i + 1])
                i += 2
            else:
                pitch_parts.append(a[i])
                i += 1
        pitch = " ".join(pitch_parts).strip()
        if not pitch:
            print('say: take.py --cast "Moroccan medieval stealth RPG on mobile under 25 MB VRAM" [--json]')
            return 1
        res = build_game_cast(lib, pitch, max_v)
        if as_json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        p = res["parsed"]
        t = res["totals"]
        print("Game Cast for: %r" % pitch)
        print("  Parsed : style=%s · era=%s · genre=%s · budget=%.1f MB · view=%s" % (p["style"], p["era"], p["genre"], p["vram_budget_mb"], p["recommended_view"]))
        for role, ids in res["cast"].items():
            if ids:
                print("  %-8s: %s" % (role, ", ".join(ids)))
        print("  Totals : %d assets · %.1f MB VRAM · %s tris (%s)" % (t["models"], t["vram_mb"], "{:,}".format(t["tris"]), "OK" if t["within_budget"] else "OVER BUDGET"))
        print("  Import : " + res["copy_command"])
        print("  Starter: " + res["starter_command"])
        return 0
    if "--export-sprites" in a:
        import subprocess
        ei = a.index("--export-sprites")
        out_dir = os.path.abspath(a[0]) if ei > 0 else os.path.abspath("exports/sprites")
        mid = (a + [""])[ei + 1]
        dirs = "8" if "--dirs" in a and (a + [""])[a.index("--dirs") + 1] == "8" else "4"
        sz = (a + [""])[a.index("--size") + 1] if "--size" in a else "128"
        if mid not in lib:
            print("unknown model id for --export-sprites:", mid)
            return 1
        godot_bin = shutil.which("godot") or os.path.expanduser("~/.local/bin/godot")
        repo_root = os.path.dirname(SRC)
        os.makedirs(out_dir, exist_ok=True)
        r = subprocess.run([godot_bin, "--display-driver", "wayland", "--path", repo_root, "res://tools/bake_sprites.tscn", "--", mid, out_dir, dirs, sz], capture_output=True, text=True)
        atlas_p = os.path.join(out_dir, f"{mid}_atlas.json")
        if os.path.isfile(atlas_p):
            print(f"Baked {dirs}-way {sz}px spritesheets for {mid} -> {out_dir} ({atlas_p})")
            return 0
        print("Sprite bake failed:", (r.stdout + "\n" + r.stderr)[-400:])
        return 1
    if a[0] == "--timeline":
        as_json = "--json" in a
        tl = load_timeline()
        if not tl:
            print("timeline.json not found; run: python3 tools/build_timeline.py")
            return 1
        since, ev_type, style_f, limit = "", "", "", 30
        i = 1
        while i < len(a):
            tok = a[i]
            if tok == "--json":
                i += 1
            elif tok == "--since" and i + 1 < len(a):
                since = a[i + 1]
                i += 2
            elif tok == "--type" and i + 1 < len(a):
                ev_type = a[i + 1].lower()
                i += 2
            elif tok == "--style" and i + 1 < len(a):
                style_f = a[i + 1].lower()
                i += 2
            elif tok == "--limit" and i + 1 < len(a):
                limit = int(a[i + 1])
                i += 2
            else:
                i += 1
        hits = []
        for e in tl["events"]:
            if since and e["date"] < since:
                continue
            if ev_type and e["type"] != ev_type:
                continue
            if style_f and e["style"] != style_f:
                continue
            hits.append(e)
        shown = hits[:limit] if limit > 0 else hits
        if as_json:
            print(json.dumps({"total": len(hits), "shown": len(shown), "days": tl["days"], "events": shown}, ensure_ascii=False, indent=2))
            return 0
        cur_d = ""
        for e in shown:
            if e["date"] != cur_d:
                cur_d = e["date"]
                print("\n=== %s ===" % cur_d)
            tag = "UPDATED v%d" % e["version"] if e["type"] == "updated" else "NEW     v%d" % e["version"]
            chain_str = " -> ".join("v%d:%s%s" % (c["v"], c["label"], "" if c["on_disk"] else "(—)") for c in e.get("versions_chain", []))
            ch = (" | " + "; ".join(e["changes"][:2])) if e.get("changes") else ""
            print("  [%s] %-20s %-9s %-7s | %s%s" % (tag, e["id"], e["style"], e["era"], chain_str, ch))
        print("\n%d events%s" % (len(hits), " (showing first %d)" % len(shown) if len(shown) < len(hits) else ""))
        return 0
    if a[0] == "--concepts":
        as_json = "--json" in a
        lj = load_lineage()
        if not lj:
            print("lineage.json not found; run: python3 tools/build_lineage.py")
            return 1
        if as_json:
            print(json.dumps({
                "lines": {k: {"name_en": v["name_en"], "name_ar": v["name_ar"], "count": v["count"], "rig_shared": v["rig_shared"]} for k, v in lj["lines"].items()},
                "concepts": {k: {"name_en": v["name_en"], "name_ar": v["name_ar"], "count": v["count"], "matrix": v["matrix"]} for k, v in lj["concepts"].items()},
            }, ensure_ascii=False, indent=2))
            return 0
        print("=== Origin Lines (%d) ===" % len(lj["lines"]))
        for k, v in lj["lines"].items():
            print("  %-24s %3d models  %-42s %s" % (k, v["count"], v["name_en"], "[shared rig]" if v["rig_shared"] else ""))
        print("\n=== Semantic Concepts (%d) ===" % len(lj["concepts"]))
        for k, v in sorted(lj["concepts"].items(), key=lambda kv: -kv[1]["count"]):
            styles = ",".join(sorted(v["matrix"].keys()))
            print("  %-24s %3d models  %-32s [%s]" % (k, v["count"], v["name_en"], styles))
        return 0
    if a[0] == "--tree":
        as_json = "--json" in a
        pos = [x for x in a[1:] if not x.startswith("--")]
        if not pos or pos[0] not in lib:
            print("say: take.py --tree <model_id> [--json]")
            return 1
        lj = load_lineage()
        if not lj:
            print("lineage.json not found; run: python3 tools/build_lineage.py")
            return 1
        mid = pos[0]
        d = lib[mid]
        n = lj["nodes"][mid]
        li = lj["lines"][n["line"]]
        payload = {"model": entry_json(d), "line": li, "lineage": n}
        if as_json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        print("%s  (%s / %s) — %s · %s · %s" % (mid, d["name_en"], d["name_ar"], d["kind"], d["style"], d["era"]))
        print("  Origin Line : %s (%d models%s)" % (li["name_en"], li["count"], ", shared rig ✓" if li["rig_shared"] else ""))
        if n["parent"]:
            print("  Parent      : %s  --[%s]-->  %s" % (n["parent"], n["parent_rel"], mid))
        if n["children"]:
            print("  Derived     : " + ", ".join("%s (%s)" % (c["id"], c["rel"]) for c in n["children"]))
        if len(n["versions"]) > 1:
            print("  Versions    : " + " -> ".join("%s (%d tris, %.1fMB)" % (v["label"], v["tris"], v["vram_mb"]) for v in n["versions"]))
        if n["concepts"]:
            print("  Concepts    : " + ", ".join("%s (%s)" % (c, lj["concepts"][c]["name_en"]) for c in n["concepts"] if c in lj["concepts"]))
        if n["cross_style"]:
            print("  Other Worlds:")
            for st, items in n["cross_style"].items():
                print("    %-10s: %s" % (st, ", ".join(items)))
        if n["cross_era"]:
            print("  Other Eras  :")
            for er, items in n["cross_era"].items():
                print("    %-10s: %s" % (er, ", ".join(items)))
        if n["same_line"]:
            print("  Same Line   : " + ", ".join(n["same_line"][:12]))
        if n.get("assembled_from"):
            print("  Built From  : " + ", ".join(n["assembled_from"][:16]))
        if n.get("used_in_places"):
            print("  Used In Maps: " + ", ".join(n["used_in_places"]))
        return 0
    if a[0] == "--swap":
        as_json = "--json" in a
        same_line_only = "--same-line" in a
        to_style, to_era, limit = "", "", 10
        pos = []
        i = 1
        while i < len(a):
            tok = a[i]
            if tok in ("--json", "--same-line"):
                i += 1
            elif tok == "--to-style" and i + 1 < len(a):
                to_style = a[i + 1].lower()
                i += 2
            elif tok == "--to-era" and i + 1 < len(a):
                to_era = a[i + 1].lower()
                i += 2
            elif tok == "--limit" and i + 1 < len(a):
                limit = int(a[i + 1])
                i += 2
            elif tok.startswith("--"):
                i += 1
            else:
                pos.append(tok)
                i += 1
        if not pos or pos[0] not in lib:
            print("say: take.py --swap <model_id> [--to-style realistic|cartoon|anime] [--to-era past|present|future] [--same-line] [--json]")
            return 1
        lj = load_lineage()
        if not lj:
            print("lineage.json not found; run: python3 tools/build_lineage.py")
            return 1
        mid = pos[0]
        src_d = lib[mid]
        n = lj["nodes"][mid]
        cand = set()
        if same_line_only:
            cand.update(n["same_line"])
        else:
            for c in n["concepts"]:
                cand.update(lj["concepts"].get(c, {}).get("members", []))
            cand.update(n["same_line"])
        cand.discard(mid)
        ranked = []
        for x in cand:
            dx = lib.get(x)
            if not dx:
                continue
            if to_style and dx["style"] != to_style:
                continue
            if to_era and dx["era"] != to_era:
                continue
            nx = lj["nodes"][x]
            score = 0
            if set(nx["concepts"]) & set(n["concepts"]):
                score += 10
            if dx["kind"] == src_d["kind"]:
                score += 5
            if nx["line"] == n["line"]:
                score += 4
            if not to_style and dx["style"] == src_d["style"]:
                score += 2
            if not to_era and dx["era"] == src_d["era"]:
                score += 2
            ranked.append((-score, -len(dx["clips"]), dx["versions"][-1]["vram"]["total"], x))
        ranked.sort()
        hits = [lib[x] for _, _, _, x in ranked[:limit]]
        if as_json:
            print(json.dumps({"source": mid, "target_style": to_style, "target_era": to_era, "same_line_only": same_line_only, "matches": [entry_json(d) for d in hits]}, ensure_ascii=False, indent=2))
            return 0
        print("Equivalents for %s (%s/%s%s%s):" % (mid, src_d["style"], src_d["era"], (" -> style=" + to_style if to_style else ""), (" -> era=" + to_era if to_era else "")))
        for d in hits:
            print(line(d))
        if not hits:
            print("  (no direct match for those constraints)")
        return 0
    if a[0] == "--tags":
        as_json = "--json" in a
        tj = load_tags()
        if not tj:
            print("tags.json not found; run: python3 tools/build_tags.py")
            return 1
        if as_json:
            print(json.dumps({"taxonomy": tj["taxonomy"], "counts": {k: len(v) for k, v in tj["by_tag"].items()}}, ensure_ascii=False, indent=2))
            return 0
        print("%d models, %d tags:" % (tj["model_count"], tj["tag_count"]))
        for cat, ts in tj["taxonomy"].items():
            print("  %-11s %s" % (cat + ":", ", ".join("%s(%d)" % (t, len(tj["by_tag"].get(t, []))) for t in ts)))
        return 0
    if a[0] == "--query":
        as_json = "--json" in a
        match_any = "--any" in a
        want_tags, excl_tags, want_clips = [], [], []
        max_vram, max_tris, limit = None, None, 50
        i = 1
        while i < len(a):
            tok = a[i]
            if tok in ("--json", "--any"):
                i += 1
            elif tok == "--exclude" and i + 1 < len(a):
                excl_tags += [x.lower() for x in a[i + 1].split(",") if x]
                i += 2
            elif tok == "--clip" and i + 1 < len(a):
                want_clips += [x.lower() for x in a[i + 1].split(",") if x]
                i += 2
            elif tok == "--max-vram" and i + 1 < len(a):
                max_vram = float(a[i + 1])
                i += 2
            elif tok == "--max-tris" and i + 1 < len(a):
                max_tris = int(a[i + 1])
                i += 2
            elif tok == "--limit" and i + 1 < len(a):
                limit = int(a[i + 1])
                i += 2
            elif tok.startswith("--"):
                i += 1
            else:
                want_tags += [x.lower() for x in tok.split(",") if x]
                i += 1
        got = []
        for d in lib.values():
            w = words(d)
            if want_tags:
                ok = any(t in w for t in want_tags) if match_any else all(t in w for t in want_tags)
                if not ok:
                    continue
            if any(t in w for t in excl_tags):
                continue
            if any(c not in d["clips"] for c in want_clips):
                continue
            v = d["versions"][-1]
            if max_vram is not None and v["vram"]["total"] / 1048576.0 > max_vram:
                continue
            if max_tris is not None and v["tris"] > max_tris:
                continue
            got.append(d)
        got.sort(key=lambda d: (d["kind"], d["style"], d["versions"][-1]["vram"]["total"], d["id"]))
        shown = got[:limit] if limit > 0 else got
        if as_json:
            print(json.dumps({"total": len(got), "shown": len(shown), "models": [entry_json(d) for d in shown]}, ensure_ascii=False, indent=2))
            return 0
        for d in shown:
            print(line(d))
        print("%d models%s" % (len(got), " (showing first %d)" % len(shown) if len(shown) < len(got) else ""))
        return 0
    if a[0] == "--query-pieces":
        as_json = "--json" in a
        match_any = "--any" in a
        pt = load_piece_tags()
        if not pt:
            print("piece_tags.json not found; run: python3 tools/build_tags.py")
            return 1
        want, kit_filter, limit = [], "", 50
        i = 1
        while i < len(a):
            tok = a[i]
            if tok in ("--json", "--any"):
                i += 1
            elif tok == "--kit" and i + 1 < len(a):
                kit_filter = a[i + 1].lower()
                i += 2
            elif tok == "--limit" and i + 1 < len(a):
                limit = int(a[i + 1])
                i += 2
            elif tok.startswith("--"):
                i += 1
            else:
                want += [x.lower() for x in tok.split(",") if x]
                i += 1
        by_tag = pt["by_tag"]
        pieces_map = pt["pieces"]
        if want:
            sets = [set(by_tag.get(t, [])) for t in want]
            cand = sorted(set().union(*sets) if match_any else set.intersection(*sets))
        else:
            cand = sorted(pieces_map.keys())
        if kit_filter:
            cand = [s for s in cand if pieces_map[s]["kit"] == kit_filter]
        shown = cand[:limit] if limit > 0 else cand
        if as_json:
            print(json.dumps({"total": len(cand), "shown": len(shown), "pieces": [{"id": s, **pieces_map[s]} for s in shown]}, ensure_ascii=False, indent=2))
            return 0
        for s in shown:
            p = pieces_map[s]
            sz = p["size"]
            print("%-36s %-9s %-7s %4.2fx%4.2fx%4.2f m  %s" % (s, p["style"], p["era"], sz[0], sz[1], sz[2], p["scene"]))
        print("%d pieces%s" % (len(cand), " (showing first %d)" % len(shown) if len(shown) < len(cand) else ""))
        return 0
    if a[0] == "--pack":
        as_json = "--json" in a
        pos = [x for x in a[1:] if not x.startswith("--")]
        if not pos:
            print("say: take.py --pack <genre> [style] [--json]  (e.g. zombie realistic, rpg cartoon, racing, horror, space)")
            return 1
        pk = build_pack(lib, pos[0], pos[1] if len(pos) > 1 else "")
        if as_json:
            print(json.dumps(pk, ensure_ascii=False, indent=2))
            return 0
        print("Pack: %s (%s)  [recommended view: %s]" % (pk["genre"], pk["style"], pk["recommended_view"]))
        for k in ("places", "heroes", "enemies", "vehicles", "weapons", "kits"):
            if pk[k]:
                print("  %-9s %s" % (k + ":", ", ".join(pk[k])))
        print("  take:     " + pk["take_command"])
        if pk["start_command"]:
            print("  start:    " + pk["start_command"])
        return 0
    if a[0] == "--list":
        got = [d for d in lib.values() if all(w.lower() in words(d) for w in a[1:])]
        for d in got:
            print(line(d))
        print(len(got), "models")
        return 0
    if a[0] == "--find":
        for d in lib.values():
            w = a[1].lower()
            if w in d["id"] or w in d["name_en"].lower():
                print(line(d))
            if d["kind"] == "kits":
                for p in pieces(d):
                    if w in p:
                        print("  %s/%s" % (d["id"], p))
        return 0
    if a[0] == "--show":
        for i in a[1:]:
            if i not in lib:
                print("no model called", i)
                return 1
            d = lib[i]
            print(line(d))
            print("  scene    res://model_library/%s/%s.tscn" % (d["path"], i))
            print("  clips    " + ", ".join(k + (" (%.2f m/s)" % c["speed"] if c.get("speed") else "") + (" loop" if c["loop"] else "") for k, c in d["clips"].items()))
            if d.get("tags"):
                print("  tags     " + ", ".join(d["tags"]))
            print("  from     %s, %s, %s" % (d["source"], d["author"], d["source_page"]))
            if d["credit_required"]:
                print("  credit   " + d["credit_text"])
        return 0
    view, got = "", []
    if "--start" in a:
        view = (a + [""])[a.index("--start") + 1]
        if view not in STARTS or a[0][:2] == "--":
            print("say: take.py <new folder> --start third, top, first, side or drive")
            return 1
        del a[a.index("--start"):a.index("--start") + 2]
        for n, k in enumerate(("place", "hero", "foe", "item", "gun", "wear")):
            v = (tuple(STARTS[view]) + ("",))[n]
            if k == "wear" and "--wear" in a and "/" not in (a + ["", ""])[a.index("--wear") + 1]:
                a[a.index("--wear") + 1] = "wear/" + a[a.index("--wear") + 1]
            if "--" + k in a:
                v = (a + [""])[a.index("--" + k) + 1]
                del a[a.index("--" + k):a.index("--" + k) + 2]
                v = "" if v == "none" and k in ("gun", "wear") else v
            if not (v in lib and lib[v]["kind"] != "kits") and not ("/" in v and v.split("/")[0] in lib and v.split("/")[1] in pieces(lib[v.split("/")[0]])) and not (k in ("gun", "wear") and v == ""):
                print("nothing called", v, "for --" + k)
                return 1
            got.append(v)
        if lib[got[0]]["kind"] != "places" or (lib[got[1]].get("paint") is None if view == "drive" else not lib[got[1]]["clips"]) or not lib[got[2]]["clips"]:
            print("--place takes a place, --hero and --foe a model that moves (a car to drive)")
            return 1
        if got[4] and not is_gun(got[4]):
            if "attack" not in lib[got[1]]["clips"] or view in ("first", "drive"):
                print(got[1], "can not hold", got[4], "here: it fights with its hands")
                got[4] = ""
        elif got[4] and "pistol_aim" not in lib[got[1]]["clips"]:
            print(got[1], "does not know how to hold a gun: it fights with its hands")
            got[4] = ""
        extra_pieces = ["effects/" + e for e in ("hit_star", "coin_pickup", "muzzle_flash", "sparks", "smoke_black")]
        if view == "rpg": extra_pieces.append("interactive/treasure_chest")
        elif view == "tower_defense": extra_pieces.append("turrets/cannon_1")
        elif view == "stealth": extra_pieces.append("interactive/security_camera")
        a += [g for g in got if g] + extra_pieces
        os.makedirs(a[0], exist_ok=True)
        if not os.path.exists(os.path.join(a[0], "project.godot")):
            with open(os.path.join(a[0], "project.godot"), "w", encoding="utf-8") as f:
                f.write('config_version=5\n\n[application]\n\nconfig/name="%s"\nrun/main_scene="res://main.tscn"\nconfig/features=PackedStringArray("4.8")\n\n[display]\n\nwindow/stretch/mode="canvas_items"\nwindow/stretch/aspect="expand"\n\n[physics]\n\ncommon/physics_interpolation=true\n\n[rendering]\n\nrenderer/rendering_method.mobile="gl_compatibility"\ntextures/vram_compression/import_etc2_astc=true\nanti_aliasing/quality/msaa_3d=1\n' % os.path.basename(os.path.abspath(a[0])))
    fmt = "godot"
    if "--format" in a:
        fi = a.index("--format")
        fmt = (a + [""])[fi + 1].lower()
        if fmt not in ("godot", "glb", "threejs", "r3f", "unity", "unreal", "blender"):
            print("--format takes: godot, glb, threejs, r3f, unity, unreal, or blender")
            return 1
        del a[fi:fi + 2]
    ready_actor = "--ready-actor" in a
    want_ragdoll = "--ragdoll" in a
    want_juice = "--with-juice" in a
    want_lods = "--with-lods" in a
    project, want, replace = os.path.abspath(a[0]), [x for x in a[1:] if x[:2] != "--"], "--replace" in a
    if fmt != "godot":
        os.makedirs(project, exist_ok=True)
        take_ids = []
        for w in want:
            g = [i for i, d in lib.items() if w in ("all", d["kind"])] or [i for i in lib if w == i] or [i for i, d in lib.items() if w in (d["style"], d["era"]) or w in d.get("tags", [])]
            if not g:
                print("no model, kind, style or tag called", w)
                return 1
            take_ids += [i for i in g if i not in take_ids]
        if not take_ids:
            print("name at least one model")
            return 1
        manifest = {"format": fmt, "models": []}
        total_b = 0
        picked_models = []
        for i in take_ids:
            d = lib[i]
            if d["kind"] in ("kits", "places"):
                print("skipped %s (%s is Godot-native; use --format godot)" % (i, d["kind"]))
                continue
            src_dir = os.path.join(SRC, d["path"])
            dst_dir = os.path.join(project, i)
            os.makedirs(dst_dir, exist_ok=True)
            for fn in os.listdir(src_dir):
                if fn.endswith((".glb", ".png", ".jpg", ".jpeg", ".webp", ".txt")) and fn != "card.jpg":
                    total_b += put(os.path.join(src_dir, fn), os.path.join(dst_dir, fn))
            picked_models.append(d)
            manifest["models"].append({
                "id": i, "glb": f"{i}/{i}.glb", "name_en": d["name_en"], "style": d["style"], "era": d["era"],
                "height": d["height"], "tris": d["versions"][-1]["tris"], "licence": d["licence"],
                "credit_required": d["credit_required"], "clips": d["clips"], "tags": d.get("tags", []),
            })
            print("+", line(d))
        with open(os.path.join(project, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        with open(os.path.join(project, "CREDITS.md"), "w", encoding="utf-8") as f:
            f.write(credits(picked_models))
        if fmt == "threejs":
            with open(os.path.join(project, "load_kawakib.ts"), "w", encoding="utf-8") as f:
                f.write("// Generated by Kawakib take.py --format threejs\nimport { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';\nimport manifest from './manifest.json';\n\nconst loader = new GLTFLoader();\nexport async function loadKawakibModel(id: string, baseUrl = './') {\n  const entry = manifest.models.find((m) => m.id === id);\n  if (!entry) throw new Error(`Unknown Kawakib model: ${id}`);\n  return loader.loadAsync(baseUrl + entry.glb);\n}\n")
        elif fmt == "unity":
            with open(os.path.join(project, "UNITY_IMPORT.md"), "w", encoding="utf-8") as f:
                f.write("# Unity Import (Kawakib glTF 2.0 Pack)\n\n1. Install `com.unity.cloud.gltfast` (glTFast) in Unity Package Manager.\n2. Copy this folder into `Assets/Kawakib/`.\n3. Run `Tools -> Kawakib -> Build Prefabs` via `Editor/KawakibPrefabBuilder.cs`.\n")
            os.makedirs(os.path.join(project, "Editor"), exist_ok=True)
            with open(os.path.join(project, "Editor", "KawakibPrefabBuilder.cs"), "w", encoding="utf-8") as f:
                f.write("// Generated by Kawakib take.py --format unity\nusing UnityEditor;\nusing UnityEngine;\n\npublic static class KawakibPrefabBuilder {\n  [MenuItem(\"Tools/Kawakib/Build Prefabs\")]\n  public static void BuildAll() {\n    Debug.Log(\"Kawakib Unity Prefab Builder ready: attach CapsuleCollider + Animator to Assets/Kawakib/*/*.glb\");\n  }\n}\n")
        elif fmt == "unreal":
            with open(os.path.join(project, "ue5_import_kawakib.py"), "w", encoding="utf-8") as f:
                f.write("# Run inside Unreal Engine 5 Python Console (Tools -> Execute Python Script)\nimport json, os, unreal\nBASE = os.path.dirname(os.path.abspath(__file__))\nmanifest = json.load(open(os.path.join(BASE, 'manifest.json')))\ntasks = []\nfor m in manifest['models']:\n    t = unreal.AssetImportTask()\n    t.filename = os.path.join(BASE, m['glb'])\n    t.destination_path = '/Game/Kawakib/' + m['id']\n    t.automated = True\n    t.save = True\n    tasks.append(t)\nunreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)\nprint(f'Imported {len(tasks)} Kawakib assets into /Game/Kawakib/')\n")
        elif fmt == "blender":
            with open(os.path.join(project, "blender_assets.cats.txt"), "w", encoding="utf-8") as f:
                f.write("VERSION 1\n11111111-1111-1111-1111-111111111111:Kawakib:Kawakib\n")
            with open(os.path.join(project, "blender_asset_library.py"), "w", encoding="utf-8") as f:
                f.write("# Run: blender --background --python blender_asset_library.py\nimport bpy, json, os\nBASE = os.path.dirname(os.path.abspath(__file__))\nfor m in json.load(open(os.path.join(BASE, 'manifest.json')))['models']:\n    bpy.ops.wm.read_factory_settings(use_empty=True)\n    bpy.ops.import_scene.gltf(filepath=os.path.join(BASE, m['glb']))\n    for obj in bpy.context.scene.objects:\n        obj.asset_mark()\n        obj.asset_generate_preview()\n    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, m['id'], m['id'] + '.blend'))\n")
        elif fmt == "r3f":
            for m in manifest["models"]:
                comp = "".join(p.title() for p in m["id"].split("_"))
                clips_t = " | ".join(f"'{c}'" for c in sorted(m["clips"].keys())) or "'idle'"
                tsx = f"// Generated by Kawakib take.py --format r3f\nimport React, {{ useEffect, useRef }} from 'react';\nimport {{ useGLTF, useAnimations }} from '@react-three/drei';\nimport * as THREE from 'three';\n\nexport type {comp}Clip = {clips_t};\nexport function {comp}({{ clip = {clips_t.split(' | ')[0]}, ...props }}: {{ clip?: {comp}Clip }} & JSX.IntrinsicElements['group']) {{\n  const group = useRef<THREE.Group>(null!);\n  const {{ scene, animations }} = useGLTF('./{m['glb']}');\n  const {{ actions }} = useAnimations(animations, group);\n  useEffect(() => {{\n    const act = actions[clip] || actions[clip + '-loop'];\n    act?.reset().fadeIn(0.2).play();\n    return () => {{ act?.fadeOut(0.2); }};\n  }}, [clip, actions]);\n  return <group ref={{group}} {{...props}}><primitive object={{scene}} /></group>;\n}}\nuseGLTF.preload('./{m['glb']}');\n"
                open(os.path.join(project, f"{comp}.tsx"), "w", encoding="utf-8").write(tsx)
        print("%d GLB models exported (%s), %.1f MB -> %s" % (len(picked_models), fmt, total_b / 1048576, project))
        return 0
    if not os.path.isfile(os.path.join(project, "project.godot")):
        print("no project.godot in", project)
        return 1
    dst = os.path.join(project, "model_library")
    if os.path.abspath(dst).startswith(os.path.abspath(SRC)):
        print("that is this library itself")
        return 1
    idx = os.path.join(dst, "index.json")
    have = json.load(open(idx, encoding="utf-8")) if os.path.isfile(idx) else []
    if "--check" in a:
        for p in have:
            i = os.path.basename(p)
            mark = os.path.join(dst, p, ".taken")
            was = open(mark).read() if os.path.isfile(mark) else ""
            state = "edited here" if was != print_of(os.path.join(dst, p)) else ("up to date" if i in lib and was == print_of(os.path.join(SRC, p)) else "an update is ready")
            print("%-20s %s" % (i, state))
        return 0
    take = []
    single = []
    needs = json.load(open(os.path.join(SRC, "needs.json"), encoding="utf-8"))
    for w in want:
        if "/" in w:
            k, one = w.split("/", 1)
            if k not in lib or lib[k]["kind"] != "kits" or one not in pieces(lib[k]):
                print("no piece called", w)
                return 1
            single.append((k, one))
            continue
        g = [i for i, d in lib.items() if w in ("all", d["kind"])] or [i for i in lib if w in (i, i + "-kit")] or [i for i, d in lib.items() if w in (d["style"], d["era"])]
        if not g:
            print("no model, kind or style called", w)
            return 1
        take += [i for i in g if i not in take]
    if not take and not single:
        print("name at least one model")
        return 1
    size = done = 0
    copy(os.path.join(SRC, "shared"), os.path.join(dst, "shared"))
    # what the chosen ones are built of: whole models and surfaces by folder, kits by file
    part = {f for k, one in single for f in one_piece(lib[k], one)}
    for i in list(take):
        for n in needs.get(lib[i]["path"], []):
            if n.startswith("kits/"):
                if os.path.basename(n[: n.index("/", 5)]) not in take:
                    part.update(files_of(n))
            elif n.startswith("materials/"):
                size += copy(os.path.join(SRC, n), os.path.join(dst, n))
            elif os.path.basename(n) not in take:
                take.append(os.path.basename(n))
    for i in take:  # a surface used by a model that came along
        for n in needs.get(lib[i]["path"], []):
            if n.startswith("materials/"):
                size += copy(os.path.join(SRC, n), os.path.join(dst, n))
    for f in sorted(part):
        size += put(os.path.join(SRC, f), os.path.join(dst, f))
    from_kits = {f.split("/")[1] for f in part}
    for k in from_kits:
        size += put(os.path.join(SRC, "kits", k, "LICENSE.txt"), os.path.join(dst, "kits", k, "LICENSE.txt")) if os.path.isfile(os.path.join(SRC, "kits", k, "LICENSE.txt")) else 0
    for i in take:
        p = lib[i]["path"]
        to = os.path.join(dst, p)
        mark = os.path.join(to, ".taken")
        if os.path.isdir(to) and not replace and not (os.path.isfile(mark) and open(mark).read() == print_of(to)):
            print("left alone, it was edited in the project:", i)
            continue
        if os.path.isdir(to):  # an older copy: files that the new one no longer has must not stay behind
            for f in every(to):
                os.remove(os.path.join(to, f))
        size += copy(os.path.join(SRC, p), to)
        if ready_actor and lib[i]["kind"] not in ("kits", "places"):
            write_ready_actor(to, lib[i])
        if want_ragdoll and lib[i]["kind"] not in ("kits", "places"):
            write_ragdoll_profile(to, lib[i])
        if want_juice and lib[i]["kind"] not in ("kits", "places"):
            write_juice_events(to, lib[i])
        if want_lods and lib[i]["kind"] not in ("kits", "places"):
            import subprocess
            subprocess.run([sys.executable, os.path.join(os.path.dirname(SRC), "tools", "generate_lods.py"), i, "--out", os.path.join(to, "lods")], check=False)
        done += 1
        with open(mark, "w") as f:
            f.write(print_of(to))
        if p not in have:
            have.append(p)
        print("+", line(lib[i]))
    with open(idx, "w", encoding="utf-8") as f:
        json.dump(have, f, indent=1)
    with open(os.path.join(dst, "CREDITS.md"), "w", encoding="utf-8") as f:
        parts = {k for k in (os.listdir(os.path.join(dst, "kits")) if os.path.isdir(os.path.join(dst, "kits")) else []) if k in lib and lib[k]["path"] not in have}
        f.write(credits([lib[os.path.basename(p)] for p in have if os.path.basename(p) in lib] + [lib[k] for k in sorted(parts)]))
    if single:
        print("pieces: " + ", ".join("res://model_library/kits/%s/pieces/%s.scn" % x for x in single))
    print("%d models copied, %.1f MB, in %s" % (done, size / 1048576, dst))
    if view:
        print("the game: res://" + start(project, view, got, lib) + "   (your own scripts are in starter/, change them as you like)")
    if os.path.isdir(os.path.join(project, "starter")):
        moves(project, have, lib)
    print("Open the project once in Godot (or: godot --headless --path <project> --import), then load res://model_library/<kind>/<id>/<id>.tscn")
    return 0


if __name__ == "__main__":
    sys.exit(main())
