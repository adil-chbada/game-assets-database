#!/usr/bin/env python3
"""Builds Kawakib's chronological Asset Activity Timeline at model_library/timeline.json.

Tracks every newly added model and every version upgrade with full version-chain visibility:
  - Original version (v0)
  - Previous version (Before update)
  - Updated version (After update)
  - Newly created version (Added)

Usage:
  python3 tools/build_timeline.py
"""
import datetime
import json
import os
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
APP_VERSION = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"]


def ver_summary(mdir: str, v: dict, idx: int) -> dict:
    vf = str(v.get("file", ""))
    on_disk = bool(vf and os.path.isfile(os.path.join(mdir, vf)))
    return {
        "idx": idx,
        "v": int(round(float(v.get("v", idx)))),
        "label": str(v.get("label", f"v{idx}")),
        "date": str(v.get("date", "")),
        "tris": int(v.get("tris", 0)),
        "vram_mb": round(float(v.get("vram", {}).get("total", 0)) / 1048576.0, 2),
        "on_disk": on_disk,
    }


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    events = []
    latest_by_model = {}

    for path in idx:
        mdir = os.path.join(ML, path)
        mj_path = os.path.join(mdir, "model.json")
        d = json.load(open(mj_path, encoding="utf-8"))
        mid = d["id"]
        vers = d.get("versions", [])
        dl_date = str(d.get("downloaded", ""))

        chain = [ver_summary(mdir, v, i) for i, v in enumerate(vers)]
        older_on_disk = [c["idx"] for c in chain[:-1] if c["on_disk"]]
        has_history = len(older_on_disk) > 0
        has_three_way = len(older_on_disk) >= 2

        glb_p = os.path.join(mdir, f"{mid}.glb")
        ref_p = glb_p if os.path.isfile(glb_p) else mj_path
        mtime_iso = datetime.datetime.fromtimestamp(os.path.getmtime(ref_p)).strftime("%Y-%m-%dT%H:%M:%S")

        if not vers:
            ev = {
                "type": "added",
                "date": dl_date or mtime_iso[:10],
                "timestamp": dl_date + "T00:00:00" if dl_date else mtime_iso,
                "id": mid,
                "name_en": d.get("name_en", mid),
                "name_ar": d.get("name_ar", mid),
                "kind": d["kind"],
                "style": d["style"],
                "era": d["era"],
                "origin": d.get("origin", ""),
                "ver_idx": 0,
                "version": 1,
                "total_versions": 1,
                "label": "النسخة 1",
                "changes": [],
                "tris": 0,
                "vram_mb": 0.0,
                "has_history": False,
                "has_three_way": False,
                "versions_chain": [],
            }
            events.append(ev)
            latest_by_model[mid] = {"date": ev["date"], "timestamp": ev["timestamp"], "type": "added", "version": 1, "total_versions": 1, "label": ev["label"], "has_history": False}
            continue

        orig_info = chain[0]
        for i, v in enumerate(vers):
            ev_type = "added" if i == 0 else "updated"
            ci = chain[i]
            vdate = ci["date"] or dl_date or mtime_iso[:10]
            ts = str(v.get("timestamp", ""))
            if not ts:
                if i == len(vers) - 1 and vdate == mtime_iso[:10]:
                    ts = mtime_iso
                else:
                    ts = f"{vdate}T{min(23, i):02d}:00:00"

            ev = {
                "type": ev_type,
                "date": vdate,
                "timestamp": ts,
                "id": mid,
                "name_en": d.get("name_en", mid),
                "name_ar": d.get("name_ar", mid),
                "kind": d["kind"],
                "style": d["style"],
                "era": d["era"],
                "origin": d.get("origin", ""),
                "ver_idx": i,
                "version": ci["v"],
                "total_versions": len(vers),
                "label": ci["label"],
                "changes": [str(c) for c in v.get("changes", [])],
                "tris": ci["tris"],
                "vram_mb": ci["vram_mb"],
                "has_history": has_history,
                "has_three_way": has_three_way,
                "orig": orig_info,
                "versions_chain": chain,
            }
            if i > 0:
                prev_info = chain[i - 1]
                ev["prev"] = prev_info
                ev["prev_tris"] = prev_info["tris"]
                ev["prev_vram_mb"] = prev_info["vram_mb"]
            events.append(ev)

        last_ev = events[-1]
        latest_by_model[mid] = {
            "date": last_ev["date"],
            "timestamp": last_ev["timestamp"],
            "type": last_ev["type"],
            "version": last_ev["version"],
            "total_versions": len(vers),
            "label": last_ev["label"],
            "has_history": has_history,
            "has_three_way": has_three_way,
        }

    events.sort(key=lambda e: (e["date"], e["timestamp"], 1 if e["type"] == "updated" else 0, e["version"]), reverse=True)

    by_day = defaultdict(lambda: {"added": 0, "updated": 0})
    for e in events:
        by_day[e["date"]][e["type"]] += 1
    days = [
        {"date": dt, "added": c["added"], "updated": c["updated"], "total": c["added"] + c["updated"]}
        for dt, c in sorted(by_day.items(), reverse=True)
    ]

    out = {
        "version": APP_VERSION,
        "event_count": len(events),
        "latest_date": days[0]["date"] if days else "",
        "days": days,
        "latest_by_model": latest_by_model,
        "events": events,
    }
    out_path = os.path.join(ML, "timeline.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))

    kb = os.path.getsize(out_path) / 1024.0
    print(f"Built timeline: {len(events)} events across {len(days)} days -> timeline.json ({kb:.1f} KB)")
    for dy in days[:5]:
        print(f"  {dy['date']}: +{dy['added']} added, {dy['updated']} updated ({dy['total']} total)")


if __name__ == "__main__":
    main()
