#!/usr/bin/env python3
"""Wave 6 (v2.5.0) — 9 High-Value Expansion Packs (+37 PBR 3-Map Models -> 700 Total!).

Packs:
  1. Cartoon Buildings Pack (6): cartoon_bakery, cartoon_tavern, cartoon_cottage, cartoon_police_hq, cartoon_lighthouse, cartoon_clock_tower
  2. Anime World Expansion (6): anime_spirit_fox, anime_spirit_owl, anime_mecha_bike, anime_torii_gate, anime_ramen_stall, anime_mana_crystal
  3. Moroccan / North African Heritage (5): moroccan_minaret_tower, moroccan_kasbah_gate, moroccan_tagine_pot, moroccan_spice_cones, desert_camel
  4. Winter & Arctic Biome (4): snowy_cabin, glacier_iceberg, snowmobile, campfire_logs
  5. Sci-Fi & Space Station (4): scifi_airlock_door, scifi_cryo_pod, scifi_holo_console, scifi_repair_bot
  6. Horror & Graveyard (4): cemetery_iron_gate, mossy_crypt, gravestone_cluster, ghost_wraith
  7. Beach, Pirate & Tropical (3): tropical_tiki_hut, pirate_cannon, treasure_chest_gold
  8. Arena & Combat Obstacles (2): gladiator_pillar, explosive_barrel
  9. Interactive Mechanisms (3): interactive_lever, pressure_plate_pad, spike_trap_floor
"""
import datetime
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_wave3_assets as w3
from make_wave5_assets import Builder, sphere_geom, _q

ML = os.path.join(ROOT, "model_library")
TODAY = datetime.date.today().isoformat()
NOW_TS = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def make_building(style, wall, roof, trim, accent, w=4.0, h=3.4, d=4.0, spire=False, tower=False):
    b = Builder(style)
    mw = b.add_mat("wall", wall, 0.05, 0.78)
    mr = b.add_mat("roof", roof, 0.08, 0.65)
    mt = b.add_mat("trim", trim, 0.15, 0.55)
    ma = b.add_mat("accent", accent, 0.25, 0.25, emissive=[accent[0]*0.35, accent[1]*0.35, accent[2]*0.35])
    root = b.add_empty("Root")
    parts = [
        (w3.box_geom(w, h, d, 0, h * 0.5, 0), mw),
        (w3.box_geom(w + 0.28, 0.22, d + 0.28, 0, h + 0.11, 0), mt),
        (w3.box_geom(1.05, 1.85, 0.14, 0, 0.925, d * 0.5 + 0.05), mt),
        (w3.box_geom(0.85, 0.85, 0.12, -w * 0.28, h * 0.58, d * 0.5 + 0.05), ma),
        (w3.box_geom(0.85, 0.85, 0.12, w * 0.28, h * 0.58, d * 0.5 + 0.05), ma),
    ]
    if tower:
        parts.append((w3.cyl_geom(w * 0.42, w * 0.55, h * 1.4, 12, 0, h * 0.7, 0), mw))
        parts.append((w3.cyl_geom(w * 0.46, w * 0.46, 0.75, 12, 0, h * 1.55, 0), ma))
        parts.append((w3.cyl_geom(0.10, w * 0.52, 1.25, 12, 0, h * 2.35, 0), mr))
    elif spire:
        parts.append((w3.box_geom(w * 0.72, h * 0.75, d * 0.72, 0, h + h * 0.375, 0), mw))
        parts.append((w3.cyl_geom(0.08, w * 0.48, 1.5, 4, 0, h * 1.75 + 0.75, 0), mr))
        parts.append((w3.sphere_geom(0.28, 10, 8, 0, h * 1.38, d * 0.37) if hasattr(w3, "sphere_geom") else sphere_geom(0.28, 10, 8, 0, h * 1.38, d * 0.37), ma))
    else:
        parts.append((w3.cyl_geom(0.12, max(w, d) * 0.72, 1.65, 4, 0, h + 1.0, 0), mr))
    b.add_mesh("Building", parts, parent=root)
    return b, {}


def make_quadruped(style, body, belly, accent, h_leg=0.7, long_neck=False, hump=False):
    b = Builder(style)
    mb = b.add_mat("fur", body, 0.05, 0.72)
    m2 = b.add_mat("belly", belly, 0.05, 0.65)
    ma = b.add_mat("accent", accent, 0.15, 0.35, emissive=[accent[0]*0.3, accent[1]*0.3, accent[2]*0.3])
    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        (w3.box_geom(0.58, 0.52, 1.25, 0, 0.26, 0), mb),
        (w3.box_geom(0.46, 0.24, 1.05, 0, 0.10, 0), m2),
    ] + ([(sphere_geom(0.32, 10, 8, 0, 0.62, 0.0), mb)] if hump else []), translation=(0, h_leg, 0), parent=root)
    head = b.add_mesh("Head", [
        (w3.cyl_geom(0.16, 0.22, 0.75 if long_neck else 0.28, 8, 0, 0.35 if long_neck else 0.14, 0.1), mb),
        (w3.box_geom(0.34, 0.28, 0.48, 0, 0.72 if long_neck else 0.28, 0.28), mb),
        (w3.box_geom(0.08, 0.22, 0.08, -0.14, 0.90 if long_neck else 0.46, 0.14), ma),
        (w3.box_geom(0.08, 0.22, 0.08, 0.14, 0.90 if long_neck else 0.46, 0.14), ma),
    ], translation=(0, 0.42, 0.62), parent=torso)
    tail = b.add_mesh("Tail", [(w3.cyl_geom(0.06, 0.14, 0.62, 8, 0, 0.18, -0.22), ma)], translation=(0, 0.38, -0.62), parent=torso)
    fl = b.add_mesh("LegFL", [(w3.box_geom(0.16, h_leg, 0.16, 0, -h_leg * 0.5, 0), mb)], translation=(-0.20, h_leg, 0.42), parent=root)
    fr = b.add_mesh("LegFR", [(w3.box_geom(0.16, h_leg, 0.16, 0, -h_leg * 0.5, 0), mb)], translation=(0.20, h_leg, 0.42), parent=root)
    bl = b.add_mesh("LegBL", [(w3.box_geom(0.16, h_leg, 0.16, 0, -h_leg * 0.5, 0), mb)], translation=(-0.20, h_leg, -0.42), parent=root)
    br = b.add_mesh("LegBR", [(w3.box_geom(0.16, h_leg, 0.16, 0, -h_leg * 0.5, 0), mb)], translation=(0.20, h_leg, -0.42), parent=root)
    b.add_anim("idle", True, [
        (torso, "translation", [0.0, 0.7, 1.4], [(0, h_leg, 0), (0, h_leg + 0.04, 0), (0, h_leg, 0)]),
        (tail, "rotation", [0.0, 0.7, 1.4], [_q(0, 1, 0, -14), _q(0, 1, 0, 14), _q(0, 1, 0, -14)]),
        (head, "rotation", [0.0, 0.7, 1.4], [_q(1, 0, 0, 0), _q(1, 0, 0, 8), _q(1, 0, 0, 0)]),
    ])
    b.add_anim("walk", True, [
        (fl, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, 26), _q(1, 0, 0, -26), _q(1, 0, 0, 26)]),
        (br, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, 26), _q(1, 0, 0, -26), _q(1, 0, 0, 26)]),
        (fr, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, -26), _q(1, 0, 0, 26), _q(1, 0, 0, -26)]),
        (bl, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, -26), _q(1, 0, 0, 26), _q(1, 0, 0, -26)]),
    ])
    b.add_anim("run", True, [
        (fl, "rotation", [0.0, 0.25, 0.5], [_q(1, 0, 0, 42), _q(1, 0, 0, -42), _q(1, 0, 0, 42)]),
        (fr, "rotation", [0.0, 0.25, 0.5], [_q(1, 0, 0, 38), _q(1, 0, 0, -38), _q(1, 0, 0, 38)]),
        (bl, "rotation", [0.0, 0.25, 0.5], [_q(1, 0, 0, -42), _q(1, 0, 0, 42), _q(1, 0, 0, -42)]),
        (br, "rotation", [0.0, 0.25, 0.5], [_q(1, 0, 0, -38), _q(1, 0, 0, 38), _q(1, 0, 0, -38)]),
    ])
    return b, {"idle": {"loop": True, "speed": 0.0, "seconds": 1.4}, "walk": {"loop": True, "speed": 1.6, "seconds": 0.8}, "run": {"loop": True, "speed": 4.2, "seconds": 0.5}}


def make_owl():
    b = Builder("anime")
    mb = b.add_mat("feather", [0.88, 0.90, 0.96, 1.0], 0.05, 0.55)
    mg = b.add_mat("gold", [0.95, 0.78, 0.24, 1.0], 0.45, 0.30, emissive=[0.35, 0.28, 0.08])
    root = b.add_empty("Root")
    body = b.add_mesh("Body", [(sphere_geom(0.28, 12, 10, 0, 0.35, 0), mb), (sphere_geom(0.20, 12, 10, 0, 0.66, 0.05), mb), (w3.box_geom(0.08, 0.08, 0.12, 0, 0.64, 0.24), mg)], parent=root)
    wl = b.add_mesh("WingL", [(w3.box_geom(0.55, 0.08, 0.28, -0.32, 0, 0), mb)], translation=(-0.22, 0.42, 0), parent=body)
    wr = b.add_mesh("WingR", [(w3.box_geom(0.55, 0.08, 0.28, 0.32, 0, 0), mb)], translation=(0.22, 0.42, 0), parent=body)
    b.add_anim("idle", True, [(body, "translation", [0.0, 0.6, 1.2], [(0, 0, 0), (0, 0.08, 0), (0, 0, 0)])])
    b.add_anim("fly", True, [
        (wl, "rotation", [0.0, 0.3, 0.6], [_q(0, 0, 1, 35), _q(0, 0, 1, -30), _q(0, 0, 1, 35)]),
        (wr, "rotation", [0.0, 0.3, 0.6], [_q(0, 0, 1, -35), _q(0, 0, 1, 30), _q(0, 0, 1, -35)]),
    ])
    return b, {"idle": {"loop": True, "speed": 0.0, "seconds": 1.2}, "fly": {"loop": True, "speed": 3.5, "seconds": 0.6}}


def make_bike(style, primary, dark, glow):
    b = Builder(style)
    mp = b.add_mat("hull", primary, 0.72, 0.24)
    md = b.add_mat("frame", dark, 0.55, 0.48)
    mg = b.add_mat("glow", glow, 0.15, 0.18, emissive=[glow[0]*0.6, glow[1]*0.6, glow[2]*0.6])
    root = b.add_empty("Root")
    b.add_mesh("Bike", [
        (w3.box_geom(0.68, 0.48, 2.05, 0, 0.62, 0), mp),
        (w3.box_geom(0.82, 0.16, 0.32, 0, 0.96, 0.58), md),
        (w3.cyl_geom(0.36, 0.36, 0.28, 12, 0, 0.36, 0.82), md),
        (w3.cyl_geom(0.36, 0.36, 0.28, 12, 0, 0.36, -0.82), md),
        (w3.box_geom(0.46, 0.14, 0.12, 0, 0.72, 1.04), mg),
    ], parent=root)
    return b, {}


def make_torii():
    b = Builder("anime")
    mr = b.add_mat("vermilion", [0.85, 0.16, 0.14, 1.0], 0.10, 0.45)
    mb = b.add_mat("black", [0.12, 0.13, 0.16, 1.0], 0.25, 0.55)
    root = b.add_empty("Root")
    b.add_mesh("Torii", [
        (w3.cyl_geom(0.18, 0.22, 3.6, 12, -1.45, 1.8, 0), mr),
        (w3.cyl_geom(0.18, 0.22, 3.6, 12, 1.45, 1.8, 0), mr),
        (w3.cyl_geom(0.25, 0.28, 0.55, 12, -1.45, 0.275, 0), mb),
        (w3.cyl_geom(0.25, 0.28, 0.55, 12, 1.45, 0.275, 0), mb),
        (w3.box_geom(4.2, 0.24, 0.34, 0, 3.25, 0), mr),
        (w3.box_geom(4.8, 0.28, 0.44, 0, 3.72, 0), mb),
        (w3.box_geom(0.42, 0.52, 0.22, 0, 3.45, 0), mb),
    ], parent=root)
    return b, {}


def make_prop(style, parts_spec, anim_mode=""):
    b = Builder(style)
    mats = [b.add_mat(f"m{i}", c, mt, rg, em) for i, (c, mt, rg, em) in enumerate(parts_spec["mats"])]
    root = b.add_empty("Root")
    static = [(g, mats[mi]) for g, mi in parts_spec["static"]]
    if static:
        b.add_mesh("Base", static, parent=root)
    clips = {}
    if anim_mode and parts_spec.get("moving"):
        mv_parts = [(g, mats[mi]) for g, mi in parts_spec["moving"]]
        piv = parts_spec.get("pivot", (0, 0, 0))
        mv = b.add_mesh("Mover", mv_parts, translation=piv, parent=root)
        b.add_anim("idle", True, [(mv, "translation", [0.0, 1.0], [piv, piv])])
        if anim_mode == "open_slide":
            b.add_anim("open", False, [(mv, "translation", [0.0, 0.7], [piv, (piv[0] + 1.15, piv[1], piv[2])])])
            clips = {"idle": {"loop": True, "speed": 0.0, "seconds": 1.0}, "open": {"loop": False, "speed": 0.0, "seconds": 0.7}}
        elif anim_mode == "open_lid":
            b.add_anim("open", False, [(mv, "rotation", [0.0, 0.6], [_q(1, 0, 0, 0), _q(1, 0, 0, -78)])])
            clips = {"idle": {"loop": True, "speed": 0.0, "seconds": 1.0}, "open": {"loop": False, "speed": 0.0, "seconds": 0.6}}
        elif anim_mode == "trigger_rot":
            b.add_anim("trigger", False, [(mv, "rotation", [0.0, 0.5], [_q(1, 0, 0, -28), _q(1, 0, 0, 32)])])
            clips = {"idle": {"loop": True, "speed": 0.0, "seconds": 1.0}, "trigger": {"loop": False, "speed": 0.0, "seconds": 0.5}}
        elif anim_mode == "trigger_pop":
            b.add_anim("trigger", False, [(mv, "translation", [0.0, 0.2, 0.6], [piv, (piv[0], piv[1] + 0.55, piv[2]), piv])])
            clips = {"idle": {"loop": True, "speed": 0.0, "seconds": 1.0}, "trigger": {"loop": False, "speed": 0.0, "seconds": 0.6}}
        elif anim_mode == "hover_bot":
            b.add_anim("walk", True, [(mv, "translation", [0.0, 0.5, 1.0], [piv, (piv[0], piv[1] + 0.16, piv[2]), piv])])
            clips = {"idle": {"loop": True, "speed": 0.0, "seconds": 1.0}, "walk": {"loop": True, "speed": 2.2, "seconds": 1.0}}
    return b, clips


def make_wraith():
    b = Builder("realistic")
    mc = b.add_mat("cloak", [0.14, 0.16, 0.24, 1.0], 0.10, 0.80)
    mg = b.add_mat("ectoplasm", [0.35, 0.95, 0.82, 1.0], 0.10, 0.25, emissive=[0.22, 0.68, 0.58])
    root = b.add_empty("Root")
    body = b.add_mesh("Cloak", [
        (w3.cyl_geom(0.28, 0.55, 1.65, 12, 0, 0.85, 0), mc),
        (sphere_geom(0.26, 12, 10, 0, 1.78, 0), mc),
        (w3.box_geom(0.20, 0.07, 0.08, 0, 1.80, 0.22), mg),
    ], parent=root)
    al = b.add_mesh("ArmL", [(w3.box_geom(0.18, 0.78, 0.18, 0, -0.35, 0), mg)], translation=(-0.45, 1.48, 0), parent=body)
    ar = b.add_mesh("ArmR", [(w3.box_geom(0.18, 0.78, 0.18, 0, -0.35, 0), mg)], translation=(0.45, 1.48, 0), parent=body)
    b.add_anim("idle", True, [(body, "translation", [0.0, 0.8, 1.6], [(0, 0, 0), (0, 0.18, 0), (0, 0, 0)])])
    b.add_anim("fly", True, [(body, "translation", [0.0, 0.4, 0.8], [(0, 0.12, 0), (0, 0.30, 0), (0, 0.12, 0)])])
    b.add_anim("attack", False, [(al, "rotation", [0.0, 0.3, 0.7], [_q(1,0,0,0), _q(1,0,0,-95), _q(1,0,0,0)]), (ar, "rotation", [0.0, 0.3, 0.7], [_q(1,0,0,0), _q(1,0,0,-95), _q(1,0,0,0)])])
    b.add_anim("death", False, [(body, "rotation", [0.0, 0.8], [_q(1,0,0,0), _q(1,0,0,-85)])])
    return b, {"idle": {"loop": True, "speed": 0.0, "seconds": 1.6}, "fly": {"loop": True, "speed": 3.0, "seconds": 0.8}, "attack": {"loop": False, "speed": 0.0, "seconds": 0.7}, "death": {"loop": False, "speed": 0.0, "seconds": 0.8}}


SPECS = [
    # Pack 1: Cartoon Buildings (6)
    ("buildings/cartoon_bakery", "مخبزة كارتون", "Cartoon Bakery Shop", "buildings", "cartoon", "present", "مدينة، محاكاة، RPG", lambda: make_building("cartoon", [0.95, 0.84, 0.68, 1], [0.85, 0.28, 0.24, 1], [0.46, 0.28, 0.16, 1], [1.0, 0.88, 0.45, 1], 4.2, 3.2, 3.8)),
    ("buildings/cartoon_tavern", "حانة قروية كارتون", "Medieval Cartoon Tavern", "buildings", "cartoon", "past", "RPG، مغامرة، قرية", lambda: make_building("cartoon", [0.84, 0.76, 0.62, 1], [0.48, 0.24, 0.18, 1], [0.34, 0.20, 0.12, 1], [1.0, 0.72, 0.26, 1], 5.0, 3.8, 4.4)),
    ("buildings/cartoon_cottage", "كوخ قروي دافئ", "Cozy Cartoon Cottage", "buildings", "cartoon", "past", "مزرعة، قرية، مغامرة", lambda: make_building("cartoon", [0.92, 0.90, 0.82, 1], [0.28, 0.56, 0.34, 1], [0.48, 0.32, 0.18, 1], [0.96, 0.84, 0.44, 1], 3.8, 2.9, 3.6)),
    ("buildings/cartoon_police_hq", "مخفر شرطة كارتون", "Cartoon Police Station", "buildings", "cartoon", "present", "مدينة، شرطة، سياقة", lambda: make_building("cartoon", [0.78, 0.84, 0.92, 1], [0.16, 0.32, 0.62, 1], [0.22, 0.26, 0.34, 1], [0.22, 0.68, 1.0, 1], 5.4, 4.0, 4.2)),
    ("buildings/cartoon_lighthouse", "منارة بحرية كارتون", "Cartoon Coastal Lighthouse", "buildings", "cartoon", "present", "شاطئ، بحر، مغامرة", lambda: make_building("cartoon", [0.94, 0.94, 0.96, 1], [0.84, 0.20, 0.20, 1], [0.26, 0.28, 0.32, 1], [1.0, 0.94, 0.48, 1], 2.8, 3.4, 2.8, tower=True)),
    ("buildings/cartoon_clock_tower", "برج الساعة كارتون", "Cartoon Town Clock Tower", "buildings", "cartoon", "past", "مدينة، مغامرة، RPG", lambda: make_building("cartoon", [0.86, 0.80, 0.72, 1], [0.24, 0.38, 0.58, 1], [0.36, 0.26, 0.18, 1], [0.98, 0.84, 0.36, 1], 3.0, 4.2, 3.0, spire=True)),

    # Pack 2: Anime World Expansion (6)
    ("animals/anime_spirit_fox", "ثعلب روحي أنمي", "Anime Spirit Fox", "animals", "anime", "past", "أنمي، RPG، مغامرة", lambda: make_quadruped("anime", [0.94, 0.42, 0.16, 1], [0.98, 0.96, 0.92, 1], [0.24, 0.88, 1.0, 1], 0.55)),
    ("animals/anime_spirit_owl", "بومة روحية أنمي", "Anime Spirit Owl", "animals", "anime", "past", "أنمي، سحر، RPG", make_owl),
    ("vehicles/anime_mecha_bike", "دراجة ميكا أنمي", "Anime Mecha Bike", "vehicles", "anime", "future", "سباق، خيال علمي، أنمي", lambda: make_bike("anime", [0.90, 0.18, 0.26, 1], [0.16, 0.18, 0.24, 1], [0.12, 0.92, 1.0, 1])),
    ("buildings/anime_torii_gate", "بوابة توري أنمي", "Anime Shrine Torii Gate", "buildings", "anime", "past", "أنمي، RPG، قصة", make_torii),
    ("props/anime_ramen_stall", "كشك رامين أنمي", "Anime Ramen Noodle Stall", "props", "anime", "present", "أنمي، مدينة، قصة", lambda: make_prop("anime", {"mats": [([0.46,0.28,0.16,1],0,0.75,None),([0.88,0.22,0.20,1],0,0.65,None),([0.98,0.88,0.52,1],0.1,0.3,[0.5,0.4,0.15])], "static": [(w3.box_geom(2.2,0.9,1.1,0,0.45,0),0),(w3.box_geom(2.4,0.14,1.3,0,2.25,0),1),(w3.box_geom(0.1,2.25,0.1,-1.05,1.125,-0.5),0),(w3.box_geom(0.1,2.25,0.1,1.05,1.125,-0.5),0),(w3.box_geom(0.1,2.25,0.1,-1.05,1.125,0.5),0),(w3.box_geom(0.1,2.25,0.1,1.05,1.125,0.5),0),(sphere_geom(0.18,10,8,-0.65,1.88,0.55),2),(sphere_geom(0.18,10,8,0.65,1.88,0.55),2)]})),
    ("props/anime_mana_crystal", "بلورة طاقة أنمي", "Anime Glowing Mana Crystal", "props", "anime", "future", "أنمي، RPG، خيال علمي", lambda: make_prop("anime", {"mats": [([0.24,0.28,0.36,1],0.4,0.5,None),([0.22,0.86,1.0,1],0.2,0.15,[0.18,0.72,0.95])], "static": [(w3.cyl_geom(0.55,0.68,0.24,6,0,0.12,0),0),(w3.cyl_geom(0.05,0.34,1.45,6,0,0.96,0),1),(w3.cyl_geom(0.04,0.18,0.82,6,0.32,0.62,0.18),1),(w3.cyl_geom(0.04,0.18,0.74,6,-0.28,0.56,-0.15),1)]})),

    # Pack 3: Full Moroccan / North African Heritage (5)
    ("buildings/moroccan_minaret_tower", "صومعة مغربية أندلسية", "Moroccan Minaret Tower", "buildings", "realistic", "past", "مغامرة، عالم مفتوح، RPG", lambda: make_building("realistic", [0.84, 0.66, 0.48, 1], [0.12, 0.48, 0.42, 1], [0.90, 0.84, 0.72, 1], [0.88, 0.70, 0.24, 1], 3.2, 5.2, 3.2, spire=True)),
    ("buildings/moroccan_kasbah_gate", "باب قصبة مغربية", "Moroccan Kasbah Fortress Gate", "buildings", "realistic", "past", "مغامرة، RPG، صحراء", lambda: make_building("realistic", [0.78, 0.54, 0.36, 1], [0.68, 0.46, 0.30, 1], [0.42, 0.24, 0.14, 1], [0.84, 0.66, 0.24, 1], 5.6, 4.4, 2.2)),
    ("props/moroccan_tagine_pot", "طاجين مغربي تقليدي", "Traditional Moroccan Tagine", "props", "realistic", "present", "قصة، سوق، محاكاة", lambda: make_prop("realistic", {"mats": [([0.74,0.36,0.20,1],0.05,0.65,None),([0.14,0.48,0.56,1],0.1,0.35,None)], "static": [(w3.cyl_geom(0.26,0.20,0.10,16,0,0.05,0),0),(w3.cyl_geom(0.05,0.24,0.28,16,0,0.24,0),0),(w3.cyl_geom(0.25,0.25,0.03,16,0,0.10,0),1)]})),
    ("props/moroccan_spice_cones", "أهرامات التوابل المغربية", "Moroccan Souk Spice Cones", "props", "realistic", "past", "سوق، قصة، RPG", lambda: make_prop("realistic", {"mats": [([0.44,0.26,0.14,1],0,0.8,None),([0.86,0.64,0.12,1],0,0.9,None),([0.78,0.18,0.12,1],0,0.9,None),([0.32,0.54,0.20,1],0,0.9,None)], "static": [(w3.box_geom(1.5,0.14,0.65,0,0.07,0),0),(w3.cyl_geom(0.04,0.22,0.38,12,-0.45,0.33,0),1),(w3.cyl_geom(0.04,0.22,0.42,12,0.0,0.35,0),2),(w3.cyl_geom(0.04,0.22,0.36,12,0.45,0.32,0),3)]})),
    ("animals/desert_camel", "جمل الصحراء", "Desert Camel Mount", "animals", "realistic", "past", "صحراء، مغامرة، RPG", lambda: make_quadruped("realistic", [0.78, 0.62, 0.40, 1], [0.68, 0.52, 0.34, 1], [0.72, 0.18, 0.18, 1], 1.05, long_neck=True, hump=True)),

    # Pack 4: Winter & Arctic Biome (4)
    ("buildings/snowy_cabin", "كوخ ثلجي جبلي", "Snowy Arctic Cabin", "buildings", "realistic", "present", "ثلج، بقاء، شتاء", lambda: make_building("realistic", [0.44, 0.28, 0.16, 1], [0.94, 0.96, 1.0, 1], [0.30, 0.18, 0.10, 1], [1.0, 0.78, 0.34, 1], 4.4, 3.0, 3.8)),
    ("nature/glacier_iceberg", "جبل جليدي قطبي", "Arctic Glacier Iceberg", "nature", "realistic", "any", "ثلج، شتاء، بحر", lambda: make_prop("realistic", {"mats": [([0.74,0.90,0.98,1],0.1,0.18,None),([0.92,0.96,1.0,1],0.05,0.35,None)], "static": [(w3.cyl_geom(0.45,2.2,2.8,7,0,1.4,0),0),(w3.cyl_geom(0.25,1.2,1.9,6,1.3,0.95,0.4),1),(w3.cyl_geom(0.20,1.1,1.6,6,-1.2,0.8,-0.3),0)]})),
    ("vehicles/snowmobile", "دراجة ثلجية", "Arctic Snowmobile", "vehicles", "realistic", "present", "ثلج، شتاء، سباق", lambda: make_bike("realistic", [0.88, 0.26, 0.14, 1], [0.16, 0.18, 0.20, 1], [0.95, 0.95, 0.75, 1])),
    ("props/campfire_logs", "نار مخيم وحطب", "Survival Campfire Logs", "props", "realistic", "any", "بقاء، ثلج، غابة", lambda: make_prop("realistic", {"mats": [([0.38,0.24,0.14,1],0,0.88,None),([0.48,0.48,0.50,1],0,0.9,None),([1.0,0.48,0.10,1],0,0.2,[0.95,0.42,0.08])], "static": [(w3.cyl_geom(0.55,0.62,0.14,10,0,0.07,0),1),(w3.box_geom(0.85,0.14,0.14,0,0.18,0),0),(w3.box_geom(0.14,0.14,0.85,0,0.22,0),0),(w3.cyl_geom(0.04,0.24,0.52,8,0,0.42,0),2)]})),

    # Pack 5: Sci-Fi & Space Station (4)
    ("props/scifi_airlock_door", "باب فضائي آلي", "Sci-Fi Airlock Door", "props", "realistic", "future", "خيال علمي، فضاء، FPS", lambda: make_prop("realistic", {"mats": [([0.24,0.28,0.34,1],0.75,0.38,None),([0.74,0.78,0.84,1],0.65,0.32,None),([0.14,0.86,1.0,1],0.2,0.2,[0.12,0.75,0.95])], "static": [(w3.box_geom(0.35,2.8,0.42,-1.35,1.4,0),0),(w3.box_geom(0.35,2.8,0.42,1.35,1.4,0),0),(w3.box_geom(3.05,0.38,0.44,0,2.75,0),0),(w3.box_geom(2.2,0.10,0.46,0,2.62,0),2)], "moving": [(w3.box_geom(2.35,2.55,0.18,0,1.275,0),1)], "pivot": (0,0,0)}, "open_slide")),
    ("props/scifi_cryo_pod", "كبسولة تجميد فضائية", "Sci-Fi Cryo Sleep Pod", "props", "realistic", "future", "خيال علمي، فضاء، رعب", lambda: make_prop("realistic", {"mats": [([0.28,0.32,0.38,1],0.75,0.34,None),([0.22,0.88,0.95,1],0.2,0.15,[0.15,0.68,0.82])], "static": [(w3.cyl_geom(0.62,0.68,0.28,12,0,0.14,0),0),(w3.cyl_geom(0.50,0.50,1.95,12,0,1.25,0),1),(w3.cyl_geom(0.64,0.58,0.26,12,0,2.35,0),0)]})),
    ("props/scifi_holo_console", "شاشة تحكم هولوغرام", "Sci-Fi Holo Terminal Console", "props", "realistic", "future", "خيال علمي، فضاء", lambda: make_prop("realistic", {"mats": [([0.22,0.26,0.32,1],0.7,0.38,None),([0.16,0.92,0.86,1],0.1,0.15,[0.14,0.80,0.75])], "static": [(w3.box_geom(1.4,1.05,0.68,0,0.525,0),0),(w3.box_geom(1.25,0.68,0.06,0,1.45,-0.12),1)]})),
    ("machines/scifi_repair_bot", "روبوت إصلاح فضائي", "Sci-Fi Repair Drone Bot", "machines", "realistic", "future", "خيال علمي، فضاء، روبوت", lambda: make_prop("realistic", {"mats": [([0.84,0.86,0.90,1],0.65,0.28,None),([0.18,0.22,0.28,1],0.7,0.4,None),([0.20,0.92,1.0,1],0.1,0.15,[0.18,0.82,0.95])], "static": [(w3.cyl_geom(0.32,0.38,0.08,10,0,0.04,0),1)], "moving": [(sphere_geom(0.42,12,10,0,0.85,0),0),(w3.box_geom(0.28,0.12,0.12,0,0.88,0.40),2),(w3.box_geom(0.10,0.38,0.10,-0.46,0.68,0.12),1),(w3.box_geom(0.10,0.38,0.10,0.46,0.68,0.12),1)], "pivot": (0,0,0)}, "hover_bot")),

    # Pack 6: Horror & Graveyard (4)
    ("buildings/cemetery_iron_gate", "بوابة مقبرة حديدية", "Graveyard Wrought-Iron Gate", "buildings", "realistic", "past", "رعب، مقبرة، زومبي", lambda: make_prop("realistic", {"mats": [([0.46,0.46,0.48,1],0.05,0.88,None),([0.14,0.15,0.17,1],0.75,0.52,None)], "static": [(w3.box_geom(0.65,2.9,0.65,-1.65,1.45,0),0),(w3.box_geom(0.65,2.9,0.65,1.65,1.45,0),0),(w3.box_geom(3.9,0.18,0.22,0,2.85,0),1)] + [(w3.cyl_geom(0.035,0.035,2.4,6,-1.1 + i*0.44,1.2,0),1) for i in range(6)]})),
    ("buildings/mossy_crypt", "ضريح مقبرة قديم", "Mossy Graveyard Crypt", "buildings", "realistic", "past", "رعب، مقبرة، RPG", lambda: make_building("realistic", [0.44, 0.46, 0.44, 1], [0.28, 0.34, 0.28, 1], [0.22, 0.24, 0.24, 1], [0.28, 0.78, 0.56, 1], 3.8, 2.8, 4.4)),
    ("props/gravestone_cluster", "شواهد قبور قديمة", "Graveyard Headstone Cluster", "props", "realistic", "past", "رعب، مقبرة، زومبي", lambda: make_prop("realistic", {"mats": [([0.48,0.50,0.49,1],0,0.9,None),([0.32,0.42,0.28,1],0,0.92,None)], "static": [(w3.box_geom(0.68,1.15,0.18,0,0.575,0),0),(w3.box_geom(0.52,0.85,0.16,-0.75,0.425,0.25),0),(w3.box_geom(0.58,0.92,0.16,0.72,0.46,-0.22),0),(w3.box_geom(1.9,0.08,1.1,0,0.04,0),1)]})),
    ("creatures/ghost_wraith", "شبح المقبرة", "Haunted Graveyard Wraith", "creatures", "realistic", "past", "رعب، مقبرة، بوس", make_wraith),

    # Pack 7: Beach, Pirate & Tropical (3)
    ("buildings/tropical_tiki_hut", "كوخ شاطئ استوائي", "Tropical Beach Tiki Hut", "buildings", "cartoon", "present", "شاطئ، بحر، مغامرة", lambda: make_building("cartoon", [0.76, 0.58, 0.36, 1], [0.84, 0.72, 0.34, 1], [0.48, 0.32, 0.16, 1], [0.24, 0.84, 0.88, 1], 3.6, 2.6, 3.6)),
    ("props/pirate_cannon", "مدفع قراصنة", "Pirate Ship Cannon", "props", "realistic", "past", "قراصنة، شاطئ، بحر", lambda: make_prop("realistic", {"mats": [([0.18,0.19,0.22,1],0.85,0.42,None),([0.44,0.26,0.14,1],0,0.78,None)], "static": [(w3.box_geom(0.88,0.42,1.15,0,0.34,0),1),(w3.cyl_geom(0.22,0.22,0.10,10,-0.48,0.22,0.35),1),(w3.cyl_geom(0.22,0.22,0.10,10,0.48,0.22,0.35),1),(w3.cyl_geom(0.18,0.26,1.45,12,0,0.72,0.15),0)]})),
    ("props/treasure_chest_gold", "صندوق كنز ذهبي", "Golden Treasure Chest", "props", "cartoon", "past", "قراصنة، شاطئ، RPG", lambda: make_prop("cartoon", {"mats": [([0.46,0.26,0.12,1],0.05,0.7,None),([0.92,0.74,0.20,1],0.85,0.22,[0.3,0.22,0.04])], "static": [(w3.box_geom(1.05,0.52,0.68,0,0.26,0),0),(w3.box_geom(0.92,0.14,0.56,0,0.50,0),1)], "moving": [(w3.box_geom(1.08,0.26,0.70,0,0.13,0.34),0),(w3.box_geom(1.10,0.08,0.72,0,0.04,0.34),1)], "pivot": (0,0.52,-0.34)}, "open_lid")),

    # Pack 8: Arena & Combat Obstacles (2)
    ("props/gladiator_pillar", "عمود ساحة القتال", "Gladiator Arena Pillar", "props", "realistic", "past", "ساحة، قتال، RPG", lambda: make_prop("realistic", {"mats": [([0.84,0.80,0.72,1],0,0.82,None),([0.74,0.68,0.58,1],0,0.85,None)], "static": [(w3.box_geom(1.15,0.34,1.15,0,0.17,0),1),(w3.cyl_geom(0.42,0.46,3.2,12,0,1.94,0),0),(w3.box_geom(1.18,0.32,1.18,0,3.68,0),1)]})),
    ("props/explosive_barrel", "برميل متفجر أحمر", "Explosive Hazard Barrel", "props", "realistic", "present", "الأكشن، FPS، ساحة", lambda: make_prop("realistic", {"mats": [([0.82,0.16,0.14,1],0.45,0.45,None),([0.94,0.78,0.18,1],0.3,0.4,None)], "static": [(w3.cyl_geom(0.36,0.36,1.08,14,0,0.54,0),0),(w3.cyl_geom(0.38,0.38,0.14,14,0,0.54,0),1)]})),

    # Pack 9: Interactive Gameplay Mechanisms (3)
    ("props/interactive_lever", "ذراع تحكم تفاعلي", "Interactive Lever Switch", "props", "cartoon", "any", "منصات، RPG، ساحة", lambda: make_prop("cartoon", {"mats": [([0.28,0.32,0.38,1],0.6,0.42,None),([0.90,0.22,0.18,1],0.2,0.3,[0.3,0.06,0.04])], "static": [(w3.box_geom(0.56,0.24,0.56,0,0.12,0),0)], "moving": [(w3.cyl_geom(0.05,0.05,0.78,8,0,0.39,0),0),(sphere_geom(0.13,10,8,0,0.82,0),1)], "pivot": (0,0.24,0)}, "trigger_rot")),
    ("props/pressure_plate_pad", "لوحة ضغط تفاعلية", "Interactive Pressure Plate", "props", "cartoon", "any", "منصات، RPG، ساحة", lambda: make_prop("cartoon", {"mats": [([0.34,0.38,0.44,1],0.5,0.5,None),([0.22,0.86,0.48,1],0.2,0.25,[0.12,0.5,0.25])], "static": [(w3.box_geom(1.25,0.10,1.25,0,0.05,0),0)], "moving": [(w3.box_geom(0.96,0.10,0.96,0,0.05,0),1)], "pivot": (0,0.08,0)}, "trigger_pop")),
    ("props/spike_trap_floor", "فخ أشواك أرضي", "Dungeon Floor Spike Trap", "props", "realistic", "past", "ساحة، مغامرة، منصات", lambda: make_prop("realistic", {"mats": [([0.30,0.32,0.34,1],0.7,0.55,None),([0.78,0.80,0.84,1],0.9,0.22,None)], "static": [(w3.box_geom(1.6,0.12,1.6,0,0.06,0),0)], "moving": [(w3.cyl_geom(0.02,0.09,0.58,6,gx,0.29,gz),1) for gx in (-0.45,0,0.45) for gz in (-0.45,0,0.45)], "pivot": (0,0.08,0)}, "trigger_pop")),
]


def main() -> None:
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0
    for rel, name_ar, name_en, kind, style, era, games, builder_fn in SPECS:
        mid = rel.split("/")[-1]
        mdir = os.path.join(ML, rel)
        os.makedirs(mdir, exist_ok=True)
        b, clips = builder_fn()
        h = b.ground_and_height()
        glb_path = os.path.join(mdir, f"{mid}.glb")
        fbytes = b.save(glb_path)
        cls_name = "".join(w.capitalize() for w in mid.split("_"))
        tscn = f'''[gd_scene format=3]

[ext_resource type="PackedScene" path="res://model_library/{rel}/{mid}.glb" id="1"]

[node name="{cls_name}" type="Node3D"]
metadata/model_id = "{mid}"

[node name="Model" parent="." instance=ExtResource("1")]
'''
        open(os.path.join(mdir, f"{mid}.tscn"), "w", encoding="utf-8").write(tscn)
        vram_tex = len(b.textures) * 128 * 128 * 4
        vram_mesh = b.verts * 48
        mj = {
            "id": mid,
            "name_ar": name_ar,
            "name_en": name_en,
            "kind": kind,
            "style": style,
            "era": era,
            "origin": "made",
            "author": "Kawakib",
            "source": "Kawakib Wave 6 Expansion Packs (v2.5)",
            "source_page": "",
            "mirror": "",
            "source_file": "tools/make_wave6_packs.py",
            "downloaded": TODAY,
            "licence": "CC0 1.0",
            "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "commercial": True,
            "redistribute": True,
            "credit_required": False,
            "credit_text": "",
            "moves_from": ["صايبناهم حنا"] if clips else [],
            "games": games,
            "height": h,
            "flies": mid in ("anime_spirit_owl", "ghost_wraith"),
            "clips": clips,
            "face_shapes": [],
            "scene": f"{mid}.tscn",
            "verdict": "موديل Wave 6 PBR 3-Map (Albedo + Normal + Roughness) جاهز للألعاب",
            "versions": [{
                "v": 1.0,
                "label": "النسخة 1، Wave 6 PBR v2.5",
                "date": TODAY,
                "timestamp": NOW_TS,
                "file": f"{mid}.glb",
                "bytes": float(fbytes),
                "changes": ["موديل Wave 6 Expansion Pack بخامات PBR 3-Map كاملة وأرضية دقيقة Y=0"],
                "clips": sorted(clips.keys()),
                "tris": b.tris,
                "verts": float(b.verts),
                "bones": 0,
                "surfaces": b.surfaces,
                "vram": {"textures": vram_tex, "meshes": vram_mesh, "total": vram_tex + vram_mesh, "texture_count": len(b.textures), "lods": 0},
            }],
            "hair": False,
        }
        open(os.path.join(mdir, "model.json"), "w", encoding="utf-8").write(json.dumps(mj, ensure_ascii=False, indent=1))
        w3.make_placeholder_thumb(mid)
        if rel not in idx:
            idx.append(rel)
            added += 1
        print(f"  + {rel:36s} h={h:.2f}m  tris={b.tris:4d}  clips={len(clips)}")

    open(idx_path, "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False, indent=1))
    print(f"\nWave 6 complete: +{added} new PBR 3-Map models -> {len(idx)} total entries in index.json")


if __name__ == "__main__":
    main()
