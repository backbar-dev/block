#!/usr/bin/env bash
# readers: staff, the default said aloud, leaves the committed data/site.json
# as it is: make check passes without make access, so no drift is reported.
printf '\nreaders: staff\n' >> site.yaml
