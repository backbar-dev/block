#!/usr/bin/env bash
# A theme shortcode that can carry a script address stops the build, even
# when validation is skipped.
printf '\n{{< pdf "javascript:alert(1)" >}}\n' >> content/guidelines/parking/index.md
