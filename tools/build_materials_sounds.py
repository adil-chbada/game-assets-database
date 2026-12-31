#!/usr/bin/env python3
"""Indexes all tileable PBR Materials (model_library/materials/) and CC0 Game SFX (sounds/)
into model_library/materials_index.json and model_library/sounds_index.json (#17, #18).
"""
import json
import os
import wave

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
SOUNDS = os.path.join(ROOT, "sounds")
CFG = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))


def build_materials() -> list[dict]:
    mdir = os.path.join(ML, "materials")
    out = []
    if not os.path.isdir(mdir):
        return out
    for name in sorted(os.listdir(mdir)):
        p = os.path.join(mdir, name)
        if not os.path.isdir(p):
            continue
        files = sorted(f for f in os.listdir(p) if not f.endswith(".import"))
        imgs = [f for f in files if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))]
        albedo = next((f for f in imgs if any(k in f.lower() for k in ("color", "diff", "albedo", "base"))), imgs[0] if imgs else "")
        normal = next((f for f in imgs if any(k in f.lower() for k in ("norm", "_n."))), "")
        rough = next((f for f in imgs if any(k in f.lower() for k in ("rough", "orm", "arm", "metal"))), "")
        size_kb = round(sum(os.path.getsize(os.path.join(p, f)) for f in files) / 1024.0, 1)
        out.append({
            "id": name,
            "name": name.replace("_", " ").title(),
            "files": files,
            "albedo": f"materials/{name}/{albedo}" if albedo else "",
            "normal": f"materials/{name}/{normal}" if normal else "",
            "roughness": f"materials/{name}/{rough}" if rough else "",
            "albedo_url": f"{CFG['cdn_base']}materials/{name}/{albedo}" if albedo else "",
            "size_kb": size_kb,
            "licence": "CC0",
        })
    p_out = os.path.join(ML, "materials_index.json")
    open(p_out, "w", encoding="utf-8").write(json.dumps({"version": CFG["version"], "count": len(out), "materials": out}, separators=(",", ":")))
    print(f"Indexed {len(out)} PBR materials -> materials_index.json")
    return out


def build_sounds() -> list[dict]:
    out = []
    if not os.path.isdir(SOUNDS):
        return out
    for fn in sorted(os.listdir(SOUNDS)):
        if not fn.lower().endswith(".wav"):
            continue
        fp = os.path.join(SOUNDS, fn)
        dur = 0.0
        rate = 44100
        try:
            with wave.open(fp, "rb") as w:
                rate = w.getframerate()
                dur = round(w.getnframes() / float(rate or 1), 2)
        except Exception:
            pass
        sid = os.path.splitext(fn)[0]
        cat = "combat" if any(k in sid for k in ("hit", "swing", "shoot", "boom", "hurt")) else (
            "movement" if any(k in sid for k in ("step", "jump", "land", "run", "car", "engine", "horn")) else (
            "ui" if any(k in sid for k in ("click", "pick", "open", "close", "coin", "win")) else "ambient"))
        out.append({
            "id": sid,
            "file": fn,
            "name": sid.replace("_", " ").title(),
            "category": cat,
            "duration_s": dur,
            "sample_rate": rate,
            "size_kb": round(os.path.getsize(fp) / 1024.0, 1),
            "wav_url": f"{CFG['sounds_base']}{fn}",
            "licence": "CC0",
        })
    p_out = os.path.join(ML, "sounds_index.json")
    open(p_out, "w", encoding="utf-8").write(json.dumps({"version": CFG["version"], "count": len(out), "sounds": out}, separators=(",", ":")))
    print(f"Indexed {len(out)} CC0 game sounds -> sounds_index.json")
    return out


if __name__ == "__main__":
    build_materials()
    build_sounds()
