#!/usr/bin/env bash
# A static HTML file carries a CDATA section, which a browser ends at the
# first > and Python's parser at ]]>, so the markup after it is live in a
# browser. (Go's templates rewrite CDATA in a layout, so it is a static
# file; validate refuses .html in static/, so validation is skipped.)
printf '%s\n' '<!doctype html><p>x</p><![CDATA[ ><b>y</b> ]]>' > static/note.html
