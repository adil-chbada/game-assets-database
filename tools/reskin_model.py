#!/usr/bin/env python3
"""1-Click Procedural PBR Reskinning Studio for Kawakib.

Preserves exact UVs, rig, skeleton, and animations while generating a fresh PBR skin
theme (albedo + roughness/metallic tint), non-destructively archiving the previous
version into history/<id>_v<N>.glb (kawakib-model-improver compliant).

Themes:
  desert_camo | cyberpunk_neon | rusted_apocalypse | moroccan_zellige |
  arctic_frost | royal_gold | shadow_stealth

Usage:
  python3 tools/reskin_model.py <model_id> <theme> [--out <path>] [--in-place]
"""
import argparse
import datetime
import io
import json
import math
import os
import shutil
import struct
from PIL import Image, ImageEnhance

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")

THEMES = {
    "desert_camo": {"tint": (210, 178, 126), "accent": (122, 98, 66), "metal": 0.15, "rough": 0.78, "pattern": "camo", "ar": "تمويه صحراوي"},
    "cyberpunk_neon": {"tint": (32, 36, 62), "accent": (0, 240, 255), "metal": 0.65, "rough": 0.30, "pattern": "circuit", "ar": "نيون سايبربانك"},
    "rusted_apocalypse": {"tint": (132, 74, 46), "accent": (72, 66, 62), "metal": 0.45, "rough": 0.88, "pattern": "rust", "ar": "صدأ ما بعد الكارثة"},
    "moroccan_zellige": {"tint": (22, 118, 148), "accent": (228, 182, 68), "metal": 0.25, "rough": 0.35, "pattern": "zellige", "ar": "زليج مغربي"},
    "arctic_frost": {"tint": (212, 232, 248), "accent": (110, 168, 212), "metal": 0.20, "rough": 0.42, "pattern": "frost", "ar": "جليد قطبي"},
    "royal_gold": {"tint": (224, 180, 62), "accent": (118, 24, 34), "metal": 0.85, "rough": 0.22, "pattern": "trim", "ar": "ذهبي ملكي"},
    "shadow_stealth": {"tint": (34, 38, 48), "accent": (90, 102, 126), "metal": 0.55, "rough": 0.48, "pattern": "hex", "ar": "تسلل ليلي"},
}


def stylize_image(im: Image.Image, theme: dict) -> Image.Image:
    im = im.convert("RGB")
    w, h = im.size
    tr, tg, tb = theme["tint"]
    ar, ag, ab = theme["accent"]
    pat = theme["pattern"]
    out = Image.new("RGB", (w, h))
    src = im.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = src[x, y]
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            use_acc = False
            if pat == "zellige":
                use_acc = ((x // 16 + y // 16) % 2 == 0) and ((x % 16 < 3) or (y % 16 < 3))
            elif pat == "circuit":
                use_acc = (x % 24 == 0) or (y % 24 == 0 and (x // 12) % 2 == 0)
            elif pat == "camo":
                use_acc = (math.sin(x * 0.08) + math.cos(y * 0.09)) > 0.55
            elif pat == "rust":
                use_acc = ((x * 7 + y * 13) % 19) < 5
            elif pat == "trim":
                use_acc = (y % 32) < 5
            elif pat == "hex":
                use_acc = ((x // 12) ^ (y // 12)) % 3 == 0
            elif pat == "frost":
                use_acc = math.sin((x + y) * 0.12) > 0.65
            cr, cg, cb = (ar, ag, ab) if use_acc else (tr, tg, tb)
            mix = 0.62 if not use_acc else 0.78
            nr = int(max(0, min(255, r * (1 - mix) + cr * (0.45 + 0.75 * lum) * mix)))
            ng = int(max(0, min(255, g * (1 - mix) + cg * (0.45 + 0.75 * lum) * mix)))
            nb = int(max(0, min(255, b * (1 - mix) + cb * (0.45 + 0.75 * lum) * mix)))
            dst[x, y] = (nr, ng, nb)
    return ImageEnhance.Contrast(out).enhance(1.08)


def reskin_glb(src_glb: str, dst_glb: str, theme_name: str) -> dict:
    if theme_name not in THEMES:
        raise SystemExit(f"Unknown theme '{theme_name}'. Choose from: {', '.join(THEMES)}")
    theme = THEMES[theme_name]
    raw = open(src_glb, "rb").read()
    jlen = struct.unpack("<I", raw[12:16])[0]
    j = json.loads(raw[20:20 + jlen])
    boff = 20 + jlen
    blen = struct.unpack("<I", raw[boff:boff + 4])[0]
    bdata = raw[boff + 8:boff + 8 + blen]

    bvs = j.get("bufferViews", [])
    images = j.get("images", [])
    texs = j.get("textures", [])

    # Collect albedo image indices only (never corrupt normal or ORM maps!)
    albedo_imgs = set()
    for m in j.get("materials", []):
        pbr = m.setdefault("pbrMetallicRoughness", {})
        bc = pbr.get("baseColorTexture")
        if bc and bc.get("index") is not None:
            t = texs[bc["index"]]
            src_i = t.get("source")
            if src_i is None and "extensions" in t and "EXT_texture_webp" in t["extensions"]:
                src_i = t["extensions"]["EXT_texture_webp"].get("source")
            if src_i is not None:
                albedo_imgs.add(src_i)
        else:
            tr, tg, tb = theme["tint"]
            pbr["baseColorFactor"] = [round(tr / 255.0, 3), round(tg / 255.0, 3), round(tb / 255.0, 3), 1.0]
        pbr["metallicFactor"] = theme["metal"]
        pbr["roughnessFactor"] = theme["rough"]

    replacements = {}
    for idx in albedo_imgs:
        im_e = images[idx]
        if "bufferView" not in im_e:
            continue
        bv = bvs[im_e["bufferView"]]
        chunk = bdata[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
        try:
            pil = stylize_image(Image.open(io.BytesIO(chunk)), theme)
            buf = io.BytesIO()
            fmt = "WEBP" if im_e.get("mimeType") == "image/webp" else "PNG"
            pil.save(buf, format=fmt, optimize=True)
            replacements[bv["bufferView"] if "bufferView" in bv else im_e["bufferView"]] = buf.getvalue()
        except Exception:
            continue

    new_bin = bytearray()
    for bi, bv in enumerate(bvs):
        old_off = bv.get("byteOffset", 0)
        old_len = bv["byteLength"]
        chunk = replacements[bi] if bi in replacements else bdata[old_off:old_off + old_len]
        while len(new_bin) % 4 != 0:
            new_bin.append(0)
        bv["byteOffset"] = len(new_bin)
        bv["byteLength"] = len(chunk)
        new_bin.extend(chunk)
    while len(new_bin) % 4 != 0:
        new_bin.append(0)

    j["buffers"][0]["byteLength"] = len(new_bin)
    jbytes = json.dumps(j, separators=(",", ":")).encode("utf-8")
    while len(jbytes) % 4 != 0:
        jbytes += b" "
    total = 12 + 8 + len(jbytes) + 8 + len(new_bin)
    out = (
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(jbytes), b"JSON") + jbytes
        + struct.pack("<I4s", len(new_bin), b"BIN\x00") + bytes(new_bin)
    )
    os.makedirs(os.path.dirname(dst_glb), exist_ok=True)
    open(dst_glb, "wb").write(out)
    return {"dst_glb": dst_glb, "theme": theme_name, "reskinned_textures": len(replacements), "bytes": len(out)}


def reskin_model_id(model_id: str, theme_name: str, out_path: str = "", in_place: bool = False) -> dict:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    rel = next((p for p in idx if os.path.basename(p) == model_id), None)
    if not rel:
        raise SystemExit(f"Model not found: {model_id}")
    mdir = os.path.join(ML, rel)
    src_glb = os.path.join(mdir, f"{model_id}.glb")
    if not os.path.isfile(src_glb):
        raise SystemExit(f"Model has no .glb: {model_id}")

    if in_place:
        mj_p = os.path.join(mdir, "model.json")
        d = json.load(open(mj_p, encoding="utf-8"))
        vers = d.get("versions", [])
        next_v = int(round(float(vers[-1]["v"]))) + 1 if vers else 2
        prev_v = next_v - 1
        hdir = os.path.join(mdir, "history")
        os.makedirs(hdir, exist_ok=True)
        arch_rel = f"history/{model_id}_v{prev_v}.glb"
        shutil.copy2(src_glb, os.path.join(mdir, arch_rel))
        if vers:
            vers[-1]["file"] = arch_rel
        res = reskin_glb(os.path.join(mdir, arch_rel), src_glb, theme_name)
        new_entry = dict(vers[-1]) if vers else {}
        new_entry.update({
            "v": float(next_v),
            "label": f"النسخة {next_v}، سكين {THEMES[theme_name]['ar']}",
            "date": datetime.date.today().isoformat(),
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "file": f"{model_id}.glb",
            "bytes": float(res["bytes"]),
            "changes": [f"تطبيق خامات PBR جديدة ({theme_name}) مع الحفاظ على الهيكل والحركات"],
        })
        vers.append(new_entry)
        d["versions"] = vers
        open(mj_p, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
        res["archived_previous"] = arch_rel
        res["new_version"] = next_v
        return res

    dst = out_path or f"/tmp/kawakib_reskins/{model_id}_{theme_name}.glb"
    return reskin_glb(src_glb, dst, theme_name)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("model_id")
    ap.add_argument("theme", choices=sorted(THEMES.keys()))
    ap.add_argument("--out", default="")
    ap.add_argument("--in-place", action="store_true", help="Archive current version to history/ and update model in-place")
    args = ap.parse_args()
    res = reskin_model_id(args.model_id, args.theme, args.out, args.in_place)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
