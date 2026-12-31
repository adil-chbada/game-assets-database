#!/usr/bin/env python3
"""Wave 7 (v2.6.0) — 20 Premium Sculpted PBR 3-Map 3D Models for Kawakib (700 -> 720).

Features:
- Bespoke 256x256 / 128x128 patterned PBR 3-Map textures (Albedo + Sobel Normal + ORM)
  across 12 procedural material shaders (plate_armor, gold_filigree, zellige, stone_ashlar,
  wood_planks, fabric_weave, carbon_fiber, neon_circuit, bark, foliage, leather, glow_rune).
- True sculpted 3D geometry primitives with analytic smooth vertex normals:
  lathe_geom, bevel_box_geom, ellipsoid_geom, torus_geom, arch_geom (horseshoe & gothic),
  curved_blade_geom, galleon_hull_geom, billowing_sail_geom, pagoda_roof_geom.
- Full articulated rigs & Godot '-loop' animation clips for heroes, bosses, mount & props.
"""
import datetime
import io
import json
import math
import os
import random
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import make_wave3_assets as w3

ML = os.path.join(ROOT, "model_library")
TODAY = datetime.date.today().isoformat()
NOW_TS = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def _clamp8(v: float) -> int:
    return 0 if v < 0 else (255 if v > 255 else int(v))


def _q(ax: float, ay: float, az: float, deg: float) -> tuple[float, float, float, float]:
    r = math.radians(deg) * 0.5
    s = math.sin(r)
    return (ax * s, ay * s, az * s, math.cos(r))


def _qmul(q1, q2):
    x1, y1, z1, w1 = q1
    x2, y2, z2, w2 = q2
    return (
        w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
        w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
        w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
    )


# ---------------------------------------------------------------------------
# 1. Bespoke Patterned PBR 3-Map Procedural Texture Synthesizer
# ---------------------------------------------------------------------------

def make_patterned_pbr_maps(
    rgba: list[float],
    metallic: float,
    roughness: float,
    seed: int,
    pattern: str = "stone_ashlar",
    size: int = 256,
) -> tuple[bytes, bytes, bytes]:
    rng = random.Random(seed)
    w = h = size
    r0, g0, b0 = rgba[0] * 255.0, rgba[1] * 255.0, rgba[2] * 255.0

    # Pre-baked fast periodic value noise grid (32x32 bilinear)
    gn = 32
    grid = [[rng.random() for _ in range(gn)] for _ in range(gn)]

    def vnoise(u: float, v: float) -> float:
        fx = (u % 1.0) * gn
        fy = (v % 1.0) * gn
        x0 = int(fx) % gn
        y0 = int(fy) % gn
        x1 = (x0 + 1) % gn
        y1 = (y0 + 1) % gn
        tx = fx - math.floor(fx)
        ty = fy - math.floor(fy)
        tx = tx * tx * (3.0 - 2.0 * tx)
        ty = ty * ty * (3.0 - 2.0 * ty)
        a = grid[y0][x0] * (1.0 - tx) + grid[y0][x1] * tx
        b = grid[y1][x0] * (1.0 - tx) + grid[y1][x1] * tx
        return a * (1.0 - ty) + b * ty

    def fbm(u: float, v: float) -> float:
        return 0.55 * vnoise(u, v) + 0.30 * vnoise(u * 2.0 + 0.17, v * 2.0 + 0.31) + 0.15 * vnoise(u * 4.0 + 0.43, v * 4.0 + 0.19)

    hf = [[0.5] * w for _ in range(h)]
    albedo = Image.new("RGB", (w, h))
    apx = albedo.load()
    rmod = [[0.0] * w for _ in range(h)]
    mmod = [[0.0] * w for _ in range(h)]

    for y in range(h):
        v = y / h
        for x in range(w):
            u = x / w
            n = fbm(u, v)
            dr, dg, db = 0.0, 0.0, 0.0
            hv = 0.5 + (n - 0.5) * 0.25
            rv = 0.0
            mv = 0.0

            if pattern == "plate_armor":
                # Brushed vertical steel sheen + beveled panel seam + corner rivets
                brush = math.sin(u * math.tau * 36.0 + n * 4.0) * 0.06
                bx = min(u % 0.5, 0.5 - (u % 0.5))
                by = min(v % 0.5, 0.5 - (v % 0.5))
                seam = -0.35 if (bx < 0.014 or by < 0.014) else 0.0
                # Corner rivets near panel intersections
                rx_d = ((u + 0.05) % 0.5) - 0.05
                ry_d = ((v + 0.05) % 0.5) - 0.05
                riv = 0.28 if (rx_d * rx_d + ry_d * ry_d) < 0.00045 else 0.0
                hv = 0.55 + brush + seam + riv + (n - 0.5) * 0.12
                shade = (hv - 0.5) * 44.0
                dr = dg = db = shade
                rv = 0.25 if seam < 0 else -0.06 * brush

            elif pattern == "gold_filigree":
                # Ornate embossed gold scrolls & filigree medallion
                ang = math.atan2((v % 0.5) - 0.25, (u % 0.5) - 0.25)
                rad = math.hypot((u % 0.5) - 0.25, (v % 0.5) - 0.25)
                ring = math.sin(rad * 48.0) * math.cos(ang * 8.0)
                emboss = 0.28 if ring > 0.25 else -0.10
                hv = 0.5 + emboss + (n - 0.5) * 0.18
                dr = (hv - 0.5) * 52.0
                dg = (hv - 0.5) * 42.0
                db = (hv - 0.5) * 18.0
                rv = -0.10 if emboss > 0 else 0.14

            elif pattern == "zellige":
                # Moroccan 8-point geometric mosaic star tiles
                cu = (u * 4.0) % 1.0 - 0.5
                cv = (v * 4.0) % 1.0 - 0.5
                d1 = max(abs(cu), abs(cv))
                d2 = (abs(cu) + abs(cv)) * 0.7071
                star = min(d1, d2)
                grout = abs(star - 0.31) < 0.025 or abs(cu) > 0.47 or abs(cv) > 0.47
                if grout:
                    hv = 0.22
                    dr, dg, db = 215 - r0, 208 - g0, 194 - b0
                    rv = 0.45
                elif star < 0.31:
                    hv = 0.76 + (n - 0.5) * 0.08
                    # Rich cobalt/turquoise star center
                    dr, dg, db = (n - 0.5) * 20.0, (n - 0.5) * 22.0, (n - 0.5) * 24.0
                    rv = -0.12
                else:
                    hv = 0.68 + (n - 0.5) * 0.08
                    # Warm ivory / emerald secondary cross tile
                    dr = (232 - r0) * 0.65
                    dg = (224 - g0) * 0.65
                    db = (206 - b0) * 0.65

            elif pattern == "stone_ashlar":
                # Offset carved limestone / cathedral ashlar blocks with weathered mortar
                row = int(v * 6.0)
                bu = (u * 3.0 + (0.5 if row % 2 else 0.0)) % 1.0
                bv = (v * 6.0) % 1.0
                mortar = bu < 0.04 or bv < 0.06
                bevel = min(bu, 1.0 - bu, bv, 1.0 - bv)
                hv = 0.18 if mortar else (0.52 + min(0.18, bevel * 1.4) + (n - 0.5) * 0.30)
                shade = -38.0 if mortar else (n - 0.5) * 42.0 + ((row * 37) % 13 - 6) * 1.8
                dr, dg, db = shade, shade * 0.98, shade * 0.93
                rv = 0.22 if mortar else (0.5 - n) * 0.14

            elif pattern == "wood_planks":
                # Rich cedar/oak plank grain + bevel grooves
                plank = int(u * 5.0)
                pu = (u * 5.0) % 1.0
                grain = math.sin((v * 14.0 + fbm(u * 2.0, v * 0.5) * 3.5) * math.pi) * 0.16
                seam = pu < 0.035 or pu > 0.965
                hv = 0.16 if seam else (0.56 + grain + (n - 0.5) * 0.14)
                pvar = ((plank * 29) % 11 - 5) * 3.2
                shade = -45.0 if seam else grain * 48.0 + pvar + (n - 0.5) * 20.0
                dr, dg, db = shade, shade * 0.78, shade * 0.56
                rv = 0.25 if seam else -grain * 0.25

            elif pattern == "fabric_weave":
                # Woven cloth twill with subtle fold shading
                twill = math.sin((u * 48.0 + v * 48.0) * math.pi) * 0.10 + math.sin((u * 48.0 - v * 48.0) * math.pi) * 0.06
                fold = math.sin(u * math.tau * 2.0 + n * 1.4) * 0.18
                hv = 0.5 + twill + fold * 0.45
                shade = fold * 36.0 + twill * 22.0 + (n - 0.5) * 18.0
                dr = dg = db = shade

            elif pattern == "carbon_fiber":
                # Tight high-tech diagonal carbon weave
                cx = int(u * 32.0)
                cy = int(v * 32.0)
                diag = (cx + cy) % 2 == 0
                sub = (u * 32.0) % 1.0 if diag else (v * 32.0) % 1.0
                ridge = math.sin(sub * math.pi)
                hv = 0.42 + ridge * 0.26 + (0.06 if diag else -0.06)
                shade = (ridge - 0.5) * 30.0 + (10.0 if diag else -10.0)
                dr = dg = db = shade
                rv = -0.10 if diag else 0.08

            elif pattern == "neon_circuit":
                # Dark cyber armor paneling + crisp glowing circuit traces
                gu = (u * 4.0) % 1.0
                gv = (v * 4.0) % 1.0
                trace = (abs(gu - 0.5) < 0.028 and gv > 0.18) or (abs(gv - 0.18) < 0.028 and gu > 0.18 and gu < 0.82)
                pad = math.hypot(gu - 0.5, gv - 0.82) < 0.075
                if trace or pad:
                    hv = 0.85
                    dr = (255 - r0) * 0.55
                    dg = (255 - g0) * 0.55
                    db = (255 - b0) * 0.55
                    rv = -0.35
                else:
                    hv = 0.42 + (n - 0.5) * 0.15
                    dr = dg = db = (n - 0.5) * 24.0

            elif pattern == "bark":
                # Deep vertical furrowed organic tree bark
                furrow = math.sin(u * math.tau * 11.0 + fbm(u * 2.0, v * 3.0) * 5.0)
                hv = 0.5 + furrow * 0.34 + (n - 0.5) * 0.22
                shade = furrow * 34.0 + (n - 0.5) * 28.0
                dr, dg, db = shade, shade * 0.92, shade * 0.78
                # Subtle moss patches in valleys
                if furrow < -0.45 and n > 0.58:
                    dr -= 18.0
                    dg += 16.0
                    db -= 12.0

            elif pattern == "foliage":
                # Rich multi-layered leaf / blossom cluster texture
                c1 = math.sin(u * math.tau * 7.0 + n * 4.0) * math.cos(v * math.tau * 7.0 - n * 3.0)
                hv = 0.5 + c1 * 0.28 + (n - 0.5) * 0.30
                dr = c1 * 26.0 + (n - 0.5) * 32.0
                dg = c1 * 34.0 + (n - 0.5) * 36.0
                db = c1 * 22.0 + (n - 0.5) * 26.0

            elif pattern == "leather":
                # Pebbled saddle/armor leather with border stitching
                peb = math.sin(u * math.tau * 22.0 + n * 5.0) * math.sin(v * math.tau * 22.0 + n * 5.0)
                stitch = (abs(u - 0.08) < 0.012 or abs(u - 0.92) < 0.012) and ((int(v * 24.0) % 2) == 0)
                hv = 0.78 if stitch else (0.5 + peb * 0.14 + (n - 0.5) * 0.18)
                shade = 38.0 if stitch else (peb * 18.0 + (n - 0.5) * 24.0)
                dr, dg, db = shade, shade * 0.88, shade * 0.72

            elif pattern == "glow_rune":
                # Luminous radial energy crystal / stained glass rose pattern
                rad = math.hypot(u - 0.5, v - 0.5)
                ang = math.atan2(v - 0.5, u - 0.5)
                petals = math.sin(ang * 8.0) * 0.15 + math.cos(rad * 26.0) * 0.20
                hv = 0.6 + petals
                boost = max(0.0, 1.0 - rad * 1.6) * 55.0 + petals * 35.0
                dr = dg = db = boost
                rv = -0.20

            else:
                shade = (n - 0.5) * 36.0
                dr = dg = db = shade

            hf[y][x] = max(0.0, min(1.0, hv))
            rmod[y][x] = rv
            mmod[y][x] = mv
            apx[x, y] = (_clamp8(r0 + dr), _clamp8(g0 + dg), _clamp8(b0 + db))

    # Sobel normal map + ORM (R=AO, G=Roughness, B=Metallic)
    nimg = Image.new("RGB", (w, h))
    npx = nimg.load()
    orm = Image.new("RGB", (w, h))
    opx = orm.load()
    strength = 3.2 if pattern in ("stone_ashlar", "bark", "wood_planks", "gold_filigree") else 2.2
    for y in range(h):
        ym, yp = (y - 1) % h, (y + 1) % h
        for x in range(w):
            xm, xp = (x - 1) % w, (x + 1) % w
            dx = (
                (hf[ym][xp] + 2.0 * hf[y][xp] + hf[yp][xp])
                - (hf[ym][xm] + 2.0 * hf[y][xm] + hf[yp][xm])
            ) * 0.25 * strength
            dy = (
                (hf[yp][xm] + 2.0 * hf[yp][x] + hf[yp][xp])
                - (hf[ym][xm] + 2.0 * hf[ym][x] + hf[ym][xp])
            ) * 0.25 * strength
            dz = 1.0
            ln = math.sqrt(dx * dx + dy * dy + dz * dz)
            nx, ny, nz = -dx / ln, -dy / ln, dz / ln
            npx[x, y] = (_clamp8((nx * 0.5 + 0.5) * 255.0), _clamp8((ny * 0.5 + 0.5) * 255.0), _clamp8((nz * 0.5 + 0.5) * 255.0))
            ao = max(0.45, min(1.0, 0.72 + hf[y][x] * 0.35))
            rv = max(0.06, min(0.98, roughness + rmod[y][x] + (0.5 - hf[y][x]) * 0.14))
            mv = max(0.0, min(1.0, metallic + mmod[y][x]))
            opx[x, y] = (_clamp8(ao * 255.0), _clamp8(rv * 255.0), _clamp8(mv * 255.0))

    def to_png(im: Image.Image) -> bytes:
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    return to_png(albedo), to_png(nimg), to_png(orm)


class PremiumBuilder(w3.GlbPbrBuilder):
    """Upgraded glTF 2.0 PBR 3-Map builder supporting patterned 256x256/128x128 maps."""

    def __init__(self, mid: str, style: str = "realistic", default_tex_size: int = 256):
        super().__init__(mid, style)
        self.default_tex_size = default_tex_size
        self.vram_tex_bytes = 0

    def add_mat(
        self,
        name: str,
        rgba: list[float],
        metallic: float = 0.0,
        roughness: float = 0.7,
        emissive: list[float] | None = None,
        pattern: str = "stone_ashlar",
        tex_size: int | None = None,
    ) -> int:
        sz = tex_size or self.default_tex_size
        seed = abs(hash((self.mid, name, pattern))) % 100000
        a_png, n_png, mr_png = make_patterned_pbr_maps(rgba, metallic, roughness, seed, pattern=pattern, size=sz)
        t_alb = self._add_tex(a_png)
        t_nrm = self._add_tex(n_png)
        t_mr = self._add_tex(mr_png)
        self.vram_tex_bytes += 3 * sz * sz * 4
        m = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorTexture": {"index": t_alb},
                "baseColorFactor": [1.0, 1.0, 1.0, rgba[3] if len(rgba) > 3 else 1.0],
                "metallicFactor": 1.0,
                "roughnessFactor": 1.0,
                "metallicRoughnessTexture": {"index": t_mr},
            },
            "normalTexture": {"index": t_nrm, "scale": 0.9 if self.style == "realistic" else 0.55},
            "occlusionTexture": {"index": t_mr, "strength": 0.65},
            "doubleSided": True,
        }
        if emissive:
            m["emissiveFactor"] = emissive
        idx = len(self.materials)
        self.materials.append(m)
        return idx

    def add_mesh(self, name: str, parts: list[tuple], translation=(0, 0, 0), parent=None) -> int:
        # Batch geometry by material per node to minimize draw calls (1 surface per material!)
        by_mat: dict[int, list] = {}
        for g, m in parts:
            by_mat.setdefault(m, []).append(g)
        merged = [(*w3.merge_parts(geoms), m) for m, geoms in by_mat.items()]
        return self.add_mesh_node(name, merged, translation=translation, parent=parent)


# ---------------------------------------------------------------------------
# 2. True Sculpted 3D Geometry Primitives (Smooth Normals + Clean UVs)
# ---------------------------------------------------------------------------

def transform_geom(geom, rx: float = 0.0, ry: float = 0.0, rz: float = 0.0, tx: float = 0.0, ty: float = 0.0, tz: float = 0.0):
    """Rotate (degrees XYZ) and translate any (pos, nrm, uvs, idx) mesh."""
    pos, nrm, uvs, idx = geom
    ax, ay, az = math.radians(rx), math.radians(ry), math.radians(rz)
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    cz, sz = math.cos(az), math.sin(az)

    def rot(x, y, z):
        # X
        y1 = y * cx - z * sx
        z1 = y * sx + z * cx
        # Y
        x2 = x * cy + z1 * sy
        z2 = -x * sy + z1 * cy
        # Z
        x3 = x2 * cz - y1 * sz
        y3 = x2 * sz + y1 * cz
        return (x3, y3, z2)

    npos = []
    nnrm = []
    for p, n in zip(pos, nrm):
        rp = rot(*p)
        rn = rot(*n)
        npos.append((rp[0] + tx, rp[1] + ty, rp[2] + tz))
        nnrm.append(rn)
    return npos, nnrm, list(uvs), list(idx)


def ellipsoid_geom(rx: float, ry: float, rz: float, segs: int = 16, rings: int = 10, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    pos, nrm, uvs, idx = [], [], [], []
    for j in range(rings + 1):
        v = j / rings
        phi = v * math.pi
        sp, cp = math.sin(phi), math.cos(phi)
        for i in range(segs + 1):
            u = i / segs
            th = u * math.tau
            dx, dy, dz = sp * math.cos(th), cp, sp * math.sin(th)
            pos.append((cx + rx * dx, cy + ry * dy, cz + rz * dz))
            nx, ny, nz = dx / max(rx, 1e-4), dy / max(ry, 1e-4), dz / max(rz, 1e-4)
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nrm.append((nx / ln, ny / ln, nz / ln))
            uvs.append((u, v))
    row = segs + 1
    for j in range(rings):
        for i in range(segs):
            a = j * row + i
            b = a + row
            idx.extend([a, a + 1, b, a + 1, b + 1, b])
    return pos, nrm, uvs, idx


def lathe_geom(profile: list[tuple[float, float]], segs: int = 18, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0, cap_bot: bool = True, cap_top: bool = True):
    """Revolve a 2D (radius, y) profile smoothly around the Y axis with analytic smooth normals."""
    pos, nrm, uvs, idx = [], [], [], []
    n_p = len(profile)
    # Compute smooth profile normals in (r, y) plane
    p_nrm = []
    for k in range(n_p):
        r_prev, y_prev = profile[max(0, k - 1)]
        r_next, y_next = profile[min(n_p - 1, k + 1)]
        dr = r_next - r_prev
        dy = y_next - y_prev
        # Outward normal for ascending y is (dy, -dr)
        ln = math.hypot(dy, dr) or 1.0
        p_nrm.append((dy / ln, -dr / ln))

    v_coords = [0.0]
    for k in range(1, n_p):
        v_coords.append(v_coords[-1] + math.hypot(profile[k][0] - profile[k - 1][0], profile[k][1] - profile[k - 1][1]))
    total_v = v_coords[-1] or 1.0

    for k, (r, y) in enumerate(profile):
        nr, ny = p_nrm[k]
        v = 1.0 - v_coords[k] / total_v
        for i in range(segs + 1):
            u = i / segs
            th = u * math.tau
            c, s = math.cos(th), math.sin(th)
            pos.append((cx + r * c, cy + y, cz + r * s))
            nrm.append((nr * c, ny, nr * s))
            uvs.append((u, v))

    row = segs + 1
    for k in range(n_p - 1):
        for i in range(segs):
            a = k * row + i
            b = a + row
            idx.extend([a, b + 1, a + 1, a, b, b + 1])

    # Optional bottom & top flat caps
    if cap_bot and profile[0][0] > 1e-4:
        r0, y0 = profile[0]
        ctr = len(pos)
        pos.append((cx, cy + y0, cz))
        nrm.append((0.0, -1.0, 0.0))
        uvs.append((0.5, 0.5))
        for i in range(segs):
            th = i * math.tau / segs
            pos.append((cx + r0 * math.cos(th), cy + y0, cz + r0 * math.sin(th)))
            nrm.append((0.0, -1.0, 0.0))
            uvs.append((0.5 + 0.5 * math.cos(th), 0.5 + 0.5 * math.sin(th)))
        for i in range(segs):
            idx.extend([ctr, ctr + 1 + i, ctr + 1 + ((i + 1) % segs)])
    if cap_top and profile[-1][0] > 1e-4:
        rt, yt = profile[-1]
        ctr = len(pos)
        pos.append((cx, cy + yt, cz))
        nrm.append((0.0, 1.0, 0.0))
        uvs.append((0.5, 0.5))
        for i in range(segs):
            th = i * math.tau / segs
            pos.append((cx + rt * math.cos(th), cy + yt, cz + rt * math.sin(th)))
            nrm.append((0.0, 1.0, 0.0))
            uvs.append((0.5 + 0.5 * math.cos(th), 0.5 + 0.5 * math.sin(th)))
        for i in range(segs):
            idx.extend([ctr, ctr + 1 + ((i + 1) % segs), ctr + 1 + i])
    return pos, nrm, uvs, idx


def torus_geom(R: float, r: float, segs: int = 20, tube_segs: int = 10, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0, axis: str = "y"):
    pos, nrm, uvs, idx = [], [], [], []
    for i in range(segs + 1):
        u = i / segs
        th = u * math.tau
        ct, st = math.cos(th), math.sin(th)
        for j in range(tube_segs + 1):
            v = j / tube_segs
            ph = v * math.tau
            cp, sp = math.cos(ph), math.sin(ph)
            x = (R + r * cp) * ct
            y = r * sp
            z = (R + r * cp) * st
            nx, ny, nz = cp * ct, sp, cp * st
            if axis == "x":
                x, y, z = y, x, z
                nx, ny, nz = ny, nx, nz
            elif axis == "z":
                x, y, z = x, z, y
                nx, ny, nz = nx, nz, ny
            pos.append((cx + x, cy + y, cz + z))
            nrm.append((nx, ny, nz))
            uvs.append((u * 2.0, v))
    row = tube_segs + 1
    for i in range(segs):
        for j in range(tube_segs):
            a = i * row + j
            b = a + row
            idx.extend([a, a + 1, b, a + 1, b + 1, b])
    return pos, nrm, uvs, idx


def bevel_box_geom(sx: float, sy: float, sz: float, bevel: float = 0.035, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    """True chamfered box (main slab + beveled inset top/bottom/side steps) for crisp architectural & armor highlights."""
    bv = min(bevel, sx * 0.22, sy * 0.22, sz * 0.22)
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    ix, iy, iz = hx - bv, hy - bv, hz - bv
    # Build via 4-ring extruded profile along Y: bottom cap, lower bevel, upper bevel, top cap
    rings = [
        (-hy, ix, iz),
        (-iy, hx, hz),
        (iy, hx, hz),
        (hy, ix, iz),
    ]
    # 8-vertex chamfered octagon cross-section per ring
    def oct_pts(rx, rz):
        dx = min(bv, rx * 0.45)
        dz = min(bv, rz * 0.45)
        return [
            (rx - dx, rz), (rx, rz - dz),
            (rx, -rz + dz), (rx - dx, -rz),
            (-rx + dx, -rz), (-rx, -rz + dz),
            (-rx, rz - dz), (-rx + dx, rz),
        ]

    pos, nrm, uvs, idx = [], [], [], []
    ring_verts = [oct_pts(rx, rz) for (_, rx, rz) in rings]
    n_s = 8
    for rk in range(len(rings) - 1):
        y0 = rings[rk][0]
        y1 = rings[rk + 1][0]
        pts0 = ring_verts[rk]
        pts1 = ring_verts[rk + 1]
        for i in range(n_s):
            j = (i + 1) % n_s
            p0 = (pts0[i][0] + cx, y0 + cy, pts0[i][1] + cz)
            p1 = (pts0[j][0] + cx, y0 + cy, pts0[j][1] + cz)
            p2 = (pts1[j][0] + cx, y1 + cy, pts1[j][1] + cz)
            p3 = (pts1[i][0] + cx, y1 + cy, pts1[i][1] + cz)
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            n = (nx / ln, ny / ln, nz / ln)
            b = len(pos)
            pos.extend([p0, p1, p2, p3])
            nrm.extend([n, n, n, n])
            u0, u1 = i / n_s, (i + 1) / n_s
            v0, v1 = rk / 3.0, (rk + 1) / 3.0
            uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
            idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])
    # Top & bottom caps
    for cap_idx, ny_s in [(0, -1.0), (3, 1.0)]:
        y = rings[cap_idx][0] + cy
        pts = ring_verts[cap_idx]
        ctr = len(pos)
        pos.append((cx, y, cz))
        nrm.append((0.0, ny_s, 0.0))
        uvs.append((0.5, 0.5))
        for px, pz in pts:
            pos.append((px + cx, y, pz + cz))
            nrm.append((0.0, ny_s, 0.0))
            uvs.append((0.5 + px / max(sx, 1e-4), 0.5 + pz / max(sz, 1e-4)))
        for i in range(n_s):
            n1 = ctr + 1 + i
            n2 = ctr + 1 + ((i + 1) % n_s)
            if ny_s > 0:
                idx.extend([ctr, n2, n1])
            else:
                idx.extend([ctr, n1, n2])
    return pos, nrm, uvs, idx


def arch_geom(
    radius: float,
    thickness: float,
    depth: float,
    start_deg: float = -24.0,
    end_deg: float = 204.0,
    segs: int = 16,
    cx: float = 0.0,
    cy: float = 0.0,
    cz: float = 0.0,
    pointed: float = 0.0,
):
    """True curved Moroccan horseshoe arch (start=-24, end=204) or Gothic pointed arch (pointed>0)."""
    r_in = radius
    r_out = radius + thickness
    hd = depth * 0.5
    pos, nrm, uvs, idx = [], [], [], []

    def pt(ang_deg: float, r: float):
        a = math.radians(ang_deg)
        x = math.cos(a) * r
        y = math.sin(a) * r
        if pointed > 0.0 and y > 0.0:
            # Pointed Gothic lancet pinch toward apex
            apex = max(0.0, math.sin(a)) ** 2.2
            y += pointed * r * apex
        return x, y

    pts_in = [pt(start_deg + (end_deg - start_deg) * i / segs, r_in) for i in range(segs + 1)]
    pts_out = [pt(start_deg + (end_deg - start_deg) * i / segs, r_out) for i in range(segs + 1)]

    def add_quad(p0, p1, p2, p3, u0, u1):
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        n = (nx / ln, ny / ln, nz / ln)
        b = len(pos)
        pos.extend([p0, p1, p2, p3])
        nrm.extend([n, n, n, n])
        uvs.extend([(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)])
        idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])

    for i in range(segs):
        u0, u1 = i / segs, (i + 1) / segs
        ix0, iy0 = pts_in[i]
        ix1, iy1 = pts_in[i + 1]
        ox0, oy0 = pts_out[i]
        ox1, oy1 = pts_out[i + 1]
        # Front face (+Z)
        add_quad((cx + ix0, cy + iy0, cz + hd), (cx + ox0, cy + oy0, cz + hd), (cx + ox1, cy + oy1, cz + hd), (cx + ix1, cy + iy1, cz + hd), u0, u1)
        # Back face (-Z)
        add_quad((cx + ox0, cy + oy0, cz - hd), (cx + ix0, cy + iy0, cz - hd), (cx + ix1, cy + iy1, cz - hd), (cx + ox1, cy + oy1, cz - hd), u0, u1)
        # Outer rim
        add_quad((cx + ox0, cy + oy0, cz + hd), (cx + ox0, cy + oy0, cz - hd), (cx + ox1, cy + oy1, cz - hd), (cx + ox1, cy + oy1, cz + hd), u0, u1)
        # Inner soffit
        add_quad((cx + ix0, cy + iy0, cz - hd), (cx + ix0, cy + iy0, cz + hd), (cx + ix1, cy + iy1, cz + hd), (cx + ix1, cy + iy1, cz - hd), u0, u1)
    return pos, nrm, uvs, idx


def curved_blade_geom(length: float, width: float, thick: float, curve: float = 0.14, segs: int = 10, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    """Diamond-section tapered curved sword / katana / scimitar blade extending along +Y."""
    pos, nrm, uvs, idx = [], [], [], []
    rings = []
    for k in range(segs + 1):
        t = k / segs
        y = t * length
        w = width * (1.0 - 0.15 * t if t < 0.82 else max(0.02, (1.0 - t) / 0.18 * 0.85))
        th = thick * (1.0 - 0.72 * t)
        z_off = curve * (t * t) * length
        # Diamond cross-section: front edge (+z), right ridge (+x), back edge (-z), left ridge (-x)
        rings.append([
            (cx, cy + y, cz + z_off + w * 0.5),
            (cx + th * 0.5, cy + y, cz + z_off),
            (cx, cy + y, cz + z_off - w * 0.5),
            (cx - th * 0.5, cy + y, cz + z_off),
        ])
    for k in range(segs):
        r0, r1 = rings[k], rings[k + 1]
        v0, v1 = k / segs, (k + 1) / segs
        for i in range(4):
            j = (i + 1) % 4
            p0, p1, p2, p3 = r0[i], r0[j], r1[j], r1[i]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            n = (nx / ln, ny / ln, nz / ln)
            b = len(pos)
            pos.extend([p0, p1, p2, p3])
            nrm.extend([n, n, n, n])
            uvs.extend([(i / 4.0, v0), ((i + 1) / 4.0, v0), ((i + 1) / 4.0, v1), (i / 4.0, v1)])
            idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])
    return pos, nrm, uvs, idx


def galleon_hull_geom(length: float = 9.0, beam: float = 2.8, height: float = 2.2):
    """Curved multi-station royal galleon ship hull with tapered bow prow & raised stern castle."""
    pos, nrm, uvs, idx = [], [], [], []
    # Longitudinal stations from stern (t=0, z=-L/2) to bow (t=1, z=+L/2)
    stations = [
        (-0.50, 0.58, 0.35, 1.38),
        (-0.36, 0.85, 0.14, 1.18),
        (-0.14, 1.00, 0.00, 0.96),
        (0.14, 0.98, 0.00, 0.98),
        (0.36, 0.72, 0.10, 1.12),
        (0.50, 0.08, 0.42, 1.32),
    ]
    # 7 cross-section ribs from port gunwale -> keel -> starboard gunwale
    cross = [(-1.0, 1.0), (-1.04, 0.62), (-0.75, 0.20), (0.0, 0.0), (0.75, 0.20), (1.04, 0.62), (1.0, 1.0)]
    grid = []
    for tz, w_fac, y_bot, y_top in stations:
        z = tz * length
        row = []
        for cx_f, cy_f in cross:
            x = cx_f * (beam * 0.5) * w_fac
            y = (y_bot + cy_f * (y_top - y_bot)) * height
            row.append((x, y, z))
        grid.append(row)

    def add_quad(p0, p1, p2, p3, u0, u1, v0, v1):
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        n = (nx / ln, ny / ln, nz / ln)
        b = len(pos)
        pos.extend([p0, p1, p2, p3])
        nrm.extend([n, n, n, n])
        uvs.extend([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])

    for s in range(len(grid) - 1):
        v0, v1 = s / (len(grid) - 1), (s + 1) / (len(grid) - 1)
        for c in range(len(cross) - 1):
            u0, u1 = c / (len(cross) - 1), (c + 1) / (len(cross) - 1)
            add_quad(grid[s][c], grid[s + 1][c], grid[s + 1][c + 1], grid[s][c + 1], u0, u1, v0, v1)
        # Main deck top cover between port & starboard gunwales
        add_quad(grid[s][0], grid[s][-1], grid[s + 1][-1], grid[s + 1][0], 0.0, 1.0, v0, v1)
    # Transom stern plate
    st0 = grid[0]
    for c in range(len(cross) // 2):
        add_quad(st0[c], st0[c + 1], st0[len(cross) - 2 - c], st0[len(cross) - 1 - c], 0.0, 1.0, 0.0, 1.0)
    return pos, nrm, uvs, idx


def billowing_sail_geom(w: float, h: float, bulge: float = 0.45, segs_u: int = 8, segs_v: int = 6, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    """Wind-filled curved sail mesh bulging forward (+Z)."""
    pos, nrm, uvs, idx = [], [], [], []
    for j in range(segs_v + 1):
        v = j / segs_v
        y = cy + (0.5 - v) * h
        # Slightly wider at bottom
        w_cur = w * (0.86 + 0.14 * v)
        sv = math.sin(v * math.pi)
        for i in range(segs_u + 1):
            u = i / segs_u
            x = cx + (u - 0.5) * w_cur
            su = math.sin(u * math.pi)
            z = cz + bulge * sv * (0.55 + 0.45 * su)
            dz_du = bulge * sv * 0.45 * math.pi * math.cos(u * math.pi) / max(w_cur, 1e-4)
            dz_dv = bulge * math.pi * math.cos(v * math.pi) * (0.55 + 0.45 * su) / max(h, 1e-4)
            nx, ny, nz = -dz_du, dz_dv, 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            pos.append((x, y, z))
            nrm.append((nx / ln, ny / ln, nz / ln))
            uvs.append((u, v))
    row = segs_u + 1
    for j in range(segs_v):
        for i in range(segs_u):
            a = j * row + i
            b = a + row
            idx.extend([a, a + 1, b, a + 1, b + 1, b])
    return pos, nrm, uvs, idx


def pagoda_roof_geom(w: float, d: float, h: float, curl: float = 0.28, rings: int = 5, cx: float = 0.0, cy: float = 0.0, cz: float = 0.0):
    """Authentic sweeping upturned curved Japanese pagoda roof tier."""
    pos, nrm, uvs, idx = [], [], [], []
    # Concentric square rings from outer upturned eaves (t=0) to upper collar (t=1)
    levels = []
    for k in range(rings + 1):
        t = k / rings
        # Radius narrows inward as t goes 0 -> 1
        rx = (w * 0.5) * (1.0 - 0.58 * t)
        rz = (d * 0.5) * (1.0 - 0.58 * t)
        # Concave pagoda slope with upturned corner eaves
        y_base = cy + h * (t ** 1.45)
        corner_lift = curl * ((1.0 - t) ** 2.0)
        # 8-point perimeter (4 midpoints + 4 upturned corners)
        pts = [
            (cx - rx, y_base + corner_lift, cz + rz),
            (cx, y_base, cz + rz),
            (cx + rx, y_base + corner_lift, cz + rz),
            (cx + rx, y_base, cz),
            (cx + rx, y_base + corner_lift, cz - rz),
            (cx, y_base, cz - rz),
            (cx - rx, y_base + corner_lift, cz - rz),
            (cx - rx, y_base, cz),
        ]
        levels.append(pts)

    for k in range(rings):
        l0, l1 = levels[k], levels[k + 1]
        v0, v1 = k / rings, (k + 1) / rings
        for i in range(8):
            j = (i + 1) % 8
            p0, p1, p2, p3 = l0[i], l0[j], l1[j], l1[i]
            ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
            vx, vy, vz = p3[0] - p0[0], p3[1] - p0[1], p3[2] - p0[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            n = (nx / ln, ny / ln, nz / ln)
            b = len(pos)
            pos.extend([p0, p1, p2, p3])
            nrm.extend([n, n, n, n])
            uvs.extend([(i / 8.0, v0), ((i + 1) / 8.0, v0), ((i + 1) / 8.0, v1), (i / 8.0, v1)])
            idx.extend([b, b + 1, b + 2, b, b + 2, b + 3])
    return pos, nrm, uvs, idx


# ---------------------------------------------------------------------------
# 3. Shared Articulated Humanoid Animation Library (8 Rich Clips)
# ---------------------------------------------------------------------------

def add_hero_clips(b: PremiumBuilder, root, torso, head, arm_l, arm_r, leg_l, leg_r, cape=None, with_wave: bool = True):
    # idle (1.8s)
    idle_ch = [
        (torso, "translation", [0.0, 0.9, 1.8], [(0, 0.96, 0), (0, 0.995, 0), (0, 0.96, 0)]),
        (head, "rotation", [0.0, 0.9, 1.8], [_q(0, 1, 0, -4), _q(0, 1, 0, 5), _q(0, 1, 0, -4)]),
        (arm_l, "rotation", [0.0, 0.9, 1.8], [_q(0, 0, 1, 5), _q(0, 0, 1, 9), _q(0, 0, 1, 5)]),
        (arm_r, "rotation", [0.0, 0.9, 1.8], [_q(0, 0, 1, -5), _q(0, 0, 1, -9), _q(0, 0, 1, -5)]),
    ]
    if cape is not None:
        idle_ch.append((cape, "rotation", [0.0, 0.9, 1.8], [_q(1, 0, 0, 6), _q(1, 0, 0, 14), _q(1, 0, 0, 6)]))
    b.add_anim("idle", True, idle_ch)

    # walk (0.9s)
    walk_ch = [
        (torso, "translation", [0.0, 0.225, 0.45, 0.675, 0.9], [(0, 0.96, 0), (0, 1.00, 0), (0, 0.96, 0), (0, 1.00, 0), (0, 0.96, 0)]),
        (torso, "rotation", [0.0, 0.45, 0.9], [_q(0, 1, 0, -6), _q(0, 1, 0, 6), _q(0, 1, 0, -6)]),
        (leg_l, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, 28), _q(1, 0, 0, -28), _q(1, 0, 0, 28)]),
        (leg_r, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, -28), _q(1, 0, 0, 28), _q(1, 0, 0, -28)]),
        (arm_l, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, -22), _q(1, 0, 0, 22), _q(1, 0, 0, -22)]),
        (arm_r, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, 22), _q(1, 0, 0, -22), _q(1, 0, 0, 22)]),
    ]
    if cape is not None:
        walk_ch.append((cape, "rotation", [0.0, 0.45, 0.9], [_q(1, 0, 0, 14), _q(1, 0, 0, 26), _q(1, 0, 0, 14)]))
    b.add_anim("walk", True, walk_ch)

    # run (0.56s)
    run_ch = [
        (torso, "translation", [0.0, 0.14, 0.28, 0.42, 0.56], [(0, 0.94, 0), (0, 1.03, 0), (0, 0.94, 0), (0, 1.03, 0), (0, 0.94, 0)]),
        (torso, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, 12), _q(1, 0, 0, 15), _q(1, 0, 0, 12)]),
        (leg_l, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, 48), _q(1, 0, 0, -45), _q(1, 0, 0, 48)]),
        (leg_r, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, -45), _q(1, 0, 0, 48), _q(1, 0, 0, -45)]),
        (arm_l, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, -44), _q(1, 0, 0, 44), _q(1, 0, 0, -44)]),
        (arm_r, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, 44), _q(1, 0, 0, -44), _q(1, 0, 0, 44)]),
    ]
    if cape is not None:
        run_ch.append((cape, "rotation", [0.0, 0.28, 0.56], [_q(1, 0, 0, 32), _q(1, 0, 0, 48), _q(1, 0, 0, 32)]))
    b.add_anim("run", True, run_ch)

    # jump (0.75s)
    b.add_anim("jump", False, [
        (root, "translation", [0.0, 0.32, 0.75], [(0, 0, 0), (0, 0.55, 0), (0, 0, 0)]),
        (leg_l, "rotation", [0.0, 0.32, 0.75], [_q(1, 0, 0, 0), _q(1, 0, 0, 34), _q(1, 0, 0, 0)]),
        (leg_r, "rotation", [0.0, 0.32, 0.75], [_q(1, 0, 0, 0), _q(1, 0, 0, -24), _q(1, 0, 0, 0)]),
        (arm_l, "rotation", [0.0, 0.32, 0.75], [_q(1, 0, 0, 0), _q(1, 0, 0, -55), _q(1, 0, 0, 0)]),
        (arm_r, "rotation", [0.0, 0.32, 0.75], [_q(1, 0, 0, 0), _q(1, 0, 0, -55), _q(1, 0, 0, 0)]),
    ])

    # attack (0.72s)
    b.add_anim("attack", False, [
        (torso, "rotation", [0.0, 0.20, 0.44, 0.72], [_q(0, 1, 0, 0), _q(0, 1, 0, -28), _q(0, 1, 0, 34), _q(0, 1, 0, 0)]),
        (arm_r, "rotation", [0.0, 0.20, 0.44, 0.72], [_q(1, 0, 0, 0), _q(1, 0, 0, -125), _q(1, 0, 0, 48), _q(1, 0, 0, 0)]),
        (arm_l, "rotation", [0.0, 0.20, 0.44, 0.72], [_q(1, 0, 0, 0), _q(1, 0, 0, 22), _q(1, 0, 0, -35), _q(1, 0, 0, 0)]),
    ])

    # hit (0.45s)
    b.add_anim("hit", False, [
        (torso, "rotation", [0.0, 0.16, 0.45], [_q(1, 0, 0, 0), _q(1, 0, 0, -26), _q(1, 0, 0, 0)]),
        (head, "rotation", [0.0, 0.16, 0.45], [_q(1, 0, 0, 0), _q(1, 0, 0, -18), _q(1, 0, 0, 0)]),
    ])

    # death (0.85s)
    b.add_anim("death", False, [
        (root, "rotation", [0.0, 0.40, 0.85], [_q(1, 0, 0, 0), _q(1, 0, 0, -48), _q(1, 0, 0, -88)]),
        (root, "translation", [0.0, 0.85], [(0, 0, 0), (0, 0.16, 0)]),
        (arm_l, "rotation", [0.0, 0.85], [_q(0, 0, 1, 0), _q(0, 0, 1, 45)]),
        (arm_r, "rotation", [0.0, 0.85], [_q(0, 0, 1, 0), _q(0, 0, 1, -45)]),
    ])

    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 1.8},
        "walk": {"loop": True, "speed": 1.8, "seconds": 0.9},
        "run": {"loop": True, "speed": 4.8, "seconds": 0.56},
        "jump": {"loop": False, "speed": 0.0, "seconds": 0.75},
        "attack": {"loop": False, "speed": 0.0, "seconds": 0.72},
        "hit": {"loop": False, "speed": 0.0, "seconds": 0.45},
        "death": {"loop": False, "speed": 0.0, "seconds": 0.85},
    }
    if with_wave:
        b.add_anim("wave", False, [
            (arm_l, "rotation", [0.0, 0.25, 0.5, 0.75, 1.0], [_q(0, 0, 1, 8), _q(0, 0, 1, 145), _q(0, 0, 1, 120), _q(0, 0, 1, 148), _q(0, 0, 1, 8)]),
            (head, "rotation", [0.0, 0.5, 1.0], [_q(0, 0, 1, 0), _q(0, 0, 1, -10), _q(0, 0, 1, 0)]),
        ])
        clips["wave"] = {"loop": False, "speed": 0.0, "seconds": 1.0}
    return clips


# ---------------------------------------------------------------------------
# 4. All 20 Premium Sculpted Models
# ---------------------------------------------------------------------------

def build_royal_paladin():
    b = PremiumBuilder("royal_paladin", "realistic", 256)
    m_steel = b.add_mat("plate_steel", [0.76, 0.80, 0.86, 1.0], 0.88, 0.24, pattern="plate_armor")
    m_gold = b.add_mat("royal_gold", [0.90, 0.72, 0.24, 1.0], 0.90, 0.22, pattern="gold_filigree")
    m_velvet = b.add_mat("crimson_cape", [0.64, 0.11, 0.15, 1.0], 0.05, 0.78, pattern="fabric_weave")
    m_leather = b.add_mat("leather_trim", [0.24, 0.15, 0.10, 1.0], 0.08, 0.65, pattern="leather", tex_size=128)
    m_glow = b.add_mat("holy_glow", [0.95, 0.88, 0.48, 1.0], 0.15, 0.18, emissive=[0.70, 0.58, 0.22], pattern="glow_rune", tex_size=128)

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        # Sculpted lathed waist + broad armored cuirass
        (lathe_geom([(0.16, 0.0), (0.21, 0.16), (0.26, 0.46), (0.22, 0.64), (0.12, 0.72)], 16), m_steel),
        (bevel_box_geom(0.46, 0.42, 0.30, 0.05, 0.0, 0.44, 0.03), m_steel),
        # Golden breastplate sunburst & belt buckle
        (bevel_box_geom(0.10, 0.30, 0.04, 0.015, 0.0, 0.45, 0.19), m_gold),
        (bevel_box_geom(0.26, 0.08, 0.04, 0.015, 0.0, 0.50, 0.19), m_gold),
        (torus_geom(0.18, 0.035, 18, 8, 0.0, 0.06, 0.0), m_gold),
        # Armored fauld / tasset plates
        (bevel_box_geom(0.20, 0.22, 0.06, 0.02, -0.14, -0.06, 0.12), m_steel),
        (bevel_box_geom(0.20, 0.22, 0.06, 0.02, 0.14, -0.06, 0.12), m_steel),
        (bevel_box_geom(0.14, 0.26, 0.05, 0.015, 0.0, -0.08, 0.15), m_velvet),
        (torus_geom(0.16, 0.04, 16, 8, 0.0, 0.67, 0.0), m_gold),
    ], translation=(0, 0.96, 0), parent=root)

    cape = b.add_mesh("Cape", [
        (bevel_box_geom(0.48, 0.96, 0.04, 0.015, 0.0, -0.46, -0.04), m_velvet),
        (bevel_box_geom(0.46, 0.08, 0.05, 0.01, 0.0, -0.90, -0.04), m_gold),
    ], translation=(0, 0.64, -0.16), parent=torso)

    head = b.add_mesh("Head", [
        # Sculpted greathelm / sallet
        (lathe_geom([(0.12, 0.0), (0.15, 0.08), (0.16, 0.20), (0.13, 0.30), (0.05, 0.35), (0.0, 0.37)], 16), m_steel),
        (bevel_box_geom(0.18, 0.05, 0.06, 0.01, 0.0, 0.19, 0.14), m_glow),
        # Golden crown ridge & winged crest
        (bevel_box_geom(0.05, 0.18, 0.30, 0.015, 0.0, 0.34, -0.02), m_gold),
        (transform_geom(bevel_box_geom(0.04, 0.20, 0.12, 0.01), rz=28, tx=-0.17, ty=0.28, tz=-0.02), m_gold),
        (transform_geom(bevel_box_geom(0.04, 0.20, 0.12, 0.01), rz=-28, tx=0.17, ty=0.28, tz=-0.02), m_gold),
        # Flowing crimson plume
        (transform_geom(ellipsoid_geom(0.05, 0.18, 0.07, 10, 8), rx=-35, tx=0.0, ty=0.38, tz=-0.18), m_velvet),
    ], translation=(0, 0.70, 0), parent=torso)

    arm_l = b.add_mesh("ArmL", [
        # Layered paladin pauldron
        (ellipsoid_geom(0.15, 0.13, 0.16, 14, 10, -0.04, 0.03, 0.0), m_steel),
        (torus_geom(0.13, 0.025, 14, 6, -0.04, -0.03, 0.0), m_gold),
        (lathe_geom([(0.07, -0.58), (0.085, -0.34), (0.095, -0.04)], 12), m_steel),
        (ellipsoid_geom(0.07, 0.07, 0.08, 10, 8, 0.0, -0.60, 0.0), m_gold),
        # Heater Kite Shield mounted on left forearm
        (bevel_box_geom(0.06, 0.72, 0.46, 0.025, -0.14, -0.42, 0.06), m_steel),
        (bevel_box_geom(0.07, 0.60, 0.08, 0.015, -0.15, -0.42, 0.06), m_gold),
        (bevel_box_geom(0.07, 0.08, 0.34, 0.015, -0.15, -0.34, 0.06), m_gold),
        (ellipsoid_geom(0.04, 0.08, 0.08, 10, 8, -0.17, -0.34, 0.06), m_glow),
    ], translation=(-0.32, 0.60, 0), parent=torso)

    arm_r = b.add_mesh("ArmR", [
        (ellipsoid_geom(0.15, 0.13, 0.16, 14, 10, 0.04, 0.03, 0.0), m_steel),
        (torus_geom(0.13, 0.025, 14, 6, 0.04, -0.03, 0.0), m_gold),
        (lathe_geom([(0.07, -0.58), (0.085, -0.34), (0.095, -0.04)], 12), m_steel),
        (ellipsoid_geom(0.07, 0.07, 0.08, 10, 8, 0.0, -0.60, 0.0), m_gold),
        # Forged Paladin Broadsword held forward
        (transform_geom(lathe_geom([(0.03, -0.18), (0.022, 0.04)], 10), rx=82, tx=0.0, ty=-0.60, tz=0.04), m_leather),
        (transform_geom(bevel_box_geom(0.28, 0.05, 0.06, 0.015), rx=82, tx=0.0, ty=-0.59, tz=0.14), m_gold),
        (transform_geom(curved_blade_geom(1.02, 0.11, 0.035, curve=0.02, segs=8), rx=82, tx=0.0, ty=-0.58, tz=0.18), m_steel),
        (transform_geom(bevel_box_geom(0.02, 0.04, 0.72, 0.008), rx=-8, tx=0.0, ty=-0.54, tz=0.56), m_glow),
    ], translation=(0.32, 0.60, 0), parent=torso)

    def make_leg(side: float):
        return [
            (lathe_geom([(0.085, -0.86), (0.095, -0.46), (0.115, -0.04)], 12), m_steel),
            (ellipsoid_geom(0.095, 0.09, 0.105, 10, 8, 0.0, -0.46, 0.04), m_gold),  # knee poleyn
            (bevel_box_geom(0.16, 0.12, 0.28, 0.03, 0.0, -0.90, 0.05), m_steel),  # sabaton boot
        ]

    leg_l = b.add_mesh("LegL", make_leg(-1), translation=(-0.15, 0.96, 0), parent=root)
    leg_r = b.add_mesh("LegR", make_leg(1), translation=(0.15, 0.96, 0), parent=root)

    clips = add_hero_clips(b, root, torso, head, arm_l, arm_r, leg_l, leg_r, cape=cape)
    return b, clips, False


def build_moroccan_assassin():
    b = PremiumBuilder("moroccan_assassin", "realistic", 256)
    m_cloth = b.add_mat("desert_robe", [0.88, 0.84, 0.76, 1.0], 0.02, 0.84, pattern="fabric_weave")
    m_sash = b.add_mat("berber_crimson", [0.66, 0.14, 0.16, 1.0], 0.04, 0.80, pattern="fabric_weave")
    m_leather = b.add_mat("moroccan_leather", [0.34, 0.19, 0.10, 1.0], 0.10, 0.62, pattern="leather")
    m_steel = b.add_mat("damascus_steel", [0.78, 0.82, 0.86, 1.0], 0.92, 0.20, pattern="plate_armor", tex_size=128)
    m_brass = b.add_mat("brass_accent", [0.86, 0.67, 0.24, 1.0], 0.88, 0.26, pattern="gold_filigree", tex_size=128)

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        (lathe_geom([(0.15, 0.0), (0.19, 0.22), (0.23, 0.50), (0.19, 0.66), (0.11, 0.72)], 16), m_cloth),
        # Crossed leather bandolier + crimson Berber waist sash
        (transform_geom(bevel_box_geom(0.08, 0.56, 0.30, 0.015), rz=36, tx=0.0, ty=0.38, tz=0.0), m_leather),
        (torus_geom(0.18, 0.055, 18, 8, 0.0, 0.08, 0.0), m_sash),
        (bevel_box_geom(0.10, 0.42, 0.04, 0.01, -0.14, -0.16, 0.14), m_sash),
        # Split coattails
        (bevel_box_geom(0.20, 0.42, 0.04, 0.015, -0.12, -0.18, -0.12), m_cloth),
        (bevel_box_geom(0.20, 0.42, 0.04, 0.015, 0.12, -0.18, -0.12), m_cloth),
        # Draped desert keffiyeh scarf collar
        (torus_geom(0.17, 0.055, 16, 8, 0.0, 0.64, 0.0), m_sash),
    ], translation=(0, 0.96, 0), parent=root)

    cape = b.add_mesh("ScarfTail", [
        (bevel_box_geom(0.24, 0.82, 0.035, 0.01, 0.0, -0.40, -0.02), m_sash),
        (bevel_box_geom(0.24, 0.07, 0.04, 0.01, 0.0, -0.80, -0.02), m_brass),
    ], translation=(0, 0.62, -0.16), parent=torso)

    head = b.add_mesh("Head", [
        # Masked desert face + amber eyes peering from beneath sculpted pointed hood
        (ellipsoid_geom(0.115, 0.135, 0.125, 14, 10, 0.0, 0.16, 0.075), m_leather),
        (bevel_box_geom(0.045, 0.025, 0.03, 0.006, -0.045, 0.19, 0.195), m_brass),
        (bevel_box_geom(0.045, 0.025, 0.03, 0.006, 0.045, 0.19, 0.195), m_brass),
        (lathe_geom([(0.16, 0.02), (0.18, 0.14), (0.17, 0.28), (0.11, 0.36), (0.03, 0.40)], 16, 0.0, 0.0, -0.03), m_cloth),
        (bevel_box_geom(0.20, 0.06, 0.16, 0.015, 0.0, 0.31, 0.11), m_cloth),  # beaked hood brow
        (torus_geom(0.155, 0.024, 16, 6, 0.0, 0.26, -0.01), m_brass),
    ], translation=(0, 0.68, 0), parent=torso)

    def make_assassin_arm(side: float):
        return [
            (ellipsoid_geom(0.11, 0.11, 0.12, 12, 8, side * 0.02, 0.0, 0.0), m_sash),
            (lathe_geom([(0.055, -0.56), (0.072, -0.32), (0.082, -0.04)], 12), m_cloth),
            (lathe_geom([(0.068, -0.52), (0.076, -0.36)], 12), m_leather),  # leather bracer
            (torus_geom(0.072, 0.016, 12, 6, 0.0, -0.50, 0.0), m_brass),
            # Curved Moroccan Scimitar / Nimcha blade
            (transform_geom(lathe_geom([(0.024, -0.14), (0.020, 0.02)], 8), rx=86, tx=0.0, ty=-0.56, tz=0.04), m_brass),
            (transform_geom(curved_blade_geom(0.76, 0.085, 0.026, curve=0.22, segs=10), rx=86, tx=0.0, ty=-0.56, tz=0.10), m_steel),
        ]

    arm_l = b.add_mesh("ArmL", make_assassin_arm(-1.0), translation=(-0.27, 0.60, 0), parent=torso)
    arm_r = b.add_mesh("ArmR", make_assassin_arm(1.0), translation=(0.27, 0.60, 0), parent=torso)

    def make_leg():
        return [
            (lathe_geom([(0.07, -0.84), (0.10, -0.45), (0.11, -0.04)], 12), m_cloth),
            (lathe_geom([(0.075, -0.86), (0.082, -0.54)], 12), m_leather),
            (bevel_box_geom(0.13, 0.11, 0.25, 0.03, 0.0, -0.90, 0.04), m_leather),
        ]

    leg_l = b.add_mesh("LegL", make_leg(), translation=(-0.14, 0.96, 0), parent=root)
    leg_r = b.add_mesh("LegR", make_leg(), translation=(0.14, 0.96, 0), parent=root)

    clips = add_hero_clips(b, root, torso, head, arm_l, arm_r, leg_l, leg_r, cape=cape)
    return b, clips, False


def build_cyber_samurai():
    b = PremiumBuilder("cyber_samurai", "anime", 256)
    m_carbon = b.add_mat("cyber_carbon", [0.14, 0.16, 0.22, 1.0], 0.55, 0.32, pattern="carbon_fiber")
    m_red = b.add_mat("lacquer_crimson", [0.76, 0.14, 0.20, 1.0], 0.48, 0.24, pattern="plate_armor")
    m_cyan = b.add_mat("neon_cyan", [0.14, 0.92, 1.0, 1.0], 0.18, 0.15, emissive=[0.12, 0.78, 0.95], pattern="neon_circuit")
    m_gold = b.add_mat("crest_gold", [0.95, 0.78, 0.24, 1.0], 0.90, 0.20, pattern="gold_filigree", tex_size=128)

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        (lathe_geom([(0.15, 0.0), (0.19, 0.24), (0.24, 0.54), (0.19, 0.68), (0.10, 0.78)], 16), m_carbon),
        # Layered samurai do chest armor plates
        (bevel_box_geom(0.46, 0.24, 0.38, 0.035, 0.0, 0.48, 0.03), m_red),
        (bevel_box_geom(0.40, 0.18, 0.34, 0.03, 0.0, 0.24, 0.03), m_red),
        (bevel_box_geom(0.32, 0.05, 0.40, 0.01, 0.0, 0.48, 0.03), m_cyan),
        # Armored neck gorget connecting torso to helmet cleanly
        (torus_geom(0.14, 0.038, 16, 8, 0.0, 0.69, 0.0), m_red),
        # Spine cyber reactor core
        (lathe_geom([(0.06, 0.26), (0.09, 0.42), (0.06, 0.58)], 12, 0.0, 0.0, -0.20), m_cyan),
        # Layered kusazuri armored skirt panels
        (bevel_box_geom(0.22, 0.28, 0.05, 0.015, -0.14, -0.08, 0.14), m_red),
        (bevel_box_geom(0.22, 0.28, 0.05, 0.015, 0.14, -0.08, 0.14), m_red),
        (bevel_box_geom(0.32, 0.28, 0.05, 0.015, 0.0, -0.08, -0.14), m_carbon),
    ], translation=(0, 0.96, 0), parent=root)

    head = b.add_mesh("Head", [
        (ellipsoid_geom(0.13, 0.15, 0.14, 14, 10, 0.0, 0.17, 0.0), m_carbon),
        # Swept Kabuto helmet dome + shikoro neck guard
        (lathe_geom([(0.20, 0.16), (0.18, 0.24), (0.16, 0.32), (0.08, 0.38), (0.0, 0.40)], 16, 0.0, 0.0, -0.02), m_red),
        # Glowing cyber visor
        (bevel_box_geom(0.22, 0.06, 0.08, 0.015, 0.0, 0.20, 0.12), m_cyan),
        # Golden crescent maedate helmet crest
        (transform_geom(arch_geom(0.13, 0.045, 0.025, 200, 340, 12), tx=0.0, ty=0.39, tz=0.14), m_gold),
    ], translation=(0, 0.68, 0), parent=torso)

    arm_l = b.add_mesh("ArmL", [
        # Layered rectangular Sode samurai shoulder guard
        (transform_geom(bevel_box_geom(0.12, 0.26, 0.24, 0.02), rz=18, tx=-0.08, ty=-0.04, tz=0.0), m_red),
        (transform_geom(bevel_box_geom(0.13, 0.04, 0.25, 0.01), rz=18, tx=-0.08, ty=-0.04, tz=0.0), m_cyan),
        (lathe_geom([(0.065, -0.56), (0.08, -0.32), (0.09, -0.04)], 12), m_carbon),
        (bevel_box_geom(0.10, 0.22, 0.10, 0.02, 0.0, -0.44, 0.0), m_red),
    ], translation=(-0.29, 0.60, 0), parent=torso)

    arm_r = b.add_mesh("ArmR", [
        (transform_geom(bevel_box_geom(0.12, 0.26, 0.24, 0.02), rz=-18, tx=0.08, ty=-0.04, tz=0.0), m_red),
        (transform_geom(bevel_box_geom(0.13, 0.04, 0.25, 0.01), rz=-18, tx=0.08, ty=-0.04, tz=0.0), m_cyan),
        (lathe_geom([(0.065, -0.56), (0.08, -0.32), (0.09, -0.04)], 12), m_carbon),
        (bevel_box_geom(0.10, 0.22, 0.10, 0.02, 0.0, -0.44, 0.0), m_red),
        # Glowing Neon Cyber Katana
        (transform_geom(lathe_geom([(0.025, -0.22), (0.025, 0.04)], 10), rx=84, tx=0.0, ty=-0.56, tz=0.04), m_carbon),
        (transform_geom(torus_geom(0.055, 0.016, 14, 6), rx=84, tx=0.0, ty=-0.55, tz=0.12), m_gold),
        (transform_geom(curved_blade_geom(1.06, 0.068, 0.022, curve=0.10, segs=10), rx=84, tx=0.0, ty=-0.54, tz=0.15), m_cyan),
    ], translation=(0.29, 0.60, 0), parent=torso)

    def make_leg():
        return [
            (lathe_geom([(0.075, -0.84), (0.095, -0.46), (0.11, -0.04)], 12), m_carbon),
            (bevel_box_geom(0.13, 0.34, 0.14, 0.025, 0.0, -0.62, 0.02), m_red),
            (bevel_box_geom(0.14, 0.12, 0.26, 0.03, 0.0, -0.90, 0.04), m_carbon),
            (bevel_box_geom(0.145, 0.03, 0.27, 0.008, 0.0, -0.88, 0.04), m_cyan),
        ]

    leg_l = b.add_mesh("LegL", make_leg(), translation=(-0.14, 0.96, 0), parent=root)
    leg_r = b.add_mesh("LegR", make_leg(), translation=(0.14, 0.96, 0), parent=root)

    clips = add_hero_clips(b, root, torso, head, arm_l, arm_r, leg_l, leg_r)
    return b, clips, False


def build_shadow_necromancer():
    b = PremiumBuilder("shadow_necromancer", "cartoon", 256)
    m_robe = b.add_mat("void_velvet", [0.16, 0.10, 0.24, 1.0], 0.05, 0.80, pattern="fabric_weave")
    m_gold = b.add_mat("arcane_gold", [0.85, 0.66, 0.26, 1.0], 0.85, 0.28, pattern="gold_filigree")
    m_soul = b.add_mat("soul_violet", [0.68, 0.28, 1.0, 1.0], 0.15, 0.18, emissive=[0.55, 0.18, 0.88], pattern="glow_rune")
    m_bone = b.add_mat("ancient_bone", [0.86, 0.82, 0.72, 1.0], 0.04, 0.55, pattern="stone_ashlar", tex_size=128)

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        # Sweeping bell-shaped wizard robe
        (lathe_geom([(0.34, -0.88), (0.28, -0.42), (0.18, 0.04), (0.24, 0.48), (0.18, 0.68)], 18), m_robe),
        (torus_geom(0.34, 0.032, 18, 8, 0.0, -0.86, 0.0), m_gold),
        # Ornate spiked mantle collar
        (lathe_geom([(0.24, 0.58), (0.34, 0.68), (0.20, 0.74)], 14), m_gold),
        (bevel_box_geom(0.14, 0.62, 0.05, 0.015, 0.0, -0.22, 0.24), m_gold),
        (ellipsoid_geom(0.08, 0.10, 0.05, 10, 8, 0.0, 0.44, 0.22), m_soul),
    ], translation=(0, 0.96, 0), parent=root)

    head = b.add_mesh("Head", [
        # Shadowed skull & glowing amethyst eyes peering cleanly from cavernous pointed hood
        (ellipsoid_geom(0.115, 0.135, 0.125, 12, 8, 0.0, 0.16, 0.085), m_bone),
        (ellipsoid_geom(0.032, 0.032, 0.032, 8, 6, -0.048, 0.185, 0.195), m_soul),
        (ellipsoid_geom(0.032, 0.032, 0.032, 8, 6, 0.048, 0.185, 0.195), m_soul),
        (lathe_geom([(0.19, 0.0), (0.22, 0.16), (0.19, 0.30), (0.10, 0.42), (0.02, 0.50)], 16, 0.0, 0.0, -0.04), m_robe),
        # Curved obsidian horns poking from hood
        (transform_geom(lathe_geom([(0.04, 0.0), (0.025, 0.14), (0.006, 0.26)], 10), rz=36, tx=-0.16, ty=0.30, tz=0.0), m_bone),
        (transform_geom(lathe_geom([(0.04, 0.0), (0.025, 0.14), (0.006, 0.26)], 10), rz=-36, tx=0.16, ty=0.30, tz=0.0), m_bone),
    ], translation=(0, 0.70, 0), parent=torso)

    arm_l = b.add_mesh("ArmL", [
        (lathe_geom([(0.13, -0.52), (0.09, -0.24), (0.11, 0.0)], 12), m_robe),
        (torus_geom(0.12, 0.02, 12, 6, 0.0, -0.50, 0.0), m_gold),
        (ellipsoid_geom(0.06, 0.06, 0.06, 8, 6, 0.0, -0.58, 0.0), m_soul),
    ], translation=(-0.29, 0.58, 0), parent=torso)

    arm_r = b.add_mesh("ArmR", [
        (lathe_geom([(0.13, -0.52), (0.09, -0.24), (0.11, 0.0)], 12), m_robe),
        (torus_geom(0.12, 0.02, 12, 6, 0.0, -0.50, 0.0), m_gold),
        # Arcane Necromancer Staff with floating crystal & rune ring
        (lathe_geom([(0.028, -1.42), (0.036, -0.20), (0.055, 0.34)], 10, 0.0, 0.0, 0.16), m_bone),
        (torus_geom(0.16, 0.026, 16, 8, 0.0, 0.48, 0.16, axis="z"), m_gold),
        (ellipsoid_geom(0.09, 0.14, 0.09, 10, 8, 0.0, 0.48, 0.16), m_soul),
    ], translation=(0.29, 0.58, 0), parent=torso)

    leg_l = b.add_mesh("LegL", [(bevel_box_geom(0.12, 0.12, 0.22, 0.025, 0.0, -0.90, 0.04), m_bone)], translation=(-0.14, 0.96, 0), parent=root)
    leg_r = b.add_mesh("LegR", [(bevel_box_geom(0.12, 0.12, 0.22, 0.025, 0.0, -0.90, 0.04), m_bone)], translation=(0.14, 0.96, 0), parent=root)

    clips = add_hero_clips(b, root, torso, head, arm_l, arm_r, leg_l, leg_r, with_wave=False)
    return b, clips, False


def build_ancient_sand_colossus():
    # Budget creatures/realistic: 6000 tris, 2.8 MB -> use 2x256 + 2x128 (~1.87 MB VRAM)
    b = PremiumBuilder("ancient_sand_colossus", "realistic", 256)
    m_sand = b.add_mat("carved_sandstone", [0.80, 0.68, 0.48, 1.0], 0.04, 0.84, pattern="stone_ashlar", tex_size=256)
    m_gold = b.add_mat("pharaoh_gold", [0.92, 0.72, 0.22, 1.0], 0.90, 0.24, pattern="gold_filigree", tex_size=256)
    m_amber = b.add_mat("molten_amber", [1.0, 0.62, 0.12, 1.0], 0.12, 0.18, emissive=[0.90, 0.48, 0.08], pattern="glow_rune", tex_size=128)
    m_lapis = b.add_mat("lapis_inlay", [0.10, 0.34, 0.66, 1.0], 0.20, 0.32, pattern="zellige", tex_size=128)

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        # Massive tapered sandstone monolith torso
        (bevel_box_geom(1.42, 1.28, 0.92, 0.14, 0.0, 0.72, 0.0), m_sand),
        (bevel_box_geom(1.12, 0.48, 0.74, 0.10, 0.0, 0.08, 0.0), m_lapis),
        # Chest molten rune core & gold frame
        (torus_geom(0.30, 0.06, 16, 8, 0.0, 0.84, 0.44, axis="z"), m_gold),
        (ellipsoid_geom(0.24, 0.28, 0.14, 12, 10, 0.0, 0.84, 0.42), m_amber),
        # Towering shoulder obelisks
        (bevel_box_geom(0.34, 0.82, 0.42, 0.06, -0.78, 1.26, -0.10), m_sand),
        (bevel_box_geom(0.34, 0.82, 0.42, 0.06, 0.78, 1.26, -0.10), m_sand),
        (lathe_geom([(0.22, 1.66), (0.02, 1.98)], 4, -0.78, 0.0, -0.10), m_gold),
        (lathe_geom([(0.22, 1.66), (0.02, 1.98)], 4, 0.78, 0.0, -0.10), m_gold),
    ], translation=(0, 1.25, 0), parent=root)

    head = b.add_mesh("Head", [
        (bevel_box_geom(0.46, 0.56, 0.46, 0.08, 0.0, 0.28, 0.0), m_sand),
        (bevel_box_geom(0.36, 0.09, 0.10, 0.02, 0.0, 0.34, 0.22), m_amber),
        # Floating golden halo crown
        (torus_geom(0.36, 0.05, 18, 8, 0.0, 0.68, 0.0), m_gold),
        (lathe_geom([(0.16, 0.56), (0.04, 0.86)], 8, 0.0, 0.0, 0.0), m_lapis),
    ], translation=(0, 1.38, 0), parent=torso)

    def make_colossus_arm(side: float):
        return [
            (ellipsoid_geom(0.34, 0.30, 0.34, 12, 8, side * 0.05, 0.0, 0.0), m_gold),
            (bevel_box_geom(0.40, 0.76, 0.40, 0.07, 0.0, -0.42, 0.0), m_sand),
            (bevel_box_geom(0.50, 0.62, 0.50, 0.08, 0.0, -1.04, 0.04), m_sand),
            (torus_geom(0.28, 0.05, 14, 6, 0.0, -0.78, 0.0), m_amber),
        ]

    arm_l = b.add_mesh("ArmL", make_colossus_arm(-1.0), translation=(-0.98, 1.12, 0), parent=torso)
    arm_r = b.add_mesh("ArmR", make_colossus_arm(1.0), translation=(0.98, 1.12, 0), parent=torso)

    def make_colossus_leg():
        return [
            (bevel_box_geom(0.46, 0.72, 0.48, 0.07, 0.0, -0.36, 0.0), m_sand),
            (bevel_box_geom(0.54, 0.52, 0.62, 0.08, 0.0, -0.98, 0.05), m_sand),
            (bevel_box_geom(0.56, 0.14, 0.64, 0.03, 0.0, -0.70, 0.05), m_gold),
        ]

    leg_l = b.add_mesh("LegL", make_colossus_leg(), translation=(-0.44, 1.25, 0), parent=root)
    leg_r = b.add_mesh("LegR", make_colossus_leg(), translation=(0.44, 1.25, 0), parent=root)

    b.add_anim("idle", True, [
        (torso, "translation", [0.0, 1.0, 2.0], [(0, 1.25, 0), (0, 1.34, 0), (0, 1.25, 0)]),
        (head, "rotation", [0.0, 1.0, 2.0], [_q(0, 1, 0, -8), _q(0, 1, 0, 8), _q(0, 1, 0, -8)]),
    ])
    b.add_anim("walk", True, [
        (torso, "translation", [0.0, 0.5, 1.0], [(0, 1.25, 0), (0, 1.33, 0), (0, 1.25, 0)]),
        (leg_l, "rotation", [0.0, 0.5, 1.0], [_q(1, 0, 0, 22), _q(1, 0, 0, -22), _q(1, 0, 0, 22)]),
        (leg_r, "rotation", [0.0, 0.5, 1.0], [_q(1, 0, 0, -22), _q(1, 0, 0, 22), _q(1, 0, 0, -22)]),
        (arm_l, "rotation", [0.0, 0.5, 1.0], [_q(1, 0, 0, -18), _q(1, 0, 0, 18), _q(1, 0, 0, -18)]),
        (arm_r, "rotation", [0.0, 0.5, 1.0], [_q(1, 0, 0, 18), _q(1, 0, 0, -18), _q(1, 0, 0, 18)]),
    ])
    b.add_anim("attack", False, [
        (arm_l, "rotation", [0.0, 0.35, 0.65, 1.0], [_q(1, 0, 0, 0), _q(1, 0, 0, -120), _q(1, 0, 0, 50), _q(1, 0, 0, 0)]),
        (arm_r, "rotation", [0.0, 0.35, 0.65, 1.0], [_q(1, 0, 0, 0), _q(1, 0, 0, -120), _q(1, 0, 0, 50), _q(1, 0, 0, 0)]),
        (torso, "rotation", [0.0, 0.35, 0.65, 1.0], [_q(1, 0, 0, 0), _q(1, 0, 0, -16), _q(1, 0, 0, 22), _q(1, 0, 0, 0)]),
    ])
    b.add_anim("hit", False, [(torso, "rotation", [0.0, 0.2, 0.5], [_q(1, 0, 0, 0), _q(1, 0, 0, -18), _q(1, 0, 0, 0)])])
    b.add_anim("death", False, [(root, "rotation", [0.0, 0.5, 1.0], [_q(1, 0, 0, 0), _q(1, 0, 0, -45), _q(1, 0, 0, -88)])])
    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 2.0},
        "walk": {"loop": True, "speed": 1.6, "seconds": 1.0},
        "attack": {"loop": False, "speed": 0.0, "seconds": 1.0},
        "hit": {"loop": False, "speed": 0.0, "seconds": 0.5},
        "death": {"loop": False, "speed": 0.0, "seconds": 1.0},
    }
    return b, clips, False


def build_crimson_oni_warlord():
    # Budget creatures/anime: 6000 tris, 1.5 MB -> use 128x128 x 4 mats (~0.75 MB VRAM)
    b = PremiumBuilder("crimson_oni_warlord", "anime", 128)
    m_skin = b.add_mat("oni_crimson", [0.76, 0.16, 0.14, 1.0], 0.05, 0.55, pattern="leather")
    m_armor = b.add_mat("obsidian_plate", [0.14, 0.13, 0.18, 1.0], 0.72, 0.30, pattern="plate_armor")
    m_gold = b.add_mat("oni_gold", [0.94, 0.74, 0.22, 1.0], 0.88, 0.24, pattern="gold_filigree")
    m_fire = b.add_mat("oni_ember", [1.0, 0.44, 0.08, 1.0], 0.10, 0.20, emissive=[0.85, 0.35, 0.06], pattern="glow_rune")

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        (lathe_geom([(0.34, 0.0), (0.48, 0.38), (0.58, 0.88), (0.42, 1.18)], 14), m_skin),
        (bevel_box_geom(1.12, 0.56, 0.74, 0.09, 0.0, 0.78, 0.02), m_armor),
        (torus_geom(0.46, 0.08, 16, 8, 0.0, 0.14, 0.0), m_gold),
        (bevel_box_geom(0.36, 0.42, 0.08, 0.02, -0.26, -0.14, 0.32), m_armor),
        (bevel_box_geom(0.36, 0.42, 0.08, 0.02, 0.26, -0.14, 0.32), m_armor),
    ], translation=(0, 1.08, 0), parent=root)

    head = b.add_mesh("Head", [
        (ellipsoid_geom(0.28, 0.32, 0.28, 14, 10, 0.0, 0.28, 0.0), m_skin),
        (bevel_box_geom(0.10, 0.06, 0.08, 0.015, -0.11, 0.34, 0.24), m_fire),
        (bevel_box_geom(0.10, 0.06, 0.08, 0.015, 0.11, 0.34, 0.24), m_fire),
        # Twin sweeping curved Oni horns
        (transform_geom(lathe_geom([(0.075, 0.0), (0.048, 0.28), (0.01, 0.52)], 10), rz=26, rx=14, tx=-0.18, ty=0.48, tz=0.05), m_gold),
        (transform_geom(lathe_geom([(0.075, 0.0), (0.048, 0.28), (0.01, 0.52)], 10), rz=-26, rx=14, tx=0.18, ty=0.48, tz=0.05), m_gold),
        # Wild dark flame mane
        (ellipsoid_geom(0.34, 0.24, 0.26, 12, 8, 0.0, 0.42, -0.16), m_armor),
    ], translation=(0, 1.18, 0), parent=torso)

    arm_l = b.add_mesh("ArmL", [
        (ellipsoid_geom(0.26, 0.24, 0.26, 12, 8, -0.06, 0.0, 0.0), m_armor),
        (lathe_geom([(0.14, -0.96), (0.18, -0.48), (0.20, -0.04)], 12), m_skin),
        (torus_geom(0.17, 0.035, 12, 6, 0.0, -0.78, 0.0), m_gold),
    ], translation=(-0.74, 0.94, 0), parent=torso)

    # Spiked Iron Kanabo war club in right hand
    kanabo_parts = [
        (ellipsoid_geom(0.26, 0.24, 0.26, 12, 8, 0.06, 0.0, 0.0), m_armor),
        (lathe_geom([(0.14, -0.96), (0.18, -0.48), (0.20, -0.04)], 12), m_skin),
        (torus_geom(0.17, 0.035, 12, 6, 0.0, -0.78, 0.0), m_gold),
        (transform_geom(lathe_geom([(0.05, -0.25), (0.07, 0.35), (0.15, 1.38), (0.10, 1.56)], 10), rx=82, tx=0.0, ty=-0.96, tz=0.14), m_armor),
    ]
    for z_st in (0.62, 0.96, 1.28):
        for ang in (0, 90, 180, 270):
            sx = math.cos(math.radians(ang)) * 0.14
            sy = math.sin(math.radians(ang)) * 0.14
            kanabo_parts.append((ellipsoid_geom(0.045, 0.045, 0.045, 6, 6, sx, -0.96 + sy, z_st), m_gold))

    arm_r = b.add_mesh("ArmR", kanabo_parts, translation=(0.74, 0.94, 0), parent=torso)

    def make_oni_leg():
        return [
            (lathe_geom([(0.16, -0.96), (0.22, -0.48), (0.24, -0.04)], 12), m_skin),
            (bevel_box_geom(0.36, 0.42, 0.38, 0.06, 0.0, -0.76, 0.04), m_armor),
            (bevel_box_geom(0.34, 0.18, 0.48, 0.04, 0.0, -1.00, 0.08), m_gold),
        ]

    leg_l = b.add_mesh("LegL", make_oni_leg(), translation=(-0.34, 1.08, 0), parent=root)
    leg_r = b.add_mesh("LegR", make_oni_leg(), translation=(0.34, 1.08, 0), parent=root)

    b.add_anim("idle", True, [
        (torso, "translation", [0.0, 0.85, 1.7], [(0, 1.08, 0), (0, 1.16, 0), (0, 1.08, 0)]),
        (arm_r, "rotation", [0.0, 0.85, 1.7], [_q(1, 0, 0, -6), _q(1, 0, 0, 6), _q(1, 0, 0, -6)]),
    ])
    b.add_anim("walk", True, [
        (leg_l, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, 26), _q(1, 0, 0, -26), _q(1, 0, 0, 26)]),
        (leg_r, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, -26), _q(1, 0, 0, 26), _q(1, 0, 0, -26)]),
        (torso, "translation", [0.0, 0.42, 0.84], [(0, 1.08, 0), (0, 1.16, 0), (0, 1.08, 0)]),
    ])
    b.add_anim("attack", False, [
        (arm_r, "rotation", [0.0, 0.30, 0.58, 0.92], [_q(1, 0, 0, 0), _q(1, 0, 0, -135), _q(1, 0, 0, 52), _q(1, 0, 0, 0)]),
        (torso, "rotation", [0.0, 0.30, 0.58, 0.92], [_q(0, 1, 0, 0), _q(0, 1, 0, -25), _q(0, 1, 0, 30), _q(0, 1, 0, 0)]),
    ])
    b.add_anim("hit", False, [(torso, "rotation", [0.0, 0.18, 0.48], [_q(1, 0, 0, 0), _q(1, 0, 0, -22), _q(1, 0, 0, 0)])])
    b.add_anim("death", False, [(root, "rotation", [0.0, 0.45, 0.92], [_q(1, 0, 0, 0), _q(1, 0, 0, -48), _q(1, 0, 0, -88)])])
    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 1.7},
        "walk": {"loop": True, "speed": 2.0, "seconds": 0.84},
        "attack": {"loop": False, "speed": 0.0, "seconds": 0.92},
        "hit": {"loop": False, "speed": 0.0, "seconds": 0.48},
        "death": {"loop": False, "speed": 0.0, "seconds": 0.92},
    }
    return b, clips, False


def build_rally_desert_buggy():
    b = PremiumBuilder("rally_desert_buggy", "realistic", 256)
    m_body = b.add_mat("rally_ochre", [0.88, 0.46, 0.12, 1.0], 0.45, 0.32, pattern="plate_armor")
    m_cage = b.add_mat("rollcage_steel", [0.18, 0.20, 0.24, 1.0], 0.78, 0.38, pattern="carbon_fiber")
    m_tire = b.add_mat("knobby_rubber", [0.12, 0.12, 0.13, 1.0], 0.04, 0.88, pattern="leather")
    m_rim = b.add_mat("alloy_rim", [0.82, 0.84, 0.88, 1.0], 0.90, 0.22, pattern="plate_armor", tex_size=128)
    m_led = b.add_mat("led_lightbar", [1.0, 0.96, 0.82, 1.0], 0.10, 0.14, emissive=[0.95, 0.90, 0.70], pattern="glow_rune", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Lower skid chassis + tapered desert hood + rear engine deck
        (bevel_box_geom(1.62, 0.36, 3.60, 0.08, 0.0, 0.56, 0.0), m_cage),
        (bevel_box_geom(1.52, 0.38, 1.45, 0.10, 0.0, 0.88, 1.08), m_body),
        (bevel_box_geom(1.66, 0.42, 1.25, 0.10, 0.0, 0.94, -1.12), m_body),
        # Flared fenders
        (bevel_box_geom(1.96, 0.16, 0.85, 0.04, 0.0, 0.92, 1.18), m_body),
        (bevel_box_geom(1.96, 0.16, 0.85, 0.04, 0.0, 0.94, -1.16), m_body),
        # Front steel bullbar bumper
        (bevel_box_geom(1.48, 0.22, 0.18, 0.04, 0.0, 0.62, 1.92), m_cage),
        # Twin bucket racing seats
        (bevel_box_geom(0.46, 0.68, 0.42, 0.06, -0.36, 1.02, -0.18), m_tire),
        (bevel_box_geom(0.46, 0.68, 0.42, 0.06, 0.36, 1.02, -0.18), m_tire),
        # Tubular roll cage (4 pillars + roof rails + crossbars)
        (transform_geom(lathe_geom([(0.045, 0.0), (0.045, 0.92)], 8), rx=-24, tx=-0.64, ty=0.98, tz=0.58), m_cage),
        (transform_geom(lathe_geom([(0.045, 0.0), (0.045, 0.92)], 8), rx=-24, tx=0.64, ty=0.98, tz=0.58), m_cage),
        (transform_geom(lathe_geom([(0.045, 0.0), (0.045, 0.88)], 8), rx=16, tx=-0.64, ty=1.02, tz=-0.88), m_cage),
        (transform_geom(lathe_geom([(0.045, 0.0), (0.045, 0.88)], 8), rx=16, tx=0.64, ty=1.02, tz=-0.88), m_cage),
        (bevel_box_geom(1.36, 0.10, 1.24, 0.03, 0.0, 1.80, -0.18), m_body),
        # Roof LED Rally Lightbar + Headlights
        (bevel_box_geom(1.16, 0.11, 0.14, 0.02, 0.0, 1.90, 0.42), m_led),
        (ellipsoid_geom(0.14, 0.10, 0.08, 10, 8, -0.52, 0.88, 1.80), m_led),
        (ellipsoid_geom(0.14, 0.10, 0.08, 10, 8, 0.52, 0.88, 1.80), m_led),
        # Angled rear spare tire + twin exhaust pipes
        (transform_geom(torus_geom(0.32, 0.14, 16, 8, axis="y"), rx=55, tx=0.0, ty=1.34, tz=-1.48), m_tire),
        (transform_geom(lathe_geom([(0.06, 0.0), (0.06, 0.42)], 8), rx=90, tx=-0.38, ty=0.64, tz=-1.68), m_rim),
        (transform_geom(lathe_geom([(0.06, 0.0), (0.06, 0.42)], 8), rx=90, tx=0.38, ty=0.64, tz=-1.68), m_rim),
    ]
    # 4 Deep off-road torus tires + sculpted alloy rims + suspension struts
    for wx in (-0.98, 0.98):
        for wz in (1.22, -1.18):
            parts.append((torus_geom(0.34, 0.16, 18, 10, wx, 0.50, wz, axis="x"), m_tire))
            parts.append((transform_geom(lathe_geom([(0.24, -0.10), (0.24, 0.10)], 12), rz=90, tx=wx, ty=0.50, tz=wz), m_rim))
            parts.append((transform_geom(lathe_geom([(0.05, 0.0), (0.05, 0.44)], 8), rz=(22 if wx > 0 else -22), tx=wx * 0.72, ty=0.52, tz=wz), m_body))

    b.add_mesh("Buggy", parts, parent=root)
    return b, {}, False


def build_royal_galleon_ship():
    b = PremiumBuilder("royal_galleon_ship", "realistic", 256)
    m_hull = b.add_mat("oak_hull", [0.42, 0.25, 0.13, 1.0], 0.05, 0.72, pattern="wood_planks")
    m_deck = b.add_mat("teak_deck", [0.58, 0.40, 0.22, 1.0], 0.04, 0.68, pattern="wood_planks")
    m_gold = b.add_mat("gilded_trim", [0.90, 0.72, 0.24, 1.0], 0.88, 0.25, pattern="gold_filigree")
    m_sail = b.add_mat("canvas_sail", [0.94, 0.90, 0.80, 1.0], 0.02, 0.86, pattern="fabric_weave")
    m_red = b.add_mat("royal_banner", [0.72, 0.14, 0.16, 1.0], 0.05, 0.78, pattern="fabric_weave", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Curved planked galleon hull
        (galleon_hull_geom(length=9.2, beam=2.9, height=2.2), m_hull),
        # Raised quarterdeck & stern cabin with gilded balcony windows
        (bevel_box_geom(2.25, 1.05, 2.30, 0.08, 0.0, 2.75, -3.15), m_deck),
        (bevel_box_geom(2.38, 0.18, 2.42, 0.04, 0.0, 3.30, -3.15), m_gold),
        (bevel_box_geom(1.80, 0.48, 0.14, 0.03, 0.0, 2.78, -4.34), m_gold),
        # Forecastle bow deck & sweeping bowsprit
        (bevel_box_geom(1.45, 0.56, 1.65, 0.08, 0.0, 2.58, 3.10), m_deck),
        (transform_geom(lathe_geom([(0.12, 0.0), (0.05, 2.85)], 10), rx=68, tx=0.0, ty=2.55, tz=3.85), m_deck),
        # Gilded bow figurehead
        (ellipsoid_geom(0.18, 0.34, 0.24, 10, 8, 0.0, 2.38, 4.45), m_gold),
        # 3 Tall Masts (Foremast, Mainmast, Mizzenmast)
        (lathe_geom([(0.15, 1.9), (0.09, 6.2)], 12, 0.0, 0.0, 2.15), m_deck),
        (lathe_geom([(0.18, 1.9), (0.10, 7.6)], 12, 0.0, 0.0, -0.10), m_deck),
        (lathe_geom([(0.14, 2.8), (0.08, 5.8)], 12, 0.0, 0.0, -2.55), m_deck),
        # Crow's nest on mainmast
        (lathe_geom([(0.34, 5.15), (0.44, 5.45), (0.40, 5.50)], 12, 0.0, 0.0, -0.10), m_gold),
        # Horizontal yardarms
        (transform_geom(lathe_geom([(0.06, -1.65), (0.06, 1.65)], 8), rz=90, tx=0.0, ty=4.35, tz=2.25), m_deck),
        (transform_geom(lathe_geom([(0.07, -2.15), (0.07, 2.15)], 8), rz=90, tx=0.0, ty=4.65, tz=0.02), m_deck),
        (transform_geom(lathe_geom([(0.05, -1.55), (0.05, 1.55)], 8), rz=90, tx=0.0, ty=6.35, tz=0.02), m_deck),
        (transform_geom(lathe_geom([(0.05, -1.35), (0.05, 1.35)], 8), rz=90, tx=0.0, ty=4.75, tz=-2.45), m_deck),
        # Wind-filled Billowing Curved Sails!
        (billowing_sail_geom(3.0, 1.85, 0.42, 8, 6, 0.0, 3.45, 2.28), m_sail),
        (billowing_sail_geom(4.0, 2.15, 0.56, 8, 6, 0.0, 3.60, 0.06), m_sail),
        (billowing_sail_geom(2.8, 1.45, 0.36, 8, 6, 0.0, 5.62, 0.06), m_sail),
        (billowing_sail_geom(2.4, 1.55, 0.34, 8, 6, 0.0, 4.02, -2.42), m_sail),
        # Streaming crimson royal pennants at mast tops
        (bevel_box_geom(0.05, 0.36, 1.15, 0.01, 0.0, 7.45, -0.68), m_red),
        (bevel_box_geom(0.05, 0.28, 0.85, 0.01, 0.0, 6.08, 1.72), m_red),
    ]
    # 6 Bronze broadside cannons (3 per side)
    for sx in (-1.34, 1.34):
        for cz in (-1.1, 0.1, 1.3):
            parts.append((transform_geom(lathe_geom([(0.09, -0.22), (0.07, 0.34)], 8), rz=(90 if sx < 0 else -90), tx=sx, ty=1.82, tz=cz), m_gold))

    b.add_mesh("Galleon", parts, parent=root)
    return b, {}, False


def build_cyber_hypercar():
    b = PremiumBuilder("cyber_hypercar", "anime", 256)
    m_paint = b.add_mat("hyper_pearl", [0.10, 0.14, 0.26, 1.0], 0.82, 0.16, pattern="carbon_fiber")
    m_glass = b.add_mat("canopy_glass", [0.14, 0.26, 0.42, 1.0], 0.90, 0.08, pattern="plate_armor")
    m_neon = b.add_mat("cyber_cyan", [0.10, 0.94, 1.0, 1.0], 0.15, 0.14, emissive=[0.10, 0.82, 0.98], pattern="neon_circuit")
    m_tail = b.add_mat("tail_magenta", [1.0, 0.14, 0.48, 1.0], 0.15, 0.16, emissive=[0.90, 0.12, 0.44], pattern="glow_rune", tex_size=128)
    m_tire = b.add_mat("slick_tire", [0.10, 0.10, 0.12, 1.0], 0.08, 0.82, pattern="leather", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Low-slung aerodynamic hypercar body + sculpted side intakes
        (bevel_box_geom(1.96, 0.34, 4.42, 0.10, 0.0, 0.42, 0.0), m_paint),
        (bevel_box_geom(1.78, 0.24, 1.95, 0.10, 0.0, 0.62, 1.05), m_paint),
        (bevel_box_geom(1.92, 0.32, 1.45, 0.10, 0.0, 0.68, -1.25), m_paint),
        # Front aerodynamic splitter & side neon underglow strips
        (bevel_box_geom(2.02, 0.07, 0.55, 0.02, 0.0, 0.22, 2.08), m_neon),
        (bevel_box_geom(0.06, 0.06, 2.60, 0.015, -0.98, 0.24, 0.0), m_neon),
        (bevel_box_geom(0.06, 0.06, 2.60, 0.015, 0.98, 0.24, 0.0), m_neon),
        # Streamlined teardrop glass cockpit canopy
        (ellipsoid_geom(0.76, 0.42, 1.38, 16, 10, 0.0, 0.78, -0.10), m_glass),
        # Sculpted wheel arch haunches
        (ellipsoid_geom(0.32, 0.32, 0.64, 12, 8, -0.82, 0.56, 1.32), m_paint),
        (ellipsoid_geom(0.32, 0.32, 0.64, 12, 8, 0.82, 0.56, 1.32), m_paint),
        (ellipsoid_geom(0.34, 0.36, 0.70, 12, 8, -0.84, 0.60, -1.32), m_paint),
        (ellipsoid_geom(0.34, 0.36, 0.70, 12, 8, 0.84, 0.60, -1.32), m_paint),
        # Aggressive dual-strut rear GT wing spoiler
        (bevel_box_geom(2.04, 0.08, 0.38, 0.02, 0.0, 1.12, -2.06), m_paint),
        (bevel_box_geom(0.08, 0.34, 0.22, 0.015, -0.62, 0.94, -1.96), m_paint),
        (bevel_box_geom(0.08, 0.34, 0.22, 0.015, 0.62, 0.94, -1.96), m_paint),
        # Razor headlights & full-width magenta cyber taillight bar + plasma thrusters
        (bevel_box_geom(1.70, 0.07, 0.12, 0.015, 0.0, 0.58, 2.18), m_neon),
        (bevel_box_geom(1.78, 0.10, 0.10, 0.02, 0.0, 0.72, -2.18), m_tail),
        (transform_geom(torus_geom(0.12, 0.035, 14, 6, axis="z"), tx=-0.38, ty=0.40, tz=-2.20), m_neon),
        (transform_geom(torus_geom(0.12, 0.035, 14, 6, axis="z"), tx=0.38, ty=0.40, tz=-2.20), m_neon),
    ]
    # 4 Low-profile slick wheels with glowing cyan rim rings
    for wx in (-0.98, 0.98):
        for wz in (1.32, -1.32):
            parts.append((torus_geom(0.27, 0.12, 18, 8, wx, 0.39, wz, axis="x"), m_tire))
            parts.append((torus_geom(0.21, 0.026, 16, 6, wx + (0.09 if wx > 0 else -0.09), 0.39, wz, axis="x"), m_neon))

    b.add_mesh("Hypercar", parts, parent=root)
    return b, {}, False


def build_armored_warhorse():
    # Budget animals: 4000 tris, 2.0 MB -> use 128x128 x 4 mats (~0.75 MB VRAM, ~2600 tris)
    b = PremiumBuilder("armored_warhorse", "realistic", 128)
    m_coat = b.add_mat("bay_coat", [0.34, 0.19, 0.11, 1.0], 0.04, 0.62, pattern="leather")
    m_steel = b.add_mat("barding_steel", [0.74, 0.78, 0.84, 1.0], 0.88, 0.24, pattern="plate_armor")
    m_cloth = b.add_mat("royal_caparison", [0.64, 0.12, 0.16, 1.0], 0.05, 0.78, pattern="fabric_weave")
    m_gold = b.add_mat("saddle_gold", [0.88, 0.70, 0.22, 1.0], 0.88, 0.24, pattern="gold_filigree")

    root = b.add_empty("Root")
    torso = b.add_mesh("Torso", [
        # Sculpted muscular horse barrel, chest & hindquarters
        (ellipsoid_geom(0.36, 0.36, 0.82, 14, 10, 0.0, 0.36, 0.0), m_coat),
        (ellipsoid_geom(0.34, 0.34, 0.42, 12, 8, 0.0, 0.40, 0.56), m_steel),  # peytral chest barding
        # Draped crimson velvet caparison + gold hem
        (bevel_box_geom(0.76, 0.46, 0.76, 0.08, 0.0, 0.28, -0.44), m_cloth),
        (bevel_box_geom(0.78, 0.06, 0.78, 0.02, 0.0, 0.04, -0.44), m_gold),
        # Sculpted knight saddle with cantle & pommel
        (bevel_box_geom(0.56, 0.16, 0.56, 0.05, 0.0, 0.70, 0.0), m_gold),
        (bevel_box_geom(0.52, 0.24, 0.12, 0.04, 0.0, 0.82, -0.24), m_steel),
        (bevel_box_geom(0.46, 0.20, 0.10, 0.03, 0.0, 0.80, 0.26), m_steel),
    ], translation=(0, 0.92, 0), parent=root)

    head = b.add_mesh("Head", [
        # Arched sculpted neck + crinet neck armor
        (transform_geom(lathe_geom([(0.24, 0.0), (0.19, 0.36), (0.15, 0.72)], 12), rx=26, tx=0.0, ty=0.0, tz=0.0), m_coat),
        (transform_geom(bevel_box_geom(0.14, 0.62, 0.22, 0.03), rx=26, tx=0.0, ty=0.34, tz=0.04), m_steel),
        # Horse head + armored chanfron faceplate + ears
        (transform_geom(ellipsoid_geom(0.14, 0.16, 0.30, 12, 8), rx=28, tx=0.0, ty=0.68, tz=0.42), m_coat),
        (transform_geom(bevel_box_geom(0.18, 0.10, 0.40, 0.03), rx=28, tx=0.0, ty=0.76, tz=0.46), m_steel),
        (lathe_geom([(0.04, 0.84), (0.01, 0.98)], 6, -0.09, 0.0, 0.28), m_coat),
        (lathe_geom([(0.04, 0.84), (0.01, 0.98)], 6, 0.09, 0.0, 0.28), m_coat),
        (ellipsoid_geom(0.05, 0.14, 0.08, 8, 6, 0.0, 0.94, 0.30), m_cloth),  # battle plume
    ], translation=(0, 0.56, 0.72), parent=torso)

    tail = b.add_mesh("Tail", [
        (transform_geom(lathe_geom([(0.06, -0.68), (0.11, -0.32), (0.07, 0.0)], 10), rx=-22), m_coat),
    ], translation=(0, 0.50, -0.80), parent=torso)

    def make_horse_leg():
        return [
            # Muscular upper leg extends up into chest/haunch (+0.26) with rounded shoulder joint so zero gap!
            (ellipsoid_geom(0.13, 0.16, 0.15, 10, 8, 0.0, 0.14, 0.0), m_coat),
            (lathe_geom([(0.065, -0.82), (0.078, -0.42), (0.115, 0.16)], 10), m_coat),
            (bevel_box_geom(0.13, 0.10, 0.16, 0.025, 0.0, -0.87, 0.02), m_steel),  # iron shod hoof
        ]

    fl = b.add_mesh("LegFL", make_horse_leg(), translation=(-0.22, 0.92, 0.56), parent=root)
    fr = b.add_mesh("LegFR", make_horse_leg(), translation=(0.22, 0.92, 0.56), parent=root)
    bl = b.add_mesh("LegBL", make_horse_leg(), translation=(-0.22, 0.92, -0.56), parent=root)
    br = b.add_mesh("LegBR", make_horse_leg(), translation=(0.22, 0.92, -0.56), parent=root)

    b.add_anim("idle", True, [
        (torso, "translation", [0.0, 0.8, 1.6], [(0, 0.92, 0), (0, 0.96, 0), (0, 0.92, 0)]),
        (head, "rotation", [0.0, 0.8, 1.6], [_q(1, 0, 0, -4), _q(1, 0, 0, 8), _q(1, 0, 0, -4)]),
        (tail, "rotation", [0.0, 0.8, 1.6], [_q(0, 0, 1, -12), _q(0, 0, 1, 12), _q(0, 0, 1, -12)]),
    ])
    b.add_anim("walk", True, [
        (fl, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, 26), _q(1, 0, 0, -26), _q(1, 0, 0, 26)]),
        (br, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, 26), _q(1, 0, 0, -26), _q(1, 0, 0, 26)]),
        (fr, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, -26), _q(1, 0, 0, 26), _q(1, 0, 0, -26)]),
        (bl, "rotation", [0.0, 0.42, 0.84], [_q(1, 0, 0, -26), _q(1, 0, 0, 26), _q(1, 0, 0, -26)]),
    ])
    b.add_anim("run", True, [
        (torso, "rotation", [0.0, 0.25, 0.50], [_q(1, 0, 0, -8), _q(1, 0, 0, 10), _q(1, 0, 0, -8)]),
        (fl, "rotation", [0.0, 0.25, 0.50], [_q(1, 0, 0, 44), _q(1, 0, 0, -42), _q(1, 0, 0, 44)]),
        (fr, "rotation", [0.0, 0.25, 0.50], [_q(1, 0, 0, 38), _q(1, 0, 0, -36), _q(1, 0, 0, 38)]),
        (bl, "rotation", [0.0, 0.25, 0.50], [_q(1, 0, 0, -44), _q(1, 0, 0, 42), _q(1, 0, 0, -44)]),
        (br, "rotation", [0.0, 0.25, 0.50], [_q(1, 0, 0, -38), _q(1, 0, 0, 36), _q(1, 0, 0, -38)]),
    ])
    b.add_anim("jump", False, [
        (root, "translation", [0.0, 0.35, 0.78], [(0, 0, 0), (0, 0.75, 0), (0, 0, 0)]),
        (torso, "rotation", [0.0, 0.28, 0.58, 0.78], [_q(1, 0, 0, 0), _q(1, 0, 0, -22), _q(1, 0, 0, 16), _q(1, 0, 0, 0)]),
    ])
    clips = {
        "idle": {"loop": True, "speed": 0.0, "seconds": 1.6},
        "walk": {"loop": True, "speed": 2.2, "seconds": 0.84},
        "run": {"loop": True, "speed": 6.4, "seconds": 0.50},
        "jump": {"loop": False, "speed": 0.0, "seconds": 0.78},
    }
    return b, clips, False


def build_moroccan_grand_riad():
    b = PremiumBuilder("moroccan_grand_riad", "realistic", 256)
    m_stucco = b.add_mat("ochre_stucco", [0.89, 0.76, 0.62, 1.0], 0.02, 0.84, pattern="stone_ashlar")
    m_zellige = b.add_mat("fez_zellige", [0.10, 0.48, 0.62, 1.0], 0.14, 0.24, pattern="zellige")
    m_cedar = b.add_mat("atlas_cedar", [0.36, 0.20, 0.11, 1.0], 0.05, 0.66, pattern="wood_planks")
    m_tile = b.add_mat("emerald_roof", [0.14, 0.46, 0.28, 1.0], 0.12, 0.30, pattern="stone_ashlar")
    m_brass = b.add_mat("brass_lantern", [0.94, 0.76, 0.26, 1.0], 0.86, 0.22, emissive=[0.55, 0.40, 0.12], pattern="gold_filigree", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Stepped marble plinth + back palace block
        (bevel_box_geom(7.6, 0.30, 5.8, 0.06, 0.0, 0.15, 0.0), m_stucco),
        (bevel_box_geom(7.2, 6.2, 3.6, 0.08, 0.0, 3.4, -0.95), m_stucco),
        # Lower zellige mosaic dado wrap
        (bevel_box_geom(7.32, 1.55, 3.72, 0.04, 0.0, 1.08, -0.95), m_zellige),
        # Ground-floor Triple Horseshoe Arcade Columns + True Curved Horseshoe Arches
        (bevel_box_geom(7.2, 0.48, 0.65, 0.05, 0.0, 3.24, 2.25), m_stucco),
        (bevel_box_geom(7.35, 0.22, 0.80, 0.04, 0.0, 3.55, 2.25), m_cedar),
        # Upper Gallery Floor + Carved Cedar Mashrabiya Balustrade
        (bevel_box_geom(7.2, 0.26, 2.10, 0.04, 0.0, 3.48, 1.35), m_cedar),
        (bevel_box_geom(7.1, 0.92, 0.14, 0.02, 0.0, 4.06, 2.34), m_cedar),
        # Upper Emerald Glazed Tile Roof Eaves
        (bevel_box_geom(7.65, 0.42, 4.2, 0.08, 0.0, 6.62, -0.85), m_tile),
        (bevel_box_geom(7.50, 0.36, 1.35, 0.06, 0.0, 6.42, 1.85), m_tile),
        # Central Sculpted Ribbed Palace Dome + Golden Triple-Orb Finial (Jamour)
        (lathe_geom([(1.35, 6.75), (1.42, 7.25), (1.18, 7.85), (0.68, 8.35), (0.14, 8.65), (0.0, 8.75)], 20, 0.0, 0.0, -0.85), m_tile),
        (lathe_geom([(0.05, 8.70), (0.18, 8.95), (0.05, 9.15), (0.13, 9.32), (0.03, 9.55)], 12, 0.0, 0.0, -0.85), m_brass),
    ]
    # 4 Arcade pillars + 3 authentic curved Moroccan horseshoe arches
    for px in (-3.15, -1.05, 1.05, 3.15):
        parts.append((lathe_geom([(0.24, 0.30), (0.18, 0.52), (0.16, 2.15), (0.24, 2.40)], 14, px, 0.0, 2.25), m_stucco))
        parts.append((bevel_box_geom(0.46, 0.90, 0.46, 0.04, px, 0.75, 2.25), m_zellige))
        # Upper gallery cedar pillars
        parts.append((bevel_box_geom(0.24, 2.75, 0.24, 0.03, px, 4.98, 2.25), m_cedar))
    for ax in (-2.10, 0.0, 2.10):
        parts.append((arch_geom(0.84, 0.28, 0.52, -26, 206, 14, ax, 2.25, 2.25), m_zellige if ax == 0.0 else m_stucco))
        parts.append((arch_geom(0.76, 0.22, 0.36, -20, 200, 12, ax, 5.22, 2.25), m_cedar))
        # Hanging glowing brass lanterns inside each arch!
        parts.append((lathe_geom([(0.03, 2.95), (0.14, 2.65), (0.16, 2.45), (0.04, 2.22)], 10, ax, 0.0, 2.25), m_brass))
    # Stepped Merlon Parapet Crenellations along roofline
    for mx in (-3.2, -2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4, 3.2):
        parts.append((bevel_box_geom(0.46, 0.52, 0.24, 0.03, mx, 6.86, 2.30), m_stucco))

    b.add_mesh("GrandRiad", parts, parent=root)
    return b, {}, False


def build_gothic_cathedral_spire():
    b = PremiumBuilder("gothic_cathedral_spire", "realistic", 256)
    m_stone = b.add_mat("cathedral_limestone", [0.64, 0.62, 0.58, 1.0], 0.04, 0.85, pattern="stone_ashlar")
    m_slate = b.add_mat("gothic_slate", [0.22, 0.25, 0.32, 1.0], 0.16, 0.52, pattern="stone_ashlar")
    m_rose = b.add_mat("stained_rose", [0.84, 0.26, 0.42, 1.0], 0.18, 0.20, emissive=[0.52, 0.22, 0.36], pattern="glow_rune")
    m_iron = b.add_mat("wrought_iron", [0.16, 0.17, 0.20, 1.0], 0.82, 0.36, pattern="plate_armor", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Stepped plinth + Nave Hall + Tall Belfry Tower
        (bevel_box_geom(6.6, 0.45, 7.2, 0.08, 0.0, 0.225, 0.0), m_stone),
        (bevel_box_geom(5.4, 5.2, 6.2, 0.10, 0.0, 3.05, 0.0), m_stone),
        (bevel_box_geom(3.4, 4.2, 3.4, 0.10, 0.0, 7.60, 0.2), m_stone),
        # Soaring Octagonal Ribbed Gothic Spire + Iron Cross Finial
        (lathe_geom([(2.05, 9.65), (1.45, 11.4), (0.78, 13.6), (0.16, 15.6), (0.0, 16.0)], 8, 0.0, 0.0, 0.2), m_slate),
        (bevel_box_geom(0.10, 0.95, 0.10, 0.02, 0.0, 16.45, 0.2), m_iron),
        (bevel_box_geom(0.56, 0.10, 0.10, 0.02, 0.0, 16.62, 0.2), m_iron),
        # Grand Pointed Gothic Portal Arch + Dark Iron Doors
        (arch_geom(1.12, 0.38, 0.72, 0, 180, 16, 0.0, 1.65, 3.16, pointed=0.42), m_stone),
        (bevel_box_geom(1.85, 2.55, 0.16, 0.04, 0.0, 1.72, 3.05), m_iron),
        # Glowing Stained-Glass Rose Window + Stone Tracery Ring
        (torus_geom(0.95, 0.14, 20, 8, 0.0, 4.25, 3.14, axis="z"), m_stone),
        (transform_geom(lathe_geom([(0.88, -0.05), (0.88, 0.05)], 18), rx=90, tx=0.0, ty=4.25, tz=3.12), m_rose),
        # Upper Belfry Lancet Arches
        (arch_geom(0.62, 0.22, 0.35, 0, 180, 12, 0.0, 7.65, 1.92, pointed=0.38), m_stone),
        (bevel_box_geom(1.05, 1.35, 0.12, 0.02, 0.0, 7.65, 1.82), m_rose),
    ]
    # 4 Corner Pinnacles & 4 Flying Buttresses
    for sx in (-2.65, 2.65):
        for sz in (-2.75, 2.75):
            parts.append((bevel_box_geom(0.82, 5.8, 0.82, 0.08, sx, 3.35, sz), m_stone))
            parts.append((lathe_geom([(0.52, 6.25), (0.04, 7.95)], 6, sx, 0.0, sz), m_slate))
        # Flying buttress arches connecting outer piers to upper belfry
        for sz in (-1.2, 1.4):
            parts.append((bevel_box_geom(0.55, 4.4, 0.65, 0.06, sx * 1.18, 2.65, sz), m_stone))
            parts.append((transform_geom(bevel_box_geom(1.65, 0.34, 0.42, 0.04), rz=(32 if sx < 0 else -32), tx=sx * 0.92, ty=5.35, tz=sz), m_stone))

    b.add_mesh("Cathedral", parts, parent=root)
    return b, {}, False


def build_cyberpunk_neon_tower():
    b = PremiumBuilder("cyberpunk_neon_tower", "anime", 256)
    m_dark = b.add_mat("tower_alloy", [0.12, 0.14, 0.20, 1.0], 0.65, 0.34, pattern="carbon_fiber")
    m_glass = b.add_mat("cyber_windows", [0.16, 0.24, 0.38, 1.0], 0.80, 0.16, pattern="neon_circuit")
    m_cyan = b.add_mat("holo_cyan", [0.12, 0.94, 1.0, 1.0], 0.15, 0.14, emissive=[0.12, 0.82, 0.96], pattern="neon_circuit")
    m_pink = b.add_mat("holo_magenta", [1.0, 0.18, 0.62, 1.0], 0.15, 0.14, emissive=[0.90, 0.16, 0.56], pattern="glow_rune")

    root = b.add_empty("Root")
    parts = [
        # Heavy armored podium base + illuminated entrance canopy
        (bevel_box_geom(5.6, 2.8, 5.6, 0.12, 0.0, 1.4, 0.0), m_dark),
        (bevel_box_geom(3.4, 0.24, 1.6, 0.04, 0.0, 2.55, 3.25), m_cyan),
        (bevel_box_geom(2.2, 2.3, 0.16, 0.03, 0.0, 1.15, 2.82), m_glass),
        # Mid-rise tiered corporate core
        (bevel_box_geom(4.6, 6.2, 4.6, 0.14, 0.0, 5.8, 0.0), m_glass),
        # Upper cantilevered sky-deck + command spire
        (bevel_box_geom(5.4, 0.45, 5.4, 0.08, 0.0, 9.0, 0.0), m_dark),
        (bevel_box_geom(3.6, 3.8, 3.6, 0.12, 0.0, 11.1, 0.0), m_dark),
        (bevel_box_geom(3.75, 0.24, 3.75, 0.04, 0.0, 12.85, 0.0), m_pink),
        # Twin rooftop communication antennas + holo ring
        (lathe_geom([(0.16, 13.0), (0.04, 16.4)], 8, -0.9, 0.0, -0.6), m_dark),
        (lathe_geom([(0.12, 13.0), (0.03, 15.2)], 8, 0.9, 0.0, 0.6), m_dark),
        (ellipsoid_geom(0.18, 0.18, 0.18, 10, 8, -0.9, 16.4, -0.6), m_pink),
        (torus_geom(1.65, 0.10, 20, 8, 0.0, 13.8, 0.0), m_cyan),
        # Giant vertical & horizontal neon holographic billboards!
        (bevel_box_geom(0.18, 4.8, 1.45, 0.03, 2.75, 6.4, 1.55), m_pink),
        (bevel_box_geom(0.18, 4.2, 1.35, 0.03, -2.75, 5.8, 1.55), m_cyan),
        (bevel_box_geom(3.6, 1.25, 0.18, 0.03, 0.0, 10.6, 2.02), m_cyan),
    ]
    # Vertical structural exo-ribs + horizontal neon trim bands
    for sy in (4.0, 6.2, 8.4):
        parts.append((bevel_box_geom(4.78, 0.14, 4.78, 0.03, 0.0, sy, 0.0), m_cyan if sy != 6.2 else m_pink))
    for sx in (-2.35, 2.35):
        for sz in (-2.35, 2.35):
            parts.append((bevel_box_geom(0.38, 12.6, 0.38, 0.05, sx, 6.3, sz), m_dark))

    b.add_mesh("CyberTower", parts, parent=root)
    return b, {}, False


def build_japanese_pagoda_temple():
    b = PremiumBuilder("japanese_pagoda_temple", "anime", 256)
    m_red = b.add_mat("vermilion_wood", [0.78, 0.16, 0.14, 1.0], 0.06, 0.44, pattern="wood_planks")
    m_roof = b.add_mat("kawara_tile", [0.18, 0.21, 0.26, 1.0], 0.18, 0.48, pattern="stone_ashlar")
    m_shoji = b.add_mat("shoji_lantern", [0.98, 0.92, 0.76, 1.0], 0.02, 0.35, emissive=[0.52, 0.42, 0.22], pattern="fabric_weave")
    m_stone = b.add_mat("temple_stone", [0.56, 0.56, 0.54, 1.0], 0.04, 0.84, pattern="stone_ashlar", tex_size=128)
    m_gold = b.add_mat("sorin_gold", [0.94, 0.78, 0.24, 1.0], 0.90, 0.20, pattern="gold_filigree", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Stepped stone temple plinth + front entrance stairs
        (bevel_box_geom(5.6, 0.65, 5.6, 0.08, 0.0, 0.325, 0.0), m_stone),
        (bevel_box_geom(2.0, 0.22, 0.85, 0.03, 0.0, 0.11, 3.15), m_stone),
        (bevel_box_geom(2.0, 0.44, 0.45, 0.03, 0.0, 0.22, 2.95), m_stone),
    ]
    # 3 Progressive Temple Tiers with sweeping curved pagoda eaves!
    tiers = [
        (0.65, 4.2, 2.35, 6.2, 1.15, 0.34),
        (3.80, 3.3, 2.05, 5.0, 1.00, 0.30),
        (6.55, 2.4, 1.75, 3.9, 0.90, 0.26),
    ]
    for y0, w_core, h_core, w_roof, h_roof, curl in tiers:
        parts.append((bevel_box_geom(w_core, h_core, w_core, 0.06, 0.0, y0 + h_core * 0.5, 0.0), m_shoji))
        # Vermilion corner pillars & wraparound railing
        hc = w_core * 0.5 + 0.06
        for sx in (-hc, hc):
            for sz in (-hc, hc):
                parts.append((lathe_geom([(0.12, y0), (0.11, y0 + h_core)], 10, sx, 0.0, sz), m_red))
        parts.append((bevel_box_geom(w_core + 0.55, 0.12, w_core + 0.55, 0.03, 0.0, y0 + 0.06, 0.0), m_red))
        parts.append((bevel_box_geom(w_core + 0.48, 0.10, w_core + 0.48, 0.02, 0.0, y0 + 0.58, 0.0), m_red))
        # Upturned curved pagoda roof!
        parts.append((pagoda_roof_geom(w_roof, w_roof, h_roof, curl=curl, rings=5, cx=0.0, cy=y0 + h_core - 0.18, cz=0.0), m_roof))
    # Golden Sorin multi-ring temple spire at apex
    parts.append((lathe_geom([(0.42, 9.05), (0.16, 9.55), (0.10, 10.65), (0.18, 10.85), (0.04, 11.45)], 14, 0.0, 0.0, 0.0), m_gold))
    for ry in (9.75, 10.05, 10.35):
        parts.append((torus_geom(0.22, 0.04, 14, 6, 0.0, ry, 0.0), m_gold))

    b.add_mesh("Pagoda", parts, parent=root)
    return b, {}, False


def build_medieval_windmill():
    b = PremiumBuilder("medieval_windmill", "cartoon", 256)
    m_stone = b.add_mat("mill_stone", [0.68, 0.64, 0.58, 1.0], 0.04, 0.84, pattern="stone_ashlar")
    m_plaster = b.add_mat("cream_plaster", [0.92, 0.88, 0.78, 1.0], 0.02, 0.78, pattern="fabric_weave")
    m_wood = b.add_mat("oak_timber", [0.44, 0.27, 0.14, 1.0], 0.05, 0.70, pattern="wood_planks")
    m_roof = b.add_mat("shingle_blue", [0.22, 0.34, 0.48, 1.0], 0.10, 0.58, pattern="stone_ashlar")
    m_sail = b.add_mat("sail_cloth", [0.96, 0.91, 0.80, 1.0], 0.02, 0.86, pattern="fabric_weave", tex_size=128)

    root = b.add_empty("Root")
    parts = [
        # Tapered sculpted stone base + plaster upper tower
        (lathe_geom([(2.35, 0.0), (2.25, 0.45), (1.92, 2.85)], 16), m_stone),
        (lathe_geom([(1.92, 2.80), (1.42, 6.25)], 16), m_plaster),
        # Wooden wraparound miller's balcony & timber bands
        (torus_geom(1.96, 0.18, 18, 8, 0.0, 2.88, 0.0), m_wood),
        (torus_geom(1.48, 0.10, 16, 6, 0.0, 6.20, 0.0), m_wood),
        # Conical shingled dome cap + weathervane finial
        (lathe_geom([(1.78, 6.15), (1.42, 7.05), (0.72, 7.95), (0.14, 8.55), (0.0, 8.70)], 16), m_roof),
        # Arched timber doorway + dormer windows
        (bevel_box_geom(1.15, 1.95, 0.55, 0.06, 0.0, 1.02, 2.02), m_wood),
        (bevel_box_geom(0.75, 0.88, 0.45, 0.04, 0.0, 4.45, 1.65), m_wood),
        (bevel_box_geom(0.55, 0.68, 0.48, 0.02, 0.0, 4.45, 1.67), m_sail),
        # Sail axle housing protruding forward
        (transform_geom(lathe_geom([(0.34, 0.0), (0.26, 0.92)], 12), rx=90, tx=0.0, ty=6.15, tz=1.25), m_wood),
    ]
    b.add_mesh("Tower", parts, parent=root)

    # Animated 4-blade lattice Windmill Sails rotating continuously in 'idle'!
    sail_parts = [
        (ellipsoid_geom(0.32, 0.32, 0.24, 12, 8, 0.0, 0.0, 0.0), m_wood),
    ]
    for deg in (0, 90, 180, 270):
        # Main spar + canvas lattice panel
        sail_parts.append((transform_geom(bevel_box_geom(0.14, 3.65, 0.12, 0.02, 0.0, 1.85, 0.0), rz=deg), m_wood))
        sail_parts.append((transform_geom(bevel_box_geom(0.78, 2.75, 0.05, 0.01, 0.44, 2.15, 0.04), rz=deg), m_sail))
        for ry in (1.1, 1.8, 2.5, 3.2):
            sail_parts.append((transform_geom(bevel_box_geom(0.84, 0.07, 0.08, 0.01, 0.44, ry, 0.02), rz=deg), m_wood))

    sails = b.add_mesh("Sails", sail_parts, translation=(0.0, 6.15, 2.18), parent=root)
    b.add_anim("idle", True, [
        (sails, "rotation", [0.0, 1.5, 3.0, 4.5, 6.0], [_q(0, 0, 1, 0), _q(0, 0, 1, -90), _q(0, 0, 1, -180), _q(0, 0, 1, -270), _q(0, 0, 1, -360)]),
    ])
    return b, {"idle": {"loop": True, "speed": 0.0, "seconds": 6.0}}, False


def build_ancient_banyan_tree():
    # Budget nature: 8000 tris, 3.5 MB -> 3 mats x 256 (~2.25 MB VRAM)
    b = PremiumBuilder("ancient_banyan_tree", "realistic", 256)
    m_bark = b.add_mat("banyan_bark", [0.34, 0.25, 0.17, 1.0], 0.02, 0.90, pattern="bark")
    m_leaf_deep = b.add_mat("canopy_deep", [0.16, 0.40, 0.18, 1.0], 0.02, 0.72, pattern="foliage")
    m_leaf_sun = b.add_mat("canopy_sun", [0.28, 0.56, 0.24, 1.0], 0.02, 0.66, pattern="foliage")

    root = b.add_empty("Root")
    parts = [
        # Flared buttressed ancient trunk
        (lathe_geom([(1.25, 0.0), (0.85, 0.65), (0.58, 1.85), (0.50, 3.05), (0.64, 3.65)], 14), m_bark),
    ]
    # 5 Spreading gnarled boughs + hanging aerial roots!
    boughs = [
        (0, 26, 2.5, 1.65, 3.85, 0.0),
        (72, 30, 2.4, 0.50, 3.85, 1.55),
        (144, 28, 2.5, -1.35, 3.90, 0.95),
        (216, 32, 2.3, -1.30, 3.80, -0.95),
        (288, 26, 2.4, 0.50, 3.85, -1.55),
    ]
    for yaw, tilt, ln, lx, ly, lz in boughs:
        parts.append((transform_geom(lathe_geom([(0.24, 0.0), (0.14, ln)], 8), rz=-tilt, ry=yaw, tx=0.0, ty=2.95, tz=0.0), m_bark))
        # Hanging aerial prop root dropping down to ground
        parts.append((lathe_geom([(0.12, 0.0), (0.06, 1.8), (0.08, 3.65)], 8, lx * 0.92, 0.0, lz * 0.92), m_bark))
        # Layered organic foliage cloud at each bough
        parts.append((ellipsoid_geom(1.55, 0.95, 1.45, 12, 8, lx, ly + 0.65, lz), m_leaf_deep))
        parts.append((ellipsoid_geom(1.18, 0.78, 1.15, 10, 8, lx * 1.12, ly + 1.15, lz * 1.12), m_leaf_sun))
    # Towering central crown clusters
    parts.append((ellipsoid_geom(2.05, 1.25, 1.95, 14, 10, 0.0, 5.15, 0.0), m_leaf_deep))
    parts.append((ellipsoid_geom(1.55, 0.95, 1.55, 12, 8, 0.35, 5.85, -0.25), m_leaf_sun))
    parts.append((ellipsoid_geom(1.30, 0.85, 1.30, 12, 8, -0.45, 5.65, 0.35), m_leaf_sun))

    b.add_mesh("BanyanTree", parts, parent=root)
    return b, {}, False


def build_sakura_blossom_tree():
    b = PremiumBuilder("sakura_blossom_tree", "anime", 256)
    m_bark = b.add_mat("cherry_bark", [0.26, 0.16, 0.14, 1.0], 0.03, 0.82, pattern="bark")
    m_pink = b.add_mat("sakura_pink", [0.98, 0.66, 0.78, 1.0], 0.02, 0.62, pattern="foliage")
    m_ivory = b.add_mat("sakura_ivory", [1.0, 0.86, 0.92, 1.0], 0.02, 0.56, pattern="foliage")

    root = b.add_empty("Root")
    parts = [
        # Graceful sweeping dark cherry trunk
        (lathe_geom([(0.62, 0.0), (0.42, 0.55), (0.32, 1.65), (0.28, 2.75)], 12), m_bark),
        (transform_geom(lathe_geom([(0.26, 0.0), (0.14, 2.2)], 10), rz=32, tx=-0.05, ty=2.35, tz=0.0), m_bark),
        (transform_geom(lathe_geom([(0.24, 0.0), (0.12, 2.1)], 10), rz=-36, ry=40, tx=0.05, ty=2.45, tz=0.0), m_bark),
        (transform_geom(lathe_geom([(0.22, 0.0), (0.12, 1.9)], 10), rx=38, tx=0.0, ty=2.40, tz=0.08), m_bark),
        (transform_geom(lathe_geom([(0.20, 0.0), (0.10, 1.8)], 10), rx=-34, tx=0.0, ty=2.45, tz=-0.08), m_bark),
        # Cascading pink & ivory sakura blossom clouds
        (ellipsoid_geom(1.95, 1.05, 1.85, 14, 10, 0.0, 4.55, 0.0), m_pink),
        (ellipsoid_geom(1.45, 0.88, 1.38, 12, 8, -1.45, 3.85, 0.25), m_pink),
        (ellipsoid_geom(1.40, 0.85, 1.35, 12, 8, 1.38, 3.95, -0.45), m_ivory),
        (ellipsoid_geom(1.30, 0.78, 1.25, 12, 8, 0.25, 3.75, 1.42), m_pink),
        (ellipsoid_geom(1.22, 0.75, 1.20, 12, 8, -0.35, 3.90, -1.32), m_ivory),
        (ellipsoid_geom(1.28, 0.76, 1.22, 12, 8, 0.15, 5.25, 0.10), m_ivory),
    ]
    b.add_mesh("SakuraTree", parts, parent=root)
    return b, {}, False


def build_enchanted_alchemist_table():
    b = PremiumBuilder("enchanted_alchemist_table", "realistic", 256)
    m_oak = b.add_mat("alchemist_oak", [0.34, 0.21, 0.12, 1.0], 0.04, 0.72, pattern="wood_planks")
    m_brass = b.add_mat("alembic_brass", [0.88, 0.68, 0.24, 1.0], 0.90, 0.22, pattern="gold_filigree")
    m_pot_g = b.add_mat("elixir_emerald", [0.16, 0.92, 0.56, 1.0], 0.12, 0.14, emissive=[0.14, 0.76, 0.44], pattern="glow_rune")
    m_pot_p = b.add_mat("elixir_violet", [0.76, 0.26, 1.0, 1.0], 0.12, 0.14, emissive=[0.60, 0.20, 0.85], pattern="glow_rune")

    root = b.add_empty("Root")
    parts = [
        # Heavy beveled oak tabletop + lower shelf + 4 turned legs
        (bevel_box_geom(1.95, 0.12, 0.96, 0.03, 0.0, 0.86, 0.0), m_oak),
        (bevel_box_geom(1.68, 0.06, 0.72, 0.02, 0.0, 0.26, 0.0), m_oak),
        # Open Grimoire Spellbook on brass lectern
        (transform_geom(bevel_box_geom(0.42, 0.06, 0.32, 0.015), rx=22, tx=0.0, ty=1.02, tz=0.08), m_brass),
        (transform_geom(bevel_box_geom(0.38, 0.05, 0.28, 0.01), rx=22, tx=0.0, ty=1.05, tz=0.09), m_pot_p),
        # Sculpted Lathed Brass Alembic Distillation Coil
        (lathe_geom([(0.16, 0.92), (0.20, 1.06), (0.14, 1.24), (0.05, 1.36), (0.09, 1.44)], 14, -0.62, 0.0, -0.10), m_brass),
        (torus_geom(0.11, 0.022, 14, 6, -0.44, 1.32, -0.10, axis="z"), m_brass),
        # Glowing Emerald & Violet Lathed Potion Flasks
        (lathe_geom([(0.10, 0.92), (0.14, 1.02), (0.04, 1.18), (0.06, 1.24)], 12, -0.32, 0.0, 0.22), m_pot_g),
        (lathe_geom([(0.09, 0.92), (0.13, 1.04), (0.035, 1.20), (0.05, 1.26)], 12, 0.56, 0.0, 0.16), m_pot_p),
        (lathe_geom([(0.07, 0.92), (0.10, 1.00), (0.03, 1.12)], 10, 0.72, 0.0, -0.04), m_pot_g),
        # Glowing Scrying Crystal Orb on Brass Tripod
        (lathe_geom([(0.12, 0.92), (0.06, 1.02), (0.10, 1.08)], 12, 0.52, 0.0, -0.22), m_brass),
        (ellipsoid_geom(0.14, 0.14, 0.14, 14, 10, 0.52, 1.20, -0.22), m_pot_p),
        # Brass candelabra & mortar on lower shelf
        (lathe_geom([(0.12, 0.29), (0.16, 0.44), (0.14, 0.48)], 12, -0.42, 0.0, 0.0), m_brass),
        (lathe_geom([(0.11, 0.29), (0.14, 0.42), (0.04, 0.54)], 12, 0.36, 0.0, 0.0), m_pot_g),
    ]
    for lx in (-0.82, 0.82):
        for lz in (-0.36, 0.36):
            parts.append((lathe_geom([(0.055, 0.0), (0.075, 0.28), (0.055, 0.58), (0.08, 0.82)], 10, lx, 0.0, lz), m_oak))

    b.add_mesh("AlchemistTable", parts, parent=root)
    return b, {}, False


def build_hologram_war_table():
    b = PremiumBuilder("hologram_war_table", "realistic", 256)
    m_base = b.add_mat("command_steel", [0.18, 0.21, 0.27, 1.0], 0.78, 0.30, pattern="plate_armor")
    m_trim = b.add_mat("titanium_trim", [0.46, 0.52, 0.60, 1.0], 0.85, 0.24, pattern="carbon_fiber")
    m_holo = b.add_mat("holo_cyan", [0.12, 0.94, 1.0, 1.0], 0.12, 0.12, emissive=[0.12, 0.85, 0.98], pattern="neon_circuit")
    m_alert = b.add_mat("holo_amber", [1.0, 0.64, 0.14, 1.0], 0.12, 0.14, emissive=[0.90, 0.52, 0.10], pattern="glow_rune")

    root = b.add_empty("Root")
    b.add_mesh("Pedestal", [
        (lathe_geom([(0.92, 0.0), (0.86, 0.16), (0.56, 0.42), (0.64, 0.78), (1.18, 0.94), (1.12, 1.06)], 16), m_base),
        (torus_geom(1.16, 0.05, 20, 8, 0.0, 1.00, 0.0), m_trim),
        (torus_geom(0.94, 0.025, 20, 6, 0.0, 1.07, 0.0), m_holo),
        (lathe_geom([(0.82, 1.05), (0.82, 1.08)], 18), m_holo),
    ], parent=root)

    # Counter-rotating animated holographic planet + orbital rings!
    ring_outer = b.add_mesh("HoloRingOuter", [
        (torus_geom(0.76, 0.024, 24, 6, 0.0, 0.0, 0.0), m_holo),
        (ellipsoid_geom(0.06, 0.06, 0.06, 8, 6, 0.76, 0.0, 0.0), m_alert),
        (ellipsoid_geom(0.06, 0.06, 0.06, 8, 6, -0.76, 0.0, 0.0), m_alert),
    ], translation=(0.0, 1.48, 0.0), parent=root)

    holo_core = b.add_mesh("HoloCore", [
        (ellipsoid_geom(0.28, 0.28, 0.28, 16, 12, 0.0, 0.0, 0.0), m_holo),
        (transform_geom(torus_geom(0.48, 0.02, 20, 6), rx=30), m_alert),
        (transform_geom(torus_geom(0.56, 0.018, 20, 6), rz=-28), m_holo),
    ], translation=(0.0, 1.50, 0.0), parent=root)

    b.add_anim("idle", True, [
        (ring_outer, "rotation", [0.0, 1.5, 3.0, 4.5, 6.0], [_q(0, 1, 0, 0), _q(0, 1, 0, 90), _q(0, 1, 0, 180), _q(0, 1, 0, 270), _q(0, 1, 0, 360)]),
        (holo_core, "rotation", [0.0, 1.5, 3.0, 4.5, 6.0], [_q(0, 1, 0, 0), _q(0, 1, 0, -90), _q(0, 1, 0, -180), _q(0, 1, 0, -270), _q(0, 1, 0, -360)]),
        (holo_core, "translation", [0.0, 1.5, 3.0, 4.5, 6.0], [(0, 1.48, 0), (0, 1.58, 0), (0, 1.48, 0), (0, 1.58, 0), (0, 1.48, 0)]),
    ])
    return b, {"idle": {"loop": True, "speed": 0.0, "seconds": 6.0}}, False


def build_golden_throne_chair():
    b = PremiumBuilder("golden_throne_chair", "realistic", 256)
    m_gold = b.add_mat("throne_gold", [0.92, 0.74, 0.22, 1.0], 0.92, 0.20, pattern="gold_filigree")
    m_velvet = b.add_mat("royal_velvet", [0.64, 0.08, 0.14, 1.0], 0.04, 0.80, pattern="fabric_weave")
    m_marble = b.add_mat("palace_marble", [0.92, 0.90, 0.86, 1.0], 0.06, 0.30, pattern="stone_ashlar")
    m_ruby = b.add_mat("crown_ruby", [0.96, 0.16, 0.26, 1.0], 0.25, 0.12, emissive=[0.52, 0.08, 0.14], pattern="glow_rune")

    root = b.add_empty("Root")
    parts = [
        # Two-stepped marble royal dais with crimson carpet runner
        (bevel_box_geom(1.90, 0.16, 1.80, 0.04, 0.0, 0.08, 0.0), m_marble),
        (bevel_box_geom(1.52, 0.16, 1.44, 0.04, 0.0, 0.24, -0.08), m_marble),
        (bevel_box_geom(0.86, 0.04, 1.76, 0.01, 0.0, 0.17, 0.02), m_velvet),
        # Throne seat frame + plush velvet cushion
        (bevel_box_geom(1.06, 0.22, 0.88, 0.04, 0.0, 0.76, -0.10), m_gold),
        (bevel_box_geom(0.92, 0.18, 0.76, 0.06, 0.0, 0.92, -0.08), m_velvet),
        # 4 Sculpted turned golden throne legs
        (lathe_geom([(0.08, 0.32), (0.055, 0.52), (0.085, 0.74)], 10, -0.44, 0.0, 0.24), m_gold),
        (lathe_geom([(0.08, 0.32), (0.055, 0.52), (0.085, 0.74)], 10, 0.44, 0.0, 0.24), m_gold),
        (lathe_geom([(0.08, 0.32), (0.055, 0.52), (0.085, 0.74)], 10, -0.44, 0.0, -0.44), m_gold),
        (lathe_geom([(0.08, 0.32), (0.055, 0.52), (0.085, 0.74)], 10, 0.44, 0.0, -0.44), m_gold),
        # Ornate gilded armrests with lion-paw spheres
        (bevel_box_geom(0.14, 0.12, 0.84, 0.03, -0.48, 1.24, -0.08), m_gold),
        (bevel_box_geom(0.14, 0.12, 0.84, 0.03, 0.48, 1.24, -0.08), m_gold),
        (lathe_geom([(0.06, 0.84), (0.07, 1.20)], 10, -0.48, 0.0, 0.24), m_gold),
        (lathe_geom([(0.06, 0.84), (0.07, 1.20)], 10, 0.48, 0.0, 0.24), m_gold),
        (ellipsoid_geom(0.09, 0.09, 0.09, 10, 8, -0.48, 1.24, 0.34), m_gold),
        (ellipsoid_geom(0.09, 0.09, 0.09, 10, 8, 0.48, 1.24, 0.34), m_gold),
        # Soaring Cathedral-Arch High Backrest + Velvet Tufted Panel
        (bevel_box_geom(1.06, 1.48, 0.16, 0.04, 0.0, 1.62, -0.48), m_gold),
        (bevel_box_geom(0.84, 1.26, 0.12, 0.04, 0.0, 1.62, -0.42), m_velvet),
        (arch_geom(0.42, 0.14, 0.18, 0, 180, 14, 0.0, 2.28, -0.48, pointed=0.25), m_gold),
        # Twin side finials + Jeweled Royal Crown Medallion at apex
        (lathe_geom([(0.08, 2.34), (0.11, 2.52), (0.03, 2.74)], 10, -0.48, 0.0, -0.48), m_gold),
        (lathe_geom([(0.08, 2.34), (0.11, 2.52), (0.03, 2.74)], 10, 0.48, 0.0, -0.48), m_gold),
        (torus_geom(0.16, 0.04, 14, 6, 0.0, 2.84, -0.48, axis="z"), m_gold),
        (ellipsoid_geom(0.11, 0.14, 0.07, 10, 8, 0.0, 2.84, -0.46), m_ruby),
    ]
    b.add_mesh("GoldenThrone", parts, parent=root)
    return b, {}, False


SPECS = [
    # Heroes & Bosses (6)
    ("people/royal_paladin", "فارس ملكي مدرع", "Royal Armored Paladin", "people", "realistic", "past", "RPG، قتال، مغامرة", build_royal_paladin),
    ("people/moroccan_assassin", "مقاتل صحراوي مقنع", "Moroccan Desert Assassin", "people", "realistic", "past", "مغامرة، تسلل، قتال", build_moroccan_assassin),
    ("people/cyber_samurai", "ساموراي سايبرنيتيك", "Cyberpunk Neon Samurai", "people", "anime", "future", "قتال، أكشن، سايبر", build_cyber_samurai),
    ("people/shadow_necromancer", "ساحر الظلال القديم", "Shadow Necromancer Mage", "people", "cartoon", "past", "RPG، سحر، مغامرة", build_shadow_necromancer),
    ("creatures/ancient_sand_colossus", "عملاق الرمال القديم", "Ancient Sand Colossus Boss", "creatures", "realistic", "past", "زعيم، RPG، مغامرة", build_ancient_sand_colossus),
    ("creatures/crimson_oni_warlord", "أوني قرمزي محارب", "Crimson Oni Warlord Boss", "creatures", "anime", "past", "زعيم، قتال، أنمي", build_crimson_oni_warlord),
    # Vehicles & Mounts (4)
    ("vehicles/rally_desert_buggy", "سيارة رالي صحراوية", "Desert Rally Buggy", "vehicles", "realistic", "present", "سباق، مغامرة، صحراء", build_rally_desert_buggy),
    ("vehicles/royal_galleon_ship", "سفينة غاليون ملكية", "Royal Sailing Galleon", "vehicles", "realistic", "past", "مغامرة، قراصنة، بحر", build_royal_galleon_ship),
    ("vehicles/cyber_hypercar", "سيارة خارقة سايبر", "Cyberpunk Neon Hypercar", "vehicles", "anime", "future", "سباق، سايبر، أنمي", build_cyber_hypercar),
    ("animals/armored_warhorse", "حصان حربي مدرع", "Armored Warhorse Mount", "animals", "realistic", "past", "RPG، فروسية، مغامرة", build_armored_warhorse),
    # Landmarks & Architecture (5)
    ("buildings/moroccan_grand_riad", "رياض مغربي فخم", "Grand Moroccan Riad Palace", "buildings", "realistic", "past", "مدينة، مغامرة، تراث", build_moroccan_grand_riad),
    ("buildings/gothic_cathedral_spire", "كاتدرائية قوطية شامخة", "Gothic Cathedral Spire", "buildings", "realistic", "past", "رعب، RPG، قوطي", build_gothic_cathedral_spire),
    ("buildings/cyberpunk_neon_tower", "برج سايبر نيون", "Cyberpunk Neon Skyscraper", "buildings", "anime", "future", "سايبر، أنمي، مدينة", build_cyberpunk_neon_tower),
    ("buildings/japanese_pagoda_temple", "معبد باغودا ياباني", "Japanese Pagoda Temple", "buildings", "anime", "past", "أنمي، ساموراي، مغامرة", build_japanese_pagoda_temple),
    ("buildings/medieval_windmill", "طاحونة هوائية قروية", "Animated Medieval Windmill", "buildings", "cartoon", "past", "قرية، مزرعة، مغامرة", build_medieval_windmill),
    # Nature & Interactive Props (5)
    ("nature/ancient_banyan_tree", "شجرة بانيان عتيقة", "Ancient Banyan Tree", "nature", "realistic", "any", "غابة، مغامرة، طبيعة", build_ancient_banyan_tree),
    ("nature/sakura_blossom_tree", "شجرة ساكورا مزهرة", "Sakura Cherry Blossom Tree", "nature", "anime", "any", "أنمي، طبيعة، معبد", build_sakura_blossom_tree),
    ("props/enchanted_alchemist_table", "طاولة الخيميائي المسحورة", "Enchanted Alchemist Table", "props", "realistic", "past", "RPG، سحر، ديكور", build_enchanted_alchemist_table),
    ("props/hologram_war_table", "طاولة الهولوغرام الحربية", "Animated Hologram War Table", "props", "realistic", "future", "خيال علمي، استراتيجية", build_hologram_war_table),
    ("props/golden_throne_chair", "عرش ذهبي ملكي", "Royal Golden Throne", "props", "realistic", "past", "قصر، RPG، زعيم", build_golden_throne_chair),
]


def main() -> None:
    idx_path = os.path.join(ML, "index.json")
    idx = json.load(open(idx_path, encoding="utf-8"))
    added = 0
    for rel, name_ar, name_en, kind, style, era, games, builder_fn in SPECS:
        mid = rel.split("/")[-1]
        mdir = os.path.join(ML, rel)
        os.makedirs(mdir, exist_ok=True)
        b, clips, flies = builder_fn()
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
        vram_tex = b.vram_tex_bytes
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
            "source": "Kawakib Wave 7 Premium Collection (v2.6)",
            "source_page": "",
            "mirror": "",
            "source_file": "tools/make_wave7_models.py",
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
            "flies": flies,
            "clips": clips,
            "face_shapes": [],
            "scene": f"{mid}.tscn",
            "verdict": "موديل Wave 7 Premium منحوت بخامات PBR 3-Map عالية الدقة وأرضية Y=0",
            "versions": [{
                "v": 1.0,
                "label": "النسخة 1، Wave 7 Premium PBR v2.6",
                "date": TODAY,
                "timestamp": NOW_TS,
                "file": f"{mid}.glb",
                "bytes": float(fbytes),
                "changes": [
                    "نحت ثلاثي الأبعاد متقدم (Lathe / Bevel / Arch / Torus / Curved Hull) بخامات PBR 3-Map مخصصة",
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
            }],
            "hair": False,
        }
        open(os.path.join(mdir, "model.json"), "w", encoding="utf-8").write(json.dumps(mj, ensure_ascii=False, indent=1))
        w3.make_placeholder_thumb(mid)
        if rel not in idx:
            idx.append(rel)
            added += 1
        mb = (vram_tex + vram_mesh) / 1048576.0
        print(f"  + {rel:38s} h={h:5.2f}m  tris={b.tris:5d}  vram={mb:4.2f}MB  clips={len(clips)}")

    open(idx_path, "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False, indent=1))
    print(f"\nWave 7 models complete: +{added} new Premium PBR 3-Map models -> {len(idx)} total entries in index.json")


if __name__ == "__main__":
    main()
