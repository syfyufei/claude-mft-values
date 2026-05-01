#!/usr/bin/env bash
# Build PDF and HTML for every paper version. Run from paper/ directory.
set -e
cd "$(dirname "$0")"

build_one() {
  local stem="$1"        # e.g. manuscript
  local title="$2"       # human-readable title for HTML
  local extra=("${@:3}") # additional pandoc flags

  echo "→ Building ${stem}.pdf"
  pandoc "${stem}.md" -o "${stem}.pdf" \
    --citeproc \
    --bibliography=references.bib \
    --pdf-engine=xelatex \
    -V geometry:margin=1in \
    -V mainfont="Helvetica" \
    -M title="${title}" \
    "${extra[@]}"

  echo "→ Building ${stem}.html"
  pandoc "${stem}.md" -o "${stem}.html" \
    --citeproc \
    --bibliography=references.bib \
    --standalone \
    --toc --toc-depth=2 \
    --mathjax \
    --embed-resources \
    -M title="${title}" \
    "${extra[@]}"
}

build_one manuscript               "Claude's Moral Fingerprint: An MFT Mapping"
build_one methods_results_draft    "Methods and Results (working draft)"
build_one introduction_discussion  "Introduction and Discussion (working draft)"

echo "Done. Outputs:"
ls -1 manuscript.pdf manuscript.html \
      methods_results_draft.pdf methods_results_draft.html \
      introduction_discussion.pdf introduction_discussion.html
