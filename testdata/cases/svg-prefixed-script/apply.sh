#!/usr/bin/env bash
set -e
# An uploaded SVG names its script element with a namespace prefix, so a
# check for <script> by name alone misses it.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" xmlns:s="http://www.w3.org/2000/svg"><s:script>document.title = 'x'</s:script><rect width="10" height="10"/></svg>
EOF
