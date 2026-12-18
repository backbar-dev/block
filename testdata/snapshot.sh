#!/usr/bin/env bash
# Snapshot the working tree once. Each case needs a clean clone so init.sh
# can remove the template files. Keep the original history for Hugo's dates.
set -euo pipefail
# Source this file so no case can inherit the original Git index or worktree
# from a calling hook. Only change directory inside the subshell.
local_vars=$(git rev-parse --local-env-vars)
while read -r name; do unset "$name"; done <<<"$local_vars"
(
  copy=$1
  git clone -q -- . "$copy"
  git diff --src-prefix=a/ --dst-prefix=b/ --binary --no-ext-diff --no-textconv --no-renames --no-color HEAD -- \
    | git -C "$copy" apply --index --allow-empty --whitespace=nowarn
  git ls-files -z --others --exclude-standard \
    | tar -cf - --null -T - | tar -C "$copy" -xf -
  cd "$copy"
  git add -A
  tree=$(git write-tree)
  head_tree=$(git rev-parse 'HEAD^{tree}')
  if [[ "$tree" != "$head_tree" ]]; then
    fixture=$(git -c user.name=Fixture -c user.email=fixture@example.invalid \
      -c commit.gpgSign=false commit-tree "$tree" -p HEAD -m 'Local template fixture')
    git update-ref HEAD "$fixture"
  fi
)
