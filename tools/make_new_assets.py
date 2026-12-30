#!/usr/bin/env python3
"""Procedural glTF 2.0 (.glb) + Godot 4 (.tscn) + Thumbnail (.webp) factory for Kawakib v1.3.

Generates 18 brand-new articulated, animated 3D models across all key gaps:
  - Winter: monster_yeti (boss), polar_bear, penguin
  - Anime:  anime_slime, anime_demon, anime_shiba, anime_kei_car, anime_scooter
  - Sea:    sea_turtle, jellyfish, manta_ray, sea_crab, scuba_diver
  - Vehicles: car_police, car_ambulance, car_fire_truck, motorcycle, helicopter
Plus:
  - Interactive animated props kit: kits/interactive (8 rigged pieces with LibraryInteractive)
  - Adds looping swim/idle/bite/death animations to animals/fish_tall

Pure Python 3 + Pillow (zero Blender/numpy dependency). All assets are original ("ديالنا" / CC0).
"""
import json
import math
import os
import struct
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
THUMBS = os.path.join(ROOT, "ui", "thumbs")
DATE = "2026-12-30"


# ---------------------------------------------------------------------------
# Minimal Pure-Python glTF 2.0 (.glb) Builder with PBR Materials & Animations
# ---------------------------------------------------------------------------

def _vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _vcross(a, b): return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def _vnorm(a):
    l = math.sqrt(a[0]*a[0] + a[1]*a[1] + a[2]*a[2]) or 1.0
    return (a[0]/l, a[1]/l, a[2]/l)


def euler_to_quat(rx, ry, rz):
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return (
        sx*cy*cz - cx*sy*sz,
        cx*sy*cz + sx*cy*sz,
        cx*cy*sz - sx*sy*cz,
        cx*cy*cz + sx*sy*sz,
    )


class MeshBuilder:
    def __init__(self):
        self.pos = []
        self.nrm = []
        self.idx = []

    def add_quad(self, p0, p1, p2, p3, smooth_center=None):
        base = len(self.pos)
        n = _vnorm(_vcross(_vsub(p1, p0), _vsub(p2, p0)))
        for p in (p0, p1, p2, p3):
            self.pos.append(p)
            self.nrm.append(_vnorm(_vsub(p, smooth_center)) if smooth_center else n)
        self.idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_box(self, cx, cy, cz, sx, sy, sz):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        x0, x1 = cx - hx, cx + hx
        y0, y1 = cy - hy, cy + hy
        z0, z1 = cz - hz, cz + hz
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))  # +Z
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))  # -Z
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))  # +X
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))  # -X
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))  # +Y
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))  # -Y

    def add_sphere(self, cx, cy, cz, rx, ry, rz, segs=12, rings=8):
        base = len(self.pos)
        for r in range(rings + 1):
            phi = math.pi * r / rings
            sp, cp = math.sin(phi), math.cos(phi)
            for s in range(segs + 1):
                th = 2.0 * math.pi * s / segs
                nx, ny, nz = sp * math.cos(th), cp, sp * math.sin(th)
                self.pos.append((cx + nx * rx, cy + ny * ry, cz + nz * rz))
                self.nrm.append(_vnorm((nx / max(rx, 1e-4), ny / max(ry, 1e-4), nz / max(rz, 1e-4))))
        stride = segs + 1
        for r in range(rings):
            for s in range(segs):
                a = base + r * stride + s
                b = a + 1
                c = a + stride
                d = c + 1
                self.idx.extend([a, c, b, b, c, d])

    def add_cylinder(self, cx, cy, cz, r_bot, r_top, h, segs=12, axis="y"):
        def pt(x, y, z):
            if axis == "y": return (cx + x, cy + y, cz + z)
            if axis == "x": return (cx + y, cy + z, cz + x)
            return (cx + x, cy + z, cz + y)  # z
        hy = h * 0.5
        for s in range(segs):
            a0 = 2.0 * math.pi * s / segs
            a1 = 2.0 * math.pi * (s + 1) / segs
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            p0 = pt(c0 * r_bot, -hy, s0 * r_bot)
            p1 = pt(c1 * r_bot, -hy, s1 * r_bot)
            p2 = pt(c1 * r_top, hy, s1 * r_top)
            p3 = pt(c0 * r_top, hy, s0 * r_top)
            self.add_quad(p0, p1, p2, p3)
            # caps
            if r_top > 1e-4:
                base = len(self.pos)
                ctr = pt(0, hy, 0)
                n = _vnorm(_vcross(_vsub(p3, ctr), _vsub(p2, ctr)))
                for p in (ctr, p3, p2):
                    self.pos.append(p); self.nrm.append(n)
                self.idx.extend([base, base + 1, base + 2])
            if r_bot > 1e-4:
                base = len(self.pos)
                ctr = pt(0, -hy, 0)
                n = _vnorm(_vcross(_vsub(p0, ctr), _vsub(p1, ctr)))
                for p in (ctr, p0, p1):
                    self.pos.append(p); self.nrm.append(n)
                self.idx.extend([base, base + 1, base + 2])

    def tris(self):
        return len(self.idx) // 3


class GlbWriter:
    def __init__(self):
        self.materials = []
        self.meshes = []   # list of list of (MeshBuilder, mat_idx)
        self.nodes = []    # list of dict
        self.root_nodes = []
        self.animations = []

    def add_mat(self, name, rgba, rough=0.65, metal=0.0, emissive=None):
        m = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": [float(x) for x in rgba],
                "roughnessFactor": float(rough),
                "metallicFactor": float(metal),
            },
            "doubleSided": True,
        }
        if emissive:
            m["emissiveFactor"] = [float(x) for x in emissive]
        self.materials.append(m)
        return len(self.materials) - 1

    def add_node(self, name, prims=None, translation=None, rotation=None, scale=None, parent=None):
        node = {"name": name}
        if prims:
            mesh_idx = len(self.meshes)
            self.meshes.append(prims)
            node["mesh"] = mesh_idx
        if translation is not None:
            node["translation"] = [float(x) for x in translation]
        if rotation is not None:
            node["rotation"] = [float(x) for x in rotation]
        if scale is not None:
            node["scale"] = [float(x) for x in scale]
        idx = len(self.nodes)
        self.nodes.append(node)
        if parent is None:
            self.root_nodes.append(idx)
        else:
            self.nodes[parent].setdefault("children", []).append(idx)
        return idx

    def add_anim(self, name, tracks):
        """tracks: list of (node_idx, path ['translation'|'rotation'|'scale'], times, values)"""
        self.animations.append((name, tracks))

    def stats(self):
        tris = sum(mb.tris() for prims in self.meshes for mb, _ in prims)
        verts = sum(len(mb.pos) for prims in self.meshes for mb, _ in prims)
        surfs = sum(len(prims) for prims in self.meshes)
        # Approximate AABB across all nodes (including translations)
        mn = [1e9, 1e9, 1e9]
        mx = [-1e9, -1e9, -1e9]
        def walk(ni, off):
            n = self.nodes[ni]
            t = n.get("translation", [0, 0, 0])
            o = (off[0] + t[0], off[1] + t[1], off[2] + t[2])
            if "mesh" in n:
                for mb, _ in self.meshes[n["mesh"]]:
                    for p in mb.pos:
                        for k in range(3):
                            v = p[k] + o[k]
                            if v < mn[k]: mn[k] = v
                            if v > mx[k]: mx[k] = v
            for c in n.get("children", []):
                walk(c, o)
        for r in self.root_nodes:
            walk(r, (0, 0, 0))
        size = [round(mx[k] - mn[k], 3) for k in range(3)]
        return tris, verts, surfs, size, mn[1], mx[1]

    def write(self, path):
        buf = bytearray()
        views = []
        accessors = []

        def push(raw: bytes, target=None):
            while len(buf) % 4 != 0:
                buf.append(0)
            off = len(buf)
            buf.extend(raw)
            v = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
            if target:
                v["target"] = target
            views.append(v)
            return len(views) - 1

        def push_vec3(arr, target=34962, with_minmax=False):
            raw = struct.pack("<" + "f" * (len(arr) * 3), *[c for p in arr for c in p])
            vi = push(raw, target)
            acc = {"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "VEC3"}
            if with_minmax and arr:
                acc["min"] = [min(p[k] for p in arr) for k in range(3)]
                acc["max"] = [max(p[k] for p in arr) for k in range(3)]
            accessors.append(acc)
            return len(accessors) - 1

        def push_vec4(arr):
            raw = struct.pack("<" + "f" * (len(arr) * 4), *[c for p in arr for c in p])
            vi = push(raw)
            accessors.append({"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "VEC4"})
            return len(accessors) - 1

        def push_scalar(arr, with_minmax=False):
            raw = struct.pack("<" + "f" * len(arr), *arr)
            vi = push(raw)
            acc = {"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "SCALAR"}
            if with_minmax and arr:
                acc["min"] = [min(arr)]
                acc["max"] = [max(arr)]
            accessors.append(acc)
            return len(accessors) - 1

        def push_idx(arr):
            raw = struct.pack("<" + "I" * len(arr), *arr)
            vi = push(raw, 34963)
            accessors.append({"bufferView": vi, "componentType": 5125, "count": len(arr), "type": "SCALAR"})
            return len(accessors) - 1

        gltf_meshes = []
        for mi, prims in enumerate(self.meshes):
            g_prims = []
            for mb, mat_i in prims:
                pa = push_vec3(mb.pos, 34962, True)
                na = push_vec3(mb.nrm, 34962, False)
                ia = push_idx(mb.idx)
                g_prims.append({"attributes": {"POSITION": pa, "NORMAL": na}, "indices": ia, "material": mat_i})
            gltf_meshes.append({"name": f"Mesh_{mi}", "primitives": g_prims})

        gltf_anims = []
        for aname, tracks in self.animations:
            samplers, channels = [], []
            for node_i, tpath, times, vals in tracks:
                in_acc = push_scalar(times, True)
                out_acc = push_vec4(vals) if tpath == "rotation" else push_vec3(vals, None, False)
                si = len(samplers)
                samplers.append({"input": in_acc, "interpolation": "LINEAR", "output": out_acc})
                channels.append({"sampler": si, "target": {"node": node_i, "path": tpath}})
            gltf_anims.append({"name": aname, "samplers": samplers, "channels": channels})

        gltf = {
            "asset": {"version": "2.0", "generator": "Kawakib Procedural Factory 1.3"},
            "scene": 0,
            "scenes": [{"nodes": self.root_nodes}],
            "nodes": self.nodes,
            "meshes": gltf_meshes,
            "materials": self.materials,
            "buffers": [{"byteLength": len(buf)}],
            "bufferViews": views,
            "accessors": accessors,
        }
        if gltf_anims:
            gltf["animations"] = gltf_anims

        while len(buf) % 4 != 0:
            buf.append(0)
        gltf["buffers"][0]["byteLength"] = len(buf)
        jbytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(jbytes) % 4 != 0:
            jbytes += b" "

        total = 12 + 8 + len(jbytes) + 8 + len(buf)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total))
            f.write(struct.pack("<II", len(jbytes), 0x4E4F534A))
            f.write(jbytes)
            f.write(struct.pack("<II", len(buf), 0x004E4942))
            f.write(buf)
        return os.path.getsize(path)


def render_thumb(path: str, bg_hex: str, accent_hex: str, title: str, silhouette: str = "biped") -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = Image.new("RGB", (256, 256), bg_hex)
    dr = ImageDraw.Draw(im)
    # Soft studio floor band
    dr.rectangle([0, 178, 256, 256], fill="#1b2434")
    dr.ellipse([54, 184, 202, 224], fill="#0f1520")
    c = accent_hex
    if silhouette == "vehicle":
        dr.rounded_rectangle([42, 118, 214, 178], radius=14, fill=c)
        dr.polygon([(74, 118), (96, 82), (168, 82), (192, 118)], fill="#7ec8e3")
        dr.ellipse([58, 158, 98, 198], fill="#1a1c20")
        dr.ellipse([158, 158, 198, 198], fill="#1a1c20")
    elif silhouette == "heli":
        dr.line([36, 72, 220, 72], fill="#dce5f0", width=6)
        dr.rounded_rectangle([72, 96, 176, 156], radius=22, fill=c)
        dr.rectangle([168, 116, 226, 130], fill=c)
        dr.line([78, 174, 174, 174], fill="#95a3b3", width=5)
    elif silhouette == "sea":
        dr.ellipse([56, 92, 200, 168], fill=c)
        dr.polygon([(188, 130), (228, 100), (228, 160)], fill=c)
        dr.ellipse([78, 114, 96, 132], fill="#ffffff")
        dr.ellipse([82, 118, 90, 126], fill="#101824")
    elif silhouette == "quad":
        dr.rounded_rectangle([62, 104, 190, 156], radius=22, fill=c)
        dr.ellipse([156, 78, 208, 126], fill=c)
        for lx in (74, 102, 152, 174):
            dr.rounded_rectangle([lx, 148, lx + 16, 196], radius=6, fill=c)
    elif silhouette == "kit":
        for x, y, w, h, col in [(42, 118, 64, 62, c), (118, 96, 52, 84, "#e8b45a"), (178, 128, 42, 52, "#6fdc97")]:
            dr.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=col)
    else:  # biped / monster
        dr.ellipse([96, 46, 160, 106], fill=c)
        dr.rounded_rectangle([76, 102, 180, 164], radius=18, fill=c)
        dr.rounded_rectangle([88, 156, 118, 204], radius=8, fill=c)
        dr.rounded_rectangle([138, 156, 168, 204], radius=8, fill=c)
        dr.ellipse([112, 68, 122, 78], fill="#101824")
        dr.ellipse([134, 68, 144, 78], fill="#101824")
    im.save(path, "WEBP", quality=86)


def make_biped_anims(g, parts, h, swim=False):
    """parts: dict of node indices (root, torso, head, arm_l, arm_r, leg_l, leg_r)"""
    root, torso, head = parts["root"], parts["torso"], parts["head"]
    al, ar, ll, lr = parts["arm_l"], parts["arm_r"], parts["leg_l"], parts["leg_r"]
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]

    def rot_track(ni, angles):
        return (ni, "rotation", t4, [euler_to_quat(*a) for a in angles])

    # idle
    g.add_anim("idle", [
        (torso, "translation", t4, [(0, h*0.52, 0), (0, h*0.535, 0), (0, h*0.52, 0), (0, h*0.508, 0), (0, h*0.52, 0)]),
        rot_track(head, [(0, 0, 0), (0.04, 0.08, 0), (0, 0, 0), (-0.03, -0.08, 0), (0, 0, 0)]),
        rot_track(al, [(0, 0, 0.08), (0.06, 0, 0.12), (0, 0, 0.08), (-0.06, 0, 0.06), (0, 0, 0.08)]),
        rot_track(ar, [(0, 0, -0.08), (-0.06, 0, -0.12), (0, 0, -0.08), (0.06, 0, -0.06), (0, 0, -0.08)]),
    ])
    # walk
    g.add_anim("walk", [
        rot_track(ll, [(0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0)]),
        rot_track(lr, [(-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0)]),
        rot_track(al, [(-0.35, 0, 0.08), (0, 0, 0.08), (0.35, 0, 0.08), (0, 0, 0.08), (-0.35, 0, 0.08)]),
        rot_track(ar, [(0.35, 0, -0.08), (0, 0, -0.08), (-0.35, 0, -0.08), (0, 0, -0.08), (0.35, 0, -0.08)]),
    ])
    # run
    t_run = [0.0, 0.15, 0.30, 0.45, 0.60]
    def rtrack(ni, angles): return (ni, "rotation", t_run, [euler_to_quat(*a) for a in angles])
    g.add_anim("run", [
        rtrack(torso, [(0.16, 0, 0), (0.20, 0, 0), (0.16, 0, 0), (0.20, 0, 0), (0.16, 0, 0)]),
        rtrack(ll, [(0.80, 0, 0), (0, 0, 0), (-0.80, 0, 0), (0, 0, 0), (0.80, 0, 0)]),
        rtrack(lr, [(-0.80, 0, 0), (0, 0, 0), (0.80, 0, 0), (0, 0, 0), (-0.80, 0, 0)]),
        rtrack(al, [(-0.75, 0, 0.1), (0, 0, 0.1), (0.75, 0, 0.1), (0, 0, 0.1), (-0.75, 0, 0.1)]),
        rtrack(ar, [(0.75, 0, -0.1), (0, 0, -0.1), (-0.75, 0, -0.1), (0, 0, -0.1), (0.75, 0, -0.1)]),
    ])
    # attack
    ta = [0.0, 0.18, 0.36, 0.65]
    g.add_anim("attack", [
        (ar, "rotation", ta, [euler_to_quat(*a) for a in [(0, 0, -0.1), (-1.9, 0, -0.3), (0.8, 0, -0.1), (0, 0, -0.1)]]),
        (torso, "rotation", ta, [euler_to_quat(*a) for a in [(0, 0, 0), (-0.12, -0.25, 0), (0.18, 0.25, 0), (0, 0, 0)]]),
    ])
    # hit
    th = [0.0, 0.12, 0.35]
    g.add_anim("hit", [
        (torso, "rotation", th, [euler_to_quat(*a) for a in [(0, 0, 0), (-0.32, 0, 0.1), (0, 0, 0)]]),
    ])
    # death
    td = [0.0, 0.35, 0.7]
    g.add_anim("death", [
        (root, "rotation", td, [euler_to_quat(*a) for a in [(0, 0, 0), (-0.8, 0, 0), (-1.52, 0, 0)]]),
        (root, "translation", td, [(0, 0, 0), (0, 0.12, -0.2), (0, 0.18, -0.45)]),
    ])
    clips = {
        "idle": {"seconds": 1.0, "loop": True, "speed": 0.0},
        "walk": {"seconds": 1.0, "loop": True, "speed": round(h * 0.82, 2)},
        "run": {"seconds": 0.6, "loop": True, "speed": round(h * 1.95, 2)},
        "attack": {"seconds": 0.65, "loop": False, "speed": 0.0},
        "hit": {"seconds": 0.35, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.7, "loop": False, "speed": 0.0},
    }
    if swim:
        g.add_anim("swim", [
            rot_track(root, [(1.15, 0, 0), (1.22, 0.08, 0), (1.15, 0, 0), (1.22, -0.08, 0), (1.15, 0, 0)]),
            rot_track(ll, [(0.45, 0, 0), (-0.45, 0, 0), (0.45, 0, 0), (-0.45, 0, 0), (0.45, 0, 0)]),
            rot_track(lr, [(-0.45, 0, 0), (0.45, 0, 0), (-0.45, 0, 0), (0.45, 0, 0), (-0.45, 0, 0)]),
            rot_track(al, [(-0.7, 0, 0.6), (0.3, 0, 0.2), (-0.7, 0, 0.6), (0.3, 0, 0.2), (-0.7, 0, 0.6)]),
            rot_track(ar, [(-0.7, 0, -0.6), (0.3, 0, -0.2), (-0.7, 0, -0.6), (0.3, 0, -0.2), (-0.7, 0, -0.6)]),
        ])
        clips["swim"] = {"seconds": 1.0, "loop": True, "speed": 2.2}
    return clips


def write_model_bundle(kind, mid, name_ar, name_en, style, era, g: GlbWriter, clips: dict,
                       group="", verdict="صايبناه حنا، خفيف وواجد للعب", extra_meta=None,
                       thumb_bg="#182334", thumb_fg="#7ec8e3", silhouette="biped",
                       paint_hex=None, flies=False, floats=None):
    rel_path = f"{kind}/{mid}"
    folder = os.path.join(ML, rel_path)
    os.makedirs(folder, exist_ok=True)
    glb_path = os.path.join(folder, f"{mid}.glb")
    glb_bytes = g.write(glb_path)
    tris, verts, surfs, size, low_y, high_y = g.stats()
    height = round(max(high_y - min(0.0, low_y), size[1], 0.2), 3)

    # Write car paint material if drivable
    paint_res = ""
    if paint_hex:
        c_rgb = tuple(int(paint_hex.lstrip("#")[i:i+2], 16) / 255.0 for i in (0, 2, 4))
        tres = (
            '[gd_resource type="ShaderMaterial" load_steps=2 format=3]\n\n'
            '[ext_resource type="Shader" path="res://model_library/shared/car_paint.gdshader" id="1"]\n\n'
            '[resource]\n'
            'shader = ExtResource("1")\n'
            f'shader_parameter/paint = Color({c_rgb[0]:.3f}, {c_rgb[1]:.3f}, {c_rgb[2]:.3f}, 1)\n'
            'shader_parameter/dirt = 0.08\n'
        )
        with open(os.path.join(folder, f"{mid}_paint.tres"), "w", encoding="utf-8") as f:
            f.write(tres)
        paint_res = f"res://model_library/{rel_path}/{mid}_paint.tres"

    # Write ready-to-use .tscn
    pascal = "".join(w.capitalize() for w in mid.split("_"))
    tscn = '[gd_scene format=3]\n\n'
    tscn += f'[ext_resource type="PackedScene" path="res://model_library/{rel_path}/{mid}.glb" id="1"]\n'
    if paint_res:
        tscn += f'[ext_resource type="Material" path="{paint_res}" id="2"]\n'
    tscn += f'\n[node name="{pascal}" type="Node3D"]\nmetadata/model_id = "{mid}"\n\n'
    tscn += '[node name="Model" parent="." instance=ExtResource("1")]\n'
    if paint_res:
        tscn += '\n[node name="Body" parent="Model" index="0"]\nsurface_material_override/0 = ExtResource("2")\n'
    tscn += '\n[editable path="Model"]\n'
    with open(os.path.join(folder, f"{mid}.tscn"), "w", encoding="utf-8") as f:
        f.write(tscn)

    vram_mesh = int(tris * 48 + verts * 32)
    mj = {
        "id": mid,
        "name_ar": name_ar,
        "name_en": name_en,
        "kind": kind,
        "style": style,
        "era": era,
        "origin": "made",
        "author": "Kawakib",
        "source": "Kawakib procedural",
        "source_page": "",
        "mirror": "",
        "source_file": "",
        "downloaded": DATE,
        "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True,
        "redistribute": True,
        "credit_required": False,
        "credit_text": "Kawakib (CC0, not required)",
        "moves_from": ["صايبناهم حنا"],
        "height": height,
        "flies": flies,
        "clips": clips,
        "face_shapes": [],
        "scene": f"{mid}.tscn",
        "verdict": verdict,
        "group": group,
        "size": [round(x, 2) for x in size],
        "hair": False,
        "versions": [
            {
                "v": 1.0,
                "label": "ديالنا",
                "date": DATE,
                "file": f"{mid}.glb",
                "bytes": glb_bytes,
                "changes": ["صايبناه حنا من الصفر بالقياسات المضبوطة وبلا رخصة"],
                "clips": sorted(clips.keys()),
                "tris": tris,
                "verts": verts,
                "bones": 0,
                "surfaces": surfs,
                "vram": {"textures": 0, "meshes": vram_mesh, "total": vram_mesh, "texture_count": 0, "lods": 1},
            }
        ],
    }
    if paint_hex:
        mj["paint"] = paint_hex
    if floats is not None:
        mj["floats"] = floats
    if extra_meta:
        mj.update(extra_meta)
    with open(os.path.join(folder, "model.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)

    render_thumb(os.path.join(THUMBS, f"{mid}.webp"), thumb_bg, thumb_fg, name_en, silhouette)
    return rel_path


# ---------------------------------------------------------------------------
# Specific Procedural 3D Model Builders
# ---------------------------------------------------------------------------

def build_yeti():
    g = GlbWriter()
    fur = g.add_mat("Fur", (0.90, 0.94, 0.98, 1), 0.9)
    skin = g.add_mat("Skin", (0.45, 0.54, 0.66, 1), 0.75)
    horn = g.add_mat("Horn", (0.30, 0.36, 0.44, 1), 0.5)
    eye = g.add_mat("Eye", (0.35, 0.85, 1.0, 1), 0.2, 0.0, (0.25, 0.7, 1.0))

    root = g.add_node("Root")
    m_t = MeshBuilder(); m_t.add_sphere(0, 0.15, 0, 0.68, 0.72, 0.50); m_t.add_sphere(0, 0.55, 0.06, 0.76, 0.42, 0.46)
    torso = g.add_node("Torso", [(m_t, fur)], (0, 1.22, 0), parent=root)

    m_h = MeshBuilder(); m_h.add_sphere(0, 0.24, 0.08, 0.34, 0.32, 0.32)
    m_f = MeshBuilder(); m_f.add_sphere(0, 0.22, 0.30, 0.22, 0.18, 0.12)
    m_e = MeshBuilder(); m_e.add_sphere(-0.10, 0.28, 0.38, 0.05, 0.04, 0.04); m_e.add_sphere(0.10, 0.28, 0.38, 0.05, 0.04, 0.04)
    m_hn = MeshBuilder(); m_hn.add_cylinder(-0.24, 0.50, 0.04, 0.08, 0.015, 0.36); m_hn.add_cylinder(0.24, 0.50, 0.04, 0.08, 0.015, 0.36)
    head = g.add_node("Head", [(m_h, fur), (m_f, skin), (m_e, eye), (m_hn, horn)], (0, 0.82, 0), parent=torso)

    m_al = MeshBuilder(); m_al.add_cylinder(0, -0.45, 0, 0.20, 0.24, 0.95); m_al.add_sphere(0, -0.96, 0.04, 0.22, 0.18, 0.22)
    arm_l = g.add_node("ArmL", [(m_al, fur)], (-0.82, 0.52, 0), parent=torso)
    m_ar = MeshBuilder(); m_ar.add_cylinder(0, -0.45, 0, 0.20, 0.24, 0.95); m_ar.add_sphere(0, -0.96, 0.04, 0.22, 0.18, 0.22)
    arm_r = g.add_node("ArmR", [(m_ar, fur)], (0.82, 0.52, 0), parent=torso)

    m_ll = MeshBuilder(); m_ll.add_cylinder(0, -0.45, 0, 0.21, 0.24, 0.90); m_ll.add_box(0, -0.88, 0.10, 0.32, 0.18, 0.48)
    leg_l = g.add_node("LegL", [(m_ll, fur)], (-0.34, 0.97, 0), parent=root)
    m_lr = MeshBuilder(); m_lr.add_cylinder(0, -0.45, 0, 0.21, 0.24, 0.90); m_lr.add_box(0, -0.88, 0.10, 0.32, 0.18, 0.48)
    leg_r = g.add_node("LegR", [(m_lr, fur)], (0.34, 0.97, 0), parent=root)

    clips = make_biped_anims(g, dict(root=root, torso=torso, head=head, arm_l=arm_l, arm_r=arm_r, leg_l=leg_l, leg_r=leg_r), 2.45)
    return write_model_bundle("creatures", "monster_yeti", "وحش الثلج (ييتي)", "Snow Yeti boss", "cartoon", "any", g, clips,
                              group="boss", verdict="وحش كبير ديال الثلج، مزيان كـ Boss فـ كوكب الثلج",
                              thumb_bg="#1d3550", thumb_fg="#e6f2ff", silhouette="biped")


def build_quadruped(kind, mid, name_ar, name_en, style, era, body_col, nose_col, scale=1.0, group="land", sit=False):
    g = GlbWriter()
    m_body = g.add_mat("Body", body_col, 0.85)
    m_dark = g.add_mat("Dark", nose_col, 0.4)
    root = g.add_node("Root")
    s = scale
    mb = MeshBuilder(); mb.add_sphere(0, 0, 0, 0.38*s, 0.36*s, 0.72*s); mb.add_sphere(0, 0.05*s, -0.70*s, 0.12*s, 0.12*s, 0.16*s)
    torso = g.add_node("Torso", [(mb, m_body)], (0, 0.72*s, 0), parent=root)
    mh = MeshBuilder(); mh.add_sphere(0, 0.12*s, 0.22*s, 0.25*s, 0.23*s, 0.28*s)
    mh.add_cylinder(-0.16*s, 0.32*s, 0.14*s, 0.07*s, 0.02*s, 0.16*s); mh.add_cylinder(0.16*s, 0.32*s, 0.14*s, 0.07*s, 0.02*s, 0.16*s)
    md = MeshBuilder(); md.add_sphere(0, 0.09*s, 0.48*s, 0.07*s, 0.055*s, 0.06*s)
    md.add_sphere(-0.10*s, 0.18*s, 0.43*s, 0.035*s, 0.035*s, 0.03*s); md.add_sphere(0.10*s, 0.18*s, 0.43*s, 0.035*s, 0.035*s, 0.03*s)
    head = g.add_node("Head", [(mh, m_body), (md, m_dark)], (0, 0.14*s, 0.62*s), parent=torso)

    legs = {}
    for ln, pos in [("fl", (-0.22*s, 0.56*s, 0.42*s)), ("fr", (0.22*s, 0.56*s, 0.42*s)),
                    ("rl", (-0.22*s, 0.56*s, -0.42*s)), ("rr", (0.22*s, 0.56*s, -0.42*s))]:
        ml = MeshBuilder(); ml.add_cylinder(0, -0.28*s, 0, 0.09*s, 0.12*s, 0.56*s)
        legs[ln] = g.add_node("Leg_" + ln, [(ml, m_body)], pos, parent=root)

    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    rt = lambda ni, angs: (ni, "rotation", t4, [euler_to_quat(*a) for a in angs])
    g.add_anim("idle", [
        (torso, "translation", t4, [(0, 0.72*s, 0), (0, 0.74*s, 0), (0, 0.72*s, 0), (0, 0.71*s, 0), (0, 0.72*s, 0)]),
        rt(head, [(0, 0, 0), (0.06, 0.1, 0), (0, 0, 0), (-0.04, -0.1, 0), (0, 0, 0)]),
    ])
    g.add_anim("walk", [
        rt(legs["fl"], [(0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0)]),
        rt(legs["rr"], [(0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0)]),
        rt(legs["fr"], [(-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0)]),
        rt(legs["rl"], [(-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0)]),
    ])
    tr = [0.0, 0.15, 0.30, 0.45, 0.60]
    rr = lambda ni, angs: (ni, "rotation", tr, [euler_to_quat(*a) for a in angs])
    g.add_anim("run", [
        rr(legs["fl"], [(0.8, 0, 0), (0, 0, 0), (-0.8, 0, 0), (0, 0, 0), (0.8, 0, 0)]),
        rr(legs["fr"], [(0.7, 0, 0), (0, 0, 0), (-0.7, 0, 0), (0, 0, 0), (0.7, 0, 0)]),
        rr(legs["rl"], [(-0.8, 0, 0), (0, 0, 0), (0.8, 0, 0), (0, 0, 0), (-0.8, 0, 0)]),
        rr(legs["rr"], [(-0.7, 0, 0), (0, 0, 0), (0.7, 0, 0), (0, 0, 0), (-0.7, 0, 0)]),
    ])
    ta = [0.0, 0.2, 0.5]
    g.add_anim("attack", [(head, "rotation", ta, [euler_to_quat(*a) for a in [(0, 0, 0), (0.45, 0, 0), (0, 0, 0)]])])
    g.add_anim("hit", [(torso, "rotation", [0.0, 0.15, 0.35], [euler_to_quat(*a) for a in [(0, 0, 0), (-0.2, 0, 0.15), (0, 0, 0)]])])
    g.add_anim("death", [(root, "rotation", [0.0, 0.4, 0.7], [euler_to_quat(*a) for a in [(0, 0, 0), (0, 0, 0.8), (0, 0, 1.5)]])])
    clips = {
        "idle": {"seconds": 1.0, "loop": True, "speed": 0.0},
        "walk": {"seconds": 1.0, "loop": True, "speed": round(1.25*s, 2)},
        "run": {"seconds": 0.6, "loop": True, "speed": round(3.4*s, 2)},
        "attack": {"seconds": 0.5, "loop": False, "speed": 0.0},
        "hit": {"seconds": 0.35, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.7, "loop": False, "speed": 0.0},
    }
    if sit:
        g.add_anim("sit", [
            (torso, "rotation", [0.0, 0.4], [euler_to_quat(0, 0, 0), euler_to_quat(-0.45, 0, 0)]),
            (torso, "translation", [0.0, 0.4], [(0, 0.72*s, 0), (0, 0.58*s, -0.1*s)]),
        ])
        clips["sit"] = {"seconds": 0.4, "loop": True, "speed": 0.0}
    fg = "#%02x%02x%02x" % tuple(int(c * 255) for c in body_col[:3])
    return write_model_bundle(kind, mid, name_ar, name_en, style, era, g, clips, group=group, thumb_fg=fg, silhouette="quad")


def build_penguin():
    g = GlbWriter()
    blk = g.add_mat("Black", (0.12, 0.14, 0.18, 1), 0.5)
    wht = g.add_mat("White", (0.95, 0.97, 0.99, 1), 0.6)
    org = g.add_mat("Beak", (0.95, 0.56, 0.12, 1), 0.5)
    root = g.add_node("Root")
    mb = MeshBuilder(); mb.add_sphere(0, 0, 0, 0.24, 0.32, 0.22)
    mw = MeshBuilder(); mw.add_sphere(0, -0.02, 0.10, 0.18, 0.25, 0.15)
    torso = g.add_node("Torso", [(mb, blk), (mw, wht)], (0, 0.42, 0), parent=root)
    mh = MeshBuilder(); mh.add_sphere(0, 0.16, 0, 0.17, 0.16, 0.17)
    m_bk = MeshBuilder(); m_bk.add_cylinder(0, 0.13, 0.20, 0.05, 0.01, 0.14, axis="z")
    head = g.add_node("Head", [(mh, blk), (m_bk, org)], (0, 0.30, 0), parent=torso)
    fl = MeshBuilder(); fl.add_box(0, -0.14, 0, 0.05, 0.28, 0.12)
    arm_l = g.add_node("FlipL", [(fl, blk)], (-0.25, 0.14, 0), parent=torso)
    fr = MeshBuilder(); fr.add_box(0, -0.14, 0, 0.05, 0.28, 0.12)
    arm_r = g.add_node("FlipR", [(fr, blk)], (0.25, 0.14, 0), parent=torso)
    ll_m = MeshBuilder(); ll_m.add_box(0, -0.06, 0.06, 0.12, 0.06, 0.18)
    leg_l = g.add_node("FootL", [(ll_m, org)], (-0.11, 0.09, 0), parent=root)
    lr_m = MeshBuilder(); lr_m.add_box(0, -0.06, 0.06, 0.12, 0.06, 0.18)
    leg_r = g.add_node("FootR", [(lr_m, org)], (0.11, 0.09, 0), parent=root)
    clips = make_biped_anims(g, dict(root=root, torso=torso, head=head, arm_l=arm_l, arm_r=arm_r, leg_l=leg_l, leg_r=leg_r), 0.85, swim=True)
    return write_model_bundle("animals", "penguin", "بطريق", "Penguin", "cartoon", "present", g, clips,
                              group="land", thumb_bg="#1d3550", thumb_fg="#dce5f0", silhouette="biped")


def build_anime_slime():
    g = GlbWriter()
    mat = g.add_mat("Slime", (0.28, 0.72, 0.98, 1), 0.25)
    eye = g.add_mat("Eye", (0.08, 0.10, 0.16, 1), 0.2)
    root = g.add_node("Root")
    mb = MeshBuilder(); mb.add_sphere(0, 0.34, 0, 0.44, 0.35, 0.44); mb.add_sphere(0, 0.62, 0, 0.18, 0.14, 0.18)
    me = MeshBuilder(); me.add_sphere(-0.15, 0.38, 0.39, 0.055, 0.075, 0.04); me.add_sphere(0.15, 0.38, 0.39, 0.055, 0.075, 0.04)
    body = g.add_node("Body", [(mb, mat), (me, eye)], (0, 0, 0), parent=root)
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [(body, "scale", t4, [(1, 1, 1), (1.08, 0.9, 1.08), (1, 1, 1), (0.94, 1.08, 0.94), (1, 1, 1)])])
    g.add_anim("walk", [
        (body, "translation", t4, [(0, 0, 0), (0, 0.28, 0), (0, 0, 0), (0, 0.28, 0), (0, 0, 0)]),
        (body, "scale", t4, [(1.14, 0.82, 1.14), (0.88, 1.2, 0.88), (1.14, 0.82, 1.14), (0.88, 1.2, 0.88), (1.14, 0.82, 1.14)]),
    ])
    g.add_anim("run", [
        (body, "translation", [0.0, 0.25, 0.5], [(0, 0, 0), (0, 0.42, 0), (0, 0, 0)]),
        (body, "scale", [0.0, 0.25, 0.5], [(1.2, 0.75, 1.2), (0.82, 1.28, 0.82), (1.2, 0.75, 1.2)]),
    ])
    g.add_anim("attack", [(body, "translation", [0.0, 0.15, 0.35, 0.55], [(0, 0, 0), (0, 0.2, -0.15), (0, 0.3, 0.45), (0, 0, 0)])])
    g.add_anim("hit", [(body, "scale", [0.0, 0.12, 0.35], [(1, 1, 1), (1.35, 0.65, 1.35), (1, 1, 1)])])
    g.add_anim("death", [(body, "scale", [0.0, 0.5], [(1, 1, 1), (1.6, 0.12, 1.6)])])
    clips = {
        "idle": {"seconds": 1.0, "loop": True, "speed": 0.0},
        "walk": {"seconds": 1.0, "loop": True, "speed": 1.3},
        "run": {"seconds": 0.5, "loop": True, "speed": 2.6},
        "attack": {"seconds": 0.55, "loop": False, "speed": 0.0},
        "hit": {"seconds": 0.35, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.5, "loop": False, "speed": 0.0},
    }
    return write_model_bundle("creatures", "anime_slime", "سلايم أنمي", "Anime slime", "anime", "present", g, clips,
                              group="fantasy", thumb_bg="#2b1e3f", thumb_fg="#48b8ff", silhouette="sea")


def build_anime_demon():
    g = GlbWriter()
    body_m = g.add_mat("Shadow", (0.14, 0.10, 0.20, 1), 0.55)
    trim = g.add_mat("Accent", (0.78, 0.16, 0.32, 1), 0.4, 0.1, (0.35, 0.05, 0.12))
    eye = g.add_mat("Eye", (1.0, 0.28, 0.45, 1), 0.2, 0.0, (0.9, 0.18, 0.32))
    root = g.add_node("Root")
    mt = MeshBuilder(); mt.add_box(0, 0.18, 0, 0.52, 0.66, 0.30)
    mw = MeshBuilder(); mw.add_box(-0.55, 0.35, -0.22, 0.72, 0.42, 0.05); mw.add_box(0.55, 0.35, -0.22, 0.72, 0.42, 0.05)
    torso = g.add_node("Torso", [(mt, body_m), (mw, trim)], (0, 1.02, 0), parent=root)
    mh = MeshBuilder(); mh.add_sphere(0, 0.22, 0, 0.22, 0.24, 0.22)
    mhn = MeshBuilder(); mhn.add_cylinder(-0.15, 0.45, 0.02, 0.05, 0.01, 0.30); mhn.add_cylinder(0.15, 0.45, 0.02, 0.05, 0.01, 0.30)
    me = MeshBuilder(); me.add_box(-0.07, 0.23, 0.21, 0.07, 0.03, 0.03); me.add_box(0.07, 0.23, 0.21, 0.07, 0.03, 0.03)
    head = g.add_node("Head", [(mh, body_m), (mhn, trim), (me, eye)], (0, 0.52, 0), parent=torso)
    al = MeshBuilder(); al.add_cylinder(0, -0.34, 0, 0.09, 0.11, 0.68)
    arm_l = g.add_node("ArmL", [(al, body_m)], (-0.36, 0.40, 0), parent=torso)
    ar = MeshBuilder(); ar.add_cylinder(0, -0.34, 0, 0.09, 0.11, 0.68)
    arm_r = g.add_node("ArmR", [(ar, body_m)], (0.36, 0.40, 0), parent=torso)
    ll = MeshBuilder(); ll.add_cylinder(0, -0.40, 0, 0.10, 0.12, 0.80)
    leg_l = g.add_node("LegL", [(ll, body_m)], (-0.16, 0.80, 0), parent=root)
    lr = MeshBuilder(); lr.add_cylinder(0, -0.40, 0, 0.10, 0.12, 0.80)
    leg_r = g.add_node("LegR", [(lr, body_m)], (0.16, 0.80, 0), parent=root)
    clips = make_biped_anims(g, dict(root=root, torso=torso, head=head, arm_l=arm_l, arm_r=arm_r, leg_l=leg_l, leg_r=leg_r), 1.95)
    return write_model_bundle("creatures", "anime_demon", "شيطان أنمي", "Anime shadow demon", "anime", "present", g, clips,
                              group="fantasy", thumb_bg="#20132b", thumb_fg="#d92b5a", silhouette="biped")


def build_scuba_diver():
    g = GlbWriter()
    suit = g.add_mat("Suit", (0.12, 0.18, 0.28, 1), 0.55)
    acc = g.add_mat("Accent", (0.96, 0.72, 0.14, 1), 0.45)
    glass = g.add_mat("Mask", (0.45, 0.85, 0.96, 1), 0.15, 0.2)
    root = g.add_node("Root")
    mt = MeshBuilder(); mt.add_box(0, 0.22, 0, 0.44, 0.58, 0.26)
    mtank = MeshBuilder(); mtank.add_cylinder(-0.09, 0.24, -0.22, 0.08, 0.08, 0.48); mtank.add_cylinder(0.09, 0.24, -0.22, 0.08, 0.08, 0.48)
    torso = g.add_node("Torso", [(mt, suit), (mtank, acc)], (0, 0.94, 0), parent=root)
    mh = MeshBuilder(); mh.add_sphere(0, 0.18, 0, 0.18, 0.20, 0.18)
    mg = MeshBuilder(); mg.add_box(0, 0.20, 0.17, 0.22, 0.10, 0.06)
    head = g.add_node("Head", [(mh, suit), (mg, glass)], (0, 0.52, 0), parent=torso)
    al = MeshBuilder(); al.add_cylinder(0, -0.30, 0, 0.075, 0.09, 0.60)
    arm_l = g.add_node("ArmL", [(al, suit)], (-0.30, 0.42, 0), parent=torso)
    ar = MeshBuilder(); ar.add_cylinder(0, -0.30, 0, 0.075, 0.09, 0.60)
    arm_r = g.add_node("ArmR", [(ar, suit)], (0.30, 0.42, 0), parent=torso)
    ll = MeshBuilder(); ll.add_cylinder(0, -0.40, 0, 0.09, 0.10, 0.80); ll_f = MeshBuilder(); ll_f.add_box(0, -0.82, 0.16, 0.16, 0.04, 0.42)
    leg_l = g.add_node("LegL", [(ll, suit), (ll_f, acc)], (-0.14, 0.84, 0), parent=root)
    lr = MeshBuilder(); lr.add_cylinder(0, -0.40, 0, 0.09, 0.10, 0.80); lr_f = MeshBuilder(); lr_f.add_box(0, -0.82, 0.16, 0.16, 0.04, 0.42)
    leg_r = g.add_node("LegR", [(lr, suit), (lr_f, acc)], (0.14, 0.84, 0), parent=root)
    clips = make_biped_anims(g, dict(root=root, torso=torso, head=head, arm_l=arm_l, arm_r=arm_r, leg_l=leg_l, leg_r=leg_r), 1.80, swim=True)
    return write_model_bundle("people", "scuba_diver", "غواص", "Scuba diver", "cartoon", "present", g, clips,
                              group="water", thumb_bg="#0c3c5c", thumb_fg="#f5b82e", silhouette="biped")


def build_sea_creatures():
    out = []
    # 1. Sea Turtle
    g = GlbWriter()
    shell = g.add_mat("Shell", (0.20, 0.48, 0.28, 1), 0.65)
    skin = g.add_mat("Skin", (0.42, 0.68, 0.36, 1), 0.7)
    root = g.add_node("Root")
    ms = MeshBuilder(); ms.add_sphere(0, 0.22, 0, 0.42, 0.20, 0.54)
    mh = MeshBuilder(); mh.add_sphere(0, 0.20, 0.62, 0.14, 0.12, 0.18)
    body = g.add_node("Body", [(ms, shell), (mh, skin)], (0, 0, 0), parent=root)
    fl_m = MeshBuilder(); fl_m.add_box(-0.28, 0, 0, 0.52, 0.05, 0.20)
    fl = g.add_node("FlipL", [(fl_m, skin)], (-0.36, 0.18, 0.22), parent=body)
    fr_m = MeshBuilder(); fr_m.add_box(0.28, 0, 0, 0.52, 0.05, 0.20)
    fr = g.add_node("FlipR", [(fr_m, skin)], (0.36, 0.18, 0.22), parent=body)
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [(fl, "rotation", t4, [euler_to_quat(0, 0, z) for z in (0, 0.2, 0, -0.2, 0)]),
                        (fr, "rotation", t4, [euler_to_quat(0, 0, z) for z in (0, -0.2, 0, 0.2, 0)])])
    g.add_anim("swim", [(fl, "rotation", t4, [euler_to_quat(0, 0.2, z) for z in (0.45, -0.45, 0.45, -0.45, 0.45)]),
                        (fr, "rotation", t4, [euler_to_quat(0, -0.2, z) for z in (-0.45, 0.45, -0.45, 0.45, -0.45)])])
    g.add_anim("attack", [(body, "translation", [0.0, 0.2, 0.5], [(0, 0, 0), (0, 0, 0.35), (0, 0, 0)])])
    g.add_anim("hit", [(body, "rotation", [0.0, 0.15, 0.35], [euler_to_quat(*a) for a in [(0, 0, 0), (0.2, 0, 0.25), (0, 0, 0)]])])
    g.add_anim("death", [(body, "rotation", [0.0, 0.6], [euler_to_quat(0, 0, 0), euler_to_quat(0, 0, 3.1)])])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "swim": {"seconds": 1.0, "loop": True, "speed": 1.8},
             "attack": {"seconds": 0.5, "loop": False, "speed": 0.0}, "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.6, "loop": False, "speed": 0.0}}
    out.append(write_model_bundle("animals", "sea_turtle", "سلحفاة بحرية", "Sea turtle", "cartoon", "any", g, clips,
                                  group="water", floats=1.2, thumb_bg="#0c4268", thumb_fg="#44a862", silhouette="sea"))

    # 2. Bioluminescent Jellyfish
    g = GlbWriter()
    bell_m = g.add_mat("Bell", (0.85, 0.42, 0.95, 1), 0.2, 0.0, (0.45, 0.18, 0.65))
    tent_m = g.add_mat("Tent", (0.55, 0.85, 1.0, 1), 0.3, 0.0, (0.2, 0.45, 0.7))
    root = g.add_node("Root")
    mb = MeshBuilder(); mb.add_sphere(0, 0.65, 0, 0.34, 0.22, 0.34)
    bell = g.add_node("Bell", [(mb, bell_m)], (0, 0, 0), parent=root)
    mt = MeshBuilder()
    for a in range(6):
        ang = a * math.pi / 3.0
        mt.add_cylinder(math.cos(ang)*0.16, 0.28, math.sin(ang)*0.16, 0.025, 0.035, 0.56)
    tents = g.add_node("Tentacles", [(mt, tent_m)], (0, 0, 0), parent=bell)
    g.add_anim("idle", [(bell, "scale", t4, [(1, 1, 1), (1.14, 0.88, 1.14), (0.92, 1.12, 0.92), (1.06, 0.95, 1.06), (1, 1, 1)])])
    g.add_anim("swim", [
        (bell, "scale", t4, [(1.18, 0.84, 1.18), (0.86, 1.18, 0.86), (1.18, 0.84, 1.18), (0.86, 1.18, 0.86), (1.18, 0.84, 1.18)]),
        (bell, "translation", t4, [(0, 0, 0), (0, 0.18, 0), (0, 0, 0), (0, 0.18, 0), (0, 0, 0)]),
    ])
    g.add_anim("attack", [(tents, "scale", [0.0, 0.2, 0.5], [(1, 1, 1), (1.5, 1.3, 1.5), (1, 1, 1)])])
    g.add_anim("hit", [(bell, "scale", [0.0, 0.15, 0.35], [(1, 1, 1), (1.3, 0.7, 1.3), (1, 1, 1)])])
    g.add_anim("death", [(bell, "scale", [0.0, 0.6], [(1, 1, 1), (1.5, 0.15, 1.5)])])
    out.append(write_model_bundle("animals", "jellyfish", "قنديل البحر", "Glowing jellyfish", "cartoon", "any", g, clips,
                                  group="water", floats=1.8, thumb_bg="#0c2848", thumb_fg="#d96bf2", silhouette="sea"))

    # 3. Manta Ray
    g = GlbWriter()
    top_m = g.add_mat("Top", (0.14, 0.26, 0.42, 1), 0.45)
    root = g.add_node("Root")
    mc = MeshBuilder(); mc.add_sphere(0, 0.14, 0, 0.35, 0.12, 0.55); mc.add_cylinder(0, 0.12, -0.88, 0.02, 0.05, 0.90, axis="z")
    body = g.add_node("Body", [(mc, top_m)], (0, 0, 0), parent=root)
    wl_m = MeshBuilder(); wl_m.add_box(-0.48, 0, 0, 0.92, 0.05, 0.62)
    wl = g.add_node("WingL", [(wl_m, top_m)], (-0.28, 0.14, 0.05), parent=body)
    wr_m = MeshBuilder(); wr_m.add_box(0.48, 0, 0, 0.92, 0.05, 0.62)
    wr = g.add_node("WingR", [(wr_m, top_m)], (0.28, 0.14, 0.05), parent=body)
    g.add_anim("idle", [(wl, "rotation", t4, [euler_to_quat(0, 0, z) for z in (0, 0.15, 0, -0.15, 0)]),
                        (wr, "rotation", t4, [euler_to_quat(0, 0, z) for z in (0, -0.15, 0, 0.15, 0)])])
    g.add_anim("swim", [(wl, "rotation", t4, [euler_to_quat(0, 0, z) for z in (0.35, -0.35, 0.35, -0.35, 0.35)]),
                        (wr, "rotation", t4, [euler_to_quat(0, 0, z) for z in (-0.35, 0.35, -0.35, 0.35, -0.35)])])
    g.add_anim("attack", [(body, "translation", [0.0, 0.2, 0.5], [(0, 0, 0), (0, 0, 0.45), (0, 0, 0)])])
    g.add_anim("hit", [(body, "rotation", [0.0, 0.15, 0.35], [euler_to_quat(*a) for a in [(0, 0, 0), (0, 0, 0.3), (0, 0, 0)]])])
    g.add_anim("death", [(body, "rotation", [0.0, 0.6], [euler_to_quat(0, 0, 0), euler_to_quat(0, 0, 3.1)])])
    clips_manta = dict(clips); clips_manta["swim"] = {"seconds": 1.0, "loop": True, "speed": 2.4}
    out.append(write_model_bundle("animals", "manta_ray", "سمكة مانتا", "Manta ray", "cartoon", "any", g, clips_manta,
                                  group="water", floats=1.6, thumb_bg="#0c3456", thumb_fg="#3b78b8", silhouette="sea"))

    # 4. Sea Crab
    g = GlbWriter()
    red = g.add_mat("Red", (0.86, 0.24, 0.16, 1), 0.5)
    root = g.add_node("Root")
    mc = MeshBuilder(); mc.add_sphere(0, 0.18, 0, 0.26, 0.12, 0.20)
    body = g.add_node("Body", [(mc, red)], (0, 0, 0), parent=root)
    cl_m = MeshBuilder(); cl_m.add_sphere(-0.08, 0.04, 0.12, 0.09, 0.07, 0.12)
    cl = g.add_node("ClawL", [(cl_m, red)], (-0.22, 0.18, 0.16), parent=body)
    cr_m = MeshBuilder(); cr_m.add_sphere(0.08, 0.04, 0.12, 0.09, 0.07, 0.12)
    cr = g.add_node("ClawR", [(cr_m, red)], (0.22, 0.18, 0.16), parent=body)
    for sx in (-1, 1):
        for dz in (-0.12, 0.0, 0.12):
            ml = MeshBuilder(); ml.add_cylinder(sx*0.14, -0.06, 0, 0.025, 0.03, 0.18)
            g.add_node(f"Leg_{sx}_{dz}", [(ml, red)], (sx*0.20, 0.14, dz), parent=body)
    g.add_anim("idle", [(cl, "rotation", t4, [euler_to_quat(x, 0, 0) for x in (0, -0.2, 0, 0.1, 0)])])
    g.add_anim("walk", [(body, "rotation", t4, [euler_to_quat(0, 0, z) for z in (-0.08, 0.08, -0.08, 0.08, -0.08)])])
    g.add_anim("run", [(body, "rotation", [0.0, 0.2, 0.4], [euler_to_quat(0, 0, z) for z in (-0.14, 0.14, -0.14)])])
    g.add_anim("attack", [(cl, "rotation", [0.0, 0.18, 0.45], [euler_to_quat(x, 0, 0) for x in (0, -0.8, 0)]),
                          (cr, "rotation", [0.0, 0.18, 0.45], [euler_to_quat(x, 0, 0) for x in (0, -0.8, 0)])])
    g.add_anim("hit", [(body, "translation", [0.0, 0.15, 0.35], [(0, 0, 0), (0, 0.12, 0), (0, 0, 0)])])
    g.add_anim("death", [(body, "rotation", [0.0, 0.5], [euler_to_quat(0, 0, 0), euler_to_quat(0, 0, 3.1)])])
    clips_crab = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "walk": {"seconds": 1.0, "loop": True, "speed": 0.9},
                  "run": {"seconds": 0.4, "loop": True, "speed": 1.8}, "attack": {"seconds": 0.45, "loop": False, "speed": 0.0},
                  "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.5, "loop": False, "speed": 0.0}}
    out.append(write_model_bundle("animals", "sea_crab", "سرطان البحر", "Sea crab", "cartoon", "any", g, clips_crab,
                                  group="water", thumb_bg="#0c4268", thumb_fg="#db3d29", silhouette="sea"))
    return out


def build_drivable_vehicle(mid, name_ar, name_en, style, paint_hex, L, W, H, cab_L, wheel_r,
                           lightbar=None, stripe=None, ladder=False, two_wheel=False):
    g = GlbWriter()
    c_rgb = tuple(int(paint_hex.lstrip("#")[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    m_paint = g.add_mat("Paint", (*c_rgb, 1.0), 0.35, 0.2)
    m_trim = g.add_mat("Trim", (0.14, 0.16, 0.20, 1.0), 0.65, 0.1)
    m_glass = g.add_mat("Glass", (0.20, 0.30, 0.42, 1.0), 0.12, 0.3)

    body_paint = MeshBuilder()
    body_detail = MeshBuilder()
    body_glass = MeshBuilder()

    if two_wheel:
        body_paint.add_box(0, wheel_r + 0.32, 0.05, W * 0.72, 0.38, L * 0.62)
        body_paint.add_box(0, wheel_r + 0.56, 0.38, W * 0.58, 0.28, 0.42)
        body_detail.add_box(0, wheel_r + 0.52, -0.35, W * 0.50, 0.16, 0.62)
        body_detail.add_cylinder(0, wheel_r + 0.72, 0.48, 0.03, 0.03, W * 1.15, axis="x")
        body_glass.add_box(0, wheel_r + 0.78, 0.56, W * 0.50, 0.24, 0.08)
    else:
        base_h = H * 0.44
        base_y = wheel_r * 0.75 + base_h * 0.5
        body_paint.add_box(0, base_y, 0, W, base_h, L)
        cab_h = H - (wheel_r * 0.75 + base_h)
        cab_z = -L * 0.06 if cab_L < L * 0.75 else 0.0
        body_paint.add_box(0, wheel_r * 0.75 + base_h + cab_h * 0.5, cab_z, W * 0.90, cab_h, cab_L)
        body_glass.add_box(0, wheel_r * 0.75 + base_h + cab_h * 0.52, cab_z, W * 0.92, cab_h * 0.68, cab_L * 0.86)
        # bumpers & headlights
        body_detail.add_box(0, wheel_r * 0.72, L * 0.50, W * 0.98, 0.18, 0.12)
        body_detail.add_box(0, wheel_r * 0.72, -L * 0.50, W * 0.98, 0.18, 0.12)
        if ladder:
            body_detail.add_box(0, H + 0.14, -0.4, W * 0.52, 0.22, L * 0.72)

    prims = [(body_paint, m_paint), (body_detail, m_trim), (body_glass, m_glass)]
    if lightbar:
        m_rb = g.add_mat("BeaconR", (1.0, 0.14, 0.14, 1), 0.2, 0.0, (0.95, 0.12, 0.12))
        m_bb = g.add_mat("BeaconB", (0.14, 0.45, 1.0, 1), 0.2, 0.0, (0.12, 0.42, 1.0))
        mr = MeshBuilder(); mr.add_box(-W * 0.18, H + 0.10, 0.15, W * 0.26, 0.14, 0.20)
        mb = MeshBuilder(); mb.add_box(W * 0.18, H + 0.10, 0.15, W * 0.26, 0.14, 0.20)
        prims.append((mr, m_rb))
        prims.append((mb, m_bb if lightbar == "rb" else m_rb))
    if stripe:
        m_st = g.add_mat("Stripe", (*stripe, 1.0), 0.45)
        ms = MeshBuilder(); ms.add_box(0, wheel_r * 0.75 + H * 0.24, 0, W * 1.02, 0.16, L * 0.94)
        prims.append((ms, m_st))

    g.add_node("Body", prims)

    if two_wheel:
        for wn, wz in [("Wheel_F", L * 0.34), ("Wheel_R", -L * 0.34)]:
            mw = MeshBuilder(); mw.add_cylinder(0, 0, 0, wheel_r, wheel_r, 0.14, segs=14, axis="x")
            g.add_node(wn, [(mw, m_trim)], (0, wheel_r, wz))
    else:
        ax_f, ax_r = L * 0.31, -L * 0.31
        wx = W * 0.47
        for wn, pos in [("Wheel_FL", (-wx, wheel_r, ax_f)), ("Wheel_FR", (wx, wheel_r, ax_f)),
                        ("Wheel_RL", (-wx, wheel_r, ax_r)), ("Wheel_RR", (wx, wheel_r, ax_r))]:
            mw = MeshBuilder(); mw.add_cylinder(0, 0, 0, wheel_r, wheel_r, 0.22, segs=14, axis="x")
            g.add_node(wn, [(mw, m_trim)], pos)

    return write_model_bundle("vehicles", mid, name_ar, name_en, style, "present", g, {},
                              group="vehicles", paint_hex=paint_hex, thumb_bg="#182230", thumb_fg=paint_hex, silhouette="vehicle")


def build_helicopter():
    g = GlbWriter()
    m_body = g.add_mat("Body", (0.86, 0.22, 0.18, 1), 0.35, 0.2)
    m_dark = g.add_mat("Dark", (0.16, 0.18, 0.22, 1), 0.55, 0.3)
    m_glass = g.add_mat("Glass", (0.28, 0.52, 0.68, 1), 0.12, 0.25)

    root = g.add_node("Root")
    mb = MeshBuilder(); mb.add_sphere(0, 1.55, 0.4, 1.05, 0.85, 2.2); mb.add_cylinder(0, 1.65, -2.8, 0.18, 0.38, 3.8, axis="z")
    mb.add_box(0, 2.0, -4.65, 0.14, 0.85, 0.45)
    mg = MeshBuilder(); mg.add_sphere(0, 1.62, 1.65, 0.88, 0.62, 1.15)
    ms = MeshBuilder()
    for sx in (-0.95, 0.95):
        ms.add_cylinder(sx, 0.12, 0.2, 0.06, 0.06, 3.4, axis="z")
        ms.add_cylinder(sx * 0.82, 0.55, 0.9, 0.05, 0.05, 0.95)
        ms.add_cylinder(sx * 0.82, 0.55, -0.6, 0.05, 0.05, 0.95)
    g.add_node("Fuselage", [(mb, m_body), (mg, m_glass), (ms, m_dark)], (0, 0, 0), parent=root)

    mr = MeshBuilder(); mr.add_cylinder(0, 0, 0, 0.14, 0.14, 0.35); mr.add_box(0, 0.14, 0, 7.6, 0.05, 0.22); mr.add_box(0, 0.14, 0, 0.22, 0.05, 7.6)
    main_r = g.add_node("MainRotor", [(mr, m_dark)], (0, 2.55, 0.2), parent=root)

    mt = MeshBuilder(); mt.add_box(0, 0, 0, 0.06, 1.3, 0.14); mt.add_box(0, 0, 0, 0.06, 0.14, 1.3)
    tail_r = g.add_node("TailRotor", [(mt, m_dark)], (0.22, 2.05, -4.65), parent=root)

    ti = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [
        (main_r, "rotation", ti, [euler_to_quat(0, a, 0) for a in (0, 1.57, 3.14, 4.71, 6.28)]),
        (tail_r, "rotation", ti, [euler_to_quat(a, 0, 0) for a in (0, 1.57, 3.14, 4.71, 6.28)]),
    ])
    tf = [0.0, 0.08, 0.16, 0.24, 0.32]
    g.add_anim("fly", [
        (main_r, "rotation", tf, [euler_to_quat(0, a, 0) for a in (0, 1.57, 3.14, 4.71, 6.28)]),
        (tail_r, "rotation", tf, [euler_to_quat(a, 0, 0) for a in (0, 1.57, 3.14, 4.71, 6.28)]),
        (root, "rotation", [0.0, 0.16, 0.32], [euler_to_quat(0.10, 0, 0), euler_to_quat(0.13, 0, 0), euler_to_quat(0.10, 0, 0)]),
    ])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "fly": {"seconds": 0.32, "loop": True, "speed": 10.0}}
    return write_model_bundle("vehicles", "helicopter", "هليكوبتر", "Rescue helicopter", "realistic", "present", g, clips,
                              group="vehicles", flies=True, thumb_bg="#182436", thumb_fg="#dc382e", silhouette="heli")


def build_interactive_kit():
    kit_dir = os.path.join(ML, "kits", "interactive")
    pieces_dir = os.path.join(kit_dir, "pieces")
    os.makedirs(pieces_dir, exist_ok=True)

    piece_specs = [
        ("treasure_chest", (0.90, 0.62, 0.56), "#7a4a24", "#e0b044", "open_lid", False),
        ("lever_switch", (0.34, 0.72, 0.34), "#4c5460", "#d93b2b", "flip_lever", False),
        ("floor_button", (0.76, 0.18, 0.76), "#4c5460", "#e64538", "press_btn", True),
        ("security_camera", (0.32, 0.36, 0.44), "#d6dbe2", "#28303b", "sweep_cam", False),
        ("spike_trap", (1.20, 0.48, 1.20), "#4c5460", "#c8d0da", "pop_spikes", True),
        ("moving_platform", (2.20, 0.28, 2.20), "#3568a8", "#e8b45a", "float_plat", False),
        ("destructible_crate", (0.90, 0.90, 0.90), "#8f6236", "#5a3c1e", "break_box", False),
        ("destructible_barrel", (0.66, 0.96, 0.66), "#c83828", "#2b3038", "break_box", False),
    ]

    pieces_meta = []
    total_tris = 0
    for pid, (sx, sy, sz), c1, c2, anim_kind, auto_trig in piece_specs:
        # Build clean self-contained Godot 4 .scn (text .tscn saved as .scn works seamlessly in Godot 4)
        def col_str(h):
            r, g_, b = (int(h.lstrip("#")[i:i+2], 16) / 255.0 for i in (0, 2, 4))
            return f"Color({r:.3f}, {g_:.3f}, {b:.3f}, 1)"

        loop_clip = "active" if anim_kind in ("sweep_cam", "float_plat") else ""
        # Create Animation subresources
        if anim_kind == "open_lid":
            anim_open = 'length = 0.5\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:rotation:x")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.5), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.0, -1.65]}'
            anim_close = 'length = 0.4\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:rotation:x")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.4), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [-1.65, 0.0]}'
        elif anim_kind == "flip_lever":
            anim_open = 'length = 0.35\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:rotation:x")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.35), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [-0.55, 0.55]}'
            anim_close = 'length = 0.35\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:rotation:x")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.35), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.55, -0.55]}'
        elif anim_kind == "press_btn":
            anim_open = 'length = 0.2\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:position:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.2), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.12, 0.04]}'
            anim_close = 'length = 0.2\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:position:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.2), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.04, 0.12]}'
        elif anim_kind == "sweep_cam":
            anim_open = 'length = 4.0\nloop_mode = 1\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:rotation:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 1.0, 2.0, 3.0, 4.0), "transitions": PackedFloat32Array(1, 1, 1, 1, 1), "update": 0, "values": [0.0, 0.85, 0.0, -0.85, 0.0]}'
            anim_close = anim_open
        elif anim_kind == "pop_spikes":
            anim_open = 'length = 0.3\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:position:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.3), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [-0.32, 0.22]}'
            anim_close = 'length = 0.4\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:position:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.4), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.22, -0.32]}'
        elif anim_kind == "float_plat":
            anim_open = 'length = 4.0\nloop_mode = 1\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:position:y")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 2.0, 4.0), "transitions": PackedFloat32Array(1, 1, 1), "update": 0, "values": [0.14, 2.14, 0.14]}'
            anim_close = anim_open
        else:  # break_box
            anim_open = 'length = 0.35\ntracks/0/type = "value"\ntracks/0/path = NodePath("Mover:scale")\ntracks/0/interp = 1\ntracks/0/keys = {"times": PackedFloat32Array(0, 0.35), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [Vector3(1, 1, 1), Vector3(1.25, 0.08, 1.25)]}'
            anim_close = anim_open

        open_name = "break" if anim_kind == "break_box" else ("active" if loop_clip else "open")
        pascal = "".join(w.capitalize() for w in pid.split("_"))
        scn = f"""[gd_scene format=3]

[ext_resource type="Script" path="res://model_library/shared/interactive.gd" id="1"]

[sub_resource type="StandardMaterial3D" id="m1"]
albedo_color = {col_str(c1)}
roughness = 0.65

[sub_resource type="StandardMaterial3D" id="m2"]
albedo_color = {col_str(c2)}
roughness = 0.35
metallic = 0.25

[sub_resource type="BoxMesh" id="b1"]
size = Vector3({sx:.2f}, {sy*0.58:.2f}, {sz:.2f})

[sub_resource type="BoxMesh" id="b2"]
size = Vector3({sx*0.86:.2f}, {sy*0.42:.2f}, {sz*0.86:.2f})

[sub_resource type="BoxShape3D" id="col"]
size = Vector3({sx:.2f}, {sy:.2f}, {sz:.2f})

[sub_resource type="SphereShape3D" id="trig"]
radius = {max(sx, sz) * 0.9 + 0.5:.2f}

[sub_resource type="Animation" id="a1"]
{anim_open}

[sub_resource type="Animation" id="a2"]
{anim_close}

[sub_resource type="AnimationLibrary" id="alib"]
_data = {{
&"{open_name}": SubResource("a1"),
&"close": SubResource("a2")
}}

[node name="{pascal}" type="Node3D"]
script = ExtResource("1")
auto_trigger = {"true" if auto_trig else "false"}
loop_clip = "{loop_clip}"

[node name="Base" type="MeshInstance3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {sy*0.29:.3f}, 0)
mesh = SubResource("b1")
surface_material_override/0 = SubResource("m1")

[node name="Mover" type="Node3D" parent="."]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {sy*0.60:.3f}, 0)

[node name="Top" type="MeshInstance3D" parent="Mover"]
mesh = SubResource("b2")
surface_material_override/0 = SubResource("m2")

[node name="Body" type="StaticBody3D" parent="."]

[node name="Shape" type="CollisionShape3D" parent="Body"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {sy*0.5:.3f}, 0)
shape = SubResource("col")

[node name="Trigger" type="Area3D" parent="."]

[node name="Zone" type="CollisionShape3D" parent="Trigger"]
transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, {sy*0.5:.3f}, 0)
shape = SubResource("trig")

[node name="AnimationPlayer" type="AnimationPlayer" parent="."]
libraries = {{
&"": SubResource("alib")
}}
"""
        with open(os.path.join(pieces_dir, f"{pid}.scn"), "w", encoding="utf-8") as f:
            f.write(scn)
        total_tris += 24
        pieces_meta.append({"id": pid, "size": [sx, sy, sz], "low": 0.0, "at": [0.0, 0.0]})

    # Kit card.jpg, kit.json, model.json, thumb
    card = Image.new("RGB", (640, 360), "#152030")
    dr = ImageDraw.Draw(card)
    for idx_i, (pid, _, c1, c2, _, _) in enumerate(piece_specs):
        col_i, row_i = idx_i % 4, idx_i // 4
        x0, y0 = 28 + col_i * 150, 28 + row_i * 158
        dr.rounded_rectangle([x0, y0, x0 + 132, y0 + 136], radius=12, fill="#1f2d42")
        dr.rounded_rectangle([x0 + 26, y0 + 54, x0 + 106, y0 + 104], radius=8, fill=c1)
        dr.rounded_rectangle([x0 + 34, y0 + 30, x0 + 98, y0 + 62], radius=6, fill=c2)
    card.save(os.path.join(kit_dir, "card.jpg"), "JPEG", quality=88)
    render_thumb(os.path.join(THUMBS, "interactive.webp"), "#152030", "#e8b45a", "Interactive props", "kit")

    with open(os.path.join(kit_dir, "kit.json"), "w", encoding="utf-8") as f:
        json.dump({"folder": "interactive", "materials": 2, "pieces": pieces_meta, "tris": total_tris}, f, indent=1)

    mj = {
        "id": "interactive",
        "name_ar": "قطع تفاعلية متحركة: صناديق، أزرار، فخاخ",
        "name_en": "Interactive animated props: chests, levers, traps, platforms",
        "kind": "kits",
        "style": "cartoon",
        "era": "any",
        "origin": "made",
        "author": "Kawakib",
        "source": "Kawakib procedural",
        "source_page": "",
        "mirror": "",
        "source_file": "",
        "downloaded": DATE,
        "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True,
        "redistribute": True,
        "credit_required": False,
        "credit_text": "Kawakib (CC0, not required)",
        "moves_from": ["صايبناهم حنا"],
        "height": 1.2,
        "flies": False,
        "clips": {},
        "face_shapes": [],
        "scene": "kit.json",
        "verdict": "8 قطع متحركة جاهزة بـ LibraryInteractive: صندوق كنز، زر، رافعة، فخ، كاميرا، منصة متحركة وصناديق كيتهرسو",
        "group": "items",
        "show": pieces_meta[:4],
        "versions": [{"v": 1.0, "label": "ديالنا", "date": DATE, "file": "kit.json", "bytes": 12000, "changes": ["8 قطع تفاعلية متحركة مع سكريبت LibraryInteractive"], "clips": [], "tris": total_tris, "verts": total_tris * 2, "bones": 0, "surfaces": 16, "vram": {"textures": 0, "meshes": 24000, "total": 24000, "texture_count": 0, "lods": 0}}],
    }
    with open(os.path.join(kit_dir, "model.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)
    return "kits/interactive"


def animate_fish_tall():
    """Adds procedural idle/swim/bite/death animations to animals/fish_tall so 0 living animals lack animations."""
    folder = os.path.join(ML, "animals", "fish_tall")
    tscn = """[gd_scene format=3]

[ext_resource type="PackedScene" path="res://model_library/animals/fish_tall/fish_tall.glb" id="1_tler3"]

[sub_resource type="Animation" id="a_idle"]
length = 1.2
loop_mode = 1
tracks/0/type = "value"
tracks/0/path = NodePath("Model:rotation:y")
tracks/0/interp = 1
tracks/0/keys = {"times": PackedFloat32Array(0, 0.3, 0.6, 0.9, 1.2), "transitions": PackedFloat32Array(1, 1, 1, 1, 1), "update": 0, "values": [0.0, 0.14, 0.0, -0.14, 0.0]}

[sub_resource type="Animation" id="a_swim"]
length = 0.7
loop_mode = 1
tracks/0/type = "value"
tracks/0/path = NodePath("Model:rotation:y")
tracks/0/interp = 1
tracks/0/keys = {"times": PackedFloat32Array(0, 0.175, 0.35, 0.525, 0.7), "transitions": PackedFloat32Array(1, 1, 1, 1, 1), "update": 0, "values": [0.0, 0.26, 0.0, -0.26, 0.0]}
tracks/1/type = "value"
tracks/1/path = NodePath("Model:position:y")
tracks/1/interp = 1
tracks/1/keys = {"times": PackedFloat32Array(0, 0.35, 0.7), "transitions": PackedFloat32Array(1, 1, 1), "update": 0, "values": [0.0, 0.04, 0.0]}

[sub_resource type="Animation" id="a_bite"]
length = 0.45
tracks/0/type = "value"
tracks/0/path = NodePath("Model:position:z")
tracks/0/interp = 1
tracks/0/keys = {"times": PackedFloat32Array(0, 0.18, 0.45), "transitions": PackedFloat32Array(1, 1, 1), "update": 0, "values": [0.0, 0.24, 0.0]}

[sub_resource type="Animation" id="a_death"]
length = 0.6
tracks/0/type = "value"
tracks/0/path = NodePath("Model:rotation:z")
tracks/0/interp = 1
tracks/0/keys = {"times": PackedFloat32Array(0, 0.6), "transitions": PackedFloat32Array(1, 1), "update": 0, "values": [0.0, 3.14]}

[sub_resource type="AnimationLibrary" id="alib"]
_data = {
&"bite": SubResource("a_bite"),
&"death": SubResource("a_death"),
&"idle": SubResource("a_idle"),
&"swim": SubResource("a_swim")
}

[node name="FishTall" type="Node3D" unique_id=147444620]
metadata/model_id = "fish_tall"

[node name="Model" parent="." unique_id=1600979436 instance=ExtResource("1_tler3")]

[node name="AnimationPlayer" type="AnimationPlayer" parent="."]
libraries = {
&"": SubResource("alib")
}

[editable path="Model"]
"""
    with open(os.path.join(folder, "fish_tall.tscn"), "w", encoding="utf-8") as f:
        f.write(tscn)
    mj_path = os.path.join(folder, "model.json")
    mj = json.load(open(mj_path, encoding="utf-8"))
    mj["clips"] = {
        "idle": {"seconds": 1.2, "loop": True, "speed": 0.0},
        "swim": {"seconds": 0.7, "loop": True, "speed": 1.6},
        "bite": {"seconds": 0.45, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.6, "loop": False, "speed": 0.0},
    }
    mj["versions"][-1]["clips"] = sorted(mj["clips"].keys())
    with open(mj_path, "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)


def main() -> None:
    new_paths = []
    # 1. Winter pack
    new_paths.append(build_yeti())
    new_paths.append(build_quadruped("animals", "polar_bear", "دب قطبي", "Polar bear", "cartoon", "present", (0.93, 0.96, 0.98, 1), (0.14, 0.16, 0.20, 1), scale=1.25, group="land"))
    new_paths.append(build_penguin())

    # 2. Anime ecosystem expansion
    new_paths.append(build_anime_slime())
    new_paths.append(build_anime_demon())
    new_paths.append(build_quadruped("animals", "anime_shiba", "كلب شيبا أنمي", "Anime Shiba dog", "anime", "present", (0.86, 0.58, 0.28, 1), (0.12, 0.10, 0.10, 1), scale=0.62, group="land", sit=True))
    new_paths.append(build_drivable_vehicle("anime_kei_car", "طوموبيل أنمي صغيرة", "Anime Kei car", "anime", "#f2c94c", 3.4, 1.48, 1.62, 2.35, 0.28))
    new_paths.append(build_drivable_vehicle("anime_scooter", "موطور أنمي", "Anime city scooter", "anime", "#56ccf2", 1.85, 0.64, 1.15, 0.6, 0.26, two_wheel=True))

    # 3. Sea & underwater expansion
    new_paths.extend(build_sea_creatures())
    new_paths.append(build_scuba_diver())

    # 4. Emergency & new drivable vehicles
    new_paths.append(build_drivable_vehicle("car_police", "طوموبيل البوليس", "Police cruiser", "realistic", "#1d2638", 4.65, 1.82, 1.48, 2.45, 0.33, lightbar="rb", stripe=(0.94, 0.95, 0.97)))
    new_paths.append(build_drivable_vehicle("car_ambulance", "إسعاف", "Ambulance van", "realistic", "#f0f2f5", 5.35, 2.02, 2.32, 4.10, 0.35, lightbar="rr", stripe=(0.86, 0.14, 0.16)))
    new_paths.append(build_drivable_vehicle("car_fire_truck", "شاحنة الوقاية المدنية", "Fire truck", "realistic", "#c62420", 7.60, 2.38, 2.75, 5.90, 0.46, lightbar="rb", stripe=(0.95, 0.85, 0.20), ladder=True))
    new_paths.append(build_drivable_vehicle("motorcycle", "موطور سريع", "Sport motorcycle", "realistic", "#b82222", 2.10, 0.72, 1.14, 0.7, 0.30, two_wheel=True))
    new_paths.append(build_helicopter())

    # 5. Interactive animated props kit
    new_paths.append(build_interactive_kit())

    # 6. Animate fish_tall
    animate_fish_tall()

    # Register in model_library/index.json (deduped)
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0
    for p in new_paths:
        if p not in idx:
            idx.append(p)
            added += 1
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=1)

    # Restore monster_yeti + add polar_bear & penguin to planets/winter.json
    w_path = os.path.join(ROOT, "planets", "winter.json")
    wd = json.load(open(w_path, encoding="utf-8"))
    for wid in ("monster_yeti", "polar_bear", "penguin"):
        if wid not in wd["only"]:
            wd["only"].append(wid)
    with open(w_path, "w", encoding="utf-8") as f:
        json.dump(wd, f, ensure_ascii=False, indent=1)

    # Allow anime.json to show animals, creatures, vehicles too (so all 5 new anime models live on the Anime planet!)
    a_path = os.path.join(ROOT, "planets", "anime.json")
    ad = json.load(open(a_path, encoding="utf-8"))
    ad["kinds"] = ["people", "animals", "creatures", "vehicles", "nature"]
    zone_kinds = {z["kind"] for z in ad.get("zones", [])}
    if "creatures" not in zone_kinds:
        ad["zones"].append({"kind": "creatures", "angle": 35, "spread": 70, "from": 18, "rows": 1, "gap": 5.5, "wander": 2.6})
    if "animals" not in zone_kinds:
        ad["zones"].append({"kind": "animals", "angle": 300, "spread": 60, "from": 16, "rows": 1, "gap": 5.0, "wander": 3.0})
    if "vehicles" not in zone_kinds:
        ad["zones"].append({"kind": "vehicles", "angle": 115, "spread": 60, "from": 22, "rows": 1, "gap": 6.0, "wander": 0.0})
    with open(a_path, "w", encoding="utf-8") as f:
        json.dump(ad, f, ensure_ascii=False, indent=1)

    # Allow sea.json to show scuba_diver (people with group=water)
    s_path = os.path.join(ROOT, "planets", "sea.json")
    sd = json.load(open(s_path, encoding="utf-8"))
    if not any(z["kind"] == "people" for z in sd.get("zones", [])):
        sd["zones"].append({"kind": "people", "angle": 0, "spread": 60, "from": 11, "rows": 1, "gap": 5.0, "wander": 2.0})
    with open(s_path, "w", encoding="utf-8") as f:
        json.dump(sd, f, ensure_ascii=False, indent=1)

    print(f"Created {len(new_paths)} new entries ({added} added to index.json -> {len(idx)} total) + animated fish_tall + updated winter/anime/sea planets.")


if __name__ == "__main__":
    main()
