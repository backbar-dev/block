#!/usr/bin/env bash
set -euo pipefail
printf "staged\n" >"staged file"
git add "staged file"
printf "first\n" >>site.yaml
git add site.yaml
printf "last\n" >>site.yaml
git rm -q -- STRINGS.md
printf '\000\001' >"new file"
printf 'ignored\n' >doctor.json
printf 'binary\000\n' >"staged binary"
git add "staged binary"
printf 'tail\n' >>"staged binary"
ln -s "staged file" "new link"
