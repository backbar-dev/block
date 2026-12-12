#!/usr/bin/env bash
# A layout carries an embedded page whose srcdoc holds script.
printf '%s\n' '<iframe srcdoc="&lt;script&gt;alert(1)&lt;/script&gt;"></iframe>' >> layouts/_partials/hb/footer.html
