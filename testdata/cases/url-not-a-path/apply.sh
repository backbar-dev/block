#!/usr/bin/env bash
# A page's front matter sets url to a script address.
mkdir -p content/guidelines/elsewhere
printf -- '---\ntitle: Elsewhere\nurl: "javascript:alert(1)"\n---\nText.\n' > content/guidelines/elsewhere/index.md
