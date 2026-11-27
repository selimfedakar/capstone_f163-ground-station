#!/usr/bin/env bash
# Render the diagrams and assemble the Capstone I package as PDF and DOCX.
set -euo pipefail
cd "$(dirname "$0")"

CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
OUT=dist
NAME="F163-SEN-Capstone1-Package"
mkdir -p "$OUT" diagrams/out

echo "Rendering diagrams..."
plantuml -tpng -Sdpi=160 -o ../out diagrams/src/D*.puml
plantuml -tsvg -o ../out diagrams/src/D*.puml

echo "Assembling..."
python3 tools/assemble.py "$OUT/$NAME.md"

pandoc "$OUT/$NAME.md" -o "$OUT/$NAME.html" \
  --standalone --embed-resources --toc --toc-depth=2 \
  --css tools/print.css --resource-path=. \
  --metadata title="Capstone I Engineering Package" \
  --metadata subtitle="F163 Autonomous RC Car Racing Platform, Software Engineering lane"

pandoc "$OUT/$NAME.md" -o "$OUT/$NAME.docx" \
  --toc --toc-depth=2 --resource-path=. \
  --metadata title="Capstone I Engineering Package" \
  --metadata subtitle="F163 Autonomous RC Car Racing Platform, Software Engineering lane"

if [ -x "$CHROME" ]; then
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="$PWD/$OUT/$NAME.pdf" "file://$PWD/$OUT/$NAME.html" 2>/dev/null
  echo "Wrote $OUT/$NAME.pdf"
else
  echo "Chrome not found; skipped PDF (set CHROME=...)"
fi
echo "Wrote $OUT/$NAME.docx and $OUT/$NAME.html"
