#!/usr/bin/env bash
# A public site for a club's members, with a signed_in section, builds and
# passes, and its labels use the member wording.
bash testdata/add-signed-in-section.sh
printf '\nreaders: members\n' >> site.yaml
python3 scripts/site.py access >/dev/null
