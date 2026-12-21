# Browser tests

These drive a built site in Chrome through Playwright, against
`server.py`, a stand-in for Caddy and the gateway that adds `X-Reader` to
`/staff/` pages and can answer them with a redirect to sign-in. CI does not
run them; run them by hand after changing `handbook.js` or the service
worker.

    hugo --quiet -b http://127.0.0.1:8799/ -d /tmp/hb-site
    python3 testdata/browser/server.py /tmp/hb-site 8799 &
    python3 testdata/browser/test.py http://127.0.0.1:8799
    python3 testdata/browser/test_signout.py http://127.0.0.1:8799 /staff/after-hours-contacts/
    python3 testdata/browser/test_signout_redirect.py http://127.0.0.1:8799

`test_signout_redirect.py` checks that the worker never shows a copy saved
before the gateway's sign-out mark, online or offline, and still shows one
saved after it. It uses the server's `offline`, `noscript` and `skew`
switches, described at the top of `server.py`, and exits 1 if a check fails.

Build with the Hugo version in `.hugo-version`. In a git worktree, Docker
cannot see the repository's Git data, so turn Git info off:

    docker run --rm -u "$(id -u):$(id -g)" -e HUGO_CACHEDIR=/tmp/hugo -e HUGO_ENABLEGITINFO=false \
      -v "$PWD:/src:ro" -v /tmp/hb-site:/out -w /src ghcr.io/gohugoio/hugo:v<version> \
      build --quiet --noBuildLock -b http://127.0.0.1:8799/ -d /out

They need Python with `playwright` and a local Chrome.

## Keyboard navigation on a new site

From a clean template commit, use a new directory. The fixture runs the
site initializer and adds the example Guidelines section. The browser
reads only the built files and needs Playwright with Chromium installed.

    bash testdata/browser/menu-site.sh /tmp/new-menu-site
    python3 testdata/browser/test_menu.py /tmp/new-menu-site/public

At 320 and 900 pixels, open Menu with Enter and tab to Guidelines.
At 901 and 1280 pixels, reach Guidelines in the sidebar. Enter must open
the section with scripting disabled, with the Handbook script missing,
and with the script loaded normally or after focus reaches the link.
If focus has already left the menu, startup must leave the drawer closed.

New sites enable `nativeMenu = true` in the `[params]` table of
`hugo.toml`. To adopt the same behaviour on an existing site with the
updated template, set that key and rebuild. Leaving it unset preserves
the original version 1 output.

For the same starter with a site declaration, check the first direct visit
to a Guidelines article. The test stops its local server before reopening
the article and checks that Updates has no worker.

    bash testdata/browser/menu-site.sh /tmp/folder-site declared
    python3 testdata/browser/test_folder_offline.py /tmp/folder-site/public

`test_folder_signout.py` checks that sign-out removes a folder's saved gated
pages even from a page no worker controls, that a failed delete leaves the
sign-out unremembered so the next load tries again, and that a folder that
becomes public leaves no copy in the gated store. It needs two builds of one
declared site (one with a `backbar.yaml`), the second with the staff section
set to `access: public`, both made with `-b http://127.0.0.1:8798/`:

    python3 testdata/browser/test_folder_signout.py /tmp/gated/public /tmp/public/public
