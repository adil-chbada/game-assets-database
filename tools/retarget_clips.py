#!/usr/bin/env python3
"""Cross-Rig Animation Bank & Clip Retargeter powered by model_library/lineage.json.

Inspects all shared-rig Origin Lines (Rocketbox, Quaternius Ultimate, VRoid, KayKit, Kenney)
and safely transfers matching node/bone animation clips from any source model to any rig-compatible
sibling (archiving the target model first via tools/model_versions.py!).

Usage:
  python3 tools/retarget_clips.py list-banks
  python3 tools/retarget_clips.py audit <model_id>
  python3 tools/retarget_clips.py transfer <src_id> <dst_id> --clip <clip_name>
"""
import argparse
import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import model_versions as mv


def load_all():
    lj = json.load(open(os.path.join(ML, "lineage.json"), encoding="utf-8"))
    tj = json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8"))
    return lj, tj


def read_glb(path: str):
    with open(path, "rb") as f:
        data = f.read()
    jlen, _ = struct.unpack_from("<II", data, 12)
    gltf = json.loads(data[20:20 + jlen].decode("utf-8"))
    boff = 20 + jlen
    blen, _ = struct.unpack_from("<II", data, boff)
    blob = bytearray(data[boff + 8:boff + 8 + blen])
    return gltf, blob


def write_glb(path: str, gltf: dict, blob: bytearray) -> None:
    while len(blob) % 4 != 0:
        blob.append(0)
    gltf["buffers"][0]["byteLength"] = len(blob)
    jb = json.dumps(gltf, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    while len(jb) % 4 != 0:
        jb += b" "
    total = 12 + 8 + len(jb) + 8 + len(blob)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<II", len(jb), 0x4E4F534A))
        f.write(jb)
        f.write(struct.pack("<II", len(blob), 0x004E4942))
        f.write(blob)


def copy_accessor(src_g, src_b, dst_g, dst_b, acc_i: int) -> int:
    acc = dict(src_g["accessors"][acc_i])
    bv = src_g["bufferViews"][acc["bufferView"]]
    off = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    cnt = acc["count"]
    ctype = acc["componentType"]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[acc["type"]]
    esize = {5121: 1, 5123: 2, 5125: 4, 5126: 4}[ctype] * ncomp
    stride = bv.get("byteStride", esize)
    raw = bytearray()
    for k in range(cnt):
        raw.extend(src_b[off + k * stride:off + k * stride + esize])
    while len(dst_b) % 4 != 0:
        dst_b.append(0)
    new_off = len(dst_b)
    dst_b.extend(raw)
    dst_g["bufferViews"].append({"buffer": 0, "byteOffset": new_off, "byteLength": len(raw)})
    acc["bufferView"] = len(dst_g["bufferViews"]) - 1
    acc.pop("byteOffset", None)
    dst_g["accessors"].append(acc)
    return len(dst_g["accessors"]) - 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Kawakib cross-rig animation bank & clip retargeter")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list-banks")
    pa = sub.add_parser("audit")
    pa.add_argument("id")
    pt = sub.add_parser("transfer")
    pt.add_argument("src_id")
    pt.add_argument("dst_id")
    pt.add_argument("--clip", required=True)
    args = ap.parse_args()

    lj, tj = load_all()
    if args.cmd == "list-banks":
        print("=== Shared-Rig Animation Banks ===")
        for lid, li in lj["lines"].items():
            if not li.get("rig_shared"):
                continue
            members = [mid for mid, n in lj["nodes"].items() if n["line"] == lid]
            clips = sorted({c for m in members for c in tj["models"].get(m, {}).get("clips", [])})
            print(f"  {lid:24s} | {len(members):3d} models | {len(clips):2d} bank clips: {', '.join(clips[:12])}{' ...' if len(clips) > 12 else ''}")
        return 0

    if args.cmd == "audit":
        mid = args.id
        node = lj["nodes"].get(mid)
        if not node:
            print("Unknown model:", mid)
            return 1
        lid = node["line"]
        li = lj["lines"][lid]
        have = set(tj["models"][mid]["clips"])
        members = [m for m, n in lj["nodes"].items() if n["line"] == lid]
        bank = sorted({c for m in members for c in tj["models"].get(m, {}).get("clips", [])})
        missing = [c for c in bank if c not in have]
        print(f"{mid} | Line: {li['name_en']} (rig_shared={li['rig_shared']})")
        print(f"  Has ({len(have)}): {', '.join(sorted(have))}")
        print(f"  Missing from bank ({len(missing)}): {', '.join(missing) if missing else '(none — full bank!)'}")
        return 0

    if args.cmd == "transfer":
        src_dir = mv.find_model_dir(args.src_id)
        dst_dir = mv.find_model_dir(args.dst_id)
        src_g, src_b = read_glb(os.path.join(src_dir, f"{args.src_id}.glb"))
        dst_g, dst_b = read_glb(os.path.join(dst_dir, f"{args.dst_id}.glb"))
        cname = args.clip
        src_anim = next((a for a in src_g.get("animations", []) if a["name"] in (cname, cname + "-loop")), None)
        if not src_anim:
            print(f"Clip '{cname}' not found in {args.src_id}.glb")
            return 1
        src_names = {i: n.get("name", "") for i, n in enumerate(src_g.get("nodes", []))}
        dst_by_name = {n.get("name", ""): i for i, n in enumerate(dst_g.get("nodes", []))}

        new_samplers, new_channels = [], []
        acc_map = {}
        for ch in src_anim.get("channels", []):
            tgt = ch.get("target", {})
            if "node" not in tgt:
                continue
            bname = src_names.get(tgt["node"], "")
            if bname not in dst_by_name:
                continue
            smp = src_anim["samplers"][ch["sampler"]]
            for key in ("input", "output"):
                if smp[key] not in acc_map:
                    acc_map[smp[key]] = copy_accessor(src_g, src_b, dst_g, dst_b, smp[key])
            si = len(new_samplers)
            new_samplers.append({"input": acc_map[smp["input"]], "interpolation": smp.get("interpolation", "LINEAR"), "output": acc_map[smp["output"]]})
            new_channels.append({"sampler": si, "target": {"node": dst_by_name[bname], "path": tgt["path"]}})

        if not new_channels:
            print(f"No matching bone/node names between {args.src_id} and {args.dst_id}")
            return 1

        mv.archive_current(args.dst_id)
        dst_g.setdefault("animations", []).append({"name": src_anim["name"], "samplers": new_samplers, "channels": new_channels})
        write_glb(os.path.join(dst_dir, f"{args.dst_id}.glb"), dst_g, dst_b)
        src_d = mv.load_meta(src_dir)
        dst_d = mv.load_meta(dst_dir)
        if cname in src_d.get("clips", {}):
            dst_d["clips"][cname] = dict(src_d["clips"][cname])
            mv.save_meta(dst_dir, dst_d)
        mv.commit_new_version(args.dst_id, changes=[f"نقل حركة '{cname}' من {args.src_id} ({len(new_channels)} مسارات متطابقة)"])
        print(f"Transferred clip '{cname}' ({len(new_channels)} tracks) from {args.src_id} -> {args.dst_id} (archived previous version).")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
