#!/usr/bin/env bash
set -e
# An ordinary uploaded SVG: shapes, a gradient, a local <use>, a title and
# an embedded PNG pass.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 20 20"><title>Diagram</title><defs><linearGradient id="g"><stop offset="0" stop-color="#000"/></linearGradient><circle id="c" r="2"/></defs><rect width="20" height="20" fill="url(#g)"/><use xlink:href="#c" x="5" y="5"/><image width="1" height="1" href="data:image/png;base64,iVBORw0KGgo="/><a href="/guidelines/"><text y="15">Map</text></a></svg>
EOF
