#!/usr/bin/env bash
# Steps written with < and a capital letter, which Hugo still runs, put
# its text into the page as raw HTML, so the build stops, even when
# validation is skipped.
printf '\n{{< Steps >}}\n<img src=x onerror=alert(1)>\n{{< /Steps >}}\n' >> content/guidelines/parking/index.md
