#!/usr/bin/env python3
"""Non-destructive multi-version manager for Kawakib 3D models.

Every improvement archives the previous active version into `<model_dir>/history/<id>_v<N>.glb`
(never touching `original/` v0) and appends a new version entry to `model.json["versions"]`.
Allows comparing Original (v0) vs Previous (vN-1) vs Current (vN) side-by-side in Kawakib,
and safely pruning old archived versions once you're satisfied with the new one.

Usage:
  python3 tools/model_versions.py list <id>
  python3 tools/model_versions.py archive <id>
  python3 tools/model_versions.py commit <id> --label "النسخة 2، تحسين AI" --change "Fixed loop" --change "Added UVs"
  python3 tools/model_versions.py restore <id> <version_index>
  python3 tools/model_versions.py prune <id> <version_index>
"""
import argparse
import datetime
import json
import os
import shutil
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")


def find_model_dir(mid: str) -> str:
    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    for p in idx:
        if os.path.basename(p) == mid:
            return os.path.join(ML, p)
    raise FileNotFoundError(f"Model not found in index.json: {mid}")


def load_meta(mdir: str) -> dict:
    return json.load(open(os.path.join(mdir, "model.json"), encoding="utf-8"))


def save_meta(mdir: str, d: dict) -> None:
    with open(os.path.join(mdir, "model.json"), "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def archive_current(mid: str) -> tuple[str, int]:
    """Copy the current active <id>.glb into history/<id>_v<N>.glb and update its model.json file pointer.
    Returns (archived_rel_path, archived_v_num). Idempotent if already archived with same file path.
    """
    mdir = find_model_dir(mid)
    d = load_meta(mdir)
    vers = d.get("versions", [])
    if not vers:
        raise RuntimeError(f"{mid} has no versions[] in model.json")
    cur = vers[-1]
    cur_v = int(round(float(cur.get("v", len(vers) - 1))))
    active_glb = os.path.join(mdir, f"{mid}.glb")
    if not os.path.isfile(active_glb):
        raise FileNotFoundError(f"Active GLB not found: {active_glb}")

    hist_dir = os.path.join(mdir, "history")
    os.makedirs(hist_dir, exist_ok=True)
    rel = f"history/{mid}_v{cur_v}.glb"
    dst = os.path.join(mdir, rel)
    if not os.path.isfile(dst):
        shutil.copy2(active_glb, dst)
    # Point the previous entry to the archived copy so CompareView can load it!
    cur["file"] = rel
    if "ديالنا دابا" in str(cur.get("label", "")) or cur.get("label") == "ديالنا":
        cur["label"] = f"النسخة {cur_v} (قبل التحسين)"
    save_meta(mdir, d)
    return rel, cur_v


def commit_new_version(
    mid: str,
    changes: list[str],
    label: str = "",
    tris: int | None = None,
    verts: int | None = None,
    bones: int | None = None,
    surfaces: int | None = None,
    vram: dict | None = None,
) -> dict:
    """Append a new active version entry pointing to <mid>.glb after archive_current()."""
    mdir = find_model_dir(mid)
    d = load_meta(mdir)
    vers = d.get("versions", [])
    prev = vers[-1] if vers else {}
    next_v = int(round(float(prev.get("v", 0)))) + 1
    active_glb = os.path.join(mdir, f"{mid}.glb")
    size_bytes = os.path.getsize(active_glb) if os.path.isfile(active_glb) else prev.get("bytes", 0)
    now = datetime.datetime.now()
    today = now.date().isoformat()
    entry = {
        "v": float(next_v),
        "label": label or f"النسخة {next_v}، تحسين AI",
        "date": today,
        "timestamp": now.strftime("%Y-%m-%dT%H:%M:%S"),
        "file": f"{mid}.glb",
        "bytes": float(size_bytes),
        "changes": changes or ["تحسين تلقائي للموديل (حركات، خامات، أو قياسات)"],
        "clips": sorted(d.get("clips", {}).keys()),
        "tris": int(tris if tris is not None else prev.get("tris", 0)),
        "verts": float(verts if verts is not None else prev.get("verts", 0)),
        "bones": int(bones if bones is not None else prev.get("bones", 0)),
        "surfaces": int(surfaces if surfaces is not None else prev.get("surfaces", 1)),
        "vram": vram if vram is not None else dict(prev.get("vram", {"textures": 0, "meshes": 0, "total": 0, "texture_count": 0, "lods": 0})),
    }
    vers.append(entry)
    d["versions"] = vers
    save_meta(mdir, d)
    return entry


def prune_version(mid: str, ver_index: int) -> str:
    mdir = find_model_dir(mid)
    d = load_meta(mdir)
    vers = d.get("versions", [])
    if ver_index < 0:
        ver_index += len(vers)
    if ver_index < 0 or ver_index >= len(vers) - 1:
        raise ValueError(f"Cannot prune index {ver_index}: only archived older versions (0..{len(vers)-2}) can be pruned.")
    target = vers[ver_index]
    rel = str(target.get("file", ""))
    removed_file = ""
    if rel and rel != f"{mid}.glb":
        fp = os.path.join(mdir, rel)
        if os.path.isfile(fp):
            os.remove(fp)
            removed_file = rel
        imp = fp + ".import"
        if os.path.isfile(imp):
            os.remove(imp)
    vers.pop(ver_index)
    d["versions"] = vers
    save_meta(mdir, d)
    return removed_file or "(metadata only)"


def restore_version(mid: str, ver_index: int) -> dict:
    mdir = find_model_dir(mid)
    d = load_meta(mdir)
    vers = d.get("versions", [])
    if ver_index < 0:
        ver_index += len(vers)
    if ver_index < 0 or ver_index >= len(vers) - 1:
        raise ValueError("Choose an older archived version index to restore.")
    src_entry = vers[ver_index]
    src_fp = os.path.join(mdir, str(src_entry["file"]))
    if not os.path.isfile(src_fp):
        raise FileNotFoundError(f"Archived file not on disk: {src_fp}")
    archive_current(mid)
    shutil.copy2(src_fp, os.path.join(mdir, f"{mid}.glb"))
    return commit_new_version(
        mid,
        changes=[f"رجوع للنسخة السابقة: {src_entry.get('label', 'v' + str(ver_index))}"],
        label=f"استرجاع ({src_entry.get('label', '')})",
        tris=src_entry.get("tris"),
        verts=src_entry.get("verts"),
        bones=src_entry.get("bones"),
        surfaces=src_entry.get("surfaces"),
        vram=src_entry.get("vram"),
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Kawakib non-destructive model version manager")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list")
    p_list.add_argument("id")

    p_arch = sub.add_parser("archive")
    p_arch.add_argument("id")

    p_com = sub.add_parser("commit")
    p_com.add_argument("id")
    p_com.add_argument("--label", default="")
    p_com.add_argument("--change", action="append", default=[])
    p_com.add_argument("--tris", type=int, default=None)
    p_com.add_argument("--verts", type=int, default=None)
    p_com.add_argument("--bones", type=int, default=None)
    p_com.add_argument("--surfaces", type=int, default=None)

    p_pr = sub.add_parser("prune")
    p_pr.add_argument("id")
    p_pr.add_argument("index", type=int)

    p_re = sub.add_parser("restore")
    p_re.add_argument("id")
    p_re.add_argument("index", type=int)

    args = ap.parse_args()
    if args.cmd == "list":
        mdir = find_model_dir(args.id)
        d = load_meta(mdir)
        for i, v in enumerate(d.get("versions", [])):
            fp = os.path.join(mdir, str(v.get("file", "")))
            exists = "ON DISK" if os.path.isfile(fp) else "missing"
            active = " [ACTIVE]" if i == len(d["versions"]) - 1 else ""
            print(f"  [{i}] v{int(v.get('v', i))} | {v.get('label',''):24s} | {v.get('file',''):34s} | {exists:7s} | {int(v.get('tris',0)):6d} tris | {v.get('date','')}{active}")
    elif args.cmd == "archive":
        rel, cv = archive_current(args.id)
        print(f"Archived {args.id} v{cv} -> {rel}")
    elif args.cmd == "commit":
        e = commit_new_version(args.id, args.change, args.label, args.tris, args.verts, args.bones, args.surfaces)
        print(f"Committed {args.id} v{int(e['v'])}: {e['label']}")
    elif args.cmd == "prune":
        rem = prune_version(args.id, args.index)
        print(f"Pruned {args.id} version[{args.index}] -> deleted {rem}")
    elif args.cmd == "restore":
        e = restore_version(args.id, args.index)
        print(f"Restored {args.id} version[{args.index}] as active v{int(e['v'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
