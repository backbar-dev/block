#!/usr/bin/env bash
# A layout animates an SVG link's address to a javascript: address.
printf '%s\n' '<svg><a><set attributeName="href" to="javascript:alert(1)"/><text>x</text></a></svg>' >> layouts/_partials/hb/footer.html
