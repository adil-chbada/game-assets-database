#!/bin/bash
# Stages and deploys Kawakib Studio v4 (/), 7 REST APIs (/api/*), Medina Shadows (/medina-shadows/), and Godot 4.8 Web World (/play/)
# Usage: bash tools/deploy_vercel.sh
set -euo pipefail
cd "$(dirname "$0")/.."

python3 tools/build_materials_sounds.py
python3 tools/build_catalog_html.py

DIST="build/vercel_dist"
rm -rf "$DIST"
mkdir -p "$DIST/web/data" "$DIST/web/medina-shadows" "$DIST/docs/qa_sheets" "$DIST/ui/thumbs" "$DIST/play" "$DIST/api/_data"

cp vercel.json "$DIST/"
cp web/index.html web/styles.css web/app.js "$DIST/web/"
cp web/medina-shadows/index.html "$DIST/web/medina-shadows/"
cp web/data/catalog_compact.json "$DIST/web/data/"
cp kawakib.config.json "$DIST/web/data/"
cp model_library/lineage.json model_library/timeline.json model_library/visual_index.json model_library/materials_index.json model_library/sounds_index.json "$DIST/web/data/"
cp docs/perf_dashboard.json docs/quality_scores.json "$DIST/web/data/"

cp docs/catalog.html docs/perf_dashboard.json docs/quality_scores.json "$DIST/docs/"
cp docs/qa_sheets/*.png "$DIST/docs/qa_sheets/" 2>/dev/null || true
cp ui/icon.svg "$DIST/ui/"
cp ui/thumbs/*.webp "$DIST/ui/thumbs/"

# Stage Vercel Serverless REST API (7 endpoints + OpenAPI 3.1)
cp api/*.js api/package.json "$DIST/api/"
cp kawakib.config.json model_library/cast_rules.json model_library/tags.json model_library/lineage.json model_library/piece_tags.json model_library/visual_index.json model_library/materials_index.json model_library/sounds_index.json "$DIST/api/_data/"
cp docs/quality_scores.json "$DIST/api/_data/"

if [ -f build/web/index.wasm ]; then
  cp build/web/index.* "$DIST/play/"
elif [ -f play/index.wasm ]; then
  cp play/index.* "$DIST/play/"
fi

if [ -d .vercel ]; then
  cp -r .vercel "$DIST/.vercel"
fi

echo "Staged Vercel bundle size: $(du -sh "$DIST" | cut -f1)"
(cd "$DIST" && /home/adil/.bun/bin/bunx vercel --prod --yes)
