#!/usr/bin/env bash
# A layout loads a script of its own that is not one of the theme's, from the site
# itself, which the vendoring check does not see.
printf '<script src="/js/extra.js"></script>\n' >> layouts/_partials/hb/footer.html
