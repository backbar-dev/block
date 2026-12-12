#!/usr/bin/env bash
# check-v1-output.sh: a site on a version 1 pack is built exactly as before.
#
# Version 2 brand packs are an option. A site whose pack is version 1, such
# as neutral, example or an organisation's own pack, must produce the same
# HTML and CSS, byte for byte, as the template did before Block learnt to
# read version 2 (commit 0530bdf). testdata/v1/<pack>.sha256 holds that
# output's checksums. The fonts under /brands/fonts/ are left out: they are
# copied from the Label module, whose fonts.css gains faces with each release
# that no version 1 page downloads.
#
# The same checksums also hold the access labels to their staff wording: a
# site that leaves readers out of site.yaml, or says readers: staff, must
# build exactly as before readers: members existed (neutral-staff below).
#
#   testdata/check-v1-output.sh              check neutral and example
#   UPDATE=1 testdata/check-v1-output.sh     rewrite the checksums (only
#                                            from the commit named above)
# scripts/init.sh deletes testdata/, because this tests the template.
set -euo pipefail

cd "$(dirname "$0")/.."
here="$(pwd)"
work="$(mktemp -d "${TMPDIR:-/tmp}/site-v1.XXXXXX")"
trap 'rm -rf -- "$work"' EXIT
HUGO="${HUGO:-hugo}"

failed=0
for variant in neutral example neutral-staff; do
  pack="${variant%%-*}"
  copy="$work/$variant"
  # Hugo uses Git dates for lastmod. Give only the disposable clone the
  # original fixture date, so a new root commit cannot change the expected HTML.
  git clone -q "$here" "$copy"
  (
    cd "$copy"
    fixture_commit() {
      GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git \
        -c user.name=Fixture -c user.email=fixture@example.invalid \
        -c commit.gpgSign=false commit-tree "$2" "${@:3}" -m 'Local page date fixture'
    }
    # The staff index predates the other pages by one day.
    git read-tree --empty
    git add -f content/staff/_index.md
    first=$(fixture_commit 2026-12-04T21:41:44+11:00 "$(git write-tree)")
    git read-tree HEAD
    fixture=$(fixture_commit 2026-12-05T20:30:27+11:00 'HEAD^{tree}' -p "$first")
    git checkout -q --detach "$fixture"
  )
  # shellcheck disable=SC2016 # the inner shell expands $1 and $2
  (cd "$here" && git ls-files -z --modified --others --exclude-standard) \
    | (cd "$here" && xargs -0 -I{} sh -c 'mkdir -p "$1/$(dirname "$2")" && cp "$2" "$1/$2"' _ "$copy" {}) || true
  (cd "$here" && git ls-files -z --deleted) | (cd "$copy" && xargs -0 rm -f --) || true
  if [[ "$variant" == *-staff ]]; then printf '\nreaders: staff\n' >> "$copy/site.yaml"; fi
  (cd "$copy" && perl -0pi -e 's{(\nbrand:\n  name: )\S+}{$1'"$pack"'}' site.yaml \
    && python3 scripts/site.py access >/dev/null \
    && "$HUGO" --quiet --environment production --destination "$work/$variant.out" >/dev/null)
  (cd "$work/$variant.out" && find . -type f \( -name '*.html' -o -name '*.css' \) -not -path './brands/fonts/*' \
    | LC_ALL=C sort | while IFS= read -r f; do shasum -a 256 "$f"; done) > "$work/$variant.sha256"
  if [[ -n "${UPDATE:-}" ]]; then
    [[ "$variant" == "$pack" ]] || continue
    cp "$work/$pack.sha256" "testdata/v1/$pack.sha256"
    echo "wrote testdata/v1/$pack.sha256"
  elif ! diff -u "testdata/v1/$pack.sha256" "$work/$variant.sha256" > "$work/$variant.diff"; then
    echo "FAIL the site ($variant) is built differently from before:"
    sed 's/^/    /' "$work/$variant.diff" | head -40
    failed=1
  else
    echo "ok   the site ($variant) is built exactly as before"
  fi
done
exit $failed
