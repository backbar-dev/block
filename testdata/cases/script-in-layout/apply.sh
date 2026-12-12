#!/usr/bin/env bash
# A layout carries an inline script, which no page check reads.
printf '<script>document.title = "x"</script>\n' >> layouts/_partials/hb/footer.html
