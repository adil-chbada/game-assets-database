#!/bin/bash
# Unified Kawakib Release Pipeline (#8): verifies all models, rebuilds web-packs, Windows Lite exe, Android APK, and deploys Vercel
# Usage: bash tools/release.sh [version]
set -euo pipefail
cd "$(dirname "$0")/.."

V="${1:-$(python3 -c "import json; print(json.load(open('kawakib.config.json'))['version'])")}"
GODOT="${GODOT:-/home/adil/.local/bin/godot}"

echo "=== [1/5] Running full QA verification (v$V) ==="
bash tools/verify_all.sh --godot

echo "=== [2/5] Rebuilding Godot 4.8 WebAssembly core + ZSTD web-packs ==="
rm -rf build/web && mkdir -p build/web && touch build/.gdignore
"$GODOT" --headless --path . --export-release Web "$PWD/build/web/index.html" >/dev/null
"$GODOT" --headless --path . -s tools/pack_planets.gd -- "$PWD/build/web" 24 | tail -n 10

echo "=== [3/5] Syncing web-packs branch to GitHub ==="
TMP_WP="$(mktemp -d /tmp/kw_wp.XXXX)"
cp build/web/planets.json build/web/p*.bin "$TMP_WP/"
(
  cd "$TMP_WP"
  git init -b web-packs >/dev/null
  git config user.name "adil chbada"
  git config user.email "nanoadil@gmail.com"
  git add -A
  git commit -m "Publish Kawakib v$V ZSTD Web planet packs" >/dev/null
  git remote add origin git@github.com:adil-chbada/game-assets-database.git
  git push -u origin web-packs --force
)
rm -rf "$TMP_WP"

echo "=== [4/5] Building Windows Lite (.exe) & Android (.apk) ==="
bash tools/build_win.sh "$V" --lite
bash tools/build_apk.sh "$V"

echo "=== [5/5] Deploying Studio v4 + REST API + /play/ + Medina Shadows to Vercel ==="
bash tools/deploy_vercel.sh
echo "=== Release v$V complete! ==="
ls -lh "build/out/kawakib_${V}_windows_lite.zip" "build/out/kawakib_${V}.apk"
