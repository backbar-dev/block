#!/usr/bin/env bash
# An emergency page links to a protected page with backslashes, which
# browsers read as slashes. Raw HTML is off and Markdown percent-encodes a
# backslash, so the link comes from a shortcode of the site's own.
bash testdata/add-emergency-section.sh
mkdir -p layouts/_shortcodes
printf '%s\n' '<a href="\staff\after-hours-contacts\">The contacts</a>' > layouts/_shortcodes/contacts-link.html
printf '\n{{< contacts-link >}}\n' >> content/handbook/fire-evacuation/index.md
grep -qF 'contacts-link' content/handbook/fire-evacuation/index.md
