#!/usr/bin/env bash
# An organisation's pack with a heading font of its own builds, and the
# site serves the font from its own address.
set -euo pipefail
bash testdata/add-organisation-pack.sh
bash testdata/add-organisation-font.sh

# The helper can live in the site's pinned Block checkout. Read the site's
# versions, pack and fonts even with a different working directory.
python3 -IB - <<'PY'
import os
import runpy
import shutil
import tempfile
from pathlib import Path

root = Path.cwd()
site = {"brand": {"module": "example.org/site-brand", "name": "acme"}}
with tempfile.TemporaryDirectory() as tmp:
    tool = Path(tmp) / "scripts/block_brand.py"
    tool.parent.mkdir()
    shutil.copyfile(root / "scripts/block_brand.py", tool)
    os.chdir(tmp)
    check = runpy.run_path(str(tool))["check_brand_repo"]
    assert not check(site, root)
    assert any("go.mod does not require example.org/site-brand" in problem
               for problem in check(site, Path(tmp)))
    assert not check({}, root)
    font = root / "_vendor/example.org/site-brand/brands/acme/fonts/test-sans.woff2"
    saved = font.rename(font.with_suffix(".saved"))
    try:
        assert any("fonts/test-sans.woff2" in problem for problem in check(site, root))
    finally:
        saved.rename(font)
    assert not check(site, root)
    os.chdir(root)
PY
