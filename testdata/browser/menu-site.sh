#!/usr/bin/env bash
# Generate a fresh site and give it the template's public Guidelines section.
set -eu
cd "$(dirname "$0")/../.."
site=${1:?Supply a new directory for the test site}
test ! -e "$site"
git clone -q -- . "$site"
(
  cd "$site"
  export CHECK_DIR="$PWD/.check-output"
  # Exercise the supported offline setup path. Never look up the fictional
  # owner or approver on GitHub, even if the developer has gh installed.
  mkdir .fixture-bin
  printf '%s\n' '#!/bin/sh' 'exit 1' > .fixture-bin/gh
  chmod +x .fixture-bin/gh
  PATH="$PWD/.fixture-bin:$PATH" scripts/init.sh --slug menu-test --host menu --title "Menu test" \
    --domain example.org --owner example-org --repo menu-test \
    --codeowner example-owner --access public --cms no --yes
  rm .fixture-bin/gh
  rmdir .fixture-bin
  git restore --source=HEAD --staged --worktree content/guidelines
  python3 - <<'PY'
from pathlib import Path
site = Path("site.yaml")
site.write_text(site.read_text().replace("sections: []", """sections:
  - path: guidelines
    access: public
    reason: Public guidance for visitors."""))
PY
  make access check build
)
