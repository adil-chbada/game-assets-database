#!/usr/bin/env python3
"""Automated Performance & Quality Regression Tracker for Kawakib.

Computes library-wide triangle, VRAM, multi-version, and style coverage telemetry,
compares against previous snapshots in docs/perf_dashboard.json, and flags regressions.

Usage:
  python3 tools/perf_regression.py
"""
import datetime
import json
import os
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
OUT = os.path.join(ROOT, "docs", "perf_dashboard.json")


def main() -> None:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    by_style = Counter()
    by_kind = Counter()
    total_tris = 0
    total_vram_mb = 0.0
    multi_ver = 0
    history_on_disk = 0
    animated = 0
    top_vram = []

    for rel in idx:
        mdir = os.path.join(ML, rel)
        d = json.load(open(os.path.join(mdir, "model.json"), encoding="utf-8"))
        by_style[d["style"]] += 1
        by_kind[d["kind"]] += 1
        if d.get("clips"):
            animated += 1
        vers = d.get("versions", [])
        if len(vers) > 1:
            multi_ver += 1
        if any(os.path.isfile(os.path.join(mdir, str(v.get("file", "")))) for v in vers[:-1]):
            history_on_disk += 1
        if d["kind"] not in ("kits", "places") and vers:
            last = vers[-1]
            t = int(last.get("tris", 0))
            vm = float(last.get("vram", {}).get("total", 0)) / 1048576.0
            total_tris += t
            total_vram_mb += vm
            top_vram.append((round(vm, 2), t, d["id"], d["kind"]))

    top_vram.sort(reverse=True)
    standalone = sum(c for k, c in by_kind.items() if k not in ("kits", "places"))
    snap = {
        "version": json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"],
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "total_entries": len(idx),
        "standalone_models": standalone,
        "animated_models": animated,
        "multi_version_models": multi_ver,
        "models_with_archived_history": history_on_disk,
        "total_tris": total_tris,
        "avg_tris": round(total_tris / max(standalone, 1), 1),
        "total_vram_mb": round(total_vram_mb, 2),
        "avg_vram_mb": round(total_vram_mb / max(standalone, 1), 2),
        "by_style": dict(by_style),
        "by_kind": dict(by_kind),
        "heaviest_vram": [{"id": i, "kind": k, "vram_mb": vm, "tris": t} for vm, t, i, k in top_vram[:8]],
    }

    prev_data = json.load(open(OUT, encoding="utf-8")) if os.path.isfile(OUT) else {"history": []}
    history = prev_data.get("history", [])
    regressions = []
    if history:
        prev = history[-1]
        if snap["avg_vram_mb"] > prev.get("avg_vram_mb", 999) * 1.15:
            regressions.append(f"Average VRAM jumped {prev['avg_vram_mb']} -> {snap['avg_vram_mb']} MB (+15%)")
        if snap["avg_tris"] > prev.get("avg_tris", 999999) * 1.20:
            regressions.append(f"Average tris jumped {prev['avg_tris']} -> {snap['avg_tris']} (+20%)")
    snap["regressions"] = regressions

    # Keep last 20 snapshots (deduplicate if identical version + entry count + avg_vram)
    if not history or (history[-1].get("version"), history[-1].get("total_entries"), history[-1].get("avg_vram_mb")) != (snap["version"], snap["total_entries"], snap["avg_vram_mb"]):
        history.append(snap)
        history = history[-20:]

    out = {"latest": snap, "history": history}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Perf Dashboard: {snap['total_entries']} entries · avg {snap['avg_tris']} tris · avg {snap['avg_vram_mb']} MB VRAM · {history_on_disk} with archived history · {len(regressions)} regressions")


if __name__ == "__main__":
    main()
