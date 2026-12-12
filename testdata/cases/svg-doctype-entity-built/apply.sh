#!/usr/bin/env bash
set -e
# The same SVG, with validation skipped.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<?xml version="1.0"?>
<!DOCTYPE svg [ <!ENTITY e "<rect width='1' height='1'/>"> ]>
<svg xmlns="http://www.w3.org/2000/svg">&e;</svg>
EOF
