#!/usr/bin/env python3
"""Wave 5 (v2.0.0) Signature Content Expansion Pack for Kawakib.

Adds 12 new PBR 3-Map models completing key high-demand genres & Multiverse slots:
  - Moroccan / MENA Pack (4): moroccan_riad_arch, zellige_fountain, souk_carpet_stall, mint_tea_set
  - Boss Arena Monsters (3): desert_djinn_boss, mecha_dragon_boss, frost_titan_boss
  - Cozy Farming Pack (3): crop_wheat_patch, crop_pumpkin_patch, greenhouse_shed
  - FPS Reloadable Weapons (2): fps_tactical_rifle, fps_sci_fi_plasma
"""
import datetime
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_wave3_assets as w3  # reuse battle-tested PBR 3-Map GLBBuilder & geometry helpers

ML = os.path.join(ROOT, "model_library")
TODAY = datetime.date.today().isoformat()
NOW_TS = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


class Builder(w3.GlbPbrBuilder):
    def __init__(self, style: str, mid: str = "wave5"):
        super().__init__(mid, style)

    def add_mesh(self, name: str, parts: list[tuple], translation=(0, 0, 0), parent=None) -> int:
        return self.add_mesh_node(name, [(*g, m) for g, m in parts], translation=translation, parent=parent)


def sphere_geom(r: float, segs: int = 12, rings: int = 8, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    pos, nrm, uvs, idx = [], [], [], []
    for j in range(rings + 1):
        v = j / rings
        phi = v * math.pi
        sp, cp = math.sin(phi), math.cos(phi)
        for i in range(segs + 1):
            u = i / segs
            th = u * 2.0 * math.pi
            nx, ny, nz = sp * math.cos(th), cp, sp * math.sin(th)
            pos.append((cx + r * nx, cy + r * ny, cz + r * nz))
            nrm.append((nx, ny, nz))
            uvs.append((u, v))
    row = segs + 1
    for j in range(rings):
        for i in range(segs):
            a = j * row + i
            b = a + row
            idx.extend([a, a + 1, b, a + 1, b + 1, b])
    return pos, nrm, uvs, idx


def _q(ax, ay, az, deg):
    r = math.radians(deg) * 0.5
    s = math.sin(r)
    return (ax * s, ay * s, az * s, math.cos(r))


def build_riad_arch():
    b = Builder("realistic")
    m_stucco = b.add_mat("stucco", [0.89, 0.84, 0.75, 1.0], 0.0, 0.82)
    m_zellige = b.add_mat("zellige", [0.10, 0.46, 0.56, 1.0], 0.15, 0.30)
    m_cedar = b.add_mat("cedar", [0.36, 0.21, 0.11, 1.0], 0.05, 0.65)
    m_brass = b.add_mat("brass", [0.82, 0.64, 0.22, 1.0], 0.85, 0.26)
    root = b.add_empty("Root")
    parts = [
        (w3.box_geom(0.55, 2.8, 0.55, -1.35, 1.4, 0.0), m_stucco),
        (w3.box_geom(0.55, 2.8, 0.55, 1.35, 1.4, 0.0), m_stucco),
        (w3.box_geom(0.62, 1.1, 0.62, -1.35, 0.55, 0.0), m_zellige),
        (w3.box_geom(0.62, 1.1, 0.62, 1.35, 0.55, 0.0), m_zellige),
        (w3.box_geom(3.4, 0.75, 0.60, 0.0, 3.15, 0.0), m_stucco),
        (w3.box_geom(3.55, 0.18, 0.72, 0.0, 3.55, 0.0), m_cedar),
        (w3.box_geom(2.2, 0.28, 0.64, 0.0, 2.88, 0.0), m_zellige),
        (w3.cyl_geom(0.18, 0.22, 0.45, 12, 0.0, 2.35, 0.0), m_brass),
    ]
    # Horseshoe arch voussoirs
    for i in range(9):
        ang = math.radians(-18 + i * (216 / 8))
        px = math.cos(ang) * 0.98
        py = 2.05 + math.sin(ang) * 0.88
        parts.append((w3.box_geom(0.32, 0.26, 0.52, px, py, 0.0), m_zellige if i % 2 == 0 else m_stucco))
    b.add_mesh("Arch", parts, parent=root)
    return b, {}, False


def build_zellige_fountain():
    b = Builder("realistic")
    m_tile = b.add_mat("tile", [0.11, 0.52, 0.62, 1.0], 0.12, 0.28)
    m_marble = b.add_mat("marble", [0.92, 0.90, 0.85, 1.0], 0.05, 0.35)
    m_water = b.add_mat("water", [0.16, 0.66, 0.78, 1.0], 0.10, 0.12)
    m_brass = b.add_mat("brass", [0.85, 0.68, 0.25, 1.0], 0.88, 0.22)
    root = b.add_empty("Root")
    b.add_mesh("Basin", [
        (w3.cyl_geom(1.18, 1.25, 0.52, 8, 0.0, 0.26, 0.0), m_tile),
        (w3.cyl_geom(1.04, 1.04, 0.08, 8, 0.0, 0.46, 0.0), m_water),
        (w3.cyl_geom(0.28, 0.36, 0.82, 8, 0.0, 0.78, 0.0), m_marble),
        (w3.cyl_geom(0.54, 0.30, 0.22, 8, 0.0, 1.22, 0.0), m_marble),
        (w3.cyl_geom(0.46, 0.46, 0.06, 8, 0.0, 1.32, 0.0), m_water),
        (w3.cyl_geom(0.06, 0.10, 0.32, 10, 0.0, 1.48, 0.0), m_brass),
    ], parent=root)
    return b, {}, False


def build_souk_carpet_stall():
    b = Builder("realistic")
    m_wood = b.add_mat("wood", [0.42, 0.26, 0.14, 1.0], 0.0, 0.78)
    m_red = b.add_mat("rug_red", [0.74, 0.17, 0.16, 1.0], 0.0, 0.90)
    m_gold = b.add_mat("rug_gold", [0.84, 0.64, 0.20, 1.0], 0.05, 0.85)
    m_blue = b.add_mat("rug_blue", [0.15, 0.34, 0.62, 1.0], 0.0, 0.88)
    m_cloth = b.add_mat("awning", [0.92, 0.86, 0.72, 1.0], 0.0, 0.92)
    root = b.add_empty("Root")
    parts = [
        (w3.box_geom(0.10, 2.35, 0.10, -1.15, 1.175, -0.65), m_wood),
        (w3.box_geom(0.10, 2.35, 0.10, 1.15, 1.175, -0.65), m_wood),
        (w3.box_geom(0.10, 2.10, 0.10, -1.15, 1.05, 0.65), m_wood),
        (w3.box_geom(0.10, 2.10, 0.10, 1.15, 1.05, 0.65), m_wood),
        (w3.box_geom(2.55, 0.12, 1.65, 0.0, 2.30, 0.0), m_cloth),
        (w3.box_geom(2.25, 0.68, 0.82, 0.0, 0.34, 0.15), m_wood),
        # Hanging Berber carpets
        (w3.box_geom(0.68, 1.25, 0.05, -0.72, 1.45, -0.62), m_red),
        (w3.box_geom(0.68, 1.25, 0.05, 0.0, 1.45, -0.62), m_gold),
        (w3.box_geom(0.68, 1.25, 0.05, 0.72, 1.45, -0.62), m_blue),
        # Rolled carpets on table
        (w3.cyl_geom(0.13, 0.13, 0.95, 10, -0.55, 0.82, 0.15), m_red),
        (w3.cyl_geom(0.13, 0.13, 0.95, 10, 0.0, 0.82, 0.15), m_blue),
        (w3.cyl_geom(0.13, 0.13, 0.95, 10, 0.55, 0.82, 0.15), m_gold),
    ]
    b.add_mesh("Stall", parts, parent=root)
    return b, {}, False


def build_mint_tea_set():
    b = Builder("realistic")
    m_silver = b.add_mat("silver", [0.86, 0.88, 0.90, 1.0], 0.92, 0.16)
    m_glass = b.add_mat("glass_gold", [0.84, 0.68, 0.24, 1.0], 0.35, 0.14)
    m_tea = b.add_mat("mint", [0.22, 0.58, 0.26, 1.0], 0.0, 0.45)
    root = b.add_empty("Root")
    parts = [
        (w3.cyl_geom(0.32, 0.30, 0.03, 16, 0.0, 0.015, 0.0), m_silver),
        (sphere_geom(0.11, 12, 10, -0.05, 0.14, 0.0), m_silver),
        (w3.cyl_geom(0.05, 0.08, 0.09, 12, -0.05, 0.25, 0.0), m_silver),
        (w3.cyl_geom(0.015, 0.025, 0.16, 8, 0.06, 0.17, 0.0), m_silver),
    ]
    for gx, gz in [(0.14, 0.12), (0.16, -0.04), (0.04, -0.17), (-0.17, -0.12)]:
        parts.append((w3.cyl_geom(0.035, 0.030, 0.09, 10, gx, 0.075, gz), m_glass))
        parts.append((w3.cyl_geom(0.028, 0.028, 0.02, 8, gx, 0.10, gz), m_tea))
    b.add_mesh("TeaSet", parts, parent=root)
    return b, {}, False


def build_boss(style: str, body_col, armor_col, glow_col, winged: bool = False):
    b = Builder(style)
    m_body = b.add_mat("body", body_col, 0.20, 0.55)
    m_armor = b.add_mat("armor", armor_col, 0.72, 0.28)
    m_glow = b.add_mat("glow", glow_col, 0.10, 0.20, emissive=[glow_col[0] * 0.6, glow_col[1] * 0.6, glow_col[2] * 0.6])
    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        (w3.box_geom(1.15, 1.25, 0.78, 0.0, 0.62, 0.0), m_body),
        (w3.box_geom(1.32, 0.52, 0.88, 0.0, 0.92, 0.0), m_armor),
        (sphere_geom(0.22, 10, 8, 0.0, 0.88, 0.44), m_glow),
    ], translation=(0, 1.15, 0), parent=root)
    head = b.add_mesh("Head", [
        (sphere_geom(0.38, 12, 10, 0.0, 0.35, 0.0), m_body),
        (w3.cyl_geom(0.06, 0.12, 0.42, 8, -0.26, 0.66, 0.0), m_armor),
        (w3.cyl_geom(0.06, 0.12, 0.42, 8, 0.26, 0.66, 0.0), m_armor),
        (w3.box_geom(0.30, 0.09, 0.10, 0.0, 0.38, 0.34), m_glow),
    ], translation=(0, 1.25, 0), parent=torso)
    arm_l = b.add_mesh("ArmL", [
        (w3.box_geom(0.42, 1.18, 0.42, 0.0, -0.52, 0.0), m_body),
        (sphere_geom(0.30, 10, 8, 0.0, 0.0, 0.0), m_armor),
    ], translation=(-0.82, 1.05, 0), parent=torso)
    arm_r = b.add_mesh("ArmR", [
        (w3.box_geom(0.42, 1.18, 0.42, 0.0, -0.52, 0.0), m_body),
        (sphere_geom(0.30, 10, 8, 0.0, 0.0, 0.0), m_armor),
        (w3.box_geom(0.14, 1.35, 0.24, 0.0, -1.12, 0.38), m_glow),
    ], translation=(0.82, 1.05, 0), parent=torso)
    leg_l = b.add_mesh("LegL", [(w3.box_geom(0.44, 1.15, 0.48, 0.0, -0.575, 0.0), m_armor)], translation=(-0.36, 1.15, 0), parent=root)
    leg_r = b.add_mesh("LegR", [(w3.box_geom(0.44, 1.15, 0.48, 0.0, -0.575, 0.0), m_armor)], translation=(0.36, 1.15, 0), parent=root)
    wings = []
    if winged:
        wl = b.add_mesh("WingL", [(w3.box_geom(1.55, 0.85, 0.10, -0.82, 0.22, -0.15), m_armor)], translation=(-0.45, 0.95, -0.35), parent=torso)
        wr = b.add_mesh("WingR", [(w3.box_geom(1.55, 0.85, 0.10, 0.82, 0.22, -0.15), m_armor)], translation=(0.45, 0.95, -0.35), parent=torso)
        wings = [wl, wr]

    # Animations
    b.add_anim("idle", True, [
        (torso, "translation", [0.0, 0.8, 1.6], [(0, 1.15, 0), (0, 1.24, 0), (0, 1.15, 0)]),
        (arm_l, "rotation", [0.0, 0.8, 1.6], [_q(1, 0, 0, 4), _q(1, 0, 0, -6), _q(1, 0, 0, 4)]),
        (arm_r, "rotation", [0.0, 0.8, 1.6], [_q(1, 0, 0, -4), _q(1, 0, 0, 6), _q(1, 0, 0, -4)]),
    ])
    loco_name = "fly" if winged else "walk"
    loco_chs = [
        (torso, "translation", [0.0, 0.4, 0.8], [(0, 1.22 if winged else 1.15, 0), (0, 1.38 if winged else 1.22, 0), (0, 1.22 if winged else 1.15, 0)]),
        (leg_l, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, 24), _q(1, 0, 0, -24), _q(1, 0, 0, 24)]),
        (leg_r, "rotation", [0.0, 0.4, 0.8], [_q(1, 0, 0, -24), _q(1, 0, 0, 24), _q(1, 0, 0, -24)]),
    ]
    if wings:
        loco_chs.append((wings[0], "rotation", [0.0, 0.4, 0.8], [_q(0, 1, 0, 28), _q(0, 1, 0, -22), _q(0, 1, 0, 28)]))
        loco_chs.append((wings[1], "rotation", [0.0, 0.4, 0.8], [_q(0, 1, 0, -28), _q(0, 1, 0, 22), _q(0, 1, 0, -28)]))
    b.add_anim(loco_name, True, loco_chs)
    b.add_anim("attack", False, [
        (arm_r, "rotation", [0.0, 0.25, 0.55, 0.9], [_q(1, 0, 0, 0), _q(1, 0, 0, -110), _q(1, 0, 0, 55), _q(1, 0, 0, 0)]),
        (torso, "rotation", [0.0, 0.25, 0.55, 0.9], [_q(0, 1, 0, 0), _q(0, 1, 0, -24), _q(0, 1, 0, 28), _q(0, 1, 0, 0)]),
    ])
    b.add_anim("death", False, [
        (root, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, 0), _q(1, 0, 0, -48), _q(1, 0, 0, -88)]),
        (head, "rotation", [0.0, 0.9], [_q(1, 0, 0, 0), _q(1, 0, 0, 25)]),
    ])
    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 1.6},
        loco_name: {"loop": True, "speed": 3.4 if winged else 2.2, "seconds": 0.8},
        "attack": {"loop": False, "speed": 0.0, "seconds": 0.9},
        "death": {"loop": False, "speed": 0.0, "seconds": 0.9},
    }
    return b, clips, False


def build_crop_wheat():
    b = Builder("cartoon")
    m_soil = b.add_mat("soil", [0.36, 0.24, 0.14, 1.0], 0.0, 0.92)
    m_stalk = b.add_mat("wheat", [0.88, 0.72, 0.24, 1.0], 0.0, 0.72)
    m_stem = b.add_mat("stem", [0.58, 0.62, 0.22, 1.0], 0.0, 0.80)
    root = b.add_empty("Root")
    parts = [(w3.box_geom(1.8, 0.14, 1.8, 0.0, 0.07, 0.0), m_soil)]
    for gx in (-0.6, -0.2, 0.2, 0.6):
        for gz in (-0.6, -0.2, 0.2, 0.6):
            parts.append((w3.cyl_geom(0.03, 0.04, 0.75, 6, gx, 0.48, gz), m_stem))
            parts.append((w3.cyl_geom(0.05, 0.07, 0.32, 6, gx, 0.92, gz), m_stalk))
    b.add_mesh("WheatPatch", parts, parent=root)
    return b, {}, False


def build_crop_pumpkin():
    b = Builder("cartoon")
    m_soil = b.add_mat("soil", [0.34, 0.22, 0.13, 1.0], 0.0, 0.92)
    m_pump = b.add_mat("pumpkin", [0.92, 0.46, 0.10, 1.0], 0.0, 0.52)
    m_vine = b.add_mat("vine", [0.22, 0.56, 0.20, 1.0], 0.0, 0.75)
    root = b.add_empty("Root")
    parts = [(w3.box_geom(1.9, 0.14, 1.9, 0.0, 0.07, 0.0), m_soil)]
    for px, pz, r in [(-0.45, -0.35, 0.28), (0.42, -0.28, 0.24), (-0.12, 0.42, 0.32), (0.52, 0.46, 0.21)]:
        parts.append((sphere_geom(r, 10, 8, px, 0.14 + r * 0.75, pz), m_pump))
        parts.append((w3.cyl_geom(0.03, 0.05, 0.14, 6, px, 0.14 + r * 1.55, pz), m_vine))
        parts.append((w3.box_geom(0.32, 0.04, 0.18, px + 0.2, 0.16, pz - 0.12), m_vine))
    b.add_mesh("PumpkinPatch", parts, parent=root)
    return b, {}, False


def build_greenhouse():
    b = Builder("cartoon")
    m_wood = b.add_mat("frame", [0.92, 0.92, 0.88, 1.0], 0.05, 0.55)
    m_glass = b.add_mat("glass", [0.68, 0.88, 0.96, 1.0], 0.15, 0.12)
    m_brick = b.add_mat("base", [0.68, 0.36, 0.24, 1.0], 0.0, 0.85)
    m_leaf = b.add_mat("plants", [0.24, 0.64, 0.26, 1.0], 0.0, 0.75)
    root = b.add_empty("Root")
    b.add_mesh("Greenhouse", [
        (w3.box_geom(3.4, 0.65, 4.2, 0.0, 0.325, 0.0), m_brick),
        (w3.box_geom(3.25, 1.85, 4.05, 0.0, 1.575, 0.0), m_glass),
        (w3.box_geom(3.45, 0.12, 4.25, 0.0, 2.52, 0.0), m_wood),
        (w3.cyl_geom(0.08, 1.75, 0.95, 4, 0.0, 3.02, 0.0), m_glass),
        (w3.box_geom(0.95, 1.95, 0.12, 0.0, 0.975, 2.10), m_wood),
        (w3.box_geom(2.4, 0.48, 3.0, 0.0, 0.88, 0.0), m_leaf),
    ], parent=root)
    return b, {}, False


def build_fps_weapon(style: str, body_col, trim_col, glow_col):
    b = Builder(style)
    m_body = b.add_mat("receiver", body_col, 0.78, 0.32)
    m_trim = b.add_mat("trim", trim_col, 0.45, 0.55)
    m_glow = b.add_mat("optic", glow_col, 0.15, 0.18, emissive=[glow_col[0] * 0.7, glow_col[1] * 0.7, glow_col[2] * 0.7])
    root = b.add_empty("Root")
    gun = b.add_mesh("Gun", [
        (w3.box_geom(0.11, 0.16, 0.68, 0.0, 0.24, 0.05), m_body),
        (w3.cyl_geom(0.024, 0.026, 0.44, 10, 0.0, 0.26, 0.56), m_trim),
        (w3.box_geom(0.09, 0.12, 0.26, 0.0, 0.20, -0.38), m_trim),
        (w3.box_geom(0.07, 0.16, 0.08, 0.0, 0.10, -0.10), m_trim),
        (w3.box_geom(0.06, 0.08, 0.18, 0.0, 0.35, 0.02), m_glow),
    ], parent=root)
    mag = b.add_mesh("Magazine", [
        (w3.box_geom(0.06, 0.20, 0.09, 0.0, 0.08, 0.12), m_trim),
    ], parent=gun)
    b.add_anim("idle", True, [
        (gun, "translation", [0.0, 0.7, 1.4], [(0, 0, 0), (0, 0.012, 0), (0, 0, 0)]),
    ])
    b.add_anim("shoot", False, [
        (gun, "translation", [0.0, 0.08, 0.25], [(0, 0, 0), (0, 0.02, -0.09), (0, 0, 0)]),
        (gun, "rotation", [0.0, 0.08, 0.25], [_q(1, 0, 0, 0), _q(1, 0, 0, -10), _q(1, 0, 0, 0)]),
    ])
    b.add_anim("reload", False, [
        (mag, "translation", [0.0, 0.3, 0.65, 1.0], [(0, 0, 0), (0, -0.24, 0), (0, -0.24, 0), (0, 0, 0)]),
        (gun, "rotation", [0.0, 0.3, 0.75, 1.0], [_q(0, 0, 1, 0), _q(0, 0, 1, 22), _q(0, 0, 1, 22), _q(0, 0, 1, 0)]),
    ])
    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 1.4},
        "shoot": {"loop": False, "speed": 0.0, "seconds": 0.25},
        "reload": {"loop": False, "speed": 0.0, "seconds": 1.0},
    }
    return b, clips, False


SPECS = [
    ("buildings/moroccan_riad_arch", "قوس رياض مغربي", "Moroccan Riad Arch", "buildings", "realistic", "past", "مغامرة، عالم مفتوح، RPG", build_riad_arch),
    ("props/zellige_fountain", "نافورة زليج مغربي", "Zellige Courtyard Fountain", "props", "realistic", "past", "مغامرة، RPG، قصة", build_zellige_fountain),
    ("props/souk_carpet_stall", "محل زرابي السوق", "Souk Carpet Stall", "props", "realistic", "past", "مغامرة، سوق، قصة", build_souk_carpet_stall),
    ("props/mint_tea_set", "صينية أتاي مغربي", "Moroccan Mint Tea Set", "props", "realistic", "present", "قصة، محاكاة، RPG", build_mint_tea_set),
    ("creatures/desert_djinn_boss", "بوس جني الصحراء", "Desert Djinn Boss", "creatures", "realistic", "past", "الأكشن، RPG، قتال بوس", lambda: build_boss("realistic", [0.18, 0.42, 0.52, 1.0], [0.82, 0.64, 0.22, 1.0], [0.98, 0.52, 0.14, 1.0], False)),
    ("creatures/mecha_dragon_boss", "بوس تنين ميكا أنمي", "Anime Mecha Dragon Boss", "creatures", "anime", "future", "الأكشن، خيال علمي، قتال بوس", lambda: build_boss("anime", [0.86, 0.18, 0.24, 1.0], [0.18, 0.22, 0.30, 1.0], [0.12, 0.92, 0.98, 1.0], True)),
    ("creatures/frost_titan_boss", "بوس عملاق الجليد", "Frost Titan Boss", "creatures", "cartoon", "past", "المغامرة، RPG، قتال بوس", lambda: build_boss("cartoon", [0.46, 0.78, 0.95, 1.0], [0.82, 0.92, 0.98, 1.0], [0.22, 0.88, 1.0, 1.0], False)),
    ("nature/crop_wheat_patch", "حقل قمح ذهبي", "Golden Wheat Crop Patch", "nature", "cartoon", "any", "مزرعة، محاكاة، بقاء", build_crop_wheat),
    ("nature/crop_pumpkin_patch", "حقل قرع المزرعة", "Cozy Pumpkin Crop Patch", "nature", "cartoon", "any", "مزرعة، محاكاة، RPG", build_crop_pumpkin),
    ("buildings/greenhouse_shed", "بيت زجاجي للمزرعة", "Cozy Farm Greenhouse", "buildings", "cartoon", "present", "مزرعة، محاكاة، بناء", build_greenhouse),
    ("props/fps_tactical_rifle", "بندقية تكتيكية FPS", "FPS Tactical Rifle", "props", "realistic", "present", "الأكشن، FPS، إطلاق نار", lambda: build_fps_weapon("realistic", [0.22, 0.24, 0.26, 1.0], [0.14, 0.14, 0.15, 1.0], [0.15, 0.95, 0.35, 1.0])),
    ("props/fps_sci_fi_plasma", "سلاح بلازما أنمي FPS", "Anime Sci-Fi Plasma Carbine", "props", "anime", "future", "الأكشن، FPS، خيال علمي", lambda: build_fps_weapon("anime", [0.88, 0.90, 0.94, 1.0], [0.24, 0.26, 0.38, 1.0], [0.96, 0.22, 0.78, 1.0])),
]


def main() -> None:
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0
    for rel, name_ar, name_en, kind, style, era, games, builder_fn in SPECS:
        mid = rel.split("/")[-1]
        mdir = os.path.join(ML, rel)
        os.makedirs(mdir, exist_ok=True)
        b, clips, paintable = builder_fn()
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
            "source": "Kawakib Wave 5 Signature Pack (v2.0)",
            "source_page": "",
            "mirror": "",
            "source_file": "tools/make_wave5_assets.py",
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
            "flies": mid == "mecha_dragon_boss",
            "clips": clips,
            "face_shapes": [],
            "scene": f"{mid}.tscn",
            "verdict": "موديل Wave 5 PBR 3-Map (Albedo + Normal + Roughness) جاهز للألعاب",
            "versions": [{
                "v": 1.0,
                "label": "النسخة 1، Wave 5 PBR v2.0",
                "date": TODAY,
                "timestamp": NOW_TS,
                "file": f"{mid}.glb",
                "bytes": float(fbytes),
                "changes": ["موديل Wave 5 Signature Pack بخامات PBR 3-Map كاملة وأرضية دقيقة Y=0"],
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
        print(f"  + {rel:34s} h={h:.2f}m  tris={b.tris:4d}  tex={len(b.textures):2d}  clips={len(clips)}")

    open(idx_path, "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False, indent=1))
    print(f"\nWave 5 complete: +{added} new PBR 3-Map models -> {len(idx)} total entries in index.json")


if __name__ == "__main__":
    main()
