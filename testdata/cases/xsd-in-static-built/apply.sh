#!/usr/bin/env bash
set -e
# A schema file, which the server serves as XML, carries a namespaced
# XHTML script. With validation skipped, the leak check reads it
# because it starts with <, whatever its extension.
mkdir -p static/files
printf '%s\n' '<html xmlns="http://www.w3.org/1999/xhtml"><body><script>document.title = "x"</script></body></html>' > static/files/schema.xsd
