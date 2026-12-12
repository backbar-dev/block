# Wording for the owner's approval

The template's own visible wording, with the date the owner approved it.
`scripts/init.sh` removes this file from a new site.

## Access labels for members (approved by the owner on 2026-12-07)

A site whose `site.yaml` says `readers: members`, such as a club or a
community group, shows these labels beside each section in place of the
staff wording. A site that leaves `readers` out keeps the staff wording,
which the owner approved on 2026-12-04 (apart from signed_in's, which is
proposed), and is built exactly as before.

| Access | Member wording, approved 2026-12-07 |
|---|---|
| public | Open to everyone (the same as the staff wording) |
| protected | Members sign in |
| signed_in | Members sign in each time |
| emergency | Members, or an access card |

The labels follow the staff labels, with "members" in place of "staff", and
name no organisation, so they suit a club and a community group alike. The
signed_in label says "each time" where the staff label says "on every
computer": a member signs in even where the organisation's network would
open a protected section. Each label sits on one line beside the section's
name in the section menu, which is 270 px wide at desktop width. Every label
was measured to fit there at 1440 and 390 px on the neutral pack and on
Sailcloth.
