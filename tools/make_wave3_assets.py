#!/usr/bin/env python3
"""Wave 3 (v1.5.0) Multiverse Gap-Filler PBR 3-Map Asset Generator for Kawakib.

Generates 16 new UV-mapped, PBR 3-map (Albedo + Sobel Normal + MetallicRoughness) GLB assets
with exact Y=0 grounding and Godot-native '-loop' animation suffixes:
  - Anime Expansion (6): anime_zombie, anime_knight, anime_samurai, anime_cyber_trooper, anime_katana, anime_blaster
  - Realistic Future Sci-Fi (5): hoverbike, scifi_rover, scifi_shuttle, plasma_rifle, energy_blade
  - Realistic Past Medina/Medieval (5): wooden_cart, medina_stall, brass_lantern, medieval_knight, medieval_archer
"""
import datetime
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
TODAY = datetime.date.today().isoformat()
NOW_TS = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def make_pbr_maps(rgba: list[float], metallic: float, roughness: float, seed: int, style: str = "realistic") -> tuple[bytes, bytes, bytes]:
    """Generate matching 128x128 Albedo, Sobel Normal, and MetallicRoughness PNGs."""
    rng = random.Random(seed)
    w = h = 128
    r0 = int(max(0, min(255, round(rgba[0] * 255))))
    g0 = int(max(0, min(255, round(rgba[1] * 255))))
    b0 = int(max(0, min(255, round(rgba[2] * 255))))
    amp = 18 if style == "realistic" else (11 if style == "cartoon" else 7)

    # Heightfield in [0, 1]
    hf = [[0.5] * w for _ in range(h)]
    albedo = Image.new("RGB", (w, h), (r0, g0, b0))
    apx = albedo.load()
    for y in range(h):
        grad = (y / h - 0.5) * 0.35
        wave = math.sin(y * 0.35) * 0.12
        for x in range(w):
            n = (rng.random() - 0.5) * 0.45 + grad + wave
            seam = -0.25 if ((x % 32 == 0 or y % 32 == 0) and style == "realistic") else 0.0
            hv = max(0.0, min(1.0, 0.5 + n * 0.5 + seam))
            hf[y][x] = hv
            dv = int((hv - 0.5) * amp * 2.2)
            apx[x, y] = (max(0, min(255, r0 + dv)), max(0, min(255, g0 + dv)), max(0, min(255, b0 + dv)))

    # Sobel normal map + MetallicRoughness (G=roughness, B=metallic per glTF 2.0 spec)
    nimg = Image.new("RGB", (w, h), (128, 128, 255))
    npx = nimg.load()
    mrimg = Image.new("RGB", (w, h), (0, int(roughness * 255), int(metallic * 255)))
    mpx = mrimg.load()
    strength = 2.4 if style == "realistic" else 1.2
    for y in range(h):
        ym, yp = (y - 1) % h, (y + 1) % h
        for x in range(w):
            xm, xp = (x - 1) % w, (x + 1) % w
            dx = (hf[y][xp] - hf[y][xm]) * strength
            dy = (hf[yp][x] - hf[ym][x]) * strength
            dz = 1.0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            nx, ny, nz = -dx / ln, -dy / ln, dz / ln
            npx[x, y] = (int((nx * 0.5 + 0.5) * 255), int((ny * 0.5 + 0.5) * 255), int((nz * 0.5 + 0.5) * 255))
            r_var = max(0.08, min(0.98, roughness + (0.5 - hf[y][x]) * 0.18))
            m_var = max(0.0, min(1.0, metallic))
            mpx[x, y] = (255, int(r_var * 255), int(m_var * 255))

    def to_png(im: Image.Image) -> bytes:
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    return to_png(albedo), to_png(nimg), to_png(mrimg)


def box_geom(sx: float, sy: float, sz: float, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    faces = [
        ((0, 0, 1), [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]),
        ((0, 0, -1), [(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)]),
        ((1, 0, 0), [(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)]),
        ((-1, 0, 0), [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)]),
        ((0, 1, 0), [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)]),
        ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)]),
    ]
    uvq = [(0.0, 1.0), (1.0, 1.0), (1.0, 0.0), (0.0, 0.0)]
    pos, nrm, uvs, idx = [], [], [], []
    for n, pts in faces:
        base = len(pos)
        for (x, y, z), uv in zip(pts, uvq):
            pos.append((x + cx, y + cy, z + cz))
            nrm.append(n)
            uvs.append(uv)
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return pos, nrm, uvs, idx


def cyl_geom(r_bot: float, r_top: float, height: float, segs: int = 12, cy: float = 0.0, cx: float = 0.0, cz: float = 0.0):
    hy = height * 0.5
    pos, nrm, uvs, idx = [], [], [], []
    for i in range(segs):
        a0 = 2.0 * math.pi * i / segs
        a1 = 2.0 * math.pi * (i + 1) / segs
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        base = len(pos)
        pts = [
            (r_bot * c0, -hy, r_bot * s0, c0, 0.0, s0, i / segs, 1.0),
            (r_bot * c1, -hy, r_bot * s1, c1, 0.0, s1, (i + 1) / segs, 1.0),
            (r_top * c1, hy, r_top * s1, c1, 0.0, s1, (i + 1) / segs, 0.0),
            (r_top * c0, hy, r_top * s0, c0, 0.0, s0, i / segs, 0.0),
        ]
        for x, y, z, nx, ny, nz, u, v in pts:
            pos.append((x + cx, y + cy, z + cz))
            nrm.append((nx, ny, nz))
            uvs.append((u, v))
        idx += [base, base + 2, base + 1, base, base + 3, base + 2]
    # Top & bottom caps
    for cap_y, r, ny_sign in [(hy, r_top, 1.0), (-hy, r_bot, -1.0)]:
        if r <= 1e-4:
            continue
        ctr = len(pos)
        pos.append((cx, cap_y + cy, cz))
        nrm.append((0.0, ny_sign, 0.0))
        uvs.append((0.5, 0.5))
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            pos.append((cx + r * math.cos(a), cap_y + cy, cz + r * math.sin(a)))
            nrm.append((0.0, ny_sign, 0.0))
            uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        for i in range(segs):
            n1 = ctr + 1 + i
            n2 = ctr + 1 + ((i + 1) % segs)
            if ny_sign > 0:
                idx += [ctr, n2, n1]
            else:
                idx += [ctr, n1, n2]
    return pos, nrm, uvs, idx


def merge_parts(parts):
    pos, nrm, uvs, idx = [], [], [], []
    for p, n, u, ix in parts:
        b = len(pos)
        pos.extend(p)
        nrm.extend(n)
        uvs.extend(u)
        idx.extend(i + b for i in ix)
    return pos, nrm, uvs, idx


def euler_to_quat(rx: float, ry: float, rz: float):
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return [
        sx * cy * cz - cx * sy * sz,
        cx * sy * cz + sx * cy * sz,
        cx * cy * sz - sx * sy * cz,
        cx * cy * cz + sx * sy * sz,
    ]


class GlbPbrBuilder:
    def __init__(self, mid: str, style: str):
        self.mid = mid
        self.style = style
        self.blob = bytearray()
        self.bufferViews = []
        self.accessors = []
        self.images = []
        self.textures = []
        self.materials = []
        self.meshes = []
        self.nodes = []
        self.animations = []
        self.root_nodes = []
        self.tris = 0
        self.verts = 0
        self.surfaces = 0
        self.tex_bytes = 0

    def _add_bv(self, raw: bytes, target: int | None = None) -> int:
        while len(self.blob) % 4 != 0:
            self.blob.append(0)
        off = len(self.blob)
        self.blob.extend(raw)
        bv = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
        if target is not None:
            bv["target"] = target
        self.bufferViews.append(bv)
        return len(self.bufferViews) - 1

    def _add_tex(self, png: bytes) -> int:
        self.tex_bytes += len(png)
        bv = self._add_bv(png)
        self.images.append({"bufferView": bv, "mimeType": "image/png"})
        self.textures.append({"sampler": 0, "source": len(self.images) - 1})
        return len(self.textures) - 1

    def add_mat(self, name: str, rgba: list[float], metallic: float = 0.05, roughness: float = 0.65, emissive: list[float] | None = None) -> int:
        seed = hash((self.mid, name)) & 0xFFFFFFFF
        alb_png, nrm_png, mr_png = make_pbr_maps(rgba, metallic, roughness, seed, self.style)
        t_alb = self._add_tex(alb_png)
        t_nrm = self._add_tex(nrm_png)
        t_mr = self._add_tex(mr_png)
        m = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": t_alb},
                "metallicRoughnessTexture": {"index": t_mr},
                "baseColorFactor": [1.0, 1.0, 1.0, float(rgba[3]) if len(rgba) > 3 else 1.0],
                "metallicFactor": 1.0,
                "roughnessFactor": 1.0,
            },
            "normalTexture": {"index": t_nrm, "scale": 0.65 if self.style == "realistic" else 0.35},
        }
        if emissive:
            m["emissiveFactor"] = emissive
        self.materials.append(m)
        return len(self.materials) - 1

    def add_mesh_node(self, name: str, primitives: list[tuple], translation=(0, 0, 0), parent: int | None = None) -> int:
        prims = []
        for pos, nrm, uvs, idx, mat_i in primitives:
            self.tris += len(idx) // 3
            self.verts += len(pos)
            self.surfaces += 1
            pb = bytearray()
            nb = bytearray()
            ub = bytearray()
            ib = bytearray()
            xs = [p[0] for p in pos]
            ys = [p[1] for p in pos]
            zs = [p[2] for p in pos]
            for p in pos: pb.extend(struct.pack("<fff", *p))
            for n in nrm: nb.extend(struct.pack("<fff", *n))
            for u in uvs: ub.extend(struct.pack("<ff", *u))
            for i in idx: ib.extend(struct.pack("<H", i))
            bv_p = self._add_bv(bytes(pb), 34962)
            bv_n = self._add_bv(bytes(nb), 34962)
            bv_u = self._add_bv(bytes(ub), 34962)
            bv_i = self._add_bv(bytes(ib), 34963)
            ap = len(self.accessors); self.accessors.append({"bufferView": bv_p, "componentType": 5126, "count": len(pos), "type": "VEC3", "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
            an = len(self.accessors); self.accessors.append({"bufferView": bv_n, "componentType": 5126, "count": len(nrm), "type": "VEC3"})
            au = len(self.accessors); self.accessors.append({"bufferView": bv_u, "componentType": 5126, "count": len(uvs), "type": "VEC2", "min": [0.0, 0.0], "max": [1.0, 1.0]})
            ai = len(self.accessors); self.accessors.append({"bufferView": bv_i, "componentType": 5123, "count": len(idx), "type": "SCALAR"})
            prims.append({"attributes": {"POSITION": ap, "NORMAL": an, "TEXCOORD_0": au}, "indices": ai, "material": mat_i})
        mi = len(self.meshes)
        self.meshes.append({"name": name, "primitives": prims})
        ni = len(self.nodes)
        nd = {"name": name, "mesh": mi}
        if any(abs(v) > 1e-6 for v in translation):
            nd["translation"] = [round(float(v), 5) for v in translation]
        self.nodes.append(nd)
        if parent is not None:
            self.nodes[parent].setdefault("children", []).append(ni)
        else:
            self.root_nodes.append(ni)
        return ni

    def add_empty(self, name: str, translation=(0, 0, 0), parent: int | None = None) -> int:
        ni = len(self.nodes)
        nd = {"name": name}
        if any(abs(v) > 1e-6 for v in translation):
            nd["translation"] = [round(float(v), 5) for v in translation]
        self.nodes.append(nd)
        if parent is not None:
            self.nodes[parent].setdefault("children", []).append(ni)
        else:
            self.root_nodes.append(ni)
        return ni

    def add_anim(self, name: str, loop: bool, channels: list[tuple]):
        """channels: [(node_idx, path, times, values)]"""
        gltf_name = name + "-loop" if loop else name
        samplers, chs = [], []
        for ni, path, times, vals in channels:
            tb = b"".join(struct.pack("<f", t) for t in times)
            bv_t = self._add_bv(tb)
            at = len(self.accessors)
            self.accessors.append({"bufferView": bv_t, "componentType": 5126, "count": len(times), "type": "SCALAR", "min": [min(times)], "max": [max(times)]})
            comp = 4 if path == "rotation" else 3
            vb = b"".join(struct.pack("<" + "f" * comp, *v) for v in vals)
            bv_v = self._add_bv(vb)
            av = len(self.accessors)
            self.accessors.append({"bufferView": bv_v, "componentType": 5126, "count": len(vals), "type": "VEC4" if comp == 4 else "VEC3"})
            si = len(samplers)
            samplers.append({"input": at, "interpolation": "LINEAR", "output": av})
            chs.append({"sampler": si, "target": {"node": ni, "path": path}})
        self.animations.append({"name": gltf_name, "samplers": samplers, "channels": chs})

    def ground_and_height(self) -> float:
        parent_of = {}
        for i, n in enumerate(self.nodes):
            for c in n.get("children", []):
                parent_of[c] = i

        def world_y(ni: int) -> float:
            y = 0.0
            cur = ni
            while cur is not None:
                t = self.nodes[cur].get("translation", [0, 0, 0])
                y += float(t[1])
                cur = parent_of.get(cur)
            return y

        min_y, max_y = float("inf"), float("-inf")
        for i, n in enumerate(self.nodes):
            if "mesh" not in n:
                continue
            wy = world_y(i)
            for pr in self.meshes[n["mesh"]]["primitives"]:
                acc = self.accessors[pr["attributes"]["POSITION"]]
                min_y = min(min_y, float(acc["min"][1]) + wy)
                max_y = max(max_y, float(acc["max"][1]) + wy)
        if min_y < float("inf") and abs(min_y) > 1e-4:
            dy = -min_y
            for ri in self.root_nodes:
                t = list(self.nodes[ri].get("translation", [0.0, 0.0, 0.0]))
                t[1] = round(float(t[1]) + dy, 5)
                self.nodes[ri]["translation"] = t
            max_y += dy
        return round(max_y, 2)

    def save(self, path: str) -> int:
        while len(self.blob) % 4 != 0:
            self.blob.append(0)
        gltf = {
            "asset": {"version": "2.0", "generator": "Kawakib Wave 3 PBR Builder"},
            "scene": 0,
            "scenes": [{"name": "Scene", "nodes": self.root_nodes}],
            "nodes": self.nodes,
            "meshes": self.meshes,
            "materials": self.materials,
            "textures": self.textures,
            "images": self.images,
            "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
            "accessors": self.accessors,
            "bufferViews": self.bufferViews,
            "buffers": [{"byteLength": len(self.blob)}],
        }
        if self.animations:
            gltf["animations"] = self.animations
        jb = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        while len(jb) % 4 != 0:
            jb += b" "
        total = 12 + 8 + len(jb) + 8 + len(self.blob)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, total))
            f.write(struct.pack("<II", len(jb), 0x4E4F534A))
            f.write(jb)
            f.write(struct.pack("<II", len(self.blob), 0x004E4942))
            f.write(self.blob)
        return total


def build_humanoid(b: GlbPbrBuilder, skin, tunic, accent, metal, helmet=False, cape=False, weapon="none", zombie_pose=False):
    m_skin = b.add_mat("skin", skin, 0.0, 0.72)
    m_tunic = b.add_mat("tunic", tunic, 0.05, 0.78)
    m_acc = b.add_mat("accent", accent, 0.12, 0.55)
    m_met = b.add_mat("metal", metal, 0.78, 0.28)
    m_eye = b.add_mat("eye", [0.1, 0.9, 0.3, 1.0] if zombie_pose else [0.12, 0.16, 0.24, 1.0], 0.0, 0.2, [0.1, 0.8, 0.2] if zombie_pose else None)

    root = b.add_empty("Root")
    body = b.add_mesh_node("Torso", [
        (*cyl_geom(0.18, 0.22, 0.56, 12, cy=0.28), m_tunic),
        (*box_geom(0.42, 0.10, 0.24, cy=0.05), m_acc),
        (*box_geom(0.44, 0.14, 0.28, cy=0.48), m_met if helmet else m_acc),
    ], translation=(0, 0.82, 0), parent=root)

    head_parts = [
        (*cyl_geom(0.12, 0.13, 0.24, 12, cy=0.14), m_skin),
        (*box_geom(0.05, 0.03, 0.04, cx=-0.05, cy=0.15, cz=0.12), m_eye),
        (*box_geom(0.05, 0.03, 0.04, cx=0.05, cy=0.15, cz=0.12), m_eye),
    ]
    if helmet:
        head_parts.append((*cyl_geom(0.145, 0.11, 0.16, 12, cy=0.24), m_met))
        head_parts.append((*box_geom(0.06, 0.12, 0.22, cy=0.31, cz=-0.02), m_acc))
    else:
        head_parts.append((*cyl_geom(0.14, 0.12, 0.10, 12, cy=0.25), m_acc))
    head = b.add_mesh_node("Head", head_parts, translation=(0, 0.58, 0), parent=body)

    if cape:
        b.add_mesh_node("Cape", [(*box_geom(0.42, 0.72, 0.04, cy=-0.32, cz=-0.16), m_acc)], translation=(0, 0.52, 0), parent=body)

    arm_l = b.add_mesh_node("ArmL", [
        (*cyl_geom(0.06, 0.075, 0.54, 10, cy=-0.27), m_tunic),
        (*cyl_geom(0.055, 0.055, 0.10, 8, cy=-0.56), m_skin),
    ], translation=(-0.28, 0.50, 0), parent=body)

    arm_r_parts = [
        (*cyl_geom(0.06, 0.075, 0.54, 10, cy=-0.27), m_tunic),
        (*cyl_geom(0.055, 0.055, 0.10, 8, cy=-0.56), m_skin),
    ]
    if weapon == "sword":
        arm_r_parts.append((*box_geom(0.04, 0.04, 0.85, cy=-0.56, cz=0.42), m_met))
    elif weapon == "bow":
        arm_r_parts.append((*box_geom(0.05, 0.92, 0.05, cy=-0.42, cz=0.28), m_acc))
    elif weapon == "rifle":
        arm_r_parts.append((*box_geom(0.07, 0.12, 0.68, cy=-0.52, cz=0.35), m_met))
    arm_r = b.add_mesh_node("ArmR", arm_r_parts, translation=(0.28, 0.50, 0), parent=body)

    leg_l = b.add_mesh_node("LegL", [
        (*cyl_geom(0.07, 0.095, 0.72, 10, cy=-0.36), m_tunic),
        (*box_geom(0.12, 0.10, 0.22, cy=-0.76, cz=0.04), m_acc),
    ], translation=(-0.12, 0.82, 0), parent=root)
    leg_r = b.add_mesh_node("LegR", [
        (*cyl_geom(0.07, 0.095, 0.72, 10, cy=-0.36), m_tunic),
        (*box_geom(0.12, 0.10, 0.22, cy=-0.76, cz=0.04), m_acc),
    ], translation=(0.12, 0.82, 0), parent=root)

    # Looping & combat animations
    z_arm = -1.25 if zombie_pose else 0.0
    b.add_anim("idle", True, [
        (body, "translation", [0.0, 1.0, 2.0], [(0, 0.82, 0), (0, 0.85, 0), (0, 0.82, 0)]),
        (head, "rotation", [0.0, 1.0, 2.0], [euler_to_quat(0, -0.1, 0), euler_to_quat(0.05, 0.1, 0), euler_to_quat(0, -0.1, 0)]),
        (arm_l, "rotation", [0.0, 1.0, 2.0], [euler_to_quat(z_arm, 0, 0.06), euler_to_quat(z_arm - 0.08, 0, 0.1), euler_to_quat(z_arm, 0, 0.06)]),
        (arm_r, "rotation", [0.0, 1.0, 2.0], [euler_to_quat(z_arm, 0, -0.06), euler_to_quat(z_arm - 0.08, 0, -0.1), euler_to_quat(z_arm, 0, -0.06)]),
    ])
    b.add_anim("walk", True, [
        (leg_l, "rotation", [0.0, 0.4, 0.8], [euler_to_quat(0.55, 0, 0), euler_to_quat(-0.55, 0, 0), euler_to_quat(0.55, 0, 0)]),
        (leg_r, "rotation", [0.0, 0.4, 0.8], [euler_to_quat(-0.55, 0, 0), euler_to_quat(0.55, 0, 0), euler_to_quat(-0.55, 0, 0)]),
        (arm_l, "rotation", [0.0, 0.4, 0.8], [euler_to_quat(z_arm - 0.4, 0, 0), euler_to_quat(z_arm + 0.4, 0, 0), euler_to_quat(z_arm - 0.4, 0, 0)]),
        (arm_r, "rotation", [0.0, 0.4, 0.8], [euler_to_quat(z_arm + 0.4, 0, 0), euler_to_quat(z_arm - 0.4, 0, 0), euler_to_quat(z_arm + 0.4, 0, 0)]),
    ])
    b.add_anim("run", True, [
        (leg_l, "rotation", [0.0, 0.25, 0.5], [euler_to_quat(0.9, 0, 0), euler_to_quat(-0.9, 0, 0), euler_to_quat(0.9, 0, 0)]),
        (leg_r, "rotation", [0.0, 0.25, 0.5], [euler_to_quat(-0.9, 0, 0), euler_to_quat(0.9, 0, 0), euler_to_quat(-0.9, 0, 0)]),
        (body, "translation", [0.0, 0.125, 0.25, 0.375, 0.5], [(0, 0.80, 0), (0, 0.88, 0), (0, 0.80, 0), (0, 0.88, 0), (0, 0.80, 0)]),
    ])
    b.add_anim("attack", False, [
        (arm_r, "rotation", [0.0, 0.22, 0.48, 0.7], [euler_to_quat(0, 0, 0), euler_to_quat(-1.8, 0, 0), euler_to_quat(0.5, 0, 0), euler_to_quat(0, 0, 0)]),
        (body, "rotation", [0.0, 0.3, 0.7], [euler_to_quat(0, 0, 0), euler_to_quat(0.18, 0.22, 0), euler_to_quat(0, 0, 0)]),
    ])
    b.add_anim("hit", False, [
        (body, "rotation", [0.0, 0.15, 0.45], [euler_to_quat(0, 0, 0), euler_to_quat(-0.32, 0, 0), euler_to_quat(0, 0, 0)]),
    ])
    b.add_anim("death", False, [
        (root, "rotation", [0.0, 0.55, 0.9], [euler_to_quat(0, 0, 0), euler_to_quat(-1.45, 0, 0), euler_to_quat(-1.55, 0, 0)]),
    ])
    return {
        "idle": {"seconds": 2.0, "loop": True, "speed": 0.0},
        "walk": {"seconds": 0.8, "loop": True, "speed": 1.65},
        "run": {"seconds": 0.5, "loop": True, "speed": 4.4},
        "attack": {"seconds": 0.7, "loop": False, "speed": 0.0},
        "hit": {"seconds": 0.45, "loop": False, "speed": 0.0},
        "death": {"seconds": 0.9, "loop": False, "speed": 0.0},
    }


def build_vehicle(b: GlbPbrBuilder, vtype: str):
    if vtype == "hoverbike":
        m_body = b.add_mat("hull", [0.16, 0.56, 0.88, 1.0], 0.55, 0.32)
        m_dark = b.add_mat("chassis", [0.12, 0.14, 0.18, 1.0], 0.65, 0.45)
        m_glow = b.add_mat("thruster", [0.15, 0.9, 1.0, 1.0], 0.0, 0.2, [0.15, 0.85, 1.0])
        root = b.add_empty("Root")
        body = b.add_mesh_node("Body", [
            (*box_geom(0.76, 0.44, 2.35, cy=0.62), m_body),
            (*box_geom(0.54, 0.30, 0.95, cy=0.92, cz=-0.15), m_dark),
            (*cyl_geom(0.24, 0.22, 0.18, 12, cy=0.14, cz=0.82), m_glow),
            (*cyl_geom(0.24, 0.22, 0.18, 12, cy=0.14, cz=-0.82), m_glow),
            (*box_geom(0.95, 0.06, 0.12, cy=1.08, cz=0.45), m_dark),
        ], parent=root)
        b.add_anim("idle", True, [(body, "translation", [0.0, 0.8, 1.6], [(0, 0.0, 0), (0, 0.08, 0), (0, 0.0, 0)])])
        return {"idle": {"seconds": 1.6, "loop": True, "speed": 0.0}}, True
    if vtype == "scifi_rover":
        m_hull = b.add_mat("hull", [0.84, 0.86, 0.90, 1.0], 0.42, 0.38)
        m_glass = b.add_mat("cockpit", [0.15, 0.32, 0.48, 1.0], 0.2, 0.12)
        m_wheel = b.add_mat("wheel", [0.12, 0.13, 0.15, 1.0], 0.15, 0.85)
        m_acc = b.add_mat("accent", [0.92, 0.46, 0.12, 1.0], 0.3, 0.45)
        parts = [
            (*box_geom(2.15, 0.95, 3.85, cy=1.05), m_hull),
            (*box_geom(1.75, 0.65, 1.55, cy=1.78, cz=0.45), m_glass),
            (*box_geom(1.85, 0.18, 1.35, cy=1.62, cz=-1.10), m_acc),
        ]
        for sx in (-1.18, 1.18):
            for sz in (-1.35, 0.0, 1.35):
                parts.append((*cyl_geom(0.45, 0.45, 0.36, 12, cx=sx, cy=0.45, cz=sz), m_wheel))
        b.add_mesh_node("Body", parts)
        return {}, True
    if vtype == "scifi_shuttle":
        m_hull = b.add_mat("hull", [0.86, 0.88, 0.92, 1.0], 0.45, 0.35)
        m_wing = b.add_mat("wing", [0.22, 0.27, 0.34, 1.0], 0.55, 0.4)
        m_glow = b.add_mat("engine", [0.25, 0.8, 1.0, 1.0], 0.0, 0.2, [0.2, 0.75, 1.0])
        root = b.add_empty("Root")
        hull = b.add_mesh_node("Hull", [
            (*box_geom(2.2, 1.35, 5.2, cy=1.05), m_hull),
            (*box_geom(5.6, 0.16, 1.85, cy=0.88, cz=-0.4), m_wing),
            (*box_geom(0.18, 1.25, 1.25, cy=2.15, cz=-1.85), m_wing),
            (*cyl_geom(0.35, 0.30, 0.4, 12, cx=-0.6, cy=0.95, cz=-2.7), m_glow),
            (*cyl_geom(0.35, 0.30, 0.4, 12, cx=0.6, cy=0.95, cz=-2.7), m_glow),
            (*box_geom(0.18, 0.38, 0.38, cx=-0.85, cy=0.19, cz=1.6), m_wing),
            (*box_geom(0.18, 0.38, 0.38, cx=0.85, cy=0.19, cz=1.6), m_wing),
            (*box_geom(0.18, 0.38, 0.38, cx=0.0, cy=0.19, cz=-1.6), m_wing),
        ], parent=root)
        b.add_anim("idle", True, [(hull, "translation", [0.0, 1.0, 2.0], [(0, 0, 0), (0, 0.06, 0), (0, 0, 0)])])
        b.add_anim("fly", True, [(hull, "rotation", [0.0, 0.6, 1.2], [euler_to_quat(0.05, 0, -0.06), euler_to_quat(-0.04, 0, 0.06), euler_to_quat(0.05, 0, -0.06)])])
        return {"idle": {"seconds": 2.0, "loop": True, "speed": 0.0}, "fly": {"seconds": 1.2, "loop": True, "speed": 10.0}}, False
    if vtype == "wooden_cart":
        m_wood = b.add_mat("wood", [0.48, 0.31, 0.17, 1.0], 0.0, 0.85)
        m_iron = b.add_mat("iron", [0.22, 0.23, 0.25, 1.0], 0.72, 0.45)
        m_cloth = b.add_mat("cloth", [0.84, 0.68, 0.42, 1.0], 0.0, 0.88)
        parts = [
            (*box_geom(1.45, 0.12, 2.35, cy=0.68), m_wood),
            (*box_geom(0.10, 0.58, 2.35, cx=-0.68, cy=0.98), m_wood),
            (*box_geom(0.10, 0.58, 2.35, cx=0.68, cy=0.98), m_wood),
            (*box_geom(1.45, 0.58, 0.10, cy=0.98, cz=-1.12), m_wood),
            (*box_geom(1.45, 0.58, 0.10, cy=0.98, cz=1.12), m_wood),
            (*box_geom(0.08, 0.08, 1.15, cx=-0.42, cy=0.72, cz=1.70), m_wood),
            (*box_geom(0.08, 0.08, 1.15, cx=0.42, cy=0.72, cz=1.70), m_wood),
            (*box_geom(1.1, 0.42, 1.35, cy=1.15, cz=-0.1), m_cloth),
            (*cyl_geom(0.54, 0.54, 0.12, 14, cx=-0.82, cy=0.54, cz=0.0), m_iron),
            (*cyl_geom(0.54, 0.54, 0.12, 14, cx=0.82, cy=0.54, cz=0.0), m_iron),
        ]
        b.add_mesh_node("Body", parts)
        return {}, False
    return {}, False


def build_prop(b: GlbPbrBuilder, ptype: str):
    if ptype == "anime_katana":
        m_blade = b.add_mat("blade", [0.88, 0.91, 0.96, 1.0], 0.92, 0.16)
        m_wrap = b.add_mat("handle", [0.18, 0.12, 0.24, 1.0], 0.05, 0.78)
        m_gold = b.add_mat("guard", [0.88, 0.72, 0.24, 1.0], 0.85, 0.25)
        b.add_mesh_node("Blade", [
            (*box_geom(0.025, 0.92, 0.06, cy=0.76), m_blade),
            (*cyl_geom(0.07, 0.07, 0.025, 12, cy=0.30), m_gold),
            (*cyl_geom(0.026, 0.028, 0.28, 10, cy=0.14), m_wrap),
        ])
    elif ptype in ("anime_blaster", "plasma_rifle"):
        is_an = ptype == "anime_blaster"
        m_body = b.add_mat("body", [0.92, 0.94, 0.98, 1.0] if is_an else [0.22, 0.25, 0.30, 1.0], 0.65, 0.32)
        m_glow = b.add_mat("core", [1.0, 0.32, 0.68, 1.0] if is_an else [0.15, 0.88, 1.0, 1.0], 0.0, 0.2, [0.9, 0.25, 0.6] if is_an else [0.1, 0.82, 0.95])
        m_grip = b.add_mat("grip", [0.14, 0.16, 0.20, 1.0], 0.2, 0.7)
        L = 0.56 if is_an else 0.92
        b.add_mesh_node("Weapon", [
            (*box_geom(0.08, 0.14, L, cy=0.18), m_body),
            (*box_geom(0.09, 0.05, L * 0.58, cy=0.22, cz=L * 0.1), m_glow),
            (*box_geom(0.06, 0.16, 0.09, cy=0.08, cz=-L * 0.25), m_grip),
        ])
    elif ptype == "energy_blade":
        m_hilt = b.add_mat("hilt", [0.24, 0.26, 0.32, 1.0], 0.85, 0.28)
        m_glow = b.add_mat("plasma", [0.20, 0.92, 1.0, 1.0], 0.0, 0.12, [0.2, 0.9, 1.0])
        b.add_mesh_node("Blade", [
            (*cyl_geom(0.032, 0.036, 0.28, 12, cy=0.14), m_hilt),
            (*cyl_geom(0.022, 0.012, 0.96, 12, cy=0.76), m_glow),
        ])
    elif ptype == "medina_stall":
        m_wood = b.add_mat("wood", [0.46, 0.29, 0.16, 1.0], 0.0, 0.84)
        m_awning = b.add_mat("awning", [0.78, 0.22, 0.18, 1.0], 0.0, 0.88)
        m_goods = b.add_mat("spices", [0.88, 0.64, 0.16, 1.0], 0.0, 0.78)
        b.add_mesh_node("Stall", [
            (*box_geom(2.6, 0.92, 1.15, cy=0.46), m_wood),
            (*box_geom(0.10, 2.35, 0.10, cx=-1.22, cy=1.18, cz=-0.50), m_wood),
            (*box_geom(0.10, 2.35, 0.10, cx=1.22, cy=1.18, cz=-0.50), m_wood),
            (*box_geom(0.10, 2.15, 0.10, cx=-1.22, cy=1.08, cz=0.50), m_wood),
            (*box_geom(0.10, 2.15, 0.10, cx=1.22, cy=1.08, cz=0.50), m_wood),
            (*box_geom(2.85, 0.12, 1.45, cy=2.30), m_awning),
            (*cyl_geom(0.24, 0.18, 0.24, 10, cx=-0.7, cy=1.04), m_goods),
            (*cyl_geom(0.24, 0.18, 0.24, 10, cx=0.0, cy=1.04), m_goods),
            (*cyl_geom(0.24, 0.18, 0.24, 10, cx=0.7, cy=1.04), m_goods),
        ])
    elif ptype == "brass_lantern":
        m_brass = b.add_mat("brass", [0.84, 0.66, 0.26, 1.0], 0.88, 0.28)
        m_glow = b.add_mat("flame", [1.0, 0.78, 0.32, 1.0], 0.0, 0.2, [1.0, 0.72, 0.22])
        b.add_mesh_node("Lantern", [
            (*cyl_geom(0.15, 0.12, 0.08, 10, cy=0.04), m_brass),
            (*cyl_geom(0.11, 0.11, 0.32, 8, cy=0.24), m_glow),
            (*cyl_geom(0.15, 0.04, 0.18, 10, cy=0.49), m_brass),
            (*cyl_geom(0.03, 0.03, 0.08, 8, cy=0.62), m_brass),
        ])


SPECS = [
    # Anime Expansion (6)
    ("creatures/anime_zombie", "Anime zombie", "زومبي أنمي", "creatures", "anime", "present", "humanoid", {"skin": [0.56, 0.72, 0.54, 1], "tunic": [0.22, 0.24, 0.32, 1], "accent": [0.65, 0.18, 0.22, 1], "metal": [0.4, 0.42, 0.46, 1], "zombie_pose": True}),
    ("people/anime_knight", "Anime knight", "فارس أنمي", "people", "anime", "past", "humanoid", {"skin": [0.96, 0.82, 0.74, 1], "tunic": [0.24, 0.42, 0.84, 1], "accent": [0.92, 0.76, 0.24, 1], "metal": [0.82, 0.86, 0.94, 1], "helmet": True, "cape": True, "weapon": "sword"}),
    ("people/anime_samurai", "Anime samurai", "ساموراي أنمي", "people", "anime", "past", "humanoid", {"skin": [0.96, 0.82, 0.74, 1], "tunic": [0.68, 0.16, 0.22, 1], "accent": [0.14, 0.14, 0.18, 1], "metal": [0.82, 0.72, 0.32, 1], "helmet": True, "weapon": "sword"}),
    ("people/anime_cyber_trooper", "Anime cyber trooper", "مقاتل سايبر أنمي", "people", "anime", "future", "humanoid", {"skin": [0.95, 0.82, 0.75, 1], "tunic": [0.16, 0.20, 0.30, 1], "accent": [1.0, 0.28, 0.64, 1], "metal": [0.78, 0.84, 0.94, 1], "helmet": True, "weapon": "rifle"}),
    ("props/anime_katana", "Anime katana", "كاتانا أنمي", "props", "anime", "past", "prop", {"ptype": "anime_katana"}),
    ("props/anime_blaster", "Anime plasma blaster", "مسدس بلازما أنمي", "props", "anime", "future", "prop", {"ptype": "anime_blaster"}),
    # Realistic Future Sci-Fi (5)
    ("vehicles/hoverbike", "Sci-Fi hoverbike", "دراجة طائرة مستقبلية", "vehicles", "realistic", "future", "vehicle", {"vtype": "hoverbike"}),
    ("vehicles/scifi_rover", "Planetary rover", "مركبة استكشاف كوكبية", "vehicles", "realistic", "future", "vehicle", {"vtype": "scifi_rover"}),
    ("vehicles/scifi_shuttle", "Orbital shuttle", "مكوك فضائي واقعي", "vehicles", "realistic", "future", "vehicle", {"vtype": "scifi_shuttle"}),
    ("props/plasma_rifle", "Plasma rifle", "بندقية بلازما مستقبلية", "props", "realistic", "future", "prop", {"ptype": "plasma_rifle"}),
    ("props/energy_blade", "Energy blade", "سيف طاقة مستقبلي", "props", "realistic", "future", "prop", {"ptype": "energy_blade"}),
    # Realistic Past Medina / Medieval (5)
    ("vehicles/wooden_cart", "Medina wooden cart", "عربة خشبية قديمة", "vehicles", "realistic", "past", "vehicle", {"vtype": "wooden_cart"}),
    ("props/medina_stall", "Medina spice stall", "دكان سوق المدينة القديم", "props", "realistic", "past", "prop", {"ptype": "medina_stall"}),
    ("props/brass_lantern", "Moroccan brass lantern", "فانوس نحاسي مغربي", "props", "realistic", "past", "prop", {"ptype": "brass_lantern"}),
    ("people/medieval_knight", "Medieval knight", "فارس مدرّع واقعي", "people", "realistic", "past", "humanoid", {"skin": [0.85, 0.70, 0.58, 1], "tunic": [0.58, 0.16, 0.16, 1], "accent": [0.76, 0.62, 0.24, 1], "metal": [0.68, 0.70, 0.74, 1], "helmet": True, "cape": True, "weapon": "sword"}),
    ("people/medieval_archer", "Medieval archer", "رامي سهام تاريخي", "people", "realistic", "past", "humanoid", {"skin": [0.84, 0.68, 0.55, 1], "tunic": [0.22, 0.36, 0.22, 1], "accent": [0.44, 0.28, 0.16, 1], "metal": [0.52, 0.54, 0.58, 1], "cape": True, "weapon": "bow"}),
]


def make_placeholder_thumb(mid: str, color=(70, 120, 190)):
    tp = os.path.join(THUMBS, f"{mid}.webp")
    if os.path.isfile(tp):
        return
    im = Image.new("RGBA", (224, 224), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((36, 36, 188, 188), radius=24, fill=(*color, 230))
    im.save(tp, format="WEBP", quality=85)


def main() -> None:
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0

    for rel, en, ar, kind, style, era, btype, cfg in SPECS:
        mid = os.path.basename(rel)
        mdir = os.path.join(ML, rel)
        os.makedirs(mdir, exist_ok=True)

        b = GlbPbrBuilder(mid, style)
        clips = {}
        paintable = False
        if btype == "humanoid":
            clips = build_humanoid(b, **cfg)
        elif btype == "vehicle":
            clips, paintable = build_vehicle(b, cfg["vtype"])
        elif btype == "prop":
            build_prop(b, cfg["ptype"])

        h = b.ground_and_height()
        glb_path = os.path.join(mdir, f"{mid}.glb")
        fbytes = b.save(glb_path)

        # Write clean .tscn
        cls_name = "".join(w.capitalize() for w in mid.split("_"))
        tscn = f"""[gd_scene format=3]

[ext_resource type="PackedScene" path="res://model_library/{rel}/{mid}.glb" id="1"]

[node name="{cls_name}" type="Node3D"]
metadata/model_id = "{mid}"

[node name="Model" parent="." instance=ExtResource("1")]
"""
        with open(os.path.join(mdir, f"{mid}.tscn"), "w", encoding="utf-8") as f:
            f.write(tscn)

        # Estimate VRAM
        vram_tex = len(b.textures) * 128 * 128 * 4
        vram_mesh = b.verts * 48
        mj = {
            "id": mid,
            "name_ar": ar,
            "name_en": en,
            "kind": kind,
            "style": style,
            "era": era,
            "origin": "made",
            "author": "Kawakib",
            "source": "Kawakib PBR Studio (v1.5)",
            "source_page": "",
            "mirror": "",
            "source_file": "tools/make_wave3_assets.py",
            "downloaded": TODAY,
            "licence": "CC0 1.0",
            "licence_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "commercial": True,
            "redistribute": True,
            "credit_required": False,
            "credit_text": "",
            "moves_from": ["صايبناهم حنا"] if clips else [],
            "height": h,
            "flies": mid == "scifi_shuttle",
            "clips": clips,
            "face_shapes": [],
            "scene": f"{mid}.tscn",
            "verdict": "موديل PBR 3-Map (Albedo + Normal + Roughness) جاهز للألعاب",
            "versions": [
                {
                    "v": 1.0,
                    "label": "النسخة 1، PBR v1.5",
                    "date": TODAY,
                    "timestamp": NOW_TS,
                    "file": f"{mid}.glb",
                    "bytes": float(fbytes),
                    "changes": [
                        "موديل جديد لسد ثغرات مصفوفة العوالم والحقب",
                        "خامات PBR كاملة (Albedo + Normal + MetallicRoughness) وحركات -loop",
                    ],
                    "clips": sorted(clips.keys()),
                    "tris": b.tris,
                    "verts": float(b.verts),
                    "bones": 0,
                    "surfaces": b.surfaces,
                    "vram": {
                        "textures": vram_tex,
                        "meshes": vram_mesh,
                        "total": vram_tex + vram_mesh,
                        "texture_count": len(b.textures),
                        "lods": 0,
                    },
                }
            ],
            "hair": False,
        }
        if paintable:
            mj["paint"] = 0
        with open(os.path.join(mdir, "model.json"), "w", encoding="utf-8") as f:
            json.dump(mj, f, ensure_ascii=False, indent=1)
        make_placeholder_thumb(mid)

        if rel not in idx:
            idx.append(rel)
            added += 1
        print(f"  + {rel:30s} h={h:.2f}m  tris={b.tris:4d}  surfs={b.surfaces:2d}  tex={len(b.textures):2d}  clips={len(clips)}")

    with open(idx_path, "w", encoding="utf-8") as f:
        json.dump(idx, f, ensure_ascii=False, indent=1)

    # Update planets/anime.json so past/future anime heroes & props appear on Anime planet
    ap = os.path.join(ROOT, "planets", "anime.json")
    ad = json.load(open(ap, encoding="utf-8"))
    ad["eras"] = ["past", "present", "future"]
    if "props" not in ad["kinds"]:
        ad["kinds"].append("props")
    if not any(z.get("kind") == "props" for z in ad["zones"]):
        ad["zones"].append({"kind": "props", "angle": 75, "spread": 55, "from": 19, "rows": 1, "gap": 4.2, "wander": 0.0})
    with open(ap, "w", encoding="utf-8") as f:
        json.dump(ad, f, ensure_ascii=False, indent=1)

    print(f"\nWave 3 complete: +{added} new PBR 3-Map models -> {len(idx)} total entries in index.json")


if __name__ == "__main__":
    main()
