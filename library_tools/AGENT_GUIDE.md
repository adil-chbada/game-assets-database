# Kawakib for AI Agents (Quick Reference)

Any AI coding agent (Antigravity, Claude Code, Codex, Cursor, etc.) can search and pull from Kawakib's **597 tagged 3D models, 55 modular kits (~4,800 pieces), and 39 playable maps** without guessing IDs or scanning folders.

## Commands for AI Agents

```bash
TAKE=/data/code/devit/kawakib/library_tools/take.py

# 1. Discover valid tags and counts
python3 "$TAKE" --tags --json

# 2. Get a curated asset bundle for a game genre + style
python3 "$TAKE" --pack zombie realistic --json
python3 "$TAKE" --pack rpg cartoon --json
python3 "$TAKE" --pack racing realistic --json

# 3. Structured multi-tag search with clip & VRAM constraints
python3 "$TAKE" --query realistic horror enemy can_melee --clip attack,death --max-vram 3.0 --json
python3 "$TAKE" --query realistic drivable --exclude wreck --json
python3 "$TAKE" --query playable_map indoor --json

# 4. Search inside ~4,800 modular kit pieces (with semantic tags & metre dimensions)
python3 "$TAKE" --query-pieces scifi door --json
python3 "$TAKE" --query-pieces medieval melee --json
python3 "$TAKE" --find coin

# 5. Inspect exact clips, walk speeds (m/s), height, and licence
python3 "$TAKE" --show zombie_man

# 6. Copy into a Godot 4 project (resolves dependencies + writes CREDITS.md)
python3 "$TAKE" /path/to/godot_project place_souk man_hoodie zombie_man axe wear/head_turban

# 7. Or scaffold a full playable Godot 4 starter (third | top | first | side | drive)
python3 "$TAKE" /path/to/new_game --start third --place place_souk --hero man_hoodie --foe zombie_man --gun axe --wear head_turban
python3 "$TAKE" --wizard
```

## Native MCP Server (Zero Dependencies)

Connect Kawakib directly to any MCP-compatible AI client (Antigravity, Claude Code, Cursor, Codex) by adding to `mcp_config.json`:

```json
{
  "mcpServers": {
    "kawakib": {
      "command": "python3",
      "args": ["/data/code/devit/kawakib/tools/kawakib_mcp.py"]
    }
  }
}
```

Exposed MCP tools: `list_tags`, `query_models`, `query_pieces`, `recommend_pack`, `inspect_model`, `import_to_project`.

## Godot 4 Editor Plugin

Copy `/data/code/devit/kawakib/addons/kawakib/` into your Godot 4 project's `addons/kawakib/` folder and enable **Kawakib Asset Library** under *Project Settings → Plugins* to browse thumbnails, filter by tags, and import models directly inside the Godot Editor.

## Drop-In Snippet for Any Project's `AGENTS.md` / `CLAUDE.md`

```markdown
## 3D Assets (Kawakib Library)
Before creating placeholder boxes or downloading external 3D models, search the local Kawakib library at `/data/code/devit/kawakib`:
- Discover tags: `python3 /data/code/devit/kawakib/library_tools/take.py --tags`
- Query assets: `python3 /data/code/devit/kawakib/library_tools/take.py --query <tags...> [--clip ...] [--max-vram ...] --json`
- Genre bundle: `python3 /data/code/devit/kawakib/library_tools/take.py --pack <genre> [style] --json`
- Import to project: `python3 /data/code/devit/kawakib/library_tools/take.py <project_dir> <ids...>`
Always keep one coherent art style (`realistic`, `cartoon`, or `anime`), load `<id>.tscn` (not raw `.glb`), and preserve `model_library/CREDITS.md`.
```
