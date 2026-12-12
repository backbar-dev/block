#!/usr/bin/env bash
set -e
# The kinds of file an author adds pass: an image and a PDF beside a
# page, and a data file and a font in static/.
cp static/images/logo.svg content/guidelines/parking/map.svg 2>/dev/null || printf '%s\n' '<svg xmlns="http://www.w3.org/2000/svg"/>' > content/guidelines/parking/map.svg
printf '%%PDF-1.4\n%%%%EOF\n' > content/guidelines/parking/leaflet.pdf
mkdir -p static/data static/fonts
printf '{"a": 1}\n' > static/data/list.json
printf 'wOF2' > static/fonts/extra.woff2
