#!/usr/bin/env bash
set -e
# An SVG beside a page carries an event attribute.
cat > content/guidelines/parking/map.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" onload="document.title = 'x'"><rect width="10" height="10"/></svg>
EOF
