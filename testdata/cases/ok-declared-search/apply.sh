#!/usr/bin/env bash
set -euo pipefail
# The build uses the presence of the app declaration to choose paths.
# The index has a narrower readership than the page scripts on this site.
bash testdata/add-emergency-section.sh protected
touch backbar.yaml
