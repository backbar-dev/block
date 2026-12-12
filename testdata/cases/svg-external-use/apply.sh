#!/usr/bin/env bash
set -e
# An uploaded SVG pulls in another file through <use>.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><use xlink:href="https://example.org/x.svg#a"/></svg>
EOF
