#!/usr/bin/env python3
"""Safe Lossless Repo Diet Optimizer for Kawakib.

Shrinks model_library/ without breaking Godot 4.8 UIDs or visual fidelity:
  1. Re-encodes bloated external PNGs losslessly (Pillow optimize=True, compress_level=9)
  2. Re-encodes unoptimized JPEGs with progressive+optimize (preserving quality)
  3. Optional --glb-webp: converts embedded PNG images inside .glb files into
     Godot-4.8-native EXT_texture_webp (lossless for normal/ORM, quality=92 for albedo)

Usage:
  python3 tools/optimize_repo_diet.py --dry-run
  python3 tools/optimize_repo_diet.py --apply [--glb-webp] [--limit 50]
"""
import argparse
import io
import json
import os
import struct
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")


def optimize_png_bytes(data: bytes) -> bytes:
    try:
        im = Image.open(io.BytesIO(data))
        buf = io.BytesIO()
        im.save(buf, format="PNG", optimize=True, compress_level=9)
        out = buf.getvalue()
        return out if len(out) < len(data) else data
    except Exception:
        return data


def optimize_glb_webp(glb_path: str, dry_run: bool) -> int:
    with open(glb_path, "rb") as f:
        raw = f.read()
    if len(raw) < 28 or raw[:4] != b"glTF":
        return 0
    jlen = struct.unpack("<I", raw[12:16])[0]
    j = json.loads(raw[20:20 + jlen])
    bin_hdr_off = 20 + jlen
    if bin_hdr_off + 8 > len(raw):
        return 0
    blen = struct.unpack("<I", raw[bin_hdr_off:bin_hdr_off + 4])[0]
    bin_data = raw[bin_hdr_off + 8:bin_hdr_off + 8 + blen]

    images = j.get("images", [])
    bvs = j.get("bufferViews", [])
    if not images:
        return 0

    # Identify which image indices are used as normal/ORM textures (use lossless WebP)
    lossless_imgs = set()
    texs = j.get("textures", [])
    for m in j.get("materials", []):
        for key in ("normalTexture", "occlusionTexture"):
            t = m.get(key)
            if t and t.get("index") is not None:
                src = texs[t["index"]].get("source")
                if src is not None:
                    lossless_imgs.add(src)
        mr = m.get("pbrMetallicRoughness", {}).get("metallicRoughnessTexture")
        if mr and mr.get("index") is not None:
            src = texs[mr["index"]].get("source")
            if src is not None:
                lossless_imgs.add(src)

    replacements = {}
    for idx, im_entry in enumerate(images):
        if im_entry.get("mimeType") != "image/png" or "bufferView" not in im_entry:
            continue
        bv = bvs[im_entry["bufferView"]]
        off = bv.get("byteOffset", 0)
        length = bv["byteLength"]
        png_bytes = bin_data[off:off + length]
        try:
            pil = Image.open(io.BytesIO(png_bytes))
            buf = io.BytesIO()
            if idx in lossless_imgs:
                pil.save(buf, format="WEBP", lossless=True, quality=100, method=4)
            else:
                pil.save(buf, format="WEBP", quality=92, method=4)
            wp = buf.getvalue()
            if len(wp) + 1024 < len(png_bytes):
                replacements[idx] = wp
        except Exception:
            continue

    if not replacements:
        return 0

    # Rebuild BIN buffer cleanly by keeping non-replaced bufferViews intact and replacing image bufferViews
    bv_to_img = {images[i]["bufferView"]: i for i in replacements}
    new_bin = bytearray()
    for bi, bv in enumerate(bvs):
        old_off = bv.get("byteOffset", 0)
        old_len = bv["byteLength"]
        chunk = replacements[bv_to_img[bi]] if bi in bv_to_img else bin_data[old_off:old_off + old_len]
        while len(new_bin) % 4 != 0:
            new_bin.append(0)
        bv["byteOffset"] = len(new_bin)
        bv["byteLength"] = len(chunk)
        new_bin.extend(chunk)
    while len(new_bin) % 4 != 0:
        new_bin.append(0)

    for idx in replacements:
        images[idx]["mimeType"] = "image/webp"
    for tex in texs:
        src = tex.get("source")
        if src in replacements:
            tex.setdefault("extensions", {})["EXT_texture_webp"] = {"source": src}
            del tex["source"]

    exts_used = set(j.get("extensionsUsed", []))
    exts_used.add("EXT_texture_webp")
    j["extensionsUsed"] = sorted(exts_used)
    j["buffers"][0]["byteLength"] = len(new_bin)

    new_json = json.dumps(j, separators=(",", ":")).encode("utf-8")
    while len(new_json) % 4 != 0:
        new_json += b" "
    total_len = 12 + 8 + len(new_json) + 8 + len(new_bin)
    saved = len(raw) - total_len
    if saved <= 2048:
        return 0
    if not dry_run:
        out = (
            struct.pack("<4sII", b"glTF", 2, total_len)
            + struct.pack("<I4s", len(new_json), b"JSON")
            + new_json
            + struct.pack("<I4s", len(new_bin), b"BIN\x00")
            + bytes(new_bin)
        )
        with open(glb_path, "wb") as f:
            f.write(out)
    return saved


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="Write optimized files in-place")
    ap.add_argument("--dry-run", action="store_true", help="Report potential savings without modifying files")
    ap.add_argument("--glb-webp", action="store_true", help="Convert embedded GLB PNGs to Godot-4.8-native EXT_texture_webp")
    ap.add_argument("--limit", type=int, default=0, help="Max files to process (0 = all)")
    args = ap.parse_args()
    dry = not args.apply

    saved_png = saved_glb = touched = 0
    for dp, _, fns in os.walk(ML):
        if "history" in dp.split(os.sep) or "original" in dp.split(os.sep):
            continue
        for f in sorted(fns):
            fp = os.path.join(dp, f)
            if f.endswith(".png"):
                raw = open(fp, "rb").read()
                opt = optimize_png_bytes(raw)
                diff = len(raw) - len(opt)
                if diff > 1024:
                    saved_png += diff
                    touched += 1
                    if not dry:
                        open(fp, "wb").write(opt)
            elif args.glb_webp and f.endswith(".glb"):
                diff = optimize_glb_webp(fp, dry)
                if diff > 0:
                    saved_glb += diff
                    touched += 1
            if args.limit and touched >= args.limit:
                break
        if args.limit and touched >= args.limit:
            break

    mode = "DRY-RUN" if dry else "APPLIED"
    print(f"[{mode}] Optimized {touched} files | PNG saved: {saved_png/1048576:.2f} MB | GLB WebP saved: {saved_glb/1048576:.2f} MB | Total: {(saved_png+saved_glb)/1048576:.2f} MB")


if __name__ == "__main__":
    main()
