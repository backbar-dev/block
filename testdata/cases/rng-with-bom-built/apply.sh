#!/usr/bin/env bash
set -e
# The same payload in another schema format, behind a byte-order mark
# and blank lines.
mkdir -p static/files
printf '\357\273\277\n\n  %s\n' '<html xmlns="http://www.w3.org/1999/xhtml"><body><script>document.title = "x"</script></body></html>' > static/files/grammar.rng
