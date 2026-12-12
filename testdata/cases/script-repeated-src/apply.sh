#!/usr/bin/env bash
# A layout's script names two src attributes; a browser loads the first.
printf '%s\n' '<script src="/other.js" src="/js/main.min.0123456789abcdef0123456789abcdef.js"></script>' >> layouts/_partials/hb/footer.html
