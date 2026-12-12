#!/usr/bin/env bash
# A page's raw HTML puts an event attribute straight after a quoted value.
printf '%s\n' '<a href="x"onclick="alert(1)">x</a>' >> content/guidelines/parking/index.md
