#!/usr/bin/env python3
"""Unified Kawakib CLI (v2.5.0) — Single entry point for all production tools.

Usage:
  python3 tools/kawakib.py verify [--godot]     # Run full QA, indexes, quality & perf suite
  python3 tools/kawakib.py cast "<prompt>"      # 1-sentence VRAM-budgeted Game Cast Builder
  python3 tools/kawakib.py level "<prompt>"     # 1-sentence Playable Level Generator
  python3 tools/kawakib.py ingest <file.glb> ...# Universal Model Ingestor
  python3 tools/kawakib.py reskin <id> <theme>  # 1-Click PBR Reskinning Studio
  python3 tools/kawakib.py lods <id>            # Auto-LOD Pyramid Generator
  python3 tools/kawakib.py reel <id>            # Automated MP4/GIF Demo Reel Exporter
  python3 tools/kawakib.py similar <id>         # Visual Similarity Search
  python3 tools/kawakib.py diet [--apply]       # Safe Lossless Repo Diet Optimizer
  python3 tools/kawakib.py bridge [--target ..] # Live Send-to-Engine HTTP Bridge
  python3 tools/kawakib.py serve [--port 8765]  # Local Browser Studio server
  python3 tools/kawakib.py build-win [--lite]   # Build Windows x86_64 .exe + zip
  python3 tools/kawakib.py build-apk            # Build signed Android arm64 APK
  python3 tools/kawakib.py deploy               # Deploy Studio + REST API + /play/ to Vercel
  python3 tools/kawakib.py release [version]    # Full release pipeline (web-packs + exe + apk + Vercel)
"""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CFG = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))

COMMANDS = {
    "verify": lambda a: ["bash", os.path.join(ROOT, "tools", "verify_all.sh"), *a],
    "cast": lambda a: [sys.executable, os.path.join(ROOT, "library_tools", "take.py"), "--cast", *a],
    "level": lambda a: [sys.executable, os.path.join(ROOT, "tools", "build_level.py"), *a],
    "ingest": lambda a: [sys.executable, os.path.join(ROOT, "tools", "ingest_model.py"), *a],
    "reskin": lambda a: [sys.executable, os.path.join(ROOT, "tools", "reskin_model.py"), *a],
    "lods": lambda a: [sys.executable, os.path.join(ROOT, "tools", "generate_lods.py"), *a],
    "reel": lambda a: [sys.executable, os.path.join(ROOT, "tools", "make_demo_reel.py"), *a],
    "similar": lambda a: [sys.executable, os.path.join(ROOT, "tools", "visual_search.py"), "--similar", *a],
    "diet": lambda a: [sys.executable, os.path.join(ROOT, "tools", "optimize_repo_diet.py"), *a],
    "bridge": lambda a: [sys.executable, os.path.join(ROOT, "tools", "engine_bridge.py"), *a],
    "serve": lambda a: [sys.executable, os.path.join(ROOT, "tools", "serve_catalog.py"), *a],
    "build-win": lambda a: ["bash", os.path.join(ROOT, "tools", "build_win.sh"), *a],
    "build-apk": lambda a: ["bash", os.path.join(ROOT, "tools", "build_apk.sh"), *a],
    "deploy": lambda a: ["bash", os.path.join(ROOT, "tools", "deploy_vercel.sh"), *a],
    "release": lambda a: ["bash", os.path.join(ROOT, "tools", "release.sh"), *a],
}


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(f"Kawakib Unified CLI v{CFG['version']} ({CFG['repo']})\n" + __doc__)
        return 0
    sub = sys.argv[1]
    if sub == "info":
        print(json.dumps(CFG, indent=2))
        return 0
    if sub not in COMMANDS:
        print(f"Unknown command '{sub}'. Available: {', '.join(sorted(COMMANDS))}")
        return 1
    cmd = COMMANDS[sub](sys.argv[2:])
    return subprocess.run(cmd).returncode


if __name__ == "__main__":
    sys.exit(main())
