#!/usr/bin/env python3
"""Batch non-destructive model improver driven by docs/model_audit_report.json.

Follows the kawakib-model-improver skill strictly:
  1. Archives every modified model's active version into history/<id>_v<N>.glb first.
  2. Fixes all audited defects:
     - Adds box-projected TEXCOORD_0 UVs + embedded 256x256 procedural PNG textures to untextured Wave 1 models.
     - Appends '-loop' to looping GLB animations so Godot 4.8 imports loop_mode=1 (LOOP_LINEAR).
     - Grounds sunken models (speedboat, fishing_boat, giant_spider) cleanly to min_y = 0.000m and syncs height.
     - Fixes prop_plane.tscn vanished node warning.
     - Fixes kits/interactive & kits/anime_props (pieces count, LICENSE.txt, card.jpg).
     - Adds NavigationRegion3D ('Walk') + card.jpg to place_lab, place_anime_cafe, place_anime_station.
  3. Commits new v2 entries into model.json["versions"] with exact change notes.
"""
import io
import json
import math
import os
import random
import struct
import sys
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_versions as mv


def make_procedural_png(rgba: list[float], seed: int, style: str = "cartoon") -> bytes:
    """Create a rich 256x256 procedural PNG texture tinted to baseColorFactor."""
    rng = random.Random(seed)
    r0 = int(max(0, min(255, round(rgba[0] * 255))))
    g0 = int(max(0, min(255, round(rgba[1] * 255))))
    b0 = int(max(0, min(255, round(rgba[2] * 255))))
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (r0, g0, b0))
    px = img.load()
    amp = 16 if style == "realistic" else (10 if style == "cartoon" else 7)
    for y in range(h):
        # Subtle vertical shading + gentle horizontal weave
        grad = int((y / h - 0.5) * amp * 1.3)
        band = int(math.sin(y * 0.25) * (amp * 0.25))
        for x in range(w):
            n = rng.randint(-amp // 2, amp // 2) + grad + band
            if (x % 32 == 0 or y % 32 == 0) and style == "realistic":
                n -= 6
            px[x, y] = (
                max(0, min(255, r0 + n)),
                max(0, min(255, g0 + n)),
                max(0, min(255, b0 + n)),
            )
    dr = ImageDraw.Draw(img)
    # Subtle micro-streaks for natural surface depth
    for _ in range(42):
        x1 = rng.randint(0, w - 1)
        y1 = rng.randint(0, h - 1)
        dx = rng.randint(-28, 28)
        dy = rng.randint(-28, 28)
        delta = rng.choice([-12, 10])
        col = (max(0, min(255, r0 + delta)), max(0, min(255, g0 + delta)), max(0, min(255, b0 + delta)))
        dr.line((x1, y1, x1 + dx, y1 + dy), fill=col, width=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def read_glb(path: str) -> tuple[dict, bytearray]:
    with open(path, "rb") as f:
        data = f.read()
    magic, ver, total = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and ver == 2, f"Not glTF 2.0: {path}"
    jlen, jtype = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20 + jlen].decode("utf-8"))
    boff = 20 + jlen
    blen, btype = struct.unpack_from("<II", data, boff)
    blob = bytearray(data[boff + 8:boff + 8 + blen])
    return gltf, blob


def write_glb(path: str, gltf: dict, blob: bytearray) -> None:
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


def append_bytes(gltf: dict, blob: bytearray, raw: bytes, target: int | None = None) -> int:
    while len(blob) % 4 != 0:
        blob.append(0)
    off = len(blob)
    blob.extend(raw)
    bv = {"buffer": 0, "byteOffset": off, "byteLength": len(raw)}
    if target is not None:
        bv["target"] = target
    gltf.setdefault("bufferViews", []).append(bv)
    return len(gltf["bufferViews"]) - 1


def fix_glb_model(mid: str, mdir: str, d: dict, issue_codes: set[str]) -> list[str]:
    glb_path = os.path.join(mdir, f"{mid}.glb")
    gltf, blob = read_glb(glb_path)
    changes = []

    # 1. Grounding fix (shift all mesh vertices Y by exact -min_y, and any root node Y)
    if "bad_grounding" in issue_codes:
        min_y = float("inf")
        max_y = float("-inf")
        # Compute world min_y across all nodes with meshes (accounting for node translation.y)
        node_ty = {}
        for ni, nd in enumerate(gltf.get("nodes", [])):
            t = nd.get("translation", [0.0, 0.0, 0.0])
            node_ty[ni] = float(t[1])
        # Build parent map for simple translation chain
        parent_map = {}
        for ni, nd in enumerate(gltf.get("nodes", [])):
            for ch in nd.get("children", []):
                parent_map[ch] = ni

        def world_ty(ni: int) -> float:
            y = 0.0
            cur = ni
            while cur is not None:
                y += node_ty.get(cur, 0.0)
                cur = parent_map.get(cur)
            return y

        pos_accs = set()
        for ni, nd in enumerate(gltf.get("nodes", [])):
            if "mesh" not in nd:
                continue
            wy = world_ty(ni)
            mesh = gltf["meshes"][nd["mesh"]]
            for pr in mesh.get("primitives", []):
                ai = pr["attributes"]["POSITION"]
                pos_accs.add(ai)
                acc = gltf["accessors"][ai]
                if "min" in acc and "max" in acc:
                    min_y = min(min_y, float(acc["min"][1]) + wy)
                    max_y = max(max_y, float(acc["max"][1]) + wy)
        if min_y < float("inf") and abs(min_y) > 0.01:
            dy = -min_y
            # Shift every root scene node up by dy (cleanly preserves all local animations!)
            for ri in gltf["scenes"][0].get("nodes", []):
                nd = gltf["nodes"][ri]
                t = list(nd.get("translation", [0.0, 0.0, 0.0]))
                t[1] = round(float(t[1]) + dy, 5)
                nd["translation"] = t
            new_h = round(max_y + dy, 2)
            d["height"] = new_h
            changes.append(f"تثبيت الموديل فوق الأرض (Y=0 بدل {min_y:.2f}m) وتصحيح الطول لـ {new_h:.2f}m")

    # 2. Loop suffix fix for Godot 4.8 GLB importer
    if "loop_mismatch" in issue_codes:
        fixed_loops = []
        clips_meta = d.get("clips", {})
        for anim in gltf.get("animations", []):
            aname = anim.get("name", "")
            base = aname[:-5] if aname.endswith("-loop") else aname
            want_loop = bool(clips_meta.get(base, {}).get("loop", False))
            if want_loop and not aname.endswith("-loop"):
                anim["name"] = base + "-loop"
                fixed_loops.append(base)
        if fixed_loops:
            changes.append("تفعيل تكرار الحركات بسلاسة (-loop): " + ", ".join(fixed_loops))

    # 3. Missing TEXCOORD_0 UVs + embedded procedural PNG textures
    if "missing_uv" in issue_codes:
        uv_added = 0
        for mesh in gltf.get("meshes", []):
            for pr in mesh.get("primitives", []):
                if "TEXCOORD_0" in pr["attributes"]:
                    continue
                pos_acc = gltf["accessors"][pr["attributes"]["POSITION"]]
                bv = gltf["bufferViews"][pos_acc["bufferView"]]
                count = pos_acc["count"]
                off = bv.get("byteOffset", 0) + pos_acc.get("byteOffset", 0)
                stride = bv.get("byteStride", 12)
                uvs = bytearray()
                mn = pos_acc.get("min", [-1, -1, -1])
                mx = pos_acc.get("max", [1, 1, 1])
                sx = max(mx[0] - mn[0], 0.01)
                sy = max(mx[1] - mn[1], 0.01)
                sz = max(mx[2] - mn[2], 0.01)
                for k in range(count):
                    x, y, z = struct.unpack_from("<fff", blob, off + k * stride)
                    u = ((x - mn[0]) / sx + (z - mn[2]) / sz) * 0.5
                    v = 1.0 - (y - mn[1]) / sy
                    uvs.extend(struct.pack("<ff", max(0.0, min(1.0, u)), max(0.0, min(1.0, v))))
                uv_bv = append_bytes(gltf, blob, bytes(uvs), target=34962)
                gltf["accessors"].append({
                    "bufferView": uv_bv,
                    "componentType": 5126,
                    "count": count,
                    "type": "VEC2",
                    "min": [0.0, 0.0],
                    "max": [1.0, 1.0],
                })
                pr["attributes"]["TEXCOORD_0"] = len(gltf["accessors"]) - 1
                uv_added += 1

        # Add embedded procedural PNG textures for every material lacking baseColorTexture
        mats = gltf.get("materials", [])
        if mats and uv_added > 0:
            if not gltf.get("samplers"):
                gltf["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
            tex_added = 0
            for mi, mat in enumerate(mats):
                pbr = mat.setdefault("pbrMetallicRoughness", {})
                if "baseColorTexture" in pbr:
                    continue
                col = pbr.get("baseColorFactor", [0.8, 0.8, 0.8, 1.0])
                png = make_procedural_png(col, seed=hash((mid, mi)) & 0xFFFFFFFF, style=d.get("style", "cartoon"))
                ibv = append_bytes(gltf, blob, png)
                gltf.setdefault("images", []).append({"bufferView": ibv, "mimeType": "image/png"})
                img_idx = len(gltf["images"]) - 1
                gltf.setdefault("textures", []).append({"sampler": 0, "source": img_idx})
                tex_idx = len(gltf["textures"]) - 1
                pbr["baseColorTexture"] = {"index": tex_idx}
                pbr["baseColorFactor"] = [1.0, 1.0, 1.0, float(col[3]) if len(col) > 3 else 1.0]
                tex_added += 1
            if tex_added > 0:
                changes.append(f"إضافة خرائط UV ({uv_added} أسطح) وتيكستور PNG إجرائي ({tex_added} خامات) لتحسين الواقعية")

    write_glb(glb_path, gltf, blob)
    return changes


def fix_prop_plane_tscn(mdir: str) -> list[str]:
    tp = os.path.join(mdir, "prop_plane.tscn")
    if not os.path.isfile(tp):
        return []
    txt = open(tp, encoding="utf-8").read()
    if '[node name="Body" parent="Model"' in txt:
        # Remove broken stale override (prop_plane.glb has Root/Body inside animated scene)
        clean = """[gd_scene format=3]

[ext_resource type="PackedScene" path="res://model_library/vehicles/prop_plane/prop_plane.glb" id="1"]

[node name="PropPlane" type="Node3D"]
metadata/model_id = "prop_plane"

[node name="Model" parent="." instance=ExtResource("1")]
"""
        with open(tp, "w", encoding="utf-8") as f:
            f.write(clean)
        return ["إصلاح تحذير العقدة المفقودة Model/Body في ملف المشهد prop_plane.tscn"]
    return []


def fix_kits() -> None:
    for kid in ("interactive", "anime_props"):
        kdir = os.path.join(ML, "kits", kid)
        kj = json.load(open(os.path.join(kdir, "kit.json"), encoding="utf-8"))
        mj_path = os.path.join(kdir, "model.json")
        md = json.load(open(mj_path, encoding="utf-8"))
        md["pieces"] = len(kj.get("pieces", []))
        with open(mj_path, "w", encoding="utf-8") as f:
            json.dump(md, f, ensure_ascii=False, indent=1)
        lic = os.path.join(kdir, "LICENSE.txt")
        if not os.path.isfile(lic):
            with open(lic, "w", encoding="utf-8") as f:
                f.write("CC0 1.0 Universal — Kawakib Procedural Kit\n")
        card = os.path.join(kdir, "card.jpg")
        thumb = os.path.join(ROOT, "ui", "thumbs", f"{kid}.webp")
        if not os.path.isfile(card) and os.path.isfile(thumb):
            Image.open(thumb).convert("RGB").save(card, format="JPEG", quality=88)
        print(f"Fixed kit {kid}: pieces={md['pieces']}, LICENSE.txt, card.jpg")


def fix_places() -> None:
    # Add NavigationRegion3D ('Walk') + card.jpg to place_lab, place_anime_cafe, place_anime_station
    dims = {
        "place_lab": (10.2, 13.2),
        "place_anime_cafe": (7.2, 6.2),
        "place_anime_station": (13.2, 8.2),
    }
    for pid, (hx, hz) in dims.items():
        pdir = os.path.join(ML, "places", pid)
        tp = os.path.join(pdir, f"{pid}.tscn")
        txt = open(tp, encoding="utf-8").read()
        if '[node name="Walk"' not in txt:
            nav_sub = (
                '\n[sub_resource type="NavigationMesh" id="nav_walk"]\n'
                f'vertices = PackedVector3Array(-{hx}, 0.05, -{hz}, {hx}, 0.05, -{hz}, {hx}, 0.05, {hz}, -{hx}, 0.05, {hz})\n'
                'polygons = [PackedInt32Array(0, 1, 2, 3)]\n'
            )
            # Insert sub_resource right before the first [node ...]
            idx = txt.find("\n[node ")
            txt = txt[:idx] + nav_sub + txt[idx:]
            txt += '\n[node name="Walk" type="NavigationRegion3D" parent="."]\nnavigation_mesh = SubResource("nav_walk")\n'
            with open(tp, "w", encoding="utf-8") as f:
                f.write(txt)
        card = os.path.join(pdir, "card.jpg")
        thumb = os.path.join(ROOT, "ui", "thumbs", f"{pid}.webp")
        if not os.path.isfile(card) and os.path.isfile(thumb):
            Image.open(thumb).convert("RGB").save(card, format="JPEG", quality=88)
        print(f"Fixed place {pid}: added Walk NavigationRegion3D ({hx*2:.0f}x{hz*2:.0f}m) + card.jpg")


def main() -> None:
    report = json.load(open(os.path.join(ROOT, "docs", "model_audit_report.json"), encoding="utf-8"))
    # Include giant_spider grounding fix from tight_check as well
    by_id = {f["id"]: {i["code"] for i in f["issues"]} for f in report["findings"]}
    by_id.setdefault("giant_spider", set()).add("bad_grounding")

    improved = 0
    for mid, codes in sorted(by_id.items()):
        mdir = mv.find_model_dir(mid)
        d_before = mv.load_meta(mdir)
        # Skip if already upgraded in a prior run with history/<mid>_v1.glb
        hist_v1 = os.path.join(mdir, "history", f"{mid}_v1.glb")
        need_archive = not os.path.isfile(hist_v1)
        if need_archive:
            mv.archive_current(mid)
        d = mv.load_meta(mdir)
        changes = fix_glb_model(mid, mdir, d, codes)
        if mid == "prop_plane":
            changes += fix_prop_plane_tscn(mdir)
        # Persist any height updates before commit
        mv.save_meta(mdir, d)
        if need_archive or len(d["versions"]) < 2:
            # Estimate updated VRAM when textures were added
            vram = dict(d["versions"][-1].get("vram", {}))
            if "missing_uv" in codes:
                vram["textures"] = max(int(vram.get("textures", 0)), 262144)
                vram["total"] = int(vram["textures"]) + int(vram.get("meshes", 32768))
                vram["texture_count"] = max(int(vram.get("texture_count", 0)), 1)
            mv.commit_new_version(mid, changes=changes, label="النسخة 2، تحسين AI", vram=vram)
        improved += 1
        print(f"  ✓ {mid:20s} -> {len(changes)} fix(es): {'; '.join(changes)}")

    fix_kits()
    fix_places()
    print(f"\nImproved {improved} standalone models (all previous versions archived in history/), 2 kits, and 3 places.")


if __name__ == "__main__":
    main()
