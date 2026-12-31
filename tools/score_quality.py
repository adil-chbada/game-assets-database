#!/usr/bin/env python3
"""Automated 0-100 Asset Quality Scorer (A+ to C) & Prioritized Upgrade Queue.

Scores every Kawakib entry on:
  - Mesh & draw-call efficiency (0-25)
  - VRAM budget margin (0-25)
  - PBR / texture & visual richness (0-20)
  - Animation & interaction coverage (0-15)
  - Metadata, lineage & version hygiene (0-15)

Outputs: docs/quality_scores.json
Usage:
  python3 tools/score_quality.py
"""
import json
import os
import struct
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
APP_VERSION = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"]

BUDGETS = {
    "creatures/realistic": (6000, 2.8),
    "creatures/anime": (6000, 1.5),
    "people/anime": (13500, 7.5),
    "people": (10000, 5.5),
    "animals": (4000, 2.0),
    "creatures": (6000, 1.0),
    "machines": (8500, 2.0),
    "nature": (8000, 3.5),
    "props": (6000, 3.5),
    "buildings": (15000, 9.0),
    "vehicles": (18000, 6.5),
}


def inspect_glb_pbr(glb_path: str) -> dict:
    info = {"has_normal": False, "has_orm": False, "images": 0, "materials": 0}
    if not os.path.isfile(glb_path):
        return info
    try:
        with open(glb_path, "rb") as f:
            hdr = f.read(20)
            if len(hdr) < 20 or hdr[:4] != b"glTF":
                return info
            jlen = struct.unpack("<I", hdr[12:16])[0]
            j = json.loads(f.read(jlen))
        info["images"] = len(j.get("images", []))
        mats = j.get("materials", [])
        info["materials"] = len(mats)
        for m in mats:
            if m.get("normalTexture"):
                info["has_normal"] = True
            pbr = m.get("pbrMetallicRoughness", {})
            if pbr.get("metallicRoughnessTexture") or m.get("occlusionTexture"):
                info["has_orm"] = True
    except Exception:
        pass
    return info


def grade(score: int) -> str:
    if score >= 92:
        return "A+"
    if score >= 84:
        return "A"
    if score >= 76:
        return "B+"
    if score >= 65:
        return "B"
    return "C"


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    lin_path = os.path.join(ML, "lineage.json")
    lineage = json.load(open(lin_path, encoding="utf-8")).get("nodes", {}) if os.path.isfile(lin_path) else {}

    scores = {}
    grade_counts = Counter()
    upgrade_queue = []

    for rel in idx:
        mdir = os.path.join(ML, rel)
        mj = os.path.join(mdir, "model.json")
        if not os.path.isfile(mj):
            continue
        d = json.load(open(mj, encoding="utf-8"))
        mid = d["id"]
        kind = d.get("kind", "")
        style = d.get("style", "")
        vers = d.get("versions", [])
        last = vers[-1] if vers else {}
        tris = int(last.get("tris", 0) or 0)
        draws = int(last.get("draws", 1) or 1)
        vram_mb = float(last.get("vram", {}).get("total", 0) or 0) / 1048576.0
        clips = list(d.get("clips", {}).keys())

        key = f"{kind}/{style}"
        max_tris, max_vram = BUDGETS.get(key, BUDGETS.get(kind, (10000, 5.0)))
        reasons = []

        # 1. Mesh & draw efficiency (0-25)
        if kind in ("kits", "places"):
            s_mesh = 22
        else:
            t_ratio = tris / max(max_tris, 1)
            if t_ratio <= 0.65:
                s_mesh = 17
            elif t_ratio <= 1.0:
                s_mesh = 14
            else:
                s_mesh = max(6, int(14 - (t_ratio - 1.0) * 8))
                reasons.append(f"high tris ({tris})")
            if draws <= 3:
                s_mesh += 8
            elif draws <= 8:
                s_mesh += 6
            elif draws <= 16:
                s_mesh += 4
            else:
                s_mesh += 2
                reasons.append(f"high draws ({draws})")

        # 2. VRAM budget margin (0-25)
        if kind in ("kits", "places"):
            s_vram = 22
        else:
            v_ratio = vram_mb / max(max_vram, 0.1)
            if v_ratio <= 0.45:
                s_vram = 25
            elif v_ratio <= 0.80:
                s_vram = 21
            elif v_ratio <= 1.0:
                s_vram = 17
            else:
                s_vram = max(6, int(16 - (v_ratio - 1.0) * 10))
                reasons.append(f"over VRAM budget ({vram_mb:.2f}/{max_vram} MB)")

        # 3. PBR & texture richness (0-20)
        glb_p = os.path.join(mdir, f"{mid}.glb")
        pbr = inspect_glb_pbr(glb_p)
        files_in_dir = set(os.listdir(mdir))
        has_ext_normal = any("normal" in f.lower() or "_n." in f.lower() for f in files_in_dir)
        has_ext_orm = any("orm" in f.lower() or "rough" in f.lower() for f in files_in_dir)
        has_thumb = os.path.isfile(os.path.join(ROOT, "ui", "thumbs", f"{mid}.webp"))

        if kind in ("kits", "places"):
            s_pbr = 18 if has_thumb else 14
        else:
            s_pbr = 8
            if pbr["has_normal"] or has_ext_normal:
                s_pbr += 5
            else:
                reasons.append("missing normal map")
            if pbr["has_orm"] or has_ext_orm:
                s_pbr += 5
            else:
                reasons.append("missing ORM/roughness map")
            if has_thumb:
                s_pbr += 2

        # 4. Animation & interaction coverage (0-15)
        if kind in ("people", "animals", "creatures"):
            if len(clips) >= 6:
                s_anim = 15
            elif len(clips) >= 3:
                s_anim = 12
            elif len(clips) >= 1:
                s_anim = 8
                reasons.append(f"few clips ({len(clips)})")
            else:
                s_anim = 3
                reasons.append("no animation clips")
        elif kind == "vehicles":
            s_anim = 15 if (clips or any(f.endswith("_paint.tres") for f in files_in_dir)) else 12
        else:
            s_anim = 15

        # 5. Metadata, lineage & version hygiene (0-15)
        s_meta = 6
        if d.get("name_ar") and d.get("name_en"):
            s_meta += 3
        if d.get("tags"):
            s_meta += 2
        if lineage.get(mid, {}).get("cross_style") or lineage.get(mid, {}).get("cross_era"):
            s_meta += 2
        hist_dir = os.path.join(mdir, "history")
        has_hist = os.path.isdir(hist_dir) and any(f.endswith(".glb") for f in os.listdir(hist_dir))
        if len(vers) >= 2 or has_hist:
            s_meta += 2

        total = min(100, s_mesh + s_vram + s_pbr + s_anim + s_meta)
        g = grade(total)
        grade_counts[g] += 1
        scores[mid] = {
            "score": total,
            "grade": g,
            "breakdown": {"mesh": s_mesh, "vram": s_vram, "pbr": s_pbr, "anim": s_anim, "meta": s_meta},
            "reasons": reasons,
        }
        if kind not in ("kits", "places") and (total < 84 or reasons):
            upgrade_queue.append({
                "id": mid,
                "path": rel,
                "kind": kind,
                "style": style,
                "score": total,
                "grade": g,
                "tris": tris,
                "vram_mb": round(vram_mb, 2),
                "reasons": reasons,
            })

    upgrade_queue.sort(key=lambda x: (x["score"], -x["vram_mb"], x["id"]))
    avg_score = round(sum(v["score"] for v in scores.values()) / max(len(scores), 1), 1)
    out = {
        "version": APP_VERSION,
        "model_count": len(scores),
        "avg_score": avg_score,
        "grades": dict(grade_counts),
        "upgrade_queue_top50": upgrade_queue[:50],
        "scores": scores,
    }
    out_path = os.path.join(ROOT, "docs", "quality_scores.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Quality Scores: {len(scores)} models · avg {avg_score}/100 · grades={dict(grade_counts)} -> docs/quality_scores.json")


if __name__ == "__main__":
    main()
