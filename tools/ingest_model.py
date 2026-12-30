#!/usr/bin/env python3
"""1-Command Universal Model Ingestor for Kawakib.

Drops any raw .glb (Mixamo, Sketchfab, Tripo, Meshy, Poly Haven, Blender) into Kawakib:
  - Normalizes height to target real-world meters (--height)
  - Grounds lowest vertex to Y=0
  - Optionally rotates yaw (--rotate-y 180) to face +Z
  - Remaps common Mixamo / VRM / generic clip names to Kawakib canonical names
  - Writes model.json, <id>.tscn, placeholder thumbnail, registers in index.json

Usage:
  python3 tools/ingest_model.py <input.glb> --id <model_id> --kind people --style realistic --era present \\
      --name-en "Desert Scout" --name-ar "كشاف الصحراء" [--height 1.78] [--rotate-y 0]
"""
import argparse
import datetime
import json
import math
import os
import re
import struct
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
THUMBS = os.path.join(ROOT, "ui", "thumbs")

CLIP_ALIASES = {
    r"idle|stand|breath": ("idle", True, 0.0),
    r"walk|stroll": ("walk", True, 1.4),
    r"run|jog|sprint": ("run", True, 3.8),
    r"jump|hop|leap": ("jump", False, 0.0),
    r"attack|slash|punch|strike|swing": ("attack", False, 0.0),
    r"shoot|fire": ("shoot", False, 0.0),
    r"reload": ("reload", False, 0.0),
    r"hit|damage|hurt": ("hit", False, 0.0),
    r"death|die|dead|fall": ("death", False, 0.0),
    r"fly|hover|glide": ("fly", True, 3.0),
    r"sit|chair": ("sit", True, 0.0),
    r"wave|cheer|dance|victory": ("cheer", True, 0.0),
}


def normalize_clip_name(raw: str) -> tuple[str, bool, float]:
    low = raw.lower().replace("-loop", "").strip()
    for pat, (canon, loop, spd) in CLIP_ALIASES.items():
        if re.search(pat, low):
            return canon, loop, spd
    clean = re.sub(r"[^a-z0-9_]+", "_", low).strip("_") or "clip"
    return clean, True, 0.0


def ingest_glb(src_path: str, dst_path: str, target_h: float, rotate_y_deg: float) -> dict:
    raw = open(src_path, "rb").read()
    if len(raw) < 28 or raw[:4] != b"glTF":
        raise SystemExit(f"Unsupported file (expected binary .glb): {src_path}")
    jlen = struct.unpack("<I", raw[12:16])[0]
    j = json.loads(raw[20:20 + jlen])
    boff = 20 + jlen
    blen = struct.unpack("<I", raw[boff:boff + 4])[0]
    bdata = raw[boff + 8:boff + 8 + blen]

    # Measure bounds from POSITION accessors
    accs = j.get("accessors", [])
    min_y, max_y = float("inf"), float("-inf")
    tris = verts = surfaces = 0
    for m in j.get("meshes", []):
        for p in m.get("primitives", []):
            surfaces += 1
            if "POSITION" in p.get("attributes", {}):
                acc = accs[p["attributes"]["POSITION"]]
                verts += int(acc.get("count", 0))
                if "min" in acc and "max" in acc:
                    min_y = min(min_y, float(acc["min"][1]))
                    max_y = max(max_y, float(acc["max"][1]))
            if "indices" in p:
                tris += int(accs[p["indices"]].get("count", 0)) // 3

    cur_h = max(0.01, max_y - min_y) if min_y < float("inf") else 1.0
    scale = (target_h / cur_h) if target_h > 0 else 1.0
    final_h = round(cur_h * scale, 2)

    # Wrap scene roots in a single normalized Root node (scale + Y=0 ground + optional Y rotation)
    scene_idx = j.get("scene", 0)
    scenes = j.get("scenes", [{"nodes": []}])
    old_roots = scenes[scene_idx].get("nodes", [])
    nodes = j.setdefault("nodes", [])
    rad = math.radians(rotate_y_deg)
    root_node = {
        "name": "KawakibRoot",
        "children": old_roots,
        "translation": [0.0, round(-min_y * scale, 5) if min_y < float("inf") else 0.0, 0.0],
        "scale": [round(scale, 5)] * 3,
    }
    if abs(rotate_y_deg) > 1e-3:
        root_node["rotation"] = [0.0, round(math.sin(rad / 2.0), 6), 0.0, round(math.cos(rad / 2.0), 6)]
    root_idx = len(nodes)
    nodes.append(root_node)
    scenes[scene_idx]["nodes"] = [root_idx]

    # Standardize animation clip names
    clips = {}
    used_names = set()
    for anim in j.get("animations", []):
        canon, loop, spd = normalize_clip_name(anim.get("name", "idle"))
        name = canon
        k = 2
        while name in used_names:
            name = f"{canon}_{k}"; k += 1
        used_names.add(name)
        anim["name"] = f"{name}-loop" if loop else name
        secs = 1.0
        for smp in anim.get("samplers", []):
            t_acc = accs[smp["input"]]
            if "max" in t_acc and t_acc["max"]:
                secs = max(secs, float(t_acc["max"][0]))
        clips[name] = {"loop": loop, "speed": spd, "seconds": round(secs, 2)}

    new_json = json.dumps(j, separators=(",", ":")).encode("utf-8")
    while len(new_json) % 4 != 0:
        new_json += b" "
    pad_bin = bdata + b"\x00" * ((4 - len(bdata) % 4) % 4)
    total = 12 + 8 + len(new_json) + 8 + len(pad_bin)
    out = (
        struct.pack("<4sII", b"glTF", 2, total)
        + struct.pack("<I4s", len(new_json), b"JSON") + new_json
        + struct.pack("<I4s", len(pad_bin), b"BIN\x00") + pad_bin
    )
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    open(dst_path, "wb").write(out)
    return {
        "height": final_h,
        "tris": tris,
        "verts": verts,
        "surfaces": max(1, surfaces),
        "bones": sum(len(s.get("joints", [])) for s in j.get("skins", [])),
        "textures": len(j.get("textures", [])),
        "bytes": len(out),
        "clips": clips,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src_glb", help="Path to source .glb file")
    ap.add_argument("--id", required=True, help="Target Kawakib model id (snake_case)")
    ap.add_argument("--kind", required=True, choices=["people", "animals", "creatures", "machines", "vehicles", "props", "buildings", "nature"])
    ap.add_argument("--style", default="realistic", choices=["realistic", "cartoon", "anime"])
    ap.add_argument("--era", default="present", choices=["past", "present", "future", "any"])
    ap.add_argument("--name-en", required=True)
    ap.add_argument("--name-ar", required=True)
    ap.add_argument("--height", type=float, default=0.0, help="Target height in meters (0 = keep source)")
    ap.add_argument("--rotate-y", type=float, default=0.0, help="Degrees to rotate around Y so model faces +Z")
    ap.add_argument("--author", default="Kawakib Ingest")
    ap.add_argument("--licence", default="CC0")
    ap.add_argument("--source", default="local")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rel = f"{args.kind}/{args.id}"
    mdir = os.path.join(ML, rel)
    dst_glb = os.path.join("/tmp/kw_ingest_preview" if args.dry_run else mdir, f"{args.id}.glb")
    stats = ingest_glb(args.src_glb, dst_glb, args.height, args.rotate_y)

    if args.dry_run:
        print(json.dumps({"dry_run": True, "target": rel, "dst_glb": dst_glb, **stats}, indent=2))
        return

    today = datetime.date.today().isoformat()
    now_ts = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    tscn = f'''[gd_scene load_steps=2 format=3]

[ext_resource type="PackedScene" path="res://model_library/{rel}/{args.id}.glb" id="1"]

[node name="{args.id}" instance=ExtResource("1")]
'''
    open(os.path.join(mdir, f"{args.id}.tscn"), "w", encoding="utf-8").write(tscn)
    vram_tex = stats["textures"] * 65536
    vram_mesh = stats["verts"] * 48
    mj = {
        "id": args.id,
        "name_ar": args.name_ar,
        "name_en": args.name_en,
        "kind": args.kind,
        "style": args.style,
        "era": args.era,
        "origin": "Kawakib Ingest",
        "author": args.author,
        "source": args.source,
        "licence": args.licence,
        "commercial": True,
        "credit_required": args.licence not in ("CC0", "MIT"),
        "credit_text": "" if args.licence in ("CC0", "MIT") else f"{args.name_en} by {args.author} ({args.licence})",
        "downloaded": today,
        "height": stats["height"],
        "clips": stats["clips"],
        "versions": [{
            "v": 1.0,
            "label": "النسخة 1، مستورد",
            "date": today,
            "timestamp": now_ts,
            "file": f"{args.id}.glb",
            "bytes": float(stats["bytes"]),
            "changes": ["استيراد وتطبيع أوتوماتيكي (الطول، الأرضية Y=0، تسمية الحركات)"],
            "clips": sorted(stats["clips"].keys()),
            "tris": stats["tris"],
            "verts": float(stats["verts"]),
            "bones": stats["bones"],
            "surfaces": stats["surfaces"],
            "vram": {"textures": vram_tex, "meshes": vram_mesh, "total": vram_tex + vram_mesh, "texture_count": stats["textures"], "lods": 0},
        }],
        "hair": False,
    }
    open(os.path.join(mdir, "model.json"), "w", encoding="utf-8").write(json.dumps(mj, ensure_ascii=False, indent=1))

    thumb_p = os.path.join(THUMBS, f"{args.id}.webp")
    if not os.path.isfile(thumb_p):
        im = Image.new("RGB", (256, 256), (22, 32, 52))
        dr = ImageDraw.Draw(im)
        dr.rectangle([24, 24, 232, 232], outline=(96, 165, 250), width=3)
        dr.text((36, 118), args.name_en[:24], fill=(240, 245, 255))
        im.save(thumb_p, format="WEBP", quality=88)

    idx_p = os.path.join(ML, "index.json")
    idx = json.load(open(idx_p, encoding="utf-8"))
    if rel not in idx:
        idx.append(rel)
        open(idx_p, "w", encoding="utf-8").write(json.dumps(idx, ensure_ascii=False, indent=1))
    print(f"Ingested {rel}: h={stats['height']}m, tris={stats['tris']}, clips={list(stats['clips'].keys())}")


if __name__ == "__main__":
    main()
