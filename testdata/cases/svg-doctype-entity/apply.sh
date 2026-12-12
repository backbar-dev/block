#!/usr/bin/env bash
set -e
# An uploaded SVG defines an entity in its DOCTYPE that expands to markup.
mkdir -p static/images
cat > static/images/diagram.svg <<'EOF'
<?xml version="1.0"?>
<!DOCTYPE svg [ <!ENTITY e "<rect width='1' height='1'/>"> ]>
<svg xmlns="http://www.w3.org/2000/svg">&e;</svg>
EOF
