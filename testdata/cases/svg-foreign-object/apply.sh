#!/usr/bin/env bash
set -e
# An uploaded SVG embeds an HTML document fragment.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg"><foreignObject width="10" height="10"><div xmlns="http://www.w3.org/1999/xhtml">x</div></foreignObject></svg>
EOF
