#!/usr/bin/env python3
"""Visual Similarity Search (Image-to-3D & Silhouette/Palette Matching) (#2).

Builds a lightweight visual descriptor index (model_library/visual_index.json)
from all ui/thumbs/*.webp using Pillow (HSV palette histogram + 6x6 silhouette
luminance grid + edge energy). Supports querying by model ID or any external
screenshot/concept-art image file.

Usage:
  python3 tools/visual_search.py --build
  python3 tools/visual_search.py --similar medieval_knight --limit 8
  python3 tools/visual_search.py --image /path/to/sketch.png --limit 8
"""
import argparse
import colorsys
import json
import math
import os
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
THUMBS = os.path.join(ROOT, "ui", "thumbs")
INDEX_PATH = os.path.join(ML, "visual_index.json")


def embed_image(im: Image.Image) -> list[float]:
    im = im.convert("RGB").resize((24, 24), Image.Resampling.BILINEAR)
    px = im.load()
    # 1. 12-bin Hue + 4-bin Saturation/Value palette (16 floats)
    h_bins = [0.0] * 12
    sv_bins = [0.0] * 4
    total_fg = 0.0
    # Background color sample from 4 corners
    corners = [px[0, 0], px[23, 0], px[0, 23], px[23, 23]]
    bg = tuple(sum(c[i] for c in corners) / 4.0 for i in range(3))

    for y in range(24):
        for x in range(24):
            r, g, b = px[x, y]
            dist_bg = abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2])
            w = 1.0 if dist_bg > 28 else 0.15
            h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            h_bins[min(11, int(h * 12))] += w * (0.2 + s)
            sv_bins[min(3, int(v * 4))] += w
            total_fg += w
    if total_fg > 0:
        h_bins = [x / total_fg for x in h_bins]
        sv_bins = [x / total_fg for x in sv_bins]

    # 2. 6x6 silhouette / luminance grid (36 floats)
    grid = []
    for gy in range(6):
        for gx in range(6):
            fg_sum = 0.0
            for dy in range(4):
                for dx in range(4):
                    r, g, b = px[gx * 4 + dx, gy * 4 + dy]
                    d = (abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2])) / 765.0
                    fg_sum += d
            grid.append(fg_sum / 16.0)

    vec = h_bins + sv_bins + grid
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [round(v / norm, 4) for v in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def build_index() -> dict:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    vecs = {}
    for rel in idx:
        mid = rel.split("/")[-1]
        tp = os.path.join(THUMBS, f"{mid}.webp")
        if not os.path.isfile(tp):
            continue
        try:
            vecs[mid] = embed_image(Image.open(tp))
        except Exception:
            continue
    # Precompute top-6 visually similar neighbors per model for instant web/API lookup
    ids = sorted(vecs.keys())
    neighbors = {}
    for mid in ids:
        va = vecs[mid]
        scored = []
        for other in ids:
            if other == mid:
                continue
            scored.append((cosine(va, vecs[other]), other))
        scored.sort(reverse=True)
        neighbors[mid] = [[o, round(s, 3)] for s, o in scored[:6]]

    out = {"version": "2.0.0", "count": len(vecs), "dim": 52, "neighbors": neighbors, "vectors": vecs}
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    kb = os.path.getsize(INDEX_PATH) / 1024.0
    print(f"Visual Search Index: {len(vecs)} embeddings (52-dim) + top-6 neighbors -> visual_index.json ({kb:.1f} KB)")
    return out


def query_similar(model_id: str = "", image_path: str = "", limit: int = 8) -> list[dict]:
    db = json.load(open(INDEX_PATH, encoding="utf-8"))
    vecs = db["vectors"]
    if image_path:
        qvec = embed_image(Image.open(image_path))
        skip = ""
    else:
        if model_id not in vecs:
            return []
        qvec = vecs[model_id]
        skip = model_id
    scored = []
    for mid, v in vecs.items():
        if mid == skip:
            continue
        scored.append((cosine(qvec, v), mid))
    scored.sort(reverse=True)
    tdb = json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8")).get("models", {})
    out = []
    for sc, mid in scored[:limit]:
        m = tdb.get(mid, {})
        out.append({"id": mid, "similarity": round(sc, 3), "name_en": m.get("name_en", mid), "kind": m.get("kind", ""), "style": m.get("style", "")})
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--similar", default="")
    ap.add_argument("--image", default="")
    ap.add_argument("--limit", type=int, default=8)
    args = ap.parse_args()
    if args.build or not os.path.isfile(INDEX_PATH):
        build_index()
    if args.similar or args.image:
        hits = query_similar(args.similar, args.image, args.limit)
        print(json.dumps(hits, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
