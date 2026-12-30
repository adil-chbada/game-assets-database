#!/bin/bash
# Builds a signed Android arm64-v8a release APK for Kawakib into build/out/kawakib_<version>.apk
# Usage: bash tools/build_apk.sh [version]
set -euo pipefail
cd "$(dirname "$0")/.."

V="${1:-$(sed -n 's/^config\/version="\([^"]*\)"/\1/p' project.godot)}"
GODOT="${GODOT:-/home/adil/.local/bin/godot}"
TPL="${KW_ANDROID_TEMPLATE:-$HOME/.local/share/godot/export_templates/4.8.stable/android_release.apk}"
BT_DIR="$(ls -d "$HOME/Android/Sdk/build-tools/"* 2>/dev/null | sort -V | tail -n 1)"
if [ -n "$BT_DIR" ]; then
  export PATH="$BT_DIR:$PATH"
fi
unset JAVA_TOOL_OPTIONS

if [ ! -f "$TPL" ]; then
  echo "ERROR: Missing Android export template at $TPL" >&2
  exit 1
fi

CONTENT="$PWD/build/android_content"
OUT_APK="$PWD/build/out/kawakib_${V}.apk"
mkdir -p build/out
touch build/.gdignore

if [ "${REUSE_CONTENT:-0}" != "1" ] || [ ! -f "$CONTENT/planets/groups.json" ]; then
  echo "=== [1/4] Packing Android ETC2 assets into build/android_content ==="
  rm -rf "$CONTENT"
  mkdir -p "$CONTENT"
  "$GODOT" --headless --path . -s tools/pack_android.gd -- "$CONTENT" 1
else
  echo "=== [1/4] Reusing existing Android ETC2 content at $CONTENT ==="
fi

# Ensure signing keystore exists (uses env vars if set, otherwise local kawakib_release.keystore)
KS_DIR="$HOME/.local/share/godot/keystores"
mkdir -p "$KS_DIR"
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH="${GODOT_ANDROID_KEYSTORE_RELEASE_PATH:-$KS_DIR/kawakib_release.keystore}"
export GODOT_ANDROID_KEYSTORE_RELEASE_USER="${GODOT_ANDROID_KEYSTORE_RELEASE_USER:-kawakib}"
export GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="${GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD:-kawakib160}"
if [ ! -f "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" ]; then
  echo "=== Generating local release keystore at $GODOT_ANDROID_KEYSTORE_RELEASE_PATH ==="
  keytool -genkeypair -v -keystore "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH" \
    -alias "$GODOT_ANDROID_KEYSTORE_RELEASE_USER" \
    -keyalg RSA -keysize 2048 -validity 10000 \
    -storepass "$GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD" \
    -keypass "$GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD" \
    -dname "CN=Kawakib, OU=DevIt, O=DevIt, L=Casablanca, C=MA" >/dev/null 2>&1
fi

echo "=== [2/4] Staging lightweight phone project ==="
WORK="$(mktemp -d /tmp/kwphone.XXXX)"
trap 'rm -rf "$WORK"' EXIT
KW_ANDROID_TEMPLATE="$TPL" python3 -I tools/android/project.py "$PWD" "$WORK/p"

echo "=== [3/4] Importing staged project & exporting signed APK ==="
RC=0
(
  cd "$WORK/p"
  export KW_CONTENT="$CONTENT"
  "$GODOT" --headless --import > "$WORK/import.log" 2>&1 || true
  "$GODOT" --headless --export-release Android "$OUT_APK" > "$WORK/export.log" 2>&1
) || RC=$?
grep -hiE "error|unable|failed|warning" "$WORK/import.log" "$WORK/export.log" | head -n 30 || true

if [ "$RC" -ne 0 ] || [ ! -f "$OUT_APK" ]; then
  echo "ERROR: APK export failed (rc=$RC)! Tail of export.log:" >&2
  tail -n 60 "$WORK/export.log" >&2
  exit 1
fi

echo "=== [4/4] Verifying APK signature ==="
apksigner verify --print-certs "$OUT_APK"
ls -lh "$OUT_APK"
