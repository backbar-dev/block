#!/usr/bin/env bash
set -e
# An uploaded XML file asks for a style sheet, which can be XSLT.
mkdir -p static/data
cat > static/data/list.xml <<'EOF'
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="list.xsl"?>
<list/>
EOF
