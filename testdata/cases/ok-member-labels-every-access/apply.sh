#!/usr/bin/env bash
# A public site with protected, signed_in and emergency sections, for members.
bash testdata/add-signed-in-section.sh
bash testdata/add-emergency-section.sh
printf '\nreaders: members\n' >> site.yaml
python3 scripts/site.py access >/dev/null
