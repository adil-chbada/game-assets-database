#!/usr/bin/env python3
"""Upgrades all 33 Wave 1 & Wave 2 procedural models from v2 -> v3 with full PBR 3-Maps
(Albedo + Sobel Normal Map + MetallicRoughness Map), archiving v2 into history/<id>_v2.glb
so CompareView supports true 3-Way comparison (v1 | v2 | v3).
"""
import io
import json
import math
import os
import struct
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_versions as mv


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


def append_bytes(gltf: dict, blob: bytearray, raw: bytes) -> int:
    while len(blob) % 4 != 0:
        blob.append(0)
    off = len(blob)
    blob.extend(raw)
    gltf.setdefault("bufferViews", []).append({"buffer": 0, "byteOffset": off, "byteLength": len(raw)})
    return len(gltf["bufferViews"]) - 1


def build_normal_and_mr_from_albedo(alb_img: Image.Image, metallic: float, roughness: float, style: str) -> tuple[bytes, bytes]:
    im = alb_img.convert("L").resize((128, 128), Image.Resampling.BILINEAR)
    w, h = im.size
    px = im.load()
    nimg = Image.new("RGB", (w, h), (128, 128, 255))
    npx = nimg.load()
    mrimg = Image.new("RGB", (w, h), (255, int(roughness * 255), int(metallic * 255)))
    mpx = mrimg.load()
    strength = 2.6 if style == "realistic" else (1.5 if style == "cartoon" else 0.9)
    for y in range(h):
        ym, yp = (y - 1) % h, (y + 1) % h
        for x in range(w):
            xm, xp = (x - 1) % w, (x + 1) % w
            dx = ((px[xp, y] - px[xm, y]) / 255.0) * strength
            dy = ((px[x, yp] - px[x, ym]) / 255.0) * strength
            ln = math.sqrt(dx * dx + dy * dy + 1.0)
            npx[x, y] = (int((-dx / ln * 0.5 + 0.5) * 255), int((-dy / ln * 0.5 + 0.5) * 255), int((1.0 / ln * 0.5 + 0.5) * 255))
            lum = px[x, y] / 255.0
            r_v = max(0.08, min(0.96, roughness + (0.5 - lum) * 0.22))
            mpx[x, y] = (255, int(r_v * 255), int(max(0.0, min(1.0, metallic)) * 255))
    bn, bm = io.BytesIO(), io.BytesIO()
    nimg.save(bn, format="PNG", optimize=True)
    mrimg.save(bm, format="PNG", optimize=True)
    return bn.getvalue(), bm.getvalue()


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    upgraded = 0
    for rel in idx:
        if rel.startswith(("kits/", "places/")):
            continue
        mid = os.path.basename(rel)
        mdir = os.path.join(ML, rel)
        d = mv.load_meta(mdir)
        # Only target Wave 1 & Wave 2 procedural models that have history/<id>_v1.glb and < 3 versions
        if d.get("source") not in ("Kawakib procedural", "Kawakib UV procedural"):
            continue
        if len(d.get("versions", [])) >= 3:
            continue
        glb_path = os.path.join(mdir, f"{mid}.glb")
        if not os.path.isfile(glb_path):
            continue

        # Archive v2 -> history/<id>_v2.glb
        mv.archive_current(mid)
        gltf, blob = read_glb(glb_path)
        if not gltf.get("samplers"):
            gltf["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]

        added_maps = 0
        for mat in gltf.get("materials", []):
            pbr = mat.setdefault("pbrMetallicRoughness", {})
            if "normalTexture" in mat and "metallicRoughnessTexture" in pbr:
                continue
            met = float(pbr.get("metallicFactor", 0.08))
            rgh = float(pbr.get("roughnessFactor", 0.65))
            # Extract existing albedo image if embedded, else solid 128x128
            alb_img = None
            bct = pbr.get("baseColorTexture")
            if bct is not None:
                ti = bct["index"]
                si = gltf["textures"][ti]["source"]
                im_def = gltf["images"][si]
                if "bufferView" in im_def:
                    bv = gltf["bufferViews"][im_def["bufferView"]]
                    raw_img = bytes(blob[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
                    alb_img = Image.open(io.BytesIO(raw_img))
            if alb_img is None:
                col = pbr.get("baseColorFactor", [0.7, 0.7, 0.7, 1.0])
                alb_img = Image.new("RGB", (128, 128), (int(col[0]*255), int(col[1]*255), int(col[2]*255)))
            n_png, mr_png = build_normal_and_mr_from_albedo(alb_img, met, rgh, d.get("style", "cartoon"))
            # Add normal texture
            nbv = append_bytes(gltf, blob, n_png)
            gltf.setdefault("images", []).append({"bufferView": nbv, "mimeType": "image/png"})
            gltf.setdefault("textures", []).append({"sampler": 0, "source": len(gltf["images"]) - 1})
            mat["normalTexture"] = {"index": len(gltf["textures"]) - 1, "scale": 0.65 if d.get("style") == "realistic" else 0.35}
            # Add metallic-roughness texture
            mbv = append_bytes(gltf, blob, mr_png)
            gltf["images"].append({"bufferView": mbv, "mimeType": "image/png"})
            gltf["textures"].append({"sampler": 0, "source": len(gltf["images"]) - 1})
            pbr["metallicRoughnessTexture"] = {"index": len(gltf["textures"]) - 1}
            pbr["metallicFactor"] = 1.0
            pbr["roughnessFactor"] = 1.0
            added_maps += 1

        write_glb(glb_path, gltf, blob)
        d = mv.load_meta(mdir)
        prev_vram = dict(d["versions"][-1].get("vram", {}))
        tcnt = len(gltf.get("textures", []))
        vram_tex = tcnt * 128 * 128 * 4
        prev_vram["textures"] = vram_tex
        prev_vram["total"] = vram_tex + int(prev_vram.get("meshes", 32768))
        prev_vram["texture_count"] = tcnt
        mv.commit_new_version(
            mid,
            changes=[
                f"ترقية لخامات PBR كاملة بـ 3 خرائط (Albedo + Normal + MetallicRoughness) لـ {added_maps} خامات",
                "حفظ النسخة v2 فـ history/ للمقارنة الثلاثية (v1 | v2 | v3)",
            ],
            label="النسخة 3، خامات PBR 3D",
            vram=prev_vram,
        )
        upgraded += 1
    print(f"Upgraded {upgraded} Wave 1 & 2 models to v3 PBR 3-Maps (with v1 + v2 archived for 3-Way Compare).")


if __name__ == "__main__":
    main()
