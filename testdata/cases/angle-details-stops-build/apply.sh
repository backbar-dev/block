#!/usr/bin/env bash
# Details written with <, whose text Hugo would put into the page as raw
# HTML, stops the build, even when validation is skipped.
printf '\n{{< details title="More" >}}\n<img src=x onerror=alert(1)>\n{{< /details >}}\n' >> content/guidelines/parking/index.md
