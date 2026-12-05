#!/bin/bash
# Build proposal.docx: build with current pages.json, render to PDF, re-read page numbers; repeat until stable (max 3).
# Needs Node.js (npm package "docx"), Python 3, LibreOffice and pdftotext (poppler).
set -e
cd "$(dirname "$0")"
SOFFICE=${SOFFICE:-soffice}   # LibreOffice; override with SOFFICE=/path/to/soffice
rm -f pages.json
for i in 1 2 3; do
  node build.js raw.docx pages.json 2>&1 | grep -v "^wrote" || true
  python3 post.py raw.docx doc.docx >/dev/null
  rm -rf rend && mkdir rend && cp doc.docx rend/
  (cd rend && timeout 300 $SOFFICE --headless --convert-to pdf doc.docx >/dev/null 2>&1)
  cp pages.json pages_prev.json 2>/dev/null || echo '{}' > pages_prev.json
  python3 pages.py rend/doc.pdf raw.entries.json pages.json
  if cmp -s pages.json pages_prev.json; then echo "stable after pass $i"; break; fi
done
pdfinfo rend/doc.pdf | grep Pages
cp doc.docx proposal.docx && echo "-> proposal.docx"
