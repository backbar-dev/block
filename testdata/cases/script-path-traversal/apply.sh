#!/usr/bin/env bash
# A layout loads another file through a path that starts like the theme's.
printf '%s\n' '<script src="/js/main.min.0123456789abcdef0123456789abcdef/../../other.js"></script>' >> layouts/_partials/hb/footer.html
