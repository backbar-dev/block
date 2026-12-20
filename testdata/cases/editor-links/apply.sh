#!/usr/bin/env bash
set -euo pipefail
mkdir -p content/guidelines/harbour/tidepool
printf '%s\n' '---' 'title: Harbour' '---' >content/guidelines/harbour/_index.md
printf '%s\n' '---' 'title: Tidepool' '---' >content/guidelines/harbour/tidepool/index.md
printf '%s\n' '---' 'title: Map' '---' >content/guidelines/map.md
# Collection and named file identifiers need not match the published URL.
sed -e 's/^  - name: guidelines$/  - name: guides/' \
  -e 's/^      - name: guidelines-home$/      - name: introduction/' static/admin/config.yml >config.yml
mv config.yml static/admin/config.yml
