#!/usr/bin/env bash
# Build PDF and HTML manuscripts. Run from paper/ directory.
set -e
cd "$(dirname "$0")"

echo "→ Building PDF..."
pandoc manuscript.md -o manuscript.pdf \
  --citeproc \
  --bibliography=references.bib \
  --pdf-engine=xelatex \
  -V geometry:margin=1in \
  -V mainfont="Helvetica"

echo "→ Building HTML..."
pandoc manuscript.md -o manuscript.html \
  --citeproc \
  --bibliography=references.bib \
  --standalone \
  --toc --toc-depth=2 \
  --mathjax \
  --embed-resources

echo "Done. Outputs: manuscript.pdf, manuscript.html"
