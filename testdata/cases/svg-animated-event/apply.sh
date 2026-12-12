#!/usr/bin/env bash
set -e
# An uploaded SVG animates an event attribute into being.
mkdir -p static/images
printf '%s\n' '<svg xmlns="http://www.w3.org/2000/svg"><rect width="1" height="1"><set attributeName="onclick" to="x()"/></rect></svg>' > static/images/diagram.svg
