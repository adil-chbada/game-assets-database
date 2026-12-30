#!/usr/bin/env python3
"""Upgrades flagship procedural heroes, bosses, and vehicles with Midpoint Subdivision +
Laplacian organic smoothing + smooth vertex normals + extra motion clips (jump, cheer),
archiving the previous version into history/<id>_v<N>.glb for 3-Way Compare!

Usage:
  python3 tools/upgrade_organic_v4.py
"""
import json
import math
import os
import struct
import sys
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_versions as mv

TARGETS = [
    "medieval_knight", "anime_zombie", "medina_merchant", "stone_golem",
    "werewolf", "hoverbike", "speedboat", "car_police",
]


def read_glb(path: str):
    with open(path, "rb") as f:
        data = f.read()
    jlen, _ = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20 + jlen].decode("utf-8"))
    boff = 20 + jlen
    blen, _ = struct.unpack_from("<II", data, boff)
    blob = bytearray(data[boff + 8:boff + 8 + blen])
    return gltf, blob


def write_glb(path: str, gltf: dict, blob: bytearray) -> int:
    while len(blob) % 4 != 0:
        blob.append(0)
    gltf["buffers"][0]["byteLength"] = len(blob)
    jb = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(jb) % 4 != 0:
        jb += b" "
    total = 12 + 8 + len(jb) + 8 + len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack("<II", len(blob), 0x004E4942))
        f.write(blob)
    return total


def append_bv(gltf: dict, blob: bytearray, raw: bytes, target: int | None = None) -> int:
    while len(blob) % 4 != 0:
        blob.append(0)
    off = len(blob)
    blob.extend(raw)
    bv = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
    if target is not None:
        bv["target"] = target
    gltf["bufferViews"].append(bv)
    return len(gltf["bufferViews"]) - 1


def read_accessor(gltf: dict, blob: bytearray, acc_i: int):
    acc = gltf["accessors"][acc_i]
    bv = gltf["bufferViews"][acc["bufferView"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    cnt = acc["count"]
    ctype = acc["componentType"]
    typ = acc["type"]
    fmt_c = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[ctype]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[typ]
    esize = struct.calcsize("<" + fmt_c * ncomp)
    stride = bv.get("byteStride", esize)
    out = []
    for k in range(cnt):
        vals = struct.unpack_from("<" + fmt_c * ncomp, blob, off + k * stride)
        out.append(vals[0] if ncomp == 1 else vals)
    return out


def subdivide_and_smooth(pos, uvs, idx, smooth_factor=0.22):
    """1-level triangle midpoint subdivision + gentle welded-position Laplacian rounding."""
    new_pos = list(pos)
    new_uvs = list(uvs) if uvs else [(0.0, 0.0)] * len(pos)
    new_idx = []
    mid_cache = {}

    def mid(a: int, b: int) -> int:
        key = (a, b) if a < b else (b, a)
        if key in mid_cache:
            return mid_cache[key]
        pa, pb = new_pos[a], new_pos[b]
        ua, ub = new_uvs[a], new_uvs[b]
        mi = len(new_pos)
        new_pos.append(((pa[0] + pb[0]) * 0.5, (pa[1] + pb[1]) * 0.5, (pa[2] + pb[2]) * 0.5))
        new_uvs.append(((ua[0] + ub[0]) * 0.5, (ua[1] + ub[1]) * 0.5))
        mid_cache[key] = mi
        return mi

    for t in range(0, len(idx), 3):
        a, b, c = idx[t], idx[t + 1], idx[t + 2]
        ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
        new_idx += [a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca]

    # Spatial weld graph so split-face boxes round smoothly along shared seams without cracking!
    def qkey(p): return (round(p[0], 4), round(p[1], 4), round(p[2], 4))
    key_to_verts = defaultdict(list)
    for vi, p in enumerate(new_pos):
        key_to_verts[qkey(p)].append(vi)
    nbrs = defaultdict(set)
    for t in range(0, len(new_idx), 3):
        ka, kb, kc = qkey(new_pos[new_idx[t]]), qkey(new_pos[new_idx[t + 1]]), qkey(new_pos[new_idx[t + 2]])
        nbrs[ka].update([kb, kc]); nbrs[kb].update([ka, kc]); nbrs[kc].update([ka, kb])

    # Keep bottom Y=0 vertices grounded while smoothing organic contours
    min_y = min(p[1] for p in new_pos)
    smoothed = {}
    for k, ns in nbrs.items():
        if not ns:
            smoothed[k] = k
            continue
        ax = sum(n[0] for n in ns) / len(ns)
        ay = sum(n[1] for n in ns) / len(ns)
        az = sum(n[2] for n in ns) / len(ns)
        sy = k[1] if abs(k[1] - min_y) < 0.015 else k[1] + (ay - k[1]) * smooth_factor
        smoothed[k] = (k[0] + (ax - k[0]) * smooth_factor, sy, k[2] + (az - k[2]) * smooth_factor)

    for k, vis in key_to_verts.items():
        sp = smoothed.get(k, k)
        for vi in vis:
            new_pos[vi] = sp

    # Recompute smooth area-weighted vertex normals across welded keys
    nacc = defaultdict(lambda: [0.0, 0.0, 0.0])
    for t in range(0, len(new_idx), 3):
        i0, i1, i2 = new_idx[t], new_idx[t + 1], new_idx[t + 2]
        p0, p1, p2 = new_pos[i0], new_pos[i1], new_pos[i2]
        e1 = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
        e2 = (p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2])
        nx = e1[1] * e2[2] - e1[2] * e2[1]
        ny = e1[2] * e2[0] - e1[0] * e2[2]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        for vi in (i0, i1, i2):
            k = qkey(new_pos[vi])
            nacc[k][0] += nx; nacc[k][1] += ny; nacc[k][2] += nz

    new_nrm = []
    for p in new_pos:
        v = nacc[qkey(p)]
        ln = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) or 1.0
        new_nrm.append((v[0] / ln, v[1] / ln, v[2] / ln))

    return new_pos, new_nrm, new_uvs, new_idx


def euler_q(rx, ry, rz):
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return (
        sx * cy * cz - cx * sy * sz,
        cx * sy * cz + sx * cy * sz,
        cx * cy * sz - sx * sy * cz,
        cx * cy * cz + sx * sy * sz,
    )


def add_clip(gltf, blob, name: str, channels: list):
    samplers, chs = [], []
    for ni, path, times, vals in channels:
        bv_t = append_bv(gltf, blob, b"".join(struct.pack("<f", t) for t in times))
        at = len(gltf["accessors"])
        gltf["accessors"].append({"bufferView": bv_t, "componentType": 5126, "count": len(times), "type": "SCALAR", "min": [min(times)], "max": [max(times)]})
        comp = 4 if path == "rotation" else 3
        bv_v = append_bv(gltf, blob, b"".join(struct.pack("<" + "f" * comp, *v) for v in vals))
        av = len(gltf["accessors"])
        gltf["accessors"].append({"bufferView": bv_v, "componentType": 5126, "count": len(vals), "type": "VEC4" if comp == 4 else "VEC3"})
        si = len(samplers)
        samplers.append({"input": at, "interpolation": "LINEAR", "output": av})
        chs.append({"sampler": si, "target": {"node": ni, "path": path}})
    gltf.setdefault("animations", []).append({"name": name, "samplers": samplers, "channels": chs})


def main() -> None:
    upgraded = 0
    for mid in TARGETS:
        mdir = mv.find_model_dir(mid)
        d = mv.load_meta(mdir)
        if any("تنعيم عضوي" in " ".join(v.get("changes", [])) for v in d.get("versions", [])):
            print(f"  (already organic v4) {mid}")
            continue
        mv.archive_current(mid)
        glb_path = os.path.join(mdir, f"{mid}.glb")
        gltf, blob = read_glb(glb_path)

        total_tris = 0
        total_verts = 0
        sf = 0.14 if d["kind"] == "vehicles" else 0.24
        for mesh in gltf.get("meshes", []):
            for pr in mesh.get("primitives", []):
                pos = read_accessor(gltf, blob, pr["attributes"]["POSITION"])
                uvs = read_accessor(gltf, blob, pr["attributes"]["TEXCOORD_0"]) if "TEXCOORD_0" in pr["attributes"] else None
                idx = read_accessor(gltf, blob, pr["indices"]) if "indices" in pr else list(range(len(pos)))
                npos, nnrm, nuvs, nidx = subdivide_and_smooth(pos, uvs, idx, sf)
                total_tris += len(nidx) // 3
                total_verts += len(npos)

                xs = [p[0] for p in npos]; ys = [p[1] for p in npos]; zs = [p[2] for p in npos]
                bv_p = append_bv(gltf, blob, b"".join(struct.pack("<fff", *p) for p in npos), 34962)
                bv_n = append_bv(gltf, blob, b"".join(struct.pack("<fff", *n) for n in nnrm), 34962)
                bv_u = append_bv(gltf, blob, b"".join(struct.pack("<ff", *u) for u in nuvs), 34962)
                use_u32 = len(npos) >= 65535
                bv_i = append_bv(gltf, blob, b"".join(struct.pack("<I" if use_u32 else "<H", i) for i in nidx), 34963)

                ap = len(gltf["accessors"]); gltf["accessors"].append({"bufferView": bv_p, "componentType": 5126, "count": len(npos), "type": "VEC3", "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
                an = len(gltf["accessors"]); gltf["accessors"].append({"bufferView": bv_n, "componentType": 5126, "count": len(nnrm), "type": "VEC3"})
                au = len(gltf["accessors"]); gltf["accessors"].append({"bufferView": bv_u, "componentType": 5126, "count": len(nuvs), "type": "VEC2", "min": [0.0, 0.0], "max": [1.0, 1.0]})
                ai = len(gltf["accessors"]); gltf["accessors"].append({"bufferView": bv_i, "componentType": 5125 if use_u32 else 5123, "count": len(nidx), "type": "SCALAR"})
                pr["attributes"]["POSITION"] = ap
                pr["attributes"]["NORMAL"] = an
                pr["attributes"]["TEXCOORD_0"] = au
                pr["indices"] = ai

        # Enrich animated humanoids/creatures with jump + cheer clips if not present
        extra_clips = []
        d = mv.load_meta(mdir)
        node_by_name = {nd.get("name", ""): i for i, nd in enumerate(gltf.get("nodes", []))}
        root_i = node_by_name.get("Root")
        if root_i is not None and d["kind"] in ("people", "creatures"):
            base_t = list(gltf["nodes"][root_i].get("translation", [0.0, 0.0, 0.0]))
            if "jump" not in d.get("clips", {}):
                add_clip(gltf, blob, "jump", [
                    (root_i, "translation", [0.0, 0.25, 0.55, 0.8], [
                        tuple(base_t),
                        (base_t[0], base_t[1] + 0.42, base_t[2]),
                        (base_t[0], base_t[1] + 0.14, base_t[2]),
                        tuple(base_t),
                    ]),
                ])
                d["clips"]["jump"] = {"seconds": 0.8, "loop": False, "speed": 0.0}
                extra_clips.append("jump")
            if "cheer" not in d.get("clips", {}) and "ArmL" in node_by_name and "ArmR" in node_by_name:
                add_clip(gltf, blob, "cheer", [
                    (node_by_name["ArmL"], "rotation", [0.0, 0.35, 0.7, 1.0], [euler_q(0, 0, 0), euler_q(-2.6, 0, 0.3), euler_q(-2.2, 0, 0.15), euler_q(0, 0, 0)]),
                    (node_by_name["ArmR"], "rotation", [0.0, 0.35, 0.7, 1.0], [euler_q(0, 0, 0), euler_q(-2.6, 0, -0.3), euler_q(-2.2, 0, -0.15), euler_q(0, 0, 0)]),
                ])
                d["clips"]["cheer"] = {"seconds": 1.0, "loop": False, "speed": 0.0}
                extra_clips.append("cheer")
        mv.save_meta(mdir, d)

        write_glb(glb_path, gltf, blob)
        prev_vram = dict(d["versions"][-1].get("vram", {}))
        prev_vram["meshes"] = total_verts * 48
        prev_vram["total"] = int(prev_vram.get("textures", 0)) + prev_vram["meshes"]
        changes = [
            f"تنعيم عضوي للشكل (Midpoint Subdivision + Laplacian Smoothing + Smooth Normals: {total_tris} مثلث)",
        ]
        if extra_clips:
            changes.append("إضافة حركات جديدة من بنك الحركات: " + ", ".join(extra_clips))
        next_v = int(round(float(d["versions"][-1].get("v", 1)))) + 1
        mv.commit_new_version(
            mid,
            changes=changes,
            label=f"النسخة {next_v}، تنعيم عضوي",
            tris=total_tris,
            verts=total_verts,
            vram=prev_vram,
        )
        upgraded += 1
        print(f"  ✓ {mid:20s} -> v{next_v} organic ({total_tris} tris, +{extra_clips})")
    print(f"Upgraded {upgraded} flagship models to organic smooth meshes (archived previous in history/).")


if __name__ == "__main__":
    main()
