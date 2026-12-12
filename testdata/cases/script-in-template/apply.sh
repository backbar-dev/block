#!/usr/bin/env bash
# A layout hides an inline script in a <template> inside <svg>, where a
# browser runs it.
printf '%s\n' '<svg><template><script>alert(1)</script></template></svg>' >> layouts/_partials/hb/footer.html
