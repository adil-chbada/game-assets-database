#!/usr/bin/env python3
"""Fast health check for the Kawakib repository.

Usage:
  python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py           # fast static checks (< 2s)
  python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py --godot   # also run headless Godot 4.8 checks
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ML = os.path.join(ROOT, "model_library")
PLANETS = os.path.join(ROOT, "planets")
SOUNDS = os.path.join(ROOT, "sounds")
THUMBS = os.path.join(ROOT, "ui", "thumbs")

MUST_FIELDS = [
    "id", "name_ar", "name_en", "kind", "style", "era",
    "origin", "author", "source", "licence", "clips", "versions", "height",
]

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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--godot", action="store_true", help="Also run Godot 4.8 headless checks")
    ap.add_argument("--strict", action="store_true", help="Fail on warnings (e.g. budget notes)")
    args = ap.parse_args()

    errors = []
    warnings = []

    idx = json.load(open(os.path.join(ML, "index.json"), encoding="utf-8"))
    models = {}
    kit_pieces = {}

    for p in idx:
        mj = os.path.join(ML, p, "model.json")
        if not os.path.isfile(mj):
            errors.append(f"Missing model.json: {p}")
            continue
        d = json.load(open(mj, encoding="utf-8"))
        mid = d.get("id", "")
        if mid in models:
            errors.append(f"Duplicate model id: {mid}")
        d["path"] = p
        models[mid] = d

        for k in MUST_FIELDS:
            if k not in d or (d[k] == "" and k != "clips"):
                errors.append(f"{mid}: missing field '{k}'")
        if d.get("commercial") is not True:
            errors.append(f"{mid}: commercial != true")
        if d.get("credit_required") and not d.get("credit_text"):
            errors.append(f"{mid}: credit_required=true but credit_text empty")

        if d["kind"] == "kits":
            kj = os.path.join(ML, p, "kit.json")
            if not os.path.isfile(kj):
                errors.append(f"Kit {mid}: missing kit.json")
            else:
                kd = json.load(open(kj, encoding="utf-8"))
                kit_pieces[mid] = {pc["id"] for pc in kd.get("pieces", [])}
        else:
            tscn = os.path.join(ML, p, f"{mid}.tscn")
            if not os.path.isfile(tscn):
                errors.append(f"{mid}: missing scene {p}/{mid}.tscn")

        if not os.path.isfile(os.path.join(THUMBS, f"{mid}.webp")):
            warnings.append(f"{mid}: missing thumbnail ui/thumbs/{mid}.webp")

        if d["kind"] in ("people", "animals", "creatures", "machines") and not d.get("clips"):
            warnings.append(f"{mid} ({d['kind']}): has 0 animation clips")

        if d["kind"] not in ("kits", "places") and d.get("versions"):
            last = d["versions"][-1]
            max_tris, max_mb = BUDGETS.get(f"{d['kind']}/{d['style']}", BUDGETS.get(d["kind"], (15000, 8.0)))
            tris = last.get("tris", 0)
            mb = last.get("vram", {}).get("total", 0) / 1048576.0
            if not d.get("lod_tuned", False):
                if tris > max_tris:
                    warnings.append(f"{mid}: {tris} tris > budget {max_tris}")
                if mb > max_mb:
                    warnings.append(f"{mid}: {mb:.1f} MB VRAM > budget {max_mb}")

    # Validate needs.json
    needs_path = os.path.join(ML, "needs.json")
    if os.path.isfile(needs_path):
        needs = json.load(open(needs_path, encoding="utf-8"))
        for owner, deps in needs.items():
            for dep in deps:
                full = os.path.join(ML, dep)
                if not os.path.exists(full):
                    errors.append(f"needs.json[{owner}]: missing dependency '{dep}'")

    # Validate planets/*.json
    sounds = {os.path.splitext(f)[0] for f in os.listdir(SOUNDS) if f.endswith(".wav")}
    p_idx = json.load(open(os.path.join(PLANETS, "index.json"), encoding="utf-8"))
    for pname in p_idx:
        pf = os.path.join(PLANETS, f"{pname}.json")
        if not os.path.isfile(pf):
            errors.append(f"Planet missing file: planets/{pname}.json")
            continue
        pd = json.load(open(pf, encoding="utf-8"))
        sa = pd.get("start_as", "")
        if sa not in models:
            errors.append(f"planets/{pname}.json: start_as '{sa}' not in models")
        for mid in pd.get("only", []):
            if mid not in models:
                errors.append(f"planets/{pname}.json: only[] references missing model '{mid}'")
        for mid in pd.get("not_ids", []):
            if mid not in models:
                warnings.append(f"planets/{pname}.json: not_ids[] references unknown model '{mid}'")
        for s in pd.get("scatter", []):
            sid = s.get("id", "")
            if "/" in sid:
                k, piece = sid.split("/", 1)
                if k not in kit_pieces or piece not in kit_pieces[k]:
                    errors.append(f"planets/{pname}.json: scatter[] references missing kit piece '{sid}'")
            elif sid not in models:
                errors.append(f"planets/{pname}.json: scatter[] references missing model '{sid}'")
        g = pd.get("grass", {})
        if g and g.get("id") not in models:
            errors.append(f"planets/{pname}.json: grass references missing model '{g.get('id')}'")
        for a in pd.get("air", []):
            if a[0] not in sounds:
                errors.append(f"planets/{pname}.json: missing ambient sound sounds/{a[0]}.wav")

    # Validate tags.json
    tags_path = os.path.join(ML, "tags.json")
    if not os.path.isfile(tags_path):
        errors.append("Missing model_library/tags.json (run: python3 tools/build_tags.py)")
    else:
        tj = json.load(open(tags_path, encoding="utf-8"))
        t_models = set(tj.get("models", {}).keys())
        m_ids = set(models.keys())
        if t_models != m_ids:
            errors.append(f"tags.json out of sync: missing={len(m_ids - t_models)}, extra={len(t_models - m_ids)} (run: python3 tools/build_tags.py)")

    # Smoke-test take.py CLI path resolution & tag query
    take_py = os.path.join(ROOT, "library_tools", "take.py")
    for test_args in (["--list", "machines"], ["--tags"], ["--query", "zombie", "realistic", "--json"]):
        r = subprocess.run([sys.executable, take_py, *test_args], capture_output=True, text=True)
        if r.returncode != 0:
            errors.append(f"take.py {' '.join(test_args)} failed: {r.stderr.strip() or r.stdout.strip()}")

    styles = Counter(d["style"] for d in models.values())
    print(f"Kawakib static check: {len(models)} entries ({dict(styles)}), {len(p_idx)} planets, {len(sounds)} sounds")
    print(f"Errors: {len(errors)} | Warnings: {len(warnings)}")
    for e in errors:
        print("  ERROR:", e)
    for w in warnings[:25]:
        print("  WARN: ", w)
    if len(warnings) > 25:
        print(f"  ... and {len(warnings) - 25} more warnings")

    if args.godot:
        godot = shutil.which("godot") or os.path.expanduser("~/.local/bin/godot")
        if not os.path.isfile(godot):
            errors.append("Godot binary not found for --godot checks")
        else:
            for label, cmd in [
                ("check_models.gd", [godot, "--headless", "--path", ROOT, "-s", "tools/check_models.gd"]),
                ("check_sets.gd", [godot, "--headless", "--path", ROOT, "-s", "tools/check_sets.gd"]),
            ]:
                print(f"\nRunning {label}...")
                res = subprocess.run(cmd, capture_output=True, text=True)
                out = (res.stdout + "\n" + res.stderr).strip()
                bad_lines = [l for l in out.splitlines() if l.startswith("BAD ") or "SCRIPT ERROR" in l or "Parse Error" in l]
                summary = [l for l in out.splitlines() if "checked" in l.lower()]
                for l in summary[-2:]:
                    print(" ", l)
                if res.returncode != 0 or bad_lines:
                    errors.append(f"{label} reported {len(bad_lines)} issues (rc={res.returncode})")
                    for l in bad_lines[:10]:
                        print("  GODOT:", l)

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
