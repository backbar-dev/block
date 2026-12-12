#!/usr/bin/env bash
set -e
# An uploaded SVG embeds another SVG as a data: image. Only raster data:
# images (PNG, JPEG, GIF, WebP) are allowed, because an SVG can run script.
mkdir -p static/images
printf '%s\n' '<svg xmlns="http://www.w3.org/2000/svg"><image width="1" height="1" href="data:image/svg+xml;base64,PHN2Zy8+"/></svg>' > static/images/diagram.svg
