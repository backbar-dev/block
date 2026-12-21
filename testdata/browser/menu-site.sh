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
  python3 - "${2:-legacy}" <<'PY'
import sys
from pathlib import Path
site = Path("site.yaml")
sections = """sections:
  - path: guidelines
    access: public
    reason: Public guidance for visitors."""
if sys.argv[1] == "declared":
    import yaml
    parking = Path("content/guidelines/parking")
    marker = Path("themes/hextra/static/android-chrome-192x192.png")
    (parking / "sample-marker.png").write_bytes(marker.read_bytes())
    with (parking / "index.md").open("a") as article:
        article.write("\n![A sample marker for the fictional car park.](sample-marker.png)\n")
    sections += """
  - path: updates
    access: public
    reason: Public updates for visitors.
    offline: false"""
    updates = Path("content/updates")
    updates.mkdir()
    (updates / "_index.md").write_text("---\ntitle: Updates\n---\n")
    paths = (
        "/ /guidelines /guidelines/** /updates /updates/** /brands/** /css/** /images/** "
        "/js/** /search/** /android-chrome-192x192.png /android-chrome-512x512.png "
        "/apple-touch-icon.png /favicon-16x16.png /favicon-32x32.png /favicon.ico "
        "/favicon.svg /robots.txt /site.webmanifest /sitemap.xml"
    )
    Path("backbar.yaml").write_text(yaml.safe_dump({
        "backbar": 1, "name": "menu-test", "title": "Menu test",
        "site": {"health": {"path": "/"}}, "data": {"class": "none"},
        "routes": [{"path": path, "methods": ["GET"], "who": "public"} for path in paths.split()],
    }, sort_keys=False))
site.write_text(site.read_text().replace("sections: []", sections))
PY
  make access check build
)
