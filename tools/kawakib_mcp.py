#!/usr/bin/env python3
"""Zero-dependency stdio MCP server for Kawakib 3D Asset Library.

Exposes Kawakib's tagged catalog (models, kit pieces, genre bundles, and project importer)
over JSON-RPC 2.0 stdio so any MCP-compatible AI agent can search & import assets natively.

Configure in mcp_config.json:
  "kawakib": {
    "command": "python3",
    "args": ["/data/code/devit/kawakib/tools/kawakib_mcp.py"]
  }
"""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ML = os.path.join(ROOT, "model_library")
APP_VERSION = json.load(open(os.path.join(ROOT, "kawakib.config.json"), encoding="utf-8"))["version"]
TAKE = os.path.join(ROOT, "library_tools", "take.py")

TOOLS = [
    {
        "name": "list_tags",
        "description": "List all Kawakib semantic tags grouped by category (style, era, kind, genre, role, biome, capability) with exact model counts.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "query_models",
        "description": "Search Kawakib's 3D models, playable places, and modular kits by semantic tags, animation clips, and VRAM/triangle budgets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Required tags (AND-matched unless match_any=true)."},
                "match_any": {"type": "boolean", "description": "If true, match any tag instead of all tags."},
                "exclude": {"type": "array", "items": {"type": "string"}, "description": "Exclude models with any of these tags."},
                "clips": {"type": "array", "items": {"type": "string"}, "description": "Required animation clip names (e.g. ['walk', 'attack', 'death'])."},
                "max_vram_mb": {"type": "number", "description": "Maximum VRAM in MB."},
                "max_tris": {"type": "integer", "description": "Maximum triangle count."},
                "limit": {"type": "integer", "description": "Max models to return (default 30)."},
            },
        },
    },
    {
        "name": "query_pieces",
        "description": "Search across all ~4,800 individual modular kit pieces by semantic tags or kit name (returns kit/piece specs, scene paths, and metre dimensions).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags to match (e.g. ['medieval', 'door'] or ['scifi', 'firearm'])."},
                "kit": {"type": "string", "description": "Optional kit id filter (e.g. 'wear', 'effects', 'sea_floor')."},
                "match_any": {"type": "boolean"},
                "limit": {"type": "integer", "description": "Max pieces to return (default 30)."},
            },
        },
    },
    {
        "name": "recommend_pack",
        "description": "Recommend a complete, style-coherent game asset pack (places, heroes, enemies, vehicles, weapons, kits, and ready take.py commands) for a game genre.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "genre": {"type": "string", "description": "Game genre tag (e.g. zombie, horror, rpg, racing, fps, space, pirate, survival, platformer)."},
                "style": {"type": "string", "description": "Optional style: realistic, cartoon, or anime."},
            },
            "required": ["genre"],
        },
    },
    {
        "name": "inspect_model",
        "description": "Inspect full metadata for a Kawakib model ID: scene path, clips with walk speeds (m/s), height, VRAM, triangles, tags, source, and licence.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "Exact Kawakib model id (e.g. 'zombie_man', 'place_souk', 'car_4x4')."}},
            "required": ["id"],
        },
    },
    {
        "name": "import_to_project",
        "description": "Copy selected Kawakib models, places, kits, or kit/piece specs into a Godot 4 project folder via take.py (resolves dependencies and writes CREDITS.md).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_dir": {"type": "string", "description": "Absolute path to a Godot 4 project folder containing project.godot."},
                "items": {"type": "array", "items": {"type": "string"}, "description": "Model IDs, place IDs, kit IDs, or kit/piece specs to copy."},
                "replace": {"type": "boolean", "description": "Overwrite locally edited copies if true."},
            },
            "required": ["project_dir", "items"],
        },
    },
    {
        "name": "search_natural_language",
        "description": "Fuzzy natural-language asset search with synonym expansion (e.g. 'creepy hospital enemy', 'moroccan merchant', 'fast police car', 'anime café').",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "Free-text description of what you need."},
                "limit": {"type": "integer", "description": "Max models to return (default 12)."},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "scaffold_starter_game",
        "description": "Generate a complete runnable Godot 4 starter game (third, top, first, side, drive, rpg, survival, tower_defense, stealth) using Kawakib assets.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target_dir": {"type": "string", "description": "Absolute folder path for the new Godot 4 game."},
                "view": {"type": "string", "description": "Starter template: third, top, first, side, drive, rpg, survival, tower_defense, or stealth."},
                "place": {"type": "string"},
                "hero": {"type": "string"},
                "foe": {"type": "string"},
                "gun": {"type": "string"},
                "wear": {"type": "string"},
            },
            "required": ["target_dir", "view"],
        },
    },
    {
        "name": "export_raw_glb",
        "description": "Export standalone glTF 2.0 (.glb) models + textures + manifest.json + CREDITS.md for Three.js, React Three Fiber, Unity, or Blender.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "output_dir": {"type": "string", "description": "Target output folder."},
                "items": {"type": "array", "items": {"type": "string"}, "description": "Model IDs, styles, kinds, or tags to export."},
                "format": {"type": "string", "description": "glb, threejs, or unity (default glb)."},
            },
            "required": ["output_dir", "items"],
        },
    },
    {
        "name": "get_thumbnail_path",
        "description": "Get the absolute path to a model's preview thumbnail (ui/thumbs/<id>.webp) for visual inspection.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string"}},
            "required": ["id"],
        },
    },
    {
        "name": "get_model_lineage",
        "description": "Return a model's full Origin Tree & Multiverse links: origin line (with shared-rig compatibility), direct parent & derived children (zombified, fps_hands, wrecked, style_reskin, boss_upgrade, species_variant), version evolution, same-line siblings, cross-world style twins (realistic/cartoon/anime), cross-era evolutions (past/present/future), and place assembly links.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "description": "Model ID (e.g. 'zombie_man', 'soldier', 'car_sedan', 'toon_tree')."}},
            "required": ["id"],
        },
    },
    {
        "name": "find_equivalent",
        "description": "Find equivalent Kawakib models across worlds/styles, time eras, or the same animation-compatible rig line (e.g. convert 'zombie_man' to cartoon, 'soldier' to past or future, or find Rocketbox rig-compatible swaps).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Source model ID."},
                "target_style": {"type": "string", "description": "Optional target style: realistic, cartoon, or anime."},
                "target_era": {"type": "string", "description": "Optional target era: past, present, or future."},
                "same_line_only": {"type": "boolean", "description": "If true, restrict matches to the same origin/rig line."},
                "limit": {"type": "integer", "description": "Max matches to return (default 8)."},
            },
            "required": ["id"],
        },
    },
    {
        "name": "get_timeline",
        "description": "Return the chronological timeline of newly added and updated Kawakib models, including Original (v0), Before (previous), and After (new) version chains and exact change notes.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "since": {"type": "string", "description": "Optional YYYY-MM-DD lower bound date."},
                "event_type": {"type": "string", "description": "Optional filter: 'added' or 'updated'."},
                "style": {"type": "string", "description": "Optional style: realistic, cartoon, or anime."},
                "limit": {"type": "integer", "description": "Max events to return (default 30)."},
            },
        },
    },
    {
        "name": "build_game_cast",
        "description": "1-sentence AI Game Cast Builder: takes a natural-language game pitch (e.g. 'Moroccan medieval stealth RPG on mobile under 25 MB VRAM') and returns a style-coherent, era-coherent, VRAM-budgeted cast (place, hero, boss, enemies, weapons, vehicle, props, kits) plus ready take.py & starter commands.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pitch": {"type": "string", "description": "One-sentence description of the game (genre, theme, style, platform, VRAM budget)."},
                "max_vram_mb": {"type": "number", "description": "Optional hard VRAM budget in MB."},
            },
            "required": ["pitch"],
        },
    },
    {
        "name": "generate_playable_level",
        "description": "1-sentence Playable Level Generator: turns a level prompt (e.g. 'rainy Moroccan alley leading to a boss courtyard with 3 guards and a getaway car') into a ready-to-play Godot 4.8 .tscn scene with lighting, navmesh, hero, guards, boss, props, and getaway vehicle.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "description": "One-sentence level description."},
                "out_dir": {"type": "string", "description": "Optional output directory (default /tmp/kawakib_levels)."},
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "find_similar_visual",
        "description": "Visual Similarity Search: find 3D models visually matching a given model ID or external screenshot/concept-art image path by color palette & silhouette.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Source Kawakib model ID."},
                "image_path": {"type": "string", "description": "Optional path to an external PNG/JPG/WebP reference image."},
                "limit": {"type": "integer", "description": "Max matches to return (default 8)."},
            },
        },
    },
    {
        "name": "get_quality_report",
        "description": "Get automated 0-100 quality scores (A+ to C) and the prioritized Upgrade Queue across all Kawakib models, or inspect a single model's score breakdown.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Optional single model ID to inspect."},
                "limit": {"type": "integer", "description": "Max upgrade-queue items to return (default 15)."},
            },
        },
    },
    {
        "name": "reskin_model",
        "description": "1-Click Procedural PBR Reskinning Studio: generate a themed PBR skin variant (desert_camo, cyberpunk_neon, rusted_apocalypse, moroccan_zellige, arctic_frost, royal_gold, shadow_stealth) preserving UVs, rig, and animations.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Kawakib model ID to reskin."},
                "theme": {"type": "string", "description": "Theme: desert_camo, cyberpunk_neon, rusted_apocalypse, moroccan_zellige, arctic_frost, royal_gold, or shadow_stealth."},
                "out_path": {"type": "string", "description": "Optional output .glb path (defaults to /tmp/kawakib_reskins/...)."},
            },
            "required": ["id", "theme"],
        },
    },
]

SYNONYMS = {
    "creepy": ["horror", "undead", "monster", "graveyard"],
    "scary": ["horror", "monster", "zombie"],
    "moroccan": ["medina", "souk", "turban", "tarboosh", "qamis", "desert", "fishing_boat"],
    "arab": ["medina", "souk", "qamis", "desert", "turban"],
    "cop": ["police", "car_police"],
    "doctor": ["medical", "hospital", "ambulance"],
    "fast": ["racing", "driving", "speedboat", "motorcycle"],
    "boat": ["ship", "ocean", "speedboat", "fishing_boat"],
    "plane": ["prop_plane", "helicopter", "can_fly"],
    "train": ["metro_train", "trains"],
    "cyberpunk": ["scifi", "future", "real_drone", "scifi_trooper", "place_lab"],
    "futuristic": ["future", "scifi", "space"],
    "medieval": ["past", "castle", "dungeon", "rpg", "fantasy"],
    "boss": ["boss", "monster_yeti", "giant_spider", "stone_golem", "dragon_boss", "necromancer_lich"],
    "underwater": ["ocean", "marine", "sea_turtle", "jellyfish", "scuba_diver"],
    "winter": ["snow", "monster_yeti", "polar_bear", "penguin"],
    "cafe": ["place_anime_cafe", "anime_props", "food", "management"],
}


def run_take(args: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, TAKE, *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + ("\n" + r.stderr if r.stderr else "")).strip()


def call_tool(name: str, args: dict) -> dict:
    if name == "list_tags":
        rc, out = run_take(["--tags", "--json"])
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "query_models":
        cmd = ["--query", "--json"]
        if args.get("match_any"):
            cmd.append("--any")
        if args.get("exclude"):
            cmd += ["--exclude", ",".join(args["exclude"])]
        if args.get("clips"):
            cmd += ["--clip", ",".join(args["clips"])]
        if args.get("max_vram_mb") is not None:
            cmd += ["--max-vram", str(args["max_vram_mb"])]
        if args.get("max_tris") is not None:
            cmd += ["--max-tris", str(args["max_tris"])]
        cmd += ["--limit", str(args.get("limit", 30))]
        cmd += list(args.get("tags", []))
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "query_pieces":
        cmd = ["--query-pieces", "--json"]
        if args.get("match_any"):
            cmd.append("--any")
        if args.get("kit"):
            cmd += ["--kit", str(args["kit"])]
        cmd += ["--limit", str(args.get("limit", 30))]
        cmd += list(args.get("tags", []))
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "recommend_pack":
        cmd = ["--pack", str(args["genre"])]
        if args.get("style"):
            cmd.append(str(args["style"]))
        cmd.append("--json")
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "inspect_model":
        mid = str(args["id"])
        tj = json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8"))
        if mid not in tj["models"]:
            return {"isError": True, "content": [{"type": "text", "text": f"Model '{mid}' not found"}]}
        m = tj["models"][mid]
        full = json.load(open(os.path.join(ML, m["path"], "model.json"), encoding="utf-8"))
        result = {
            **m,
            "scene": f"res://model_library/{m['path']}/{mid}.tscn" if m["kind"] != "kits" else f"res://model_library/{m['path']}/kit.json",
            "glb": f"{ML}/{m['path']}/{mid}.glb",
            "clip_details": full.get("clips", {}),
            "source": full.get("source", ""),
            "author": full.get("author", ""),
            "credit_text": full.get("credit_text", ""),
            "verdict": full.get("verdict", ""),
        }
        return {"isError": False, "content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]}

    if name == "import_to_project":
        cmd = [str(args["project_dir"]), *[str(x) for x in args.get("items", [])]]
        if args.get("replace"):
            cmd.append("--replace")
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "search_natural_language":
        import re
        prompt = str(args.get("prompt", "")).lower()
        limit = int(args.get("limit", 12))
        tokens = [w for w in re.split(r"[^a-z0-9_]+", prompt) if len(w) >= 2]
        expanded = set(tokens)
        for t in tokens:
            expanded.update(SYNONYMS.get(t, []))
        tj = json.load(open(os.path.join(ML, "tags.json"), encoding="utf-8"))
        scored = []
        for mid, m in tj["models"].items():
            hay = set(m["tags"]) | set(re.split(r"[^a-z0-9_]+", (mid + " " + m["name_en"]).lower()))
            score = sum(3 if t in m["tags"] else 2 for t in tokens if t in hay) + sum(1 for t in expanded if t in hay)
            if score > 0:
                scored.append((score, -len(m["clips"]), m["vram_mb"], mid, m))
        scored.sort(key=lambda x: (-x[0], x[1], x[2], x[3]))
        res = [{"id": mid, "score": sc, "scene": f"res://model_library/{m['path']}/{mid}.tscn", **m} for sc, _, _, mid, m in scored[:limit]]
        return {"isError": False, "content": [{"type": "text", "text": json.dumps({"query": prompt, "expanded_terms": sorted(expanded), "results": res}, ensure_ascii=False, indent=2)}]}

    if name == "scaffold_starter_game":
        cmd = [str(args["target_dir"]), "--start", str(args["view"])]
        for k in ("place", "hero", "foe", "gun", "wear"):
            if args.get(k):
                cmd += ["--" + k, str(args[k])]
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "export_raw_glb":
        fmt = str(args.get("format", "glb"))
        cmd = [str(args["output_dir"]), "--format", fmt, *[str(x) for x in args.get("items", [])]]
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "get_thumbnail_path":
        mid = str(args["id"])
        tp = os.path.join(ROOT, "ui", "thumbs", f"{mid}.webp")
        if not os.path.isfile(tp):
            return {"isError": True, "content": [{"type": "text", "text": f"Thumbnail not found: {tp}"}]}
        return {"isError": False, "content": [{"type": "text", "text": json.dumps({"id": mid, "thumbnail": tp})}]}

    if name == "get_model_lineage":
        rc, out = run_take(["--tree", str(args["id"]), "--json"])
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "find_equivalent":
        cmd = ["--swap", str(args["id"]), "--json", "--limit", str(int(args.get("limit", 8)))]
        if args.get("target_style"):
            cmd += ["--to-style", str(args["target_style"])]
        if args.get("target_era"):
            cmd += ["--to-era", str(args["target_era"])]
        if args.get("same_line_only"):
            cmd.append("--same-line")
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "get_timeline":
        cmd = ["--timeline", "--json", "--limit", str(int(args.get("limit", 30)))]
        if args.get("since"):
            cmd += ["--since", str(args["since"])]
        if args.get("event_type"):
            cmd += ["--type", str(args["event_type"])]
        if args.get("style"):
            cmd += ["--style", str(args["style"])]
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "build_game_cast":
        cmd = ["--cast", str(args["pitch"]), "--json"]
        if args.get("max_vram_mb") is not None:
            cmd += ["--max-vram", str(args["max_vram_mb"])]
        rc, out = run_take(cmd)
        return {"isError": rc != 0, "content": [{"type": "text", "text": out}]}

    if name == "generate_playable_level":
        out_dir = str(args.get("out_dir") or "/tmp/kawakib_levels")
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_level.py"), str(args["prompt"]), "--out", out_dir], capture_output=True, text=True)
        return {"isError": r.returncode != 0, "content": [{"type": "text", "text": (r.stdout + r.stderr).strip()}]}

    if name == "find_similar_visual":
        cmd = [sys.executable, os.path.join(ROOT, "tools", "visual_search.py"), "--limit", str(int(args.get("limit", 8)))]
        if args.get("image_path"):
            cmd += ["--image", str(args["image_path"])]
        elif args.get("id"):
            cmd += ["--similar", str(args["id"])]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return {"isError": r.returncode != 0, "content": [{"type": "text", "text": (r.stdout + r.stderr).strip()}]}

    if name == "get_quality_report":
        qp = os.path.join(ROOT, "docs", "quality_scores.json")
        if not os.path.isfile(qp):
            subprocess.run([sys.executable, os.path.join(ROOT, "tools", "score_quality.py")], check=False)
        qd = json.load(open(qp, encoding="utf-8"))
        if args.get("id"):
            mid = str(args["id"])
            res = {"id": mid, "quality": qd.get("scores", {}).get(mid)}
        else:
            lim = int(args.get("limit", 15))
            res = {"avg_score": qd.get("avg_score"), "grades": qd.get("grades"), "upgrade_queue": qd.get("upgrade_queue_top50", [])[:lim]}
        return {"isError": False, "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}]}

    if name == "reskin_model":
        cmd = [sys.executable, os.path.join(ROOT, "tools", "reskin_model.py"), str(args["id"]), str(args["theme"])]
        if args.get("out_path"):
            cmd += ["--out", str(args["out_path"])]
        r = subprocess.run(cmd, capture_output=True, text=True)
        return {"isError": r.returncode != 0, "content": [{"type": "text", "text": (r.stdout + r.stderr).strip()}]}

    return {"isError": True, "content": [{"type": "text", "text": f"Unknown tool: {name}"}]}


def send(msg: dict) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        rid = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        if method == "initialize":
            send({
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "kawakib-mcp", "version": APP_VERSION},
                },
            })
        elif method == "notifications/initialized":
            continue
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            try:
                res = call_tool(params.get("name", ""), params.get("arguments") or {})
            except Exception as exc:
                res = {"isError": True, "content": [{"type": "text", "text": f"Tool error: {exc}"}]}
            send({"jsonrpc": "2.0", "id": rid, "result": res})
        elif rid is not None:
            send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}})


if __name__ == "__main__":
    main()
