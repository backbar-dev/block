# Putting the site on the server

## Before you start

You can preview a site on your computer with `make serve` and check it
with `make check` while you arrange hosting.

For an existing site that anyone can read, see
[Moving a public site to a static host](#moving-a-public-site-to-a-static-host).

Ask the server owner whether the server builds Block sites on push.
If you want to edit pages in the browser, ask whether the server also
provides the content editor service. A fresh Theatre checkout includes
neither `apps/orchestrator` (the site builder) nor `apps/cms-auth`
(the editor broker).

If the server has no editor service, choose “no” when setup asks about
browser editing. You can still edit pages in the repository. If the site
builder is missing, stop before the server steps and agree on a hosting
plan with the server owner. `make snippet` only prints configuration.
It leaves the server unchanged.

## The author

1. Create the repository from this template in the organisation that
   holds the server's sites, so that the server's shared token can read it, and run
   `scripts/init.sh` as the README describes.
2. Decide each section's access with your assistant, following AGENTS.md,
   and write the pages.
3. Run `make check`, commit, and push. CI must pass on `main`.
4. Run `make snippet` and send the output to the server owner, together with
   the names of the people who should read the pages that need sign-in and
   the people who should edit the site. For emergency sections, also say
   where each card will be kept.

### Checking a published change

Once the server builds the site on push, check each published change
in a new private browser window. Open the page online at the full address
your readers use, including any path before the section name. For
example, a handbook under `/handbook/` might serve the
[parking page](CONTENT.md#a-page) at
`https://example.org/handbook/guidelines/parking/`. Sign in if required
and look for the exact sentence you changed.

If you still see the previous wording, check the site's last build at
`https://hooks.<domain>/status` or ask the server owner to check it.
Look for `success` and a commit that includes your change. An earlier
build can still show success while your change is waiting.

## The server owner

`make snippet` prints each value and command below for this site. In the
server repo:

1. Check that the site builder is enabled. If it is installed but switched
   off, follow its `apps/orchestrator/README.md` to enable it. The site
   block imports the `error_pages` snippet that `orchestrator.caddy`
   defines, and Caddy will not start without it.
2. Add the site's entry to `apps/orchestrator/sites.yaml`. If the site's
   repository is private, the server's `SITES_GIT_TOKEN` must be able to
   read it; if it is public, leave the entry's `auth:` block out.
3. Run the webhook command from the snippet. It generates the site's webhook
   secret, stores it encrypted with `scripts/set-app-secret.sh` and
   registers the webhook on the site's repository, without showing the
   secret.
4. Add the site block to the end of `apps/orchestrator/orchestrator.caddy`.
5. If the site uses the content editor, add the repository to the cms-auth
   broker's `ALLOWED_REPOS` and `REPO_ROLES`, its address to
   `ALLOWED_ORIGINS`, and the site's role to the `scaffold-roles` marker in
   `apps/cms-auth/cms-auth.caddy`. Install the cms-auth GitHub App on the
   repository.
6. Re-render the routes with `bash scaffold/docker/render-caddy-routes.sh`,
   run `bash scaffold/scripts/server/check-caddy-adapt.sh` to confirm that
   Caddy accepts them, review the diff, and commit the paths the snippet
   names through a pull request. Point DNS for the site's address at the
   server. The server deploys the change. For emergency sections, server CI
   flags the new card role, Emergency access; approve it if its paths match
   the site block.
7. On the gateway's admin pages, give the site's User role to the people who
   read the pages that need sign-in, emergency sections included. For
   emergency sections, create an Emergency access card on the app's page
   for each place that keeps one, with one of the site's card pages. If the
   site uses the content editor, give each editor the site's role in the
   CMS app. On a site with sections that need sign-in, editors also need
   the site's User role to open `/admin`.

The orchestrator builds the site when it starts and on every push to the
site's branch. Its status page, `https://hooks.<domain>/status`, shows each
site's last build.

## What the server needs for this layout

Three server changes support the Handbook layout. Until each is in place,
the site still works, and the part that depends on it stays off. The first
two come with the gateway's guard catalogue from vps-scaffold-auth 8292e55
onwards, in the server's `apps/auth/auth.caddy`.

- **The `role_gate_person` guard.** A site with `signed_in` sections guards
  them with `import role_gate_person "<slug>" "user"`, which admits only a
  person who has signed in, never the organisation's network or a card. If
  the server's catalogue is older than 8292e55, Caddy refuses a snippet that
  uses the guard and the server's Caddy check fails, so update the catalogue
  before pasting it.
- **The `X-Reader` header.** The service worker saves a page that needs
  sign-in only when the gate's response says who it admitted:
  `X-Reader: person`, `network` or `card`, with no address. On a server
  whose catalogue is older than 8292e55, the gate does not send the header,
  so no page that needs sign-in is saved on any device and "Recently
  viewed" stays empty. Public pages are saved either way.
- **The sign-out cookie.** When someone signs out, the gateway sets a
  cookie that the site can read, holding the time of the sign-out. The
  cookie is named `vps_signed_out`, or `__Secure-vps_signed_out` under TLS
  on a gateway that prefixes its cookies, and such a gateway sets both names
  for a time. The site reads either name, and takes the latest time when it
  finds more than one. The next page the device opens then clears
  "Recently viewed" and the saved copies of pages that need sign-in. The
  service worker also reads the cookie before it shows a saved copy of
  such a page, online or offline, and shows none saved before the sign-out.
  A browser whose service worker cannot read cookies (one without the
  Cookie Store API) is shown the sign-in page online instead of a saved
  copy.
  Until then they are cleared only when the organisation's network or a card
  next opens a page on that device, or when the saved copy is older than
  `offline_days`.

The site's Content Security Policy must allow its own service worker:
`worker-src 'self'`. An ordinary static site serves its worker at `/sw.js`.
A site with a `backbar.yaml` declaration serves `hb-sw.js` inside each
section folder with offline saving on. The worker handles requests to
the site itself only and never `/admin`. A gated page still carries the
gate's `Cache-Control: private, no-cache`; the service worker keeps its own
copy, separate from the browser's cache, under the rules in `site.yaml`.

## Changing access later

The author changes `site.yaml`, runs `make access` and `make check`, and
pushes. The change to the site's own pages is live after the next build,
but the server's rules change only when the server owner pastes the new
site block from `make snippet` and the server deploys it. Until then, a
section that has become protected is still served without sign-in, so the
author should not add confidential pages to it until the server owner has
confirmed the change. A new emergency section opens to cards only once the
server owner has applied the change and made the cards.

## Moving a public site to a static host

Use these steps only if the site and **every** section in `site.yaml`
already have `access: public` and the site has `cms: false`. Check that
everything you plan to publish can be read by anyone. A static host alone
cannot check who may read a page or run the browser editor. If you need
either feature, stop here and arrange hosting with the server owner.

1. Get a complete copy of the existing site's source, including the
   theme, `_vendor/`, pages and images. Keep it private. Work in a fresh
   folder and leave the old site running. Do not run `scripts/init.sh`
   again. It replaces pages.
2. Use a whole site address such as `guide.example.org/`. If you put
   the files in a folder such as `/handbook/`, the browser still looks
   for styles and pictures at the root. Keep the current address if you
   can. For `guide.example.org`, set `host: guide` and `domain: example.org`
   in `site.yaml`. If a page moves within the same domain, set up the
   redirect on the new host before the switch. If the domain changes,
   keep the old domain serving redirects. Keep the original heading IDs
   so printed links still open at the right place.
3. Use Make, the Hugo version in `.hugo-version` and Python 3 with the
   PyYAML version in `requirements.txt`. From the site folder run
   `make access check build`. If a check fails, leave the old site in
   place. If Hugo needs Git history in an older copy, use a full clone
   of the site's repository.
4. On an HTTPS host that serves `index.html` in each folder, put the
   **contents of `public/`** at the root of the site. Stage the whole
   build together. A page can open with its pictures missing if you
   publish it before the images arrive.
5. Use the new host's preview to check the home page, a direct link to
   an existing page and its pictures. Only then ask whoever manages DNS
   to point the address at the new host. Check an old link to a heading.
   For example, if `/handbook/return/` now leads to `/return/`, open
   `/handbook/return/#map` and check that the map still appears.
6. To update the site, edit a page in `content/`, repeat the build and
   publish the new edition. Open the same link and check the change.
   If the section saves pages offline, let the page and its pictures
   finish loading online. Reopen it offline. A new address needs its own
   online visit on each device.
