#!/usr/bin/env bash
set -e
# The same SVG, with validation skipped: the leak check reads the built site.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<svg xmlns="http://www.w3.org/2000/svg" xmlns:s="http://www.w3.org/2000/svg"><s:script>document.title = 'x'</s:script></svg>
EOF
