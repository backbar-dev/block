#!/usr/bin/env bash
# Use fixtures so the test does not depend on the runner's tools.
set -eu
cat >fake-hugo <<'SCRIPT'
#!/bin/sh
echo "hugo v$(cat .hugo-version)+extended linux/amd64"
SCRIPT
cat >fake-python <<'SCRIPT'
#!/bin/sh
case "$2" in
  *yaml*) sed 's/PyYAML==//' requirements.txt ;;
  *) grep '^python =' mise.toml | cut -d '"' -f2 ;;
esac
SCRIPT
chmod +x fake-hugo fake-python
