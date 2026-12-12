#!/usr/bin/env bash
# A layout puts markup in a <style> inside <svg>, where a browser parses it.
printf '%s\n' '<svg><style><img src=x onerror=alert(1)></style></svg>' >> layouts/_partials/hb/footer.html
