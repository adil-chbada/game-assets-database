#!/usr/bin/env python3
"""Wave 2 (v1.4) UV-Textured Procedural 3D Asset Factory for Kawakib.

Creates 20 brand-new assets with procedural baked UV textures (cloth weave, stone cracks,
sci-fi panels, fur/scales, wood/metal grain, anime cel shading, vehicle stripes):
  - Realistic Historical / Medina People (4): medina_merchant, desert_nomad, medina_guard, medina_craftsman
  - Realistic Sci-Fi & Future (4): scifi_trooper, real_drone, real_turret, place_lab
  - RPG Boss & Creature Variety (5): giant_spider, stone_golem, werewolf, necromancer_lich, mimic_chest
  - Anime Places & Props (3): place_anime_cafe, place_anime_station, kits/anime_props (10 pieces)
  - Boats, Aircraft & Metro Train (4): speedboat, fishing_boat, prop_plane, metro_train
"""
import io
import json
import math
import os
import random
import struct
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
THUMBS = os.path.join(ROOT, "ui", "thumbs")
DATE = "2026-12-30"


# ---------------------------------------------------------------------------
# Procedural UV Texture Generators (256x256 PNG bytes embedded in GLB)
# ---------------------------------------------------------------------------

def make_tex_png(kind: str, base_rgb: tuple, accent_rgb: tuple, seed: int = 1) -> bytes:
    rng = random.Random(seed)
    im = Image.new("RGB", (256, 256), base_rgb)
    dr = ImageDraw.Draw(im)
    br, bg, bb = base_rgb
    ar, ag, ab = accent_rgb

    if kind == "cloth":
        for y in range(0, 256, 4):
            c = (max(0, min(255, br + rng.randint(-12, 12))),
                 max(0, min(255, bg + rng.randint(-12, 12))),
                 max(0, min(255, bb + rng.randint(-12, 12))))
            dr.line([0, y, 255, y], fill=c, width=2)
        for x in range(0, 256, 16):
            dr.line([x, 0, x, 255], fill=accent_rgb, width=2)
        dr.rectangle([0, 210, 255, 232], fill=accent_rgb)
    elif kind == "stone":
        for _ in range(180):
            x, y = rng.randint(0, 255), rng.randint(0, 255)
            r = rng.randint(4, 18)
            d = rng.randint(-24, 20)
            c = (max(0, min(255, br + d)), max(0, min(255, bg + d)), max(0, min(255, bb + d)))
            dr.ellipse([x-r, y-r, x+r, y+r], fill=c)
        for _ in range(18):
            x0, y0 = rng.randint(0, 255), rng.randint(0, 255)
            dr.line([x0, y0, x0 + rng.randint(-45, 45), y0 + rng.randint(-45, 45)], fill=accent_rgb, width=2)
    elif kind == "scifi":
        for y in range(0, 256, 64):
            dr.line([0, y, 255, y], fill=(max(0, br-35), max(0, bg-35), max(0, bb-35)), width=3)
        for x in range(0, 256, 64):
            dr.line([x, 0, x, 255], fill=(max(0, br-35), max(0, bg-35), max(0, bb-35)), width=3)
        for x in (16, 144):
            for y in (16, 144):
                dr.rectangle([x, y, x+32, y+8], fill=accent_rgb)
    elif kind == "fur":
        for _ in range(420):
            x, y = rng.randint(0, 255), rng.randint(0, 255)
            d = rng.randint(-28, 28)
            c = (max(0, min(255, br + d)), max(0, min(255, bg + d)), max(0, min(255, bb + d)))
            dr.line([x, y, x + rng.randint(-4, 4), y + rng.randint(6, 16)], fill=c, width=2)
    elif kind == "wood":
        for y in range(0, 256, 6):
            d = int(16 * math.sin(y * 0.14)) + rng.randint(-8, 8)
            c = (max(0, min(255, br + d)), max(0, min(255, bg + d)), max(0, min(255, bb + d)))
            dr.line([0, y, 255, y], fill=c, width=4)
        for y in (0, 64, 128, 192):
            dr.line([0, y, 255, y], fill=accent_rgb, width=2)
    elif kind == "livery":
        dr.rectangle([0, 96, 255, 136], fill=accent_rgb)
        dr.rectangle([0, 140, 255, 152], fill=(245, 248, 252))
    else:  # cel
        for y in range(256):
            k = 0.85 if y > 170 else (1.0 if y > 80 else 1.1)
            c = (min(255, int(br * k)), min(255, int(bg * k)), min(255, int(bb * k)))
            dr.line([0, y, 255, y], fill=c)
        dr.rectangle([0, 224, 255, 240], fill=accent_rgb)

    bio = io.BytesIO()
    im.save(bio, "PNG", optimize=True)
    return bio.getvalue()


# ---------------------------------------------------------------------------
# UV-Enabled glTF 2.0 (.glb) Writer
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


class UVMesh:
    def __init__(self):
        self.pos, self.nrm, self.uv, self.idx = [], [], [], []

    def add_quad(self, p0, p1, p2, p3, uvs=((0, 0), (1, 0), (1, 1), (0, 1))):
        base = len(self.pos)
        n = _vnorm(_vcross(_vsub(p1, p0), _vsub(p2, p0)))
        for p, uv in zip((p0, p1, p2, p3), uvs):
            self.pos.append(p); self.nrm.append(n); self.uv.append(uv)
        self.idx.extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_box(self, cx, cy, cz, sx, sy, sz):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        x0, x1, y0, y1, z0, z1 = cx-hx, cx+hx, cy-hy, cy+hy, cz-hz, cz+hz
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0))
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))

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
                self.uv.append((s / segs, r / rings))
        stride = segs + 1
        for r in range(rings):
            for s in range(segs):
                a = base + r * stride + s
                b, c, d = a + 1, a + stride, a + stride + 1
                self.idx.extend([a, c, b, b, c, d])

    def add_cylinder(self, cx, cy, cz, r_bot, r_top, h, segs=12, axis="y"):
        def pt(x, y, z):
            if axis == "y": return (cx + x, cy + y, cz + z)
            if axis == "x": return (cx + y, cy + z, cz + x)
            return (cx + x, cy + z, cz + y)
        hy = h * 0.5
        for s in range(segs):
            a0, a1 = 2*math.pi*s/segs, 2*math.pi*(s+1)/segs
            c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            p0, p1 = pt(c0*r_bot, -hy, s0*r_bot), pt(c1*r_bot, -hy, s1*r_bot)
            p2, p3 = pt(c1*r_top, hy, s1*r_top), pt(c0*r_top, hy, s0*r_top)
            u0, u1 = s / segs, (s + 1) / segs
            self.add_quad(p0, p1, p2, p3, ((u0, 0), (u1, 0), (u1, 1), (u0, 1)))
            if r_top > 1e-4:
                b = len(self.pos); ctr = pt(0, hy, 0)
                n = _vnorm(_vcross(_vsub(p3, ctr), _vsub(p2, ctr)))
                for p in (ctr, p3, p2):
                    self.pos.append(p); self.nrm.append(n); self.uv.append((0.5, 0.5))
                self.idx.extend([b, b+1, b+2])
            if r_bot > 1e-4:
                b = len(self.pos); ctr = pt(0, -hy, 0)
                n = _vnorm(_vcross(_vsub(p0, ctr), _vsub(p1, ctr)))
                for p in (ctr, p0, p1):
                    self.pos.append(p); self.nrm.append(n); self.uv.append((0.5, 0.5))
                self.idx.extend([b, b+1, b+2])

    def tris(self): return len(self.idx) // 3


class UVGlbWriter:
    def __init__(self):
        self.images_bytes = []
        self.materials = []
        self.meshes = []
        self.nodes = []
        self.root_nodes = []
        self.animations = []

    def add_mat(self, name, rgba=(1, 1, 1, 1), rough=0.65, metal=0.0, emissive=None, tex_png: bytes = None):
        pbr = {"baseColorFactor": [float(x) for x in rgba], "roughnessFactor": float(rough), "metallicFactor": float(metal)}
        if tex_png is not None:
            ti = len(self.images_bytes)
            self.images_bytes.append(tex_png)
            pbr["baseColorTexture"] = {"index": ti}
            pbr["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
        m = {"name": name, "pbrMetallicRoughness": pbr, "doubleSided": True}
        if emissive:
            m["emissiveFactor"] = [float(x) for x in emissive]
        self.materials.append(m)
        return len(self.materials) - 1

    def add_node(self, name, prims=None, translation=None, rotation=None, scale=None, parent=None):
        node = {"name": name}
        if prims:
            node["mesh"] = len(self.meshes)
            self.meshes.append(prims)
        if translation is not None: node["translation"] = [float(x) for x in translation]
        if rotation is not None: node["rotation"] = [float(x) for x in rotation]
        if scale is not None: node["scale"] = [float(x) for x in scale]
        idx = len(self.nodes)
        self.nodes.append(node)
        if parent is None: self.root_nodes.append(idx)
        else: self.nodes[parent].setdefault("children", []).append(idx)
        return idx

    def add_anim(self, name, tracks):
        self.animations.append((name, tracks))

    def stats(self):
        tris = sum(mb.tris() for prims in self.meshes for mb, _ in prims)
        verts = sum(len(mb.pos) for prims in self.meshes for mb, _ in prims)
        surfs = sum(len(prims) for prims in self.meshes)
        mn, mx = [1e9, 1e9, 1e9], [-1e9, -1e9, -1e9]
        def walk(ni, off):
            n = self.nodes[ni]; t = n.get("translation", [0, 0, 0])
            o = (off[0]+t[0], off[1]+t[1], off[2]+t[2])
            if "mesh" in n:
                for mb, _ in self.meshes[n["mesh"]]:
                    for p in mb.pos:
                        for k in range(3):
                            v = p[k] + o[k]
                            if v < mn[k]: mn[k] = v
                            if v > mx[k]: mx[k] = v
            for c in n.get("children", []): walk(c, o)
        for r in self.root_nodes: walk(r, (0, 0, 0))
        return tris, verts, surfs, [round(mx[k] - mn[k], 3) for k in range(3)], mn[1], mx[1]

    def write(self, path):
        buf = bytearray(); views, accessors = [], []
        def push(raw, target=None):
            while len(buf) % 4 != 0: buf.append(0)
            off = len(buf); buf.extend(raw)
            v = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
            if target: v["target"] = target
            views.append(v); return len(views) - 1
        def push_v3(arr, target=34962, mm=False):
            vi = push(struct.pack("<" + "f"*(len(arr)*3), *[c for p in arr for c in p]), target)
            acc = {"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "VEC3"}
            if mm and arr:
                acc["min"] = [min(p[k] for p in arr) for k in range(3)]
                acc["max"] = [max(p[k] for p in arr) for k in range(3)]
            accessors.append(acc); return len(accessors) - 1
        def push_v2(arr):
            vi = push(struct.pack("<" + "f"*(len(arr)*2), *[c for p in arr for c in p]), 34962)
            accessors.append({"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "VEC2"})
            return len(accessors) - 1
        def push_v4(arr):
            vi = push(struct.pack("<" + "f"*(len(arr)*4), *[c for p in arr for c in p]))
            accessors.append({"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "VEC4"})
            return len(accessors) - 1
        def push_s(arr, mm=False):
            vi = push(struct.pack("<" + "f"*len(arr), *arr))
            acc = {"bufferView": vi, "componentType": 5126, "count": len(arr), "type": "SCALAR"}
            if mm and arr: acc["min"], acc["max"] = [min(arr)], [max(arr)]
            accessors.append(acc); return len(accessors) - 1
        def push_i(arr):
            vi = push(struct.pack("<" + "I"*len(arr), *arr), 34963)
            accessors.append({"bufferView": vi, "componentType": 5125, "count": len(arr), "type": "SCALAR"})
            return len(accessors) - 1

        gltf_images, gltf_textures = [], []
        for png in self.images_bytes:
            vi = push(png)
            img_i = len(gltf_images)
            gltf_images.append({"bufferView": vi, "mimeType": "image/png"})
            gltf_textures.append({"source": img_i})

        gltf_meshes = []
        for mi, prims in enumerate(self.meshes):
            gp = []
            for mb, mat_i in prims:
                gp.append({"attributes": {"POSITION": push_v3(mb.pos, 34962, True), "NORMAL": push_v3(mb.nrm, 34962, False), "TEXCOORD_0": push_v2(mb.uv)}, "indices": push_i(mb.idx), "material": mat_i})
            gltf_meshes.append({"name": f"Mesh_{mi}", "primitives": gp})

        gltf_anims = []
        for aname, tracks in self.animations:
            samps, chans = [], []
            for ni, tpath, times, vals in tracks:
                in_a = push_s(times, True)
                out_a = push_v4(vals) if tpath == "rotation" else push_v3(vals, None, False)
                si = len(samps)
                samps.append({"input": in_a, "interpolation": "LINEAR", "output": out_a})
                chans.append({"sampler": si, "target": {"node": ni, "path": tpath}})
            gltf_anims.append({"name": aname, "samplers": samps, "channels": chans})

        gltf = {
            "asset": {"version": "2.0", "generator": "Kawakib UV Factory 1.4"},
            "scene": 0, "scenes": [{"nodes": self.root_nodes}], "nodes": self.nodes,
            "meshes": gltf_meshes, "materials": self.materials,
            "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": accessors,
        }
        if gltf_images:
            gltf["images"] = gltf_images
            gltf["textures"] = gltf_textures
        if gltf_anims:
            gltf["animations"] = gltf_anims
        while len(buf) % 4 != 0: buf.append(0)
        gltf["buffers"][0]["byteLength"] = len(buf)
        jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        while len(jb) % 4 != 0: jb += b" "
        total = 12 + 8 + len(jb) + 8 + len(buf)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total))
            f.write(struct.pack("<II", len(jb), 0x4E4F534A)); f.write(jb)
            f.write(struct.pack("<II", len(buf), 0x004E4942)); f.write(buf)
        return os.path.getsize(path)


def render_thumb(path, bg, fg, shape="biped"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im = Image.new("RGB", (256, 256), bg)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 178, 256, 256], fill="#1a2232")
    dr.ellipse([54, 184, 202, 224], fill="#0d131d")
    if shape == "vehicle":
        dr.rounded_rectangle([38, 114, 218, 176], radius=14, fill=fg)
        dr.polygon([(74, 114), (96, 82), (168, 82), (192, 114)], fill="#7ec8e3")
        dr.ellipse([58, 156, 98, 196], fill="#181b20"); dr.ellipse([158, 156, 198, 196], fill="#181b20")
    elif shape == "place":
        dr.rectangle([34, 72, 222, 186], fill=fg)
        dr.rectangle([52, 92, 114, 146], fill="#7ec8e3"); dr.rectangle([136, 92, 202, 186], fill="#243044")
    elif shape == "boss":
        dr.ellipse([84, 38, 172, 112], fill=fg)
        dr.rounded_rectangle([60, 102, 196, 172], radius=22, fill=fg)
        dr.ellipse([104, 64, 120, 80], fill="#ff5555"); dr.ellipse([136, 64, 152, 80], fill="#ff5555")
    else:
        dr.ellipse([96, 46, 160, 106], fill=fg)
        dr.rounded_rectangle([76, 102, 180, 164], radius=18, fill=fg)
        dr.rounded_rectangle([88, 156, 118, 204], radius=8, fill=fg); dr.rounded_rectangle([138, 156, 168, 204], radius=8, fill=fg)
    im.save(path, "WEBP", quality=86)


def biped_anims(g, parts, h, shooter=False):
    root, torso, head, al, ar, ll, lr = (parts[k] for k in ("root", "torso", "head", "arm_l", "arm_r", "leg_l", "leg_r"))
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    rt = lambda ni, angs: (ni, "rotation", t4, [euler_to_quat(*a) for a in angs])
    g.add_anim("idle", [
        (torso, "translation", t4, [(0, h*0.52, 0), (0, h*0.535, 0), (0, h*0.52, 0), (0, h*0.51, 0), (0, h*0.52, 0)]),
        rt(head, [(0, 0, 0), (0.04, 0.08, 0), (0, 0, 0), (-0.03, -0.08, 0), (0, 0, 0)]),
    ])
    g.add_anim("walk", [
        rt(ll, [(0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0)]),
        rt(lr, [(-0.45, 0, 0), (0, 0, 0), (0.45, 0, 0), (0, 0, 0), (-0.45, 0, 0)]),
        rt(al, [(-0.35, 0, 0.08), (0, 0, 0.08), (0.35, 0, 0.08), (0, 0, 0.08), (-0.35, 0, 0.08)]),
        rt(ar, [(0.35, 0, -0.08), (0, 0, -0.08), (-0.35, 0, -0.08), (0, 0, -0.08), (0.35, 0, -0.08)]),
    ])
    tr = [0.0, 0.15, 0.3, 0.45, 0.6]
    rr = lambda ni, angs: (ni, "rotation", tr, [euler_to_quat(*a) for a in angs])
    g.add_anim("run", [
        rr(ll, [(0.8, 0, 0), (0, 0, 0), (-0.8, 0, 0), (0, 0, 0), (0.8, 0, 0)]),
        rr(lr, [(-0.8, 0, 0), (0, 0, 0), (0.8, 0, 0), (0, 0, 0), (-0.8, 0, 0)]),
        rr(al, [(-0.7, 0, 0.1), (0, 0, 0.1), (0.7, 0, 0.1), (0, 0, 0.1), (-0.7, 0, 0.1)]),
        rr(ar, [(0.7, 0, -0.1), (0, 0, -0.1), (-0.7, 0, -0.1), (0, 0, -0.1), (0.7, 0, -0.1)]),
    ])
    ta = [0.0, 0.18, 0.36, 0.65]
    g.add_anim("attack", [(ar, "rotation", ta, [euler_to_quat(*a) for a in [(0, 0, -0.1), (-1.8, 0, -0.2), (0.7, 0, -0.1), (0, 0, -0.1)]])])
    g.add_anim("hit", [(torso, "rotation", [0.0, 0.12, 0.35], [euler_to_quat(*a) for a in [(0, 0, 0), (-0.3, 0, 0.1), (0, 0, 0)]])])
    g.add_anim("death", [(root, "rotation", [0.0, 0.35, 0.7], [euler_to_quat(*a) for a in [(0, 0, 0), (-0.8, 0, 0), (-1.52, 0, 0)]])])
    clips = {
        "idle": {"seconds": 1.0, "loop": True, "speed": 0.0},
        "walk": {"seconds": 1.0, "loop": True, "speed": round(h * 0.82, 2)},
        "run": {"seconds": 0.6, "loop": True, "speed": round(h * 1.95, 2)},
        "attack": {"seconds": 0.65, "loop": False, "speed": 0.0},
        "hit": {"seconds": 0.35, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.7, "loop": False, "speed": 0.0},
    }
    if shooter:
        g.add_anim("pistol_aim", [(ar, "rotation", [0.0, 0.5], [euler_to_quat(-1.5, 0, 0), euler_to_quat(-1.5, 0, 0)])])
        g.add_anim("pistol_shoot", [(ar, "rotation", [0.0, 0.08, 0.25], [euler_to_quat(-1.5, 0, 0), euler_to_quat(-1.75, 0, 0), euler_to_quat(-1.5, 0, 0)])])
        clips["pistol_aim"] = {"seconds": 0.5, "loop": True, "speed": 0.0}
        clips["pistol_shoot"] = {"seconds": 0.25, "loop": False, "speed": 0.0}
    return clips


def write_bundle(kind, mid, name_ar, name_en, style, era, g: UVGlbWriter, clips, group="", verdict="صايبناه حنا بتيكستور UV وخفيف للعب",
                 paint_hex=None, flies=False, thumb_bg="#182334", thumb_fg="#e8b45a", shape="biped"):
    rel = f"{kind}/{mid}"
    folder = os.path.join(ML, rel)
    os.makedirs(folder, exist_ok=True)
    glb_bytes = g.write(os.path.join(folder, f"{mid}.glb"))
    tris, verts, surfs, size, low_y, high_y = g.stats()
    height = round(max(high_y - min(0.0, low_y), size[1], 0.2), 3)

    paint_res = ""
    if paint_hex:
        rgb = tuple(int(paint_hex.lstrip("#")[i:i+2], 16)/255.0 for i in (0, 2, 4))
        with open(os.path.join(folder, f"{mid}_paint.tres"), "w", encoding="utf-8") as f:
            f.write(f'[gd_resource type="ShaderMaterial" load_steps=2 format=3]\n\n[ext_resource type="Shader" path="res://model_library/shared/car_paint.gdshader" id="1"]\n\n[resource]\nshader = ExtResource("1")\nshader_parameter/paint = Color({rgb[0]:.3f}, {rgb[1]:.3f}, {rgb[2]:.3f}, 1)\nshader_parameter/dirt = 0.06\n')
        paint_res = f"res://model_library/{rel}/{mid}_paint.tres"

    pascal = "".join(w.capitalize() for w in mid.split("_"))
    tscn = f'[gd_scene format=3]\n\n[ext_resource type="PackedScene" path="res://model_library/{rel}/{mid}.glb" id="1"]\n'
    if paint_res:
        tscn += f'[ext_resource type="Material" path="{paint_res}" id="2"]\n'
    tscn += f'\n[node name="{pascal}" type="Node3D"]\nmetadata/model_id = "{mid}"\n\n[node name="Model" parent="." instance=ExtResource("1")]\n'
    if paint_res:
        tscn += '\n[node name="Body" parent="Model" index="0"]\nsurface_material_override/0 = ExtResource("2")\n'
    tscn += '\n[editable path="Model"]\n'
    with open(os.path.join(folder, f"{mid}.tscn"), "w", encoding="utf-8") as f:
        f.write(tscn)

    tex_vram = len(g.images_bytes) * 262144
    mesh_vram = int(tris * 48 + verts * 32)
    mj = {
        "id": mid, "name_ar": name_ar, "name_en": name_en, "kind": kind, "style": style, "era": era,
        "origin": "made", "author": "Kawakib", "source": "Kawakib UV procedural", "source_page": "",
        "mirror": "", "source_file": "", "downloaded": DATE, "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True, "redistribute": True, "credit_required": False, "credit_text": "Kawakib (CC0, not required)",
        "moves_from": ["صايبناهم حنا"], "height": height, "flies": flies, "clips": clips,
        "face_shapes": [], "scene": f"{mid}.tscn", "verdict": verdict, "group": group,
        "size": [round(x, 2) for x in size], "hair": False,
        "versions": [{"v": 1.0, "label": "ديالنا", "date": DATE, "file": f"{mid}.glb", "bytes": glb_bytes,
                      "changes": ["موديل جديد بتيكستور UV مدمج فـ GLB"], "clips": sorted(clips.keys()),
                      "tris": tris, "verts": verts, "bones": 0, "surfaces": surfs,
                      "vram": {"textures": tex_vram, "meshes": mesh_vram, "total": tex_vram + mesh_vram, "texture_count": len(g.images_bytes), "lods": 1}}],
    }
    if paint_hex: mj["paint"] = paint_hex
    with open(os.path.join(folder, "model.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)
    render_thumb(os.path.join(THUMBS, f"{mid}.webp"), thumb_bg, thumb_fg, shape)
    return rel


def build_humanoid(kind, mid, name_ar, name_en, style, era, h, robe_rgb, acc_rgb, tex_kind="cloth",
                   skin_rgb=(205, 165, 130), hat="turban", group="old times", shooter=False, visor=False, cape=False):
    g = UVGlbWriter()
    m_main = g.add_mat("Main", rough=0.72, tex_png=make_tex_png(tex_kind, robe_rgb, acc_rgb, hash(mid) & 0xffff))
    m_skin = g.add_mat("Skin", (skin_rgb[0]/255, skin_rgb[1]/255, skin_rgb[2]/255, 1), 0.7)
    m_acc = g.add_mat("Accent", (acc_rgb[0]/255, acc_rgb[1]/255, acc_rgb[2]/255, 1), 0.4, 0.2,
                      (acc_rgb[0]/255*0.8, acc_rgb[1]/255*0.8, acc_rgb[2]/255*0.8) if visor else None)
    root = g.add_node("Root")
    s = h / 1.80
    mt = UVMesh(); mt.add_box(0, 0.22*s, 0, 0.46*s, 0.62*s, 0.28*s)
    prims_t = [(mt, m_main)]
    if cape:
        mc = UVMesh(); mc.add_box(0, 0.14*s, -0.20*s, 0.56*s, 0.88*s, 0.05*s)
        prims_t.append((mc, m_acc))
    torso = g.add_node("Torso", prims_t, (0, 0.94*s, 0), parent=root)

    mh = UVMesh(); mh.add_sphere(0, 0.18*s, 0, 0.16*s, 0.19*s, 0.17*s)
    prims_h = [(mh, m_skin if not visor else m_main)]
    if hat == "turban":
        mhat = UVMesh(); mhat.add_cylinder(0, 0.30*s, 0, 0.19*s, 0.17*s, 0.14*s)
        prims_h.append((mhat, m_acc))
    elif hat == "helm":
        mhat = UVMesh(); mhat.add_sphere(0, 0.24*s, 0, 0.19*s, 0.17*s, 0.20*s)
        prims_h.append((mhat, m_acc))
    if visor:
        mv = UVMesh(); mv.add_box(0, 0.20*s, 0.16*s, 0.22*s, 0.09*s, 0.06*s)
        prims_h.append((mv, m_acc))
    head = g.add_node("Head", prims_h, (0, 0.54*s, 0), parent=torso)

    mal = UVMesh(); mal.add_cylinder(0, -0.30*s, 0, 0.075*s, 0.09*s, 0.60*s)
    arm_l = g.add_node("ArmL", [(mal, m_main)], (-0.31*s, 0.44*s, 0), parent=torso)
    mar = UVMesh(); mar.add_cylinder(0, -0.30*s, 0, 0.075*s, 0.09*s, 0.60*s)
    arm_r = g.add_node("ArmR", [(mar, m_main)], (0.31*s, 0.44*s, 0), parent=torso)
    mll = UVMesh(); mll.add_cylinder(0, -0.42*s, 0, 0.09*s, 0.11*s, 0.84*s)
    leg_l = g.add_node("LegL", [(mll, m_main)], (-0.13*s, 0.86*s, 0), parent=root)
    mlr = UVMesh(); mlr.add_cylinder(0, -0.42*s, 0, 0.09*s, 0.11*s, 0.84*s)
    leg_r = g.add_node("LegR", [(mlr, m_main)], (0.13*s, 0.86*s, 0), parent=root)

    clips = biped_anims(g, dict(root=root, torso=torso, head=head, arm_l=arm_l, arm_r=arm_r, leg_l=leg_l, leg_r=leg_r), h, shooter=shooter)
    fg = "#%02x%02x%02x" % robe_rgb
    return write_bundle(kind, mid, name_ar, name_en, style, era, g, clips, group=group, thumb_fg=fg, shape="boss" if kind == "creatures" else "biped")


def build_giant_spider():
    g = UVGlbWriter()
    m_ch = g.add_mat("Chitin", rough=0.45, tex_png=make_tex_png("fur", (38, 32, 42), (72, 24, 30), 77))
    m_eye = g.add_mat("Eyes", (1, 0.12, 0.12, 1), 0.15, 0.0, (0.95, 0.1, 0.1))
    root = g.add_node("Root")
    mb = UVMesh(); mb.add_sphere(0, 0.72, -0.55, 0.68, 0.56, 0.85); mb.add_sphere(0, 0.68, 0.45, 0.42, 0.34, 0.46)
    me = UVMesh()
    for ex in (-0.16, -0.06, 0.06, 0.16):
        me.add_sphere(ex, 0.74, 0.88, 0.045, 0.045, 0.04)
    body = g.add_node("Body", [(mb, m_ch), (me, m_eye)], (0, 0, 0), parent=root)
    legs = []
    for side in (-1, 1):
        for i, z in enumerate((0.45, 0.15, -0.15, -0.45)):
            ml = UVMesh(); ml.add_cylinder(side*0.48, 0.15, 0, 0.05, 0.06, 0.92, axis="x"); ml.add_cylinder(side*0.92, -0.32, 0, 0.035, 0.05, 0.86)
            legs.append(g.add_node(f"Leg_{side}_{i}", [(ml, m_ch)], (side*0.36, 0.68, z), parent=body))
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [(body, "translation", t4, [(0, 0, 0), (0, 0.06, 0), (0, 0, 0), (0, -0.04, 0), (0, 0, 0)])])
    walk_tr = [(l, "rotation", t4, [euler_to_quat(0, (0.28 if idx%2==0 else -0.28)*a, 0) for a in (1, 0, -1, 0, 1)]) for idx, l in enumerate(legs)]
    g.add_anim("walk", walk_tr)
    g.add_anim("run", [(l, "rotation", [0, 0.12, 0.25, 0.37, 0.5], [euler_to_quat(0, (0.45 if idx%2==0 else -0.45)*a, 0) for a in (1, 0, -1, 0, 1)]) for idx, l in enumerate(legs)])
    g.add_anim("attack", [(body, "rotation", [0, 0.2, 0.5], [euler_to_quat(x, 0, 0) for x in (0, -0.45, 0)])])
    g.add_anim("hit", [(body, "translation", [0, 0.15, 0.35], [(0, 0, 0), (0, 0.15, -0.18), (0, 0, 0)])])
    g.add_anim("death", [(body, "rotation", [0, 0.6], [euler_to_quat(0, 0, 0), euler_to_quat(0, 0, 3.1)])])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "walk": {"seconds": 1.0, "loop": True, "speed": 1.8},
             "run": {"seconds": 0.5, "loop": True, "speed": 3.8}, "attack": {"seconds": 0.5, "loop": False, "speed": 0.0},
             "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.6, "loop": False, "speed": 0.0}}
    return write_bundle("creatures", "giant_spider", "عنكبوت عملاق", "Giant spider boss", "realistic", "past", g, clips,
                        group="boss", thumb_bg="#18121e", thumb_fg="#4a3854", shape="boss")


def build_mimic_chest():
    g = UVGlbWriter()
    m_wood = g.add_mat("Wood", rough=0.72, tex_png=make_tex_png("wood", (128, 78, 38), (220, 176, 62), 91))
    m_fang = g.add_mat("Fangs", (0.96, 0.94, 0.88, 1), 0.3)
    m_tongue = g.add_mat("Tongue", (0.86, 0.18, 0.28, 1), 0.35)
    root = g.add_node("Root")
    mb = UVMesh(); mb.add_box(0, 0.28, 0, 0.92, 0.50, 0.58)
    mt = UVMesh(); mt.add_box(0, 0.42, 0.36, 0.28, 0.08, 0.48)
    base = g.add_node("Base", [(mb, m_wood), (mt, m_tongue)], (0, 0, 0), parent=root)
    ml = UVMesh(); ml.add_box(0, 0.14, 0.28, 0.92, 0.26, 0.58)
    mf = UVMesh()
    for fx in (-0.32, -0.16, 0.0, 0.16, 0.32):
        mf.add_cylinder(fx, -0.04, 0.54, 0.01, 0.04, 0.14)
    lid = g.add_node("Lid", [(ml, m_wood), (mf, m_fang)], (0, 0.53, -0.28), parent=base)
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [(lid, "rotation", t4, [euler_to_quat(x, 0, 0) for x in (-0.1, -0.35, -0.1, -0.25, -0.1)])])
    g.add_anim("walk", [(base, "translation", t4, [(0, 0, 0), (0, 0.22, 0), (0, 0, 0), (0, 0.22, 0), (0, 0, 0)]),
                        (lid, "rotation", t4, [euler_to_quat(x, 0, 0) for x in (-0.2, -0.8, -0.2, -0.8, -0.2)])])
    g.add_anim("run", [(base, "translation", [0, 0.2, 0.4], [(0, 0, 0), (0, 0.34, 0), (0, 0, 0)])])
    g.add_anim("attack", [(lid, "rotation", [0, 0.18, 0.36, 0.55], [euler_to_quat(x, 0, 0) for x in (-0.2, -1.25, 0.05, -0.2)])])
    g.add_anim("hit", [(base, "rotation", [0, 0.15, 0.35], [euler_to_quat(x, 0, 0) for x in (0, -0.35, 0)])])
    g.add_anim("death", [(lid, "rotation", [0, 0.5], [euler_to_quat(-0.2, 0, 0), euler_to_quat(-1.8, 0, 0)])])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "walk": {"seconds": 1.0, "loop": True, "speed": 1.4},
             "run": {"seconds": 0.4, "loop": True, "speed": 2.8}, "attack": {"seconds": 0.55, "loop": False, "speed": 0.0},
             "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.5, "loop": False, "speed": 0.0}}
    return write_bundle("creatures", "mimic_chest", "صندوق مفترس", "Mimic chest monster", "cartoon", "past", g, clips,
                        group="fantasy", thumb_bg="#241a12", thumb_fg="#c89236", shape="boss")


def build_real_machines():
    out = []
    # Tactical security drone
    g = UVGlbWriter()
    m_hull = g.add_mat("Hull", rough=0.35, metal=0.6, tex_png=make_tex_png("scifi", (52, 60, 74), (0, 210, 240), 101))
    m_eye = g.add_mat("Eye", (1.0, 0.22, 0.18, 1), 0.15, 0.0, (1.0, 0.18, 0.15))
    root = g.add_node("Root")
    mh = UVMesh(); mh.add_sphere(0, 1.05, 0, 0.38, 0.22, 0.44)
    for sx in (-0.42, 0.42):
        for sz in (-0.36, 0.36):
            mh.add_cylinder(sx, 1.12, sz, 0.16, 0.16, 0.08)
    me = UVMesh(); me.add_sphere(0, 1.02, 0.42, 0.10, 0.08, 0.06)
    body = g.add_node("Hull", [(mh, m_hull), (me, m_eye)], (0, 0, 0), parent=root)
    t4 = [0.0, 0.25, 0.5, 0.75, 1.0]
    g.add_anim("idle", [(body, "translation", t4, [(0, 0, 0), (0, 0.09, 0), (0, 0, 0), (0, -0.07, 0), (0, 0, 0)])])
    g.add_anim("fly", [(body, "rotation", t4, [euler_to_quat(0.16, 0, z) for z in (0, 0.08, 0, -0.08, 0)])])
    g.add_anim("attack", [(body, "translation", [0, 0.12, 0.35], [(0, 0, 0), (0, 0, -0.18), (0, 0, 0)])])
    g.add_anim("hit", [(body, "rotation", [0, 0.15, 0.35], [euler_to_quat(*a) for a in [(0, 0, 0), (-0.3, 0, 0.25), (0, 0, 0)]])])
    g.add_anim("death", [(body, "translation", [0, 0.6], [(0, 0, 0), (0, -0.88, 0)])])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "fly": {"seconds": 1.0, "loop": True, "speed": 4.2},
             "attack": {"seconds": 0.35, "loop": False, "speed": 0.0}, "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.6, "loop": False, "speed": 0.0}}
    out.append(write_bundle("machines", "real_drone", "درون أمني واقعي", "Realistic security drone", "realistic", "future", g, clips,
                            group="space", flies=True, thumb_bg="#101824", thumb_fg="#44c8e8", shape="boss"))

    # Automated defense turret
    g = UVGlbWriter()
    m_hull = g.add_mat("Armor", rough=0.4, metal=0.55, tex_png=make_tex_png("scifi", (64, 72, 84), (240, 156, 40), 102))
    m_glow = g.add_mat("Laser", (1, 0.25, 0.2, 1), 0.2, 0.0, (0.95, 0.2, 0.15))
    root = g.add_node("Root")
    mb = UVMesh(); mb.add_cylinder(0, 0.45, 0, 0.58, 0.38, 0.90)
    g.add_node("Base", [(mb, m_hull)], (0, 0, 0), parent=root)
    mh = UVMesh(); mh.add_box(0, 0.22, 0, 0.68, 0.44, 0.82); mh.add_cylinder(-0.18, 0.22, 0.72, 0.055, 0.055, 0.88, axis="z"); mh.add_cylinder(0.18, 0.22, 0.72, 0.055, 0.055, 0.88, axis="z")
    mg = UVMesh(); mg.add_box(0, 0.34, 0.42, 0.22, 0.08, 0.06)
    head = g.add_node("TurretHead", [(mh, m_hull), (mg, m_glow)], (0, 0.92, 0), parent=root)
    g.add_anim("idle", [(head, "rotation", t4, [euler_to_quat(0, y, 0) for y in (0, 0.6, 0, -0.6, 0)])])
    g.add_anim("attack", [(head, "translation", [0, 0.08, 0.25], [(0, 0.92, 0), (0, 0.92, -0.14), (0, 0.92, 0)])])
    g.add_anim("hit", [(head, "rotation", [0, 0.15, 0.35], [euler_to_quat(x, 0, 0) for x in (0, -0.25, 0)])])
    g.add_anim("death", [(head, "rotation", [0, 0.5], [euler_to_quat(0, 0, 0), euler_to_quat(0.75, 0, 0.35)])])
    clips_t = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "attack": {"seconds": 0.25, "loop": False, "speed": 0.0},
               "hit": {"seconds": 0.35, "loop": False, "speed": 0.0}, "death": {"seconds": 0.5, "loop": False, "speed": 0.0}}
    out.append(write_bundle("machines", "real_turret", "مدفع آلي مستقبلي", "Automated sci-fi turret", "realistic", "future", g, clips_t,
                            group="space", thumb_bg="#101824", thumb_fg="#f09c28", shape="boss"))
    return out


def build_watercraft_and_air():
    out = []
    # 1. Speedboat
    g = UVGlbWriter()
    m_p = g.add_mat("Paint", rough=0.25, metal=0.15, tex_png=make_tex_png("livery", (240, 244, 248), (24, 118, 210), 201))
    m_g = g.add_mat("Glass", (0.2, 0.36, 0.52, 1), 0.1, 0.3)
    m_d = g.add_mat("Deck", (0.18, 0.20, 0.24, 1), 0.7)
    mb = UVMesh(); mb.add_box(0, 0.42, -0.2, 2.0, 0.78, 4.4); mb.add_cylinder(0, 0.42, 2.45, 0.95, 0.12, 1.35, axis="z")
    mg = UVMesh(); mg.add_box(0, 1.02, 0.65, 1.72, 0.46, 0.95)
    md = UVMesh(); md.add_box(0, 0.55, -2.55, 0.42, 0.72, 0.38); md.add_box(0, 0.85, -0.6, 1.65, 0.12, 2.2)
    g.add_node("Body", [(mb, m_p), (mg, m_g), (md, m_d)])
    out.append(write_bundle("vehicles", "speedboat", "قارب سريع", "Speedboat", "realistic", "present", g, {},
                            group="vehicles", paint_hex="#f0f4f8", thumb_bg="#0c3456", thumb_fg="#1876d2", shape="vehicle"))

    # 2. Fishing Boat (Moroccan blue/wood coastal flouka)
    g = UVGlbWriter()
    m_w = g.add_mat("Hull", rough=0.6, tex_png=make_tex_png("wood", (32, 98, 168), (235, 240, 246), 202))
    m_c = g.add_mat("Cabin", (0.94, 0.94, 0.90, 1), 0.55)
    mb = UVMesh(); mb.add_box(0, 0.52, -0.1, 2.4, 0.98, 5.6); mb.add_cylinder(0, 0.52, 3.25, 1.15, 0.14, 1.5, axis="z")
    mc = UVMesh(); mc.add_box(0, 1.55, -0.7, 1.6, 1.18, 1.8)
    g.add_node("Body", [(mb, m_w), (mc, m_c)])
    out.append(write_bundle("vehicles", "fishing_boat", "فلوكة ديال الصيد", "Coastal fishing boat", "realistic", "present", g, {},
                            group="vehicles", paint_hex="#2062a8", thumb_bg="#0c3456", thumb_fg="#2b7dd6", shape="vehicle"))

    # 3. Prop Plane (with spinning propeller)
    g = UVGlbWriter()
    m_p = g.add_mat("Body", rough=0.35, metal=0.2, tex_png=make_tex_png("livery", (236, 238, 242), (210, 48, 38), 203))
    m_d = g.add_mat("Dark", (0.16, 0.18, 0.22, 1), 0.5, 0.3)
    m_g = g.add_mat("Glass", (0.24, 0.44, 0.62, 1), 0.1, 0.3)
    root = g.add_node("Root")
    mb = UVMesh(); mb.add_cylinder(0, 1.25, 0.1, 0.42, 0.52, 5.8, axis="z"); mb.add_box(0, 1.65, 0.4, 8.2, 0.14, 1.25)
    mb.add_box(0, 1.55, -2.55, 2.6, 0.10, 0.65); mb.add_box(0, 1.98, -2.6, 0.12, 1.05, 0.72)
    mg = UVMesh(); mg.add_box(0, 1.48, 0.85, 0.98, 0.45, 1.4)
    md = UVMesh(); md.add_cylinder(-0.85, 0.32, 0.8, 0.28, 0.28, 0.16, axis="x"); md.add_cylinder(0.85, 0.32, 0.8, 0.28, 0.28, 0.16, axis="x")
    g.add_node("Body", [(mb, m_p), (mg, m_g), (md, m_d)], (0, 0, 0), parent=root)
    mp = UVMesh(); mp.add_box(0, 0, 0, 1.75, 0.12, 0.05); mp.add_cylinder(0, 0, 0.08, 0.14, 0.05, 0.24, axis="z")
    prop = g.add_node("Propeller", [(mp, m_d)], (0, 1.25, 3.05), parent=root)
    t4 = [0.0, 0.1, 0.2, 0.3, 0.4]
    g.add_anim("idle", [(prop, "rotation", [0, 0.25, 0.5, 0.75, 1.0], [euler_to_quat(0, 0, a) for a in (0, 1.57, 3.14, 4.71, 6.28)])])
    g.add_anim("fly", [(prop, "rotation", t4, [euler_to_quat(0, 0, a) for a in (0, 1.57, 3.14, 4.71, 6.28)])])
    clips = {"idle": {"seconds": 1.0, "loop": True, "speed": 0.0}, "fly": {"seconds": 0.4, "loop": True, "speed": 18.0}}
    out.append(write_bundle("vehicles", "prop_plane", "طيارة صغيرة", "Light propeller plane", "realistic", "present", g, clips,
                            group="vehicles", paint_hex="#eceef2", flies=True, thumb_bg="#182a40", thumb_fg="#d23026", shape="vehicle"))

    # 4. Metro Train Carriage (sized for place_metro)
    g = UVGlbWriter()
    m_p = g.add_mat("Train", rough=0.35, metal=0.25, tex_png=make_tex_png("livery", (228, 234, 242), (26, 134, 108), 204))
    m_g = g.add_mat("Win", (0.18, 0.28, 0.38, 1), 0.12, 0.3)
    m_d = g.add_mat("Bogie", (0.15, 0.16, 0.19, 1), 0.75)
    mb = UVMesh(); mb.add_box(0, 1.85, 0, 2.75, 2.75, 12.0)
    mg = UVMesh(); mg.add_box(0, 2.15, 0, 2.80, 1.05, 10.6); mg.add_box(0, 2.15, 6.02, 2.20, 1.10, 0.08)
    md = UVMesh(); md.add_box(0, 0.32, -3.6, 2.4, 0.56, 2.4); md.add_box(0, 0.32, 3.6, 2.4, 0.56, 2.4)
    g.add_node("Body", [(mb, m_p), (mg, m_g), (md, m_d)])
    out.append(write_bundle("vehicles", "metro_train", "عربة المترو", "Modern metro train car", "realistic", "present", g, {},
                            group="vehicles", paint_hex="#e4eaf2", thumb_bg="#14202c", thumb_fg="#1a866c", shape="vehicle"))
    return out


def build_place(mid, name_ar, name_en, style, era, around, floor_col, wall_col, accent_col, W, D, H,
                props_boxes, enemy_spots, item_spots, games_ar, under_planet):
    rel = f"places/{mid}"
    folder = os.path.join(ML, rel)
    os.makedirs(folder, exist_ok=True)

    def cstr(h):
        r, g_, b = (int(h.lstrip("#")[i:i+2], 16)/255.0 for i in (0, 2, 4))
        return f"Color({r:.3f}, {g_:.3f}, {b:.3f}, 1)"

    pascal = "".join(w.capitalize() for w in mid.split("_"))
    sub_res = [
        f'[sub_resource type="StandardMaterial3D" id="mf"]\nalbedo_color = {cstr(floor_col)}\nroughness = 0.85',
        f'[sub_resource type="StandardMaterial3D" id="mw"]\nalbedo_color = {cstr(wall_col)}\nroughness = 0.72',
        f'[sub_resource type="StandardMaterial3D" id="ma"]\nalbedo_color = {cstr(accent_col)}\nroughness = 0.4\nemission_enabled = true\nemission = {cstr(accent_col)}\nemission_energy_multiplier = 0.6',
        f'[sub_resource type="BoxMesh" id="bm_floor"]\nsize = Vector3({W:.1f}, 0.2, {D:.1f})',
        f'[sub_resource type="BoxShape3D" id="bs_floor"]\nsize = Vector3({W:.1f}, 0.2, {D:.1f})',
        f'[sub_resource type="BoxMesh" id="bm_wall_z"]\nsize = Vector3({W:.1f}, {H:.1f}, 0.35)',
        f'[sub_resource type="BoxShape3D" id="bs_wall_z"]\nsize = Vector3({W:.1f}, {H:.1f}, 0.35)',
        f'[sub_resource type="BoxMesh" id="bm_wall_x"]\nsize = Vector3(0.35, {H:.1f}, {D:.1f})',
        f'[sub_resource type="BoxShape3D" id="bs_wall_x"]\nsize = Vector3(0.35, {H:.1f}, {D:.1f})',
    ]
    nodes = [
        f'[node name="{pascal}" type="Node3D"]\nscript = ExtResource("1")\nmetadata/model_id = "{mid}"\nmetadata/low = 0.0',
        f'[node name="Floor" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, 0, -0.1, 0)',
        '[node name="M" type="MeshInstance3D" parent="Floor"]\nmesh = SubResource("bm_floor")\nsurface_material_override/0 = SubResource("mf")',
        '[node name="C" type="CollisionShape3D" parent="Floor"]\nshape = SubResource("bs_floor")',
        # 4 outer walls
        f'[node name="WallN" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {H*0.5:.2f}, {-D*0.5:.2f})',
        '[node name="M" type="MeshInstance3D" parent="WallN"]\nmesh = SubResource("bm_wall_z")\nsurface_material_override/0 = SubResource("mw")',
        '[node name="C" type="CollisionShape3D" parent="WallN"]\nshape = SubResource("bs_wall_z")',
        f'[node name="WallS" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {H*0.5:.2f}, {D*0.5:.2f})',
        '[node name="M" type="MeshInstance3D" parent="WallS"]\nmesh = SubResource("bm_wall_z")\nsurface_material_override/0 = SubResource("mw")',
        '[node name="C" type="CollisionShape3D" parent="WallS"]\nshape = SubResource("bs_wall_z")',
        f'[node name="WallW" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, {-W*0.5:.2f}, {H*0.5:.2f}, 0)',
        '[node name="M" type="MeshInstance3D" parent="WallW"]\nmesh = SubResource("bm_wall_x")\nsurface_material_override/0 = SubResource("mw")',
        '[node name="C" type="CollisionShape3D" parent="WallW"]\nshape = SubResource("bs_wall_x")',
        f'[node name="WallE" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, {W*0.5:.2f}, {H*0.5:.2f}, 0)',
        '[node name="M" type="MeshInstance3D" parent="WallE"]\nmesh = SubResource("bm_wall_x")\nsurface_material_override/0 = SubResource("mw")',
        '[node name="C" type="CollisionShape3D" parent="WallE"]\nshape = SubResource("bs_wall_x")',
        # Toggleable Roof
        f'[node name="Roof" type="Node3D" parent="."]',
        f'[node name="Ceiling" type="MeshInstance3D" parent="Roof"]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {H:.2f}, 0)\nmesh = SubResource("bm_floor")\nsurface_material_override/0 = SubResource("mw")',
    ]
    for i, (px, py, pz, sx, sy, sz, mat_id) in enumerate(props_boxes):
        sub_res.append(f'[sub_resource type="BoxMesh" id="pm_{i}"]\nsize = Vector3({sx:.2f}, {sy:.2f}, {sz:.2f})')
        sub_res.append(f'[sub_resource type="BoxShape3D" id="ps_{i}"]\nsize = Vector3({sx:.2f}, {sy:.2f}, {sz:.2f})')
        nodes.append(f'[node name="Prop_{i}" type="StaticBody3D" parent="."]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, {px:.2f}, {py:.2f}, {pz:.2f})')
        nodes.append(f'[node name="M" type="MeshInstance3D" parent="Prop_{i}"]\nmesh = SubResource("pm_{i}")\nsurface_material_override/0 = SubResource("{mat_id}")')
        nodes.append(f'[node name="C" type="CollisionShape3D" parent="Prop_{i}"]\nshape = SubResource("ps_{i}")')

    nodes.append('[node name="Spots" type="Node3D" parent="."]')
    nodes.append(f'[node name="start_0" type="Marker3D" parent="Spots"]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, 0, 0.05, {D*0.36:.2f})')
    for i, (ex, ez) in enumerate(enemy_spots):
        nodes.append(f'[node name="enemy_{i}" type="Marker3D" parent="Spots"]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, {ex:.2f}, 0.05, {ez:.2f})')
    for i, (ix, iz) in enumerate(item_spots):
        nodes.append(f'[node name="item_{i}" type="Marker3D" parent="Spots"]\ntransform = Transform3D(1,0,0,0,1,0,0,0,1, {ix:.2f}, 0.05, {iz:.2f})')

    tscn = '[gd_scene format=3]\n\n[ext_resource type="Script" path="res://model_library/shared/place.gd" id="1"]\n\n' + "\n\n".join(sub_res) + "\n\n" + "\n\n".join(nodes) + "\n"
    with open(os.path.join(folder, f"{mid}.tscn"), "w", encoding="utf-8") as f:
        f.write(tscn)

    # Card & thumb
    card = Image.new("RGB", (640, 360), around)
    dr = ImageDraw.Draw(card)
    dr.rectangle([60, 50, 580, 310], fill=wall_col)
    dr.rectangle([90, 90, 550, 270], fill=floor_col)
    for px, _, pz, sx, _, sz, _ in props_boxes[:8]:
        cx = int(320 + px * (200 / max(W * 0.5, 1)))
        cy = int(180 + pz * (80 / max(D * 0.5, 1)))
        dr.rectangle([cx - 18, cy - 12, cx + 18, cy + 12], fill=accent_col)
    card.save(os.path.join(folder, "card.jpg"), "JPEG", quality=88)
    render_thumb(os.path.join(THUMBS, f"{mid}.webp"), around, accent_col, "place")

    tris = (6 + len(props_boxes)) * 12
    mj = {
        "id": mid, "name_ar": name_ar, "name_en": name_en, "kind": "places", "style": style, "era": era,
        "origin": "made", "author": "Kawakib", "source": "Kawakib procedural", "source_page": "",
        "mirror": "", "source_file": "", "downloaded": DATE, "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True, "redistribute": True, "credit_required": False, "credit_text": "Kawakib (CC0, not required)",
        "moves_from": [], "height": H, "flies": False, "clips": {}, "face_shapes": [],
        "scene": f"{mid}.tscn", "verdict": "مكان واجد للعب بـ start/enemy/item وسقف كيتحيد للـ Top-Down",
        "group": "places", "things": len(props_boxes) + 6, "around": around, "low": 0.0, "under": under_planet,
        "games": games_ar,
        "versions": [{"v": 1.0, "label": "ديالنا", "date": DATE, "file": f"{mid}.tscn", "bytes": len(tscn),
                      "changes": ["مكان جديد واجد للعب والتجربة"], "clips": [], "tris": tris, "verts": tris * 2,
                      "bones": 0, "surfaces": 3, "vram": {"textures": 0, "meshes": tris * 48, "total": tris * 48, "texture_count": 0, "lods": 0}}],
    }
    with open(os.path.join(folder, "model.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)
    return rel


def build_anime_props_kit():
    kit_dir = os.path.join(ML, "kits", "anime_props")
    pieces_dir = os.path.join(kit_dir, "pieces")
    os.makedirs(pieces_dir, exist_ok=True)
    specs = [
        ("vending_machine", (1.05, 1.85, 0.72), "#e64a45", "#eef6ff"),
        ("ramen_counter", (3.20, 1.05, 0.85), "#9e6838", "#e8c488"),
        ("cafe_table", (1.10, 0.76, 0.80), "#8a5630", "#d4b082"),
        ("cafe_stool", (0.42, 0.62, 0.42), "#383c48", "#c85242"),
        ("paper_lantern", (0.38, 0.56, 0.38), "#f55a3b", "#ffe9a8"),
        ("city_bicycle", (0.58, 1.05, 1.72), "#4aa3df", "#242a34"),
        ("street_sign", (0.65, 2.35, 0.14), "#2b6eb8", "#ffffff"),
        ("postbox", (0.52, 1.28, 0.48), "#d93228", "#22262e"),
        ("bench_station", (1.85, 0.82, 0.56), "#386898", "#d2d8e0"),
        ("ticket_gate", (0.42, 1.05, 1.45), "#c8d0da", "#35c678"),
    ]
    pieces_meta = []
    for pid, (sx, sy, sz), c1, c2 in specs:
        cstr = lambda h: "Color(%.3f, %.3f, %.3f, 1)" % tuple(int(h.lstrip("#")[i:i+2], 16)/255.0 for i in (0, 2, 4))
        pascal = "".join(w.capitalize() for w in pid.split("_"))
        scn = f"""[gd_scene format=3]

[sub_resource type="StandardMaterial3D" id="m1"]
albedo_color = {cstr(c1)}
roughness = 0.65

[sub_resource type="StandardMaterial3D" id="m2"]
albedo_color = {cstr(c2)}
roughness = 0.35

[sub_resource type="BoxMesh" id="b1"]
size = Vector3({sx:.2f}, {sy*0.72:.2f}, {sz:.2f})

[sub_resource type="BoxMesh" id="b2"]
size = Vector3({sx*0.86:.2f}, {sy*0.28:.2f}, {sz*0.90:.2f})

[sub_resource type="BoxShape3D" id="c1"]
size = Vector3({sx:.2f}, {sy:.2f}, {sz:.2f})

[node name="{pascal}" type="StaticBody3D"]

[node name="Main" type="MeshInstance3D" parent="."]
transform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {sy*0.36:.3f}, 0)
mesh = SubResource("b1")
surface_material_override/0 = SubResource("m1")

[node name="Accent" type="MeshInstance3D" parent="."]
transform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {sy*0.86:.3f}, 0)
mesh = SubResource("b2")
surface_material_override/0 = SubResource("m2")

[node name="Col" type="CollisionShape3D" parent="."]
transform = Transform3D(1,0,0,0,1,0,0,0,1, 0, {sy*0.5:.3f}, 0)
shape = SubResource("c1")
"""
        with open(os.path.join(pieces_dir, f"{pid}.scn"), "w", encoding="utf-8") as f:
            f.write(scn)
        pieces_meta.append({"id": pid, "size": [sx, sy, sz], "low": 0.0, "at": [0.0, 0.0]})

    card = Image.new("RGB", (640, 360), "#241d34")
    dr = ImageDraw.Draw(card)
    for i, (_, _, c1, c2) in enumerate(specs[:8]):
        x0, y0 = 28 + (i % 4) * 150, 28 + (i // 4) * 158
        dr.rounded_rectangle([x0, y0, x0+132, y0+136], radius=12, fill="#302744")
        dr.rounded_rectangle([x0+28, y0+48, x0+104, y0+112], radius=8, fill=c1)
        dr.rounded_rectangle([x0+36, y0+26, x0+96, y0+54], radius=6, fill=c2)
    card.save(os.path.join(kit_dir, "card.jpg"), "JPEG", quality=88)
    render_thumb(os.path.join(THUMBS, "anime_props.webp"), "#241d34", "#f55a3b", "place")

    with open(os.path.join(kit_dir, "kit.json"), "w", encoding="utf-8") as f:
        json.dump({"folder": "anime_props", "materials": 2, "pieces": pieces_meta, "tris": len(specs) * 24}, f, indent=1)
    mj = {
        "id": "anime_props", "name_ar": "قطع أنمي: آلات بيع، مطعم، محطة، دراجة",
        "name_en": "Anime city & café props kit", "kind": "kits", "style": "anime", "era": "present",
        "origin": "made", "author": "Kawakib", "source": "Kawakib procedural", "source_page": "",
        "mirror": "", "source_file": "", "downloaded": DATE, "licence": "CC0 1.0",
        "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
        "commercial": True, "redistribute": True, "credit_required": False, "credit_text": "Kawakib (CC0, not required)",
        "moves_from": [], "height": 2.35, "flies": False, "clips": {}, "face_shapes": [],
        "scene": "kit.json", "verdict": "10 قطع أنمي للزنقة والمقهى والمحطة", "group": "city", "show": pieces_meta[:4],
        "versions": [{"v": 1.0, "label": "ديالنا", "date": DATE, "file": "kit.json", "bytes": 14000,
                      "changes": ["طقم قطع أنمي للمقهى والمحطة"], "clips": [], "tris": len(specs) * 24,
                      "verts": len(specs) * 48, "bones": 0, "surfaces": 20,
                      "vram": {"textures": 0, "meshes": 28000, "total": 28000, "texture_count": 0, "lods": 0}}],
    }
    with open(os.path.join(kit_dir, "model.json"), "w", encoding="utf-8") as f:
        json.dump(mj, f, ensure_ascii=False, indent=1)
    return "kits/anime_props"


def main() -> None:
    new_paths = []
    # 1. Realistic Historical / Medina & Desert Characters
    new_paths.append(build_humanoid("people", "medina_merchant", "تاجر المدينة القديمة", "Medina merchant", "realistic", "past", 1.78, (196, 168, 128), (156, 48, 36), "cloth", hat="turban"))
    new_paths.append(build_humanoid("people", "desert_nomad", "رحال صحراوي", "Desert nomad", "realistic", "past", 1.82, (36, 72, 138), (218, 184, 108), "cloth", hat="turban", cape=True))
    new_paths.append(build_humanoid("people", "medina_guard", "حارس القلعة", "Historical castle guard", "realistic", "past", 1.85, (112, 118, 126), (176, 42, 34), "scifi", hat="helm", cape=True))
    new_paths.append(build_humanoid("people", "medina_craftsman", "حرفي تقليدي", "Traditional craftsman", "realistic", "past", 1.76, (132, 92, 58), (222, 198, 148), "cloth", hat="turban"))

    # 2. Realistic Sci-Fi & Future Pack
    new_paths.append(build_humanoid("people", "scifi_trooper", "جندي الفضاء الواقعي", "Realistic sci-fi trooper", "realistic", "future", 1.86, (214, 222, 232), (38, 210, 242), "scifi", hat="helm", group="army", shooter=True, visor=True))
    new_paths.extend(build_real_machines())
    new_paths.append(build_place(
        "place_lab", "مختبر مستقبلي", "Realistic sci-fi research lab", "realistic", "future", "#121a28",
        "#253042", "#c8d2de", "#38d2f2", 22.0, 28.0, 4.2,
        [(-6, 0.6, -4, 3.2, 1.2, 1.6, "ma"), (6, 0.6, -4, 3.2, 1.2, 1.6, "ma"), (0, 1.3, -10, 4.8, 2.6, 1.2, "mw"),
         (-7, 1.1, 4, 2.2, 2.2, 2.2, "mw"), (7, 1.1, 4, 2.2, 2.2, 2.2, "mw"), (0, 0.5, 1, 2.6, 1.0, 2.6, "ma")],
        [(-5, -8), (5, -8), (-4, 0), (4, 0), (0, -5)],
        [(-6, -2), (6, -2), (0, -7), (0, 3)],
        "الفضاء، الأكشن، التسلل، الرعب", "future",
    ))

    # 3. RPG Boss & Creature Variety Pack
    new_paths.append(build_giant_spider())
    new_paths.append(build_humanoid("creatures", "stone_golem", "عملاق الحجر", "Stone golem boss", "cartoon", "past", 2.85, (116, 120, 114), (72, 220, 152), "stone", skin_rgb=(110, 114, 108), hat="", group="boss", visor=True))
    new_paths.append(build_humanoid("creatures", "werewolf", "مستذئب", "Werewolf beast", "realistic", "present", 2.15, (68, 56, 50), (220, 52, 42), "fur", skin_rgb=(74, 62, 56), hat="", group="horror", visor=True))
    new_paths.append(build_humanoid("creatures", "necromancer_lich", "ساحر الظلام (ليتش)", "Necromancer lich boss", "cartoon", "past", 2.05, (42, 28, 62), (112, 240, 168), "cloth", skin_rgb=(210, 224, 214), hat="helm", group="boss", visor=True, cape=True))
    new_paths.append(build_mimic_chest())

    # 4. Anime Places & Props
    new_paths.append(build_place(
        "place_anime_cafe", "مقهى ومطعم أنمي", "Anime ramen café", "anime", "present", "#2b2238",
        "#b88b5a", "#f5ead6", "#e85a4a", 16.0, 18.0, 3.6,
        [(0, 0.55, -5.5, 9.0, 1.1, 1.1, "ma"), (-4.5, 0.4, 1.0, 2.0, 0.8, 1.4, "mw"), (4.5, 0.4, 1.0, 2.0, 0.8, 1.4, "mw"),
         (-4.5, 0.4, -2.2, 2.0, 0.8, 1.4, "mw"), (4.5, 0.4, -2.2, 2.0, 0.8, 1.4, "mw")],
        [(-3, -3.5), (3, -3.5), (0, -1)],
        [(0, -4.2), (-4.5, 1.0), (4.5, 1.0)],
        "القصة، التعليم، الإدارة", "anime",
    ))
    new_paths.append(build_place(
        "place_anime_station", "محطة قطار أنمي", "Anime train station", "anime", "present", "#2a384c",
        "#c8ced8", "#eef2f8", "#3a86d6", 28.0, 16.0, 4.4,
        [(-8, 0.5, -2.5, 3.2, 0.9, 0.8, "ma"), (0, 0.5, -2.5, 3.2, 0.9, 0.8, "ma"), (8, 0.5, -2.5, 3.2, 0.9, 0.8, "ma"),
         (-10, 1.0, 3.2, 1.2, 2.0, 0.8, "ma"), (10, 1.0, 3.2, 1.2, 2.0, 0.8, "ma")],
        [(-7, 0), (0, 0), (7, 0), (0, -4)],
        [(-8, -1), (0, -1), (8, -1), (10, 2)],
        "القصة، المغامرة، الأكشن", "anime",
    ))
    new_paths.append(build_anime_props_kit())

    # 5. Boats, Plane, Metro Train
    new_paths.extend(build_watercraft_and_air())

    # Register in index.json
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0
    for p in new_paths:
        if p not in idx:
            idx.append(p)
            added += 1
    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, indent=1)

    # Ensure realistic planet also shows past & future eras (or machines/vehicles) so new realistic historical & sci-fi assets appear on planets!
    r_path = os.path.join(ROOT, "planets", "realistic.json")
    rd = json.load(open(r_path, encoding="utf-8"))
    for er in ("past", "future"):
        if er not in rd["eras"]:
            rd["eras"].append(er)
    if "machines" not in rd.get("kinds", []):
        rd["kinds"] = ["people", "animals", "creatures", "machines", "nature"]
    if not any(z["kind"] == "machines" for z in rd.get("zones", [])):
        rd["zones"].append({"kind": "machines", "angle": 45, "spread": 55, "from": 24, "rows": 1, "gap": 6.0, "wander": 2.0})
    with open(r_path, "w", encoding="utf-8") as f:
        json.dump(rd, f, ensure_ascii=False, indent=1)

    print(f"Created {len(new_paths)} Wave 2 UV-textured assets ({added} added -> {len(idx)} total entries)!")


if __name__ == "__main__":
    main()
