#!/usr/bin/env bash
# One-command Kawakib Release & QA Verification Pipeline
# Usage:
#   bash tools/verify_all.sh           # fast static + tag + CLI + MCP checks (< 5s)
#   bash tools/verify_all.sh --godot   # also run Godot 4.8 headless compile & model/set checks
set -euo pipefail

cd "$(dirname "$0")/.."
GODOT="${GODOT:-$(command -v godot || echo "$HOME/.local/bin/godot")}"

echo "=== [1/5] Building semantic tag, lineage, timeline, quality, visual, materials/sounds & perf indexes ==="
python3 tools/build_tags.py
python3 tools/build_lineage.py
python3 tools/build_timeline.py
python3 tools/perf_regression.py
python3 tools/score_quality.py
python3 tools/visual_search.py --build
python3 tools/build_materials_sounds.py

echo "=== [2/5] Regenerating docs/MODELS.md and docs/catalog.html ==="
python3 tools/table.py
python3 tools/build_catalog_html.py

echo "=== [3/5] Running static repository & planet integrity verifier ==="
python3 .agents/skills/kawakib-dev/scripts/verify_kawakib.py

echo "=== [4/5] Smoke-testing take.py CLI & kawakib_mcp.py MCP server ==="
python3 library_tools/take.py --tags >/dev/null
python3 library_tools/take.py --query realistic horror enemy --clip attack,death --json >/dev/null
python3 library_tools/take.py --query-pieces medieval melee --json >/dev/null
python3 library_tools/take.py --pack zombie realistic --json >/dev/null
python3 library_tools/take.py --tree zombie_man --json >/dev/null
python3 library_tools/take.py --swap zombie_man --to-style cartoon --json >/dev/null
python3 library_tools/take.py --concepts --json >/dev/null
python3 library_tools/take.py --timeline --limit 10 --json >/dev/null
python3 library_tools/take.py --cast "Moroccan medieval stealth RPG on mobile under 25 MB VRAM" --json >/dev/null
printf '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n' | python3 tools/kawakib_mcp.py | grep -q '"kawakib-mcp"'
echo "CLI & MCP checks passed."

if [[ "${1:-}" == "--godot" ]]; then
  echo "=== [5/5] Running Godot 4.8 headless compile & asset checks ==="
  if [[ ! -x "$GODOT" ]]; then
    echo "ERROR: Godot binary not found at $GODOT"
    exit 1
  fi
  "$GODOT" --headless --path . --quit-after 2 2>&1 | grep -iE "Parse Error|Compile Error|Failed to load script" && exit 1 || echo "Runtime GDScript compilation: OK"
  "$GODOT" --headless --path . -s tools/check_models.gd | tail -n 5
  "$GODOT" --headless --path . -s tools/check_sets.gd | tail -n 5
else
  echo "=== [5/5] Skipped Godot headless checks (pass --godot to run them) ==="
fi

echo "ALL CHECKS PASSED."
