#!/usr/bin/env bash
set -e
# An uploaded SVG animates a link's address.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg"><a><set attributeName="href" to="#x"/><text>x</text></a></svg>
EOF
