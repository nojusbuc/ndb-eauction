#!/bin/sh
# Builds slides.pdf from slides.html with headless Chrome (one slide per 1280x720 page).
cd "$(dirname "$0")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PWD/slides.pdf" "file://$PWD/slides.html"
