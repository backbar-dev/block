#!/usr/bin/env bash
set -e
# A file with an extension that the server serves as XHTML, which a
# browser runs script in. validate refuses the extension.
mkdir -p static/files
printf '%s\n' '<html xmlns="http://www.w3.org/1999/xhtml"><body><script>document.title = "x"</script></body></html>' > static/files/notes.xhtm
