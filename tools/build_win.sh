#!/bin/bash
# Builds the standalone Windows x86_64 release (.exe + .pck + originals.pck + model_library + zip)
# Usage: bash tools/build_win.sh [version]
set -euo pipefail
cd "$(dirname "$0")/.."

V="${1:-$(sed -n 's/^config\/version="\([^"]*\)"/\1/p' project.godot)}"
LITE=0
if [ "${2:-}" = "--lite" ] || [ "${1:-}" = "--lite" ]; then LITE=1; fi
GODOT="${GODOT:-/home/adil/.local/bin/godot}"
TPL="$HOME/.local/share/godot/export_templates/4.8.stable/windows_release_x86_64.exe"

if [ ! -f "$TPL" ]; then
  echo "ERROR: Missing Windows export template at $TPL" >&2
  exit 1
fi

rm -rf build/win
mkdir -p build/win/Kawakib build/out
touch build/.gdignore

echo "=== [1/4] Exporting Kawakib v$V Windows x86_64 (.exe + .pck) ==="
"$GODOT" --headless --path . --export-release "Windows Desktop" "$PWD/build/win/Kawakib/Kawakib.exe"

echo "=== [2/4] Packing untouched originals into originals.pck ==="
"$GODOT" --headless --path . -s tools/pack_originals.gd -- "$PWD/build/win/Kawakib/originals.pck"

if [ "$LITE" -eq 0 ]; then
  echo "=== [3/4] Copying model_library (for offline in-app Exporter, excluding original/) ==="
  mkdir -p build/win/Kawakib/model_library
  (cd model_library && tar cf - --exclude=original .) | tar xf - -C build/win/Kawakib/model_library
  ZIP_SUFFIX=""
else
  echo "=== [3/4] Lite mode: skipping duplicate model_library (uses On-Demand Cloud Exporter) ==="
  ZIP_SUFFIX="_lite"
fi

echo "=== [4/4] Archiving portable ZIP: build/out/kawakib_${V}_windows${ZIP_SUFFIX}.zip ==="
rm -f "build/out/kawakib_${V}_windows${ZIP_SUFFIX}.zip"
python3 - "$V" "$ZIP_SUFFIX" <<'PY'
import os, sys, zipfile
v, suf = sys.argv[1], sys.argv[2]
src = "build/win"
out = f"build/out/kawakib_{v}_windows{suf}.zip"
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as zf:
    for root, _, files in os.walk(src):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, src)
            zf.write(full, rel)
print(f"Created {out} ({os.path.getsize(out)/1048576:.1f} MB)")
PY

echo "=== Done! ==="
ls -lh build/win/Kawakib/Kawakib.exe build/win/Kawakib/Kawakib.pck build/win/Kawakib/originals.pck "build/out/kawakib_${V}_windows${ZIP_SUFFIX}.zip"
