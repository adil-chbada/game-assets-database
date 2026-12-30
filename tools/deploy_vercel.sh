#!/bin/bash
# Stages and deploys Kawakib Browser Studio v2.0 (/) + REST API (/api/*) + Godot 4.8 Web World (/play/) to Vercel
# Usage: bash tools/deploy_vercel.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python3 tools/build_catalog_html.py

DIST="build/vercel_dist"
rm -rf "$DIST"
mkdir -p "$DIST/docs/qa_sheets" "$DIST/ui/thumbs" "$DIST/play" "$DIST/api/_data"

cp vercel.json "$DIST/"
cp docs/catalog.html docs/perf_dashboard.json docs/quality_scores.json "$DIST/docs/"
cp docs/qa_sheets/*.png "$DIST/docs/qa_sheets/" 2>/dev/null || true
cp ui/icon.svg "$DIST/ui/"
cp ui/thumbs/*.webp "$DIST/ui/thumbs/"

# Stage Vercel Serverless REST API + compact JSON indexes
cp api/*.js api/package.json "$DIST/api/"
cp model_library/tags.json model_library/lineage.json model_library/piece_tags.json model_library/visual_index.json "$DIST/api/_data/"
cp docs/quality_scores.json "$DIST/api/_data/"

if [ -f build/web/index.wasm ]; then
  cp build/web/index.* "$DIST/play/"
elif [ -f play/index.wasm ]; then
  cp play/index.* "$DIST/play/"
else
  echo "WARNING: No Godot Web build found in build/web/ — deploying Catalog + API only." >&2
fi

if [ -d .vercel ]; then
  cp -r .vercel "$DIST/.vercel"
fi

echo "Staged Vercel bundle size: $(du -sh "$DIST" | cut -f1)"
(cd "$DIST" && /home/adil/.bun/bin/bunx vercel --prod --yes)
