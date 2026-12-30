#!/usr/bin/env python3
"""Downscales oversized textures (>512px) on high-VRAM outlier props/trees to bring them
comfortably inside Kawakib's VRAM budgets, and updates their model.json VRAM metadata.
"""
import glob
import json
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")

TARGETS = [
    ("props/bench_street", 512),
    ("props/fire_escape", 512),
    ("props/street_lamp", 512),
    ("nature/tree_olive", 512),
    ("nature/tree_savanna", 512),
    ("creatures/burnt", 512),
    ("buildings/factory_hall", 512),
    ("buildings/factory_office", 512),
    ("buildings/warehouse", 512),
    ("buildings/apart_rose", 512),
    ("buildings/apart_white", 512),
    ("buildings/apart_brick", 512),
    ("buildings/apart_ochre", 512),
    ("buildings/apart_blue", 512),
    ("vehicles/ship_large", 512),
    ("vehicles/ship_medium", 512),
]


def main() -> None:
    for rel, max_dim in TARGETS:
        folder = os.path.join(ML, rel)
        if not os.path.isdir(folder):
            continue
        resized = 0
        ratio_sum = []
        for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
            for fp in glob.glob(os.path.join(folder, ext)):
                im = Image.open(fp)
                w, h = im.size
                if max(w, h) > max_dim:
                    scale = max_dim / float(max(w, h))
                    nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
                    im2 = im.resize((nw, nh), Image.LANCZOS)
                    if fp.lower().endswith((".jpg", ".jpeg")):
                        im2.convert("RGB").save(fp, "JPEG", quality=86, optimize=True)
                    else:
                        im2.save(fp, optimize=True)
                    ratio_sum.append((nw * nh) / float(w * h))
                    resized += 1
        if resized > 0:
            mj_path = os.path.join(folder, "model.json")
            mj = json.load(open(mj_path, encoding="utf-8"))
            avg_ratio = sum(ratio_sum) / len(ratio_sum)
            v = mj["versions"][-1]
            old_tex = v.get("vram", {}).get("textures", 0)
            new_tex = int(old_tex * avg_ratio)
            mesh_v = v.get("vram", {}).get("meshes", 0)
            v["vram"]["textures"] = new_tex
            v["vram"]["total"] = new_tex + mesh_v
            note = f"نقصنا حجم {resized} تصاور لـ {max_dim}px باش نخففو VRAM"
            if note not in v["changes"]:
                v["changes"].append(note)
            with open(mj_path, "w", encoding="utf-8") as f:
                json.dump(mj, f, ensure_ascii=False, indent=1)
            print(f"Optimized {rel}: {resized} textures -> {max_dim}px (VRAM {(old_tex + mesh_v)/1048576:.2f} -> {(new_tex + mesh_v)/1048576:.2f} MB)")
        else:
            print(f"Already optimized: {rel}")


if __name__ == "__main__":
    main()
