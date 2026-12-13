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
  scripts/init.sh --slug menu-test --host menu --title "Menu test" \
    --domain example.org --owner example-org --repo menu-test \
    --codeowner example-owner --access public --cms no --yes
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
