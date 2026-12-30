#!/bin/bash
# out/* -> library -> imported -> ready scenes -> kits and places -> figures -> check
cd /home/user/world; python3 -I /home/user/tools/build_library.py; python3 -I /home/user/tools/imports.py
timeout 100 godot --headless --path . --import 2>&1 | grep -E "ERROR|SCRIPT" | sort | uniq -c | head -8
timeout 90 godot --headless --path . -s tools/make_scenes.gd 2>&1 | grep -E "BAD|scenes:|SCRIPT|Parse" | head
python3 -I /home/user/tools/sets_index.py
for s in sizes measure_vram needs check_models; do timeout 90 godot --headless --path . -s tools/$s.gd 2>&1 | grep -E "BAD|checked|sizes|needs|SCRIPT|Parse" | head -40; done
