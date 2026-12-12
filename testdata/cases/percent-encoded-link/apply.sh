#!/usr/bin/env bash
# An emergency page links to a protected page with a percent-encoded
# address. (Raw HTML is off, so the link is Markdown.)
bash testdata/add-emergency-section.sh
echo '[The contacts](/st%61ff/after-hours-contacts/)' >> content/handbook/fire-evacuation/index.md
grep -qF 'st%61ff' content/handbook/fire-evacuation/index.md
