# Rules for working on this site

Use the [site guide](https://github.com/backbar-dev/engineering#find-the-owner) for a site
and the [Block entry](https://github.com/backbar-dev/engineering#component-guides) for the template.
With Induction, run `backbar guide` in the checkout.

This site is built by its Backbar server and served beside other
sites and apps, some of which hold staff and patient information. A few
rules are not negotiable. CI enforces each of them; this file explains them
so that your changes pass the first time.

Read `docs/COPY.md` before writing anything a person will read, and
`docs/CONTENT.md` before adding pages or images.

When setting up a site, use `docs/DECISIONS.md` to record the author's
choices in `site.yaml`. Carry forward decisions the author has already
made in the brief. For each open decision, explain the choices in the
author's terms and wait for their answer before writing pages. The questions
under "Deciding a section's access" below help settle access for each section.

Before changing a page, pick a task its reader should be able to complete
and say what you expect to see. For example, a reader using a phone can
open the menu, find the contact page and read the whole address. Use the
author's acceptance criteria where they have supplied them.

The [Backbar charter](https://github.com/backbar-dev/machine/blob/main/docs/charter.md) sets out the principles that every change keeps, and says which changes an agent decides alone, which need an independent review and which need the owner's approval.

## Who may read each part of the site

`site.yaml` decides access. The server owner turns it into the server's
rules, so a change to access takes effect only when they apply it. Change
access only in `site.yaml`, never in `hugo.toml` or a page's front matter,
then run `make access` and commit both files.

Each section has one of four kinds of access:

- **Public:** anyone can read the section.
- **Protected:** only the site's User role can read the section. The gateway
  gives that role to people, and can also give it to the organisation's
  network, so a computer on that network that nobody has signed in to may
  open the section. If the guest network reaches the site from the same
  address as the organisation's own computers, visitors' phones on the guest
  Wi-Fi can open the section too.
- **Signed in (`signed_in`):** only a person who has signed in with the
  site's User role can read the section. The organisation's network does
  not open it, and neither does a card. The build keeps it out of everything that
  protected pages show, as it keeps protected sections out of public ones.
- **Emergency:** the site's User role can read the section, and so can
  anyone with an Emergency access card. Such a card opens the emergency
  sections and nothing else.

The site as a whole is public or protected, and has one of these shapes:

- **Protected in full** (`access: protected`): every page needs sign-in with
  the site's User role. Search covers every page.
- **Protected with emergency sections** (`access: protected`, some sections
  emergency): every page apart from the emergency sections needs the User
  role. On an emergency page, the section menu lists each protected
  section's landing page and none of its pages, and the leak check fails
  the build if an emergency page links further into a protected section.
  Search covers every page but needs the User role, so it finds nothing for
  a person using a card.
- **Public in full** (`access: public`, every section public): anyone can
  read every page.
- **Public with sections that need sign-in** (`access: public`, some
  sections protected, signed_in or emergency): the build keeps each of those
  sections out of the search index, the sitemap and the feeds, and the
  section menu on a public page lists only their landing pages. Search on
  this shape covers the public pages only.

Either shape may also have signed_in sections. On a protected site, the
build keeps them out of the search index, the sitemap and the feeds, which
a computer on the organisation's network can fetch, so search there finds
no signed_in page.

A protected site cannot have public sections, and the whole site cannot be
emergency or signed_in. Access belongs to a whole folder directly under `content/`, and
every page and folder inside it follows the section. To give a page other
access, move it into a section with that access.

### Deciding a section's access

Before you create a section, or when the author asks what access a section
should have, use the author's recorded answers for that section. Ask any
unanswered questions below one at a time and wait for each answer. Do not
answer them yourself from the content.

1. Who will read this section? For example, the public, colleagues at other
   organisations, the organisation's staff, or a named team.
2. Does the section describe how the department works internally: rosters,
   escalation steps, internal procedures, or how to reach particular
   people?
3. Does it name staff, or give phone numbers, email addresses or room
   locations that the organisation has not already published?
4. Could anything in it identify a patient, even without a name, such as a
   case description, a photograph, or a rare combination of age, condition
   and date?
5. Would it matter if the section appeared in a search engine, or were
   forwarded outside the department?

Then decide:

- If the answer to question 4 is yes, stop. Set `patient_information: true`
  in `site.yaml` and tell the author that the server owner must decide how
  the site can go ahead. Do not write the content.
- If any answer to questions 2, 3 or 5 points to the department only, the
  section needs sign-in, unless the author has asked for emergency access
  as described below. Then ask one more question: "Should a computer
  on the organisation's network open this section when nobody has signed in
  on that computer?" Rosters, staff
  phone numbers, and anything about named colleagues point to no. If the
  answer is yes, the section is `protected`; if no, or if the author is
  unsure, it is `signed_in`.
- The section is `public` only when its readers include people outside the
  department and the author has confirmed that nothing in it is internal.
- **If you are unsure, the section is `signed_in`.** Opening a section to
  more readers later is easy; taking back a page that has been read is not.

Ask about emergency access only when the author raises break-glass cards,
or says that someone without an account must read a section in an
emergency. Then ask these questions one at a time:

1. Who will open the section with a card? For example, relief staff at night,
   or a colleague from another site during an emergency.
2. Where will the cards be kept? A card can be lost or photographed, and
   whoever finds one can read every emergency section.
3. Does the section hold anything that should be kept from anyone with a
   card, such as staff phone numbers, rosters or internal escalation?

A card never opens a `signed_in` section, so a card page is never in one.

The section is `emergency` only when its readers will reach it with a card
and the author confirms that nothing in it needs to be kept from them.
Otherwise the section stays `protected`. An emergency section needs a card
page: add its landing page under `card_pages` in `site.yaml`, with the
label the gateway will show.

Write the decision into `site.yaml` with a one-sentence reason that names
the readers, such as "Internal procedures and contact numbers that only
department staff need." Then add the section's collection to the content
editor (see "The content editor" below), run `make access` and
`make check`, and tell the author that the server owner must apply the
change before it takes effect.

### Keeping each page to its own readers

A page may show only what all of its readers may read. Public pages are read
by anyone, emergency pages by staff and anyone with a card, protected pages
by staff and anyone on the organisation's network, and signed_in pages by
staff who have signed in. You keep each page to its readers:

- A public page may link to the landing page of a protected, signed_in or
  emergency section, such as `/staff/`, but never to a page inside it. A
  protected page may link to a signed_in section's landing page, but never
  to a page inside it. Give the
  landing page a neutral title such as "Staff resources", because everyone
  sees it.
- An emergency page may link to a protected section's landing page, but
  never to a page inside it. `make check` warns about the landing-page link,
  because a person with a card is asked to sign in there.
- Never copy text from a signed_in page into any other page, from a
  protected page into a public or emergency page, a menu or the home page,
  or from an emergency page into a public page.
- Never put a page inside a protected or emergency section into
  `hugo.toml`'s menus.
- Never set `build`, `sitemap`, `excludeSearch`, `noindex` or `sidebar` in
  the front matter of a page that needs sign-in. `hugo.toml` decides them.
- On a public site, pages that need sign-in carry no tags or categories,
  and on any site, signed_in pages carry none.
- Write every page as a `.md` file. The checks read no other format.
- Keep each image or file in the same folder as the page that shows it,
  never in `static/images/`.

`make check` fails, naming the file, if a file shows a page's address,
title or text to readers wider than the page's own, links to such a page
(relative links included), or loads a file that some of its readers cannot
open.

The check has a known limit. It compares runs of seven or more plain words,
so a table, a list or a short phrase copied from one page to another is not
detected. Put phone numbers, door codes and similar facts only on the pages
meant to show them.

## The look of the site, and saving pages on a device

These settings in `site.yaml` are the author's to choose. Ask about each one
at a time, when the site is set up or when the author raises it, and write
the answer into `site.yaml`; then run `make access`.

1. **Brand.** "Does your organisation have its own brand pack, and if so,
   what is the pack's name and which repository holds it?" Set `brand` to
   the pack's `name` and the Go `module` that holds it, such as
   `name: acme` and `module: github.com/your-org/site-brand`. Without one,
   keep `name: neutral` and `module: github.com/backbar-dev/label`.
   Label also holds six version 2 demonstration packs (`atlas`, `chartroom`,
   `drydock`, `harbour-glass`, `helm` and `sailcloth`). Helm replaced the
   earlier Datasheet candidate. The `backbar` pack is the platform's own
   identity. Use a demonstration pack only at the author's request. A version 2
   pack brings its faces, its scale and corners, and its material
   (`assets/css/brand-v2.css`), and the site stays light; a version 1 pack
   is built exactly as before.
   Then run `make access` and `make brands`, and commit `go.mod`, `go.sum`,
   `hugo.toml` and `_vendor/`. If `make brands` cannot read a private pack
   repository, ask the author to run `gh auth setup-git` and try again.
   Never copy an organisation's logo or colours into this repository; a new
   pack belongs in a repository of its own, as Label's `CONTRACT.md`
   describes.
2. **Saving pages for offline use.** "Should a phone or computer that has
   opened a page keep a copy, so that the page still opens without a
   connection?" The default is yes (`offline: true`). A page that needs
   sign-in is kept only for a person who signed in or for the organisation's
   network, never for an access card. If the author wants some sections never kept
   on a device, such as one that changes daily, set `offline: false` on
   those sections.
3. **How long a saved staff page lasts.** "After someone's sign-in lapses,
   for how many days should the device keep showing the saved copy?" The
   default is 30 (`offline_days`); the most is 90.
4. **Recently viewed.** "Should the home page and the phone menu list the
   pages a signed-in person opened recently on that device?" The default is
   yes (`recently_viewed: true`). The list is kept only on the device, only
   for a person who signed in, and is cleared when the organisation's network
   or a card opens a page on it.

5. **Who the site is for.** "Is the site for an organisation's staff, or
   for the members of a club or community group?" The access labels beside
   each section follow the answer: staff wording such as "Staff sign in" by
   default, or member wording such as "Members sign in" when
   `readers: members`. Leave `readers` out for staff. The
   setting changes only the labels' wording, never who may read a section.

The layout is the Handbook layout in `layouts/`: the brand header band, the
section menu beside every page, and on each page "On this page", previous
and next links, and print, copy-link and edit actions. Do not restyle it
page by page. To put the few facts a reader needs first at the top of a
page, use the In short box:

```
{{</* facts */>}}
{{</* fact icon="clock" label="Open" */>}}8.30 am to 5 pm on weekdays{{</* /fact */>}}
{{</* /facts */>}}
```

## The page and its files

- Never load anything from another site: no CDN scripts, styles, fonts,
  images, iframes or embeds. Every third-party file is vendored and listed
  in `VENDOR.md` with its version and checksum. The theme's maths, diagram
  and image-zoom features fetch their scripts from a CDN, so they stay off.
- Never add `resources.GetRemote`, `getJSON` or any other build-time
  download to a layout.
- Never edit `themes/hextra/`. Override a theme file by copying it to the
  same path under `layouts/`, and say at the top of the copy what changed.
- Images live beside the page that shows them, as a page bundle
  (`content/<section>/<page>/index.md` with the image in the same folder).
  `docs/CONTENT.md` shows how.
- An SVG or XML file that an author adds must be a plain drawing: no
  script, no event attributes, no DOCTYPE and no links to other files.
  `make check` reads each one. Only Markdown, images, PDFs, fonts and data
  files may go in `content/` and `static/`.
- Write plain Markdown and the theme's shortcodes. Raw HTML is off, so Hugo
  drops any HTML typed into a page. Write steps and details as
  `{{% steps %}}` and `{{% details %}}`, and every other shortcode as
  `{{< name >}}`. Never put one shortcode inside a callout, details, steps,
  tab or fact, and never give a shortcode `attributes=`.
  `template-docs/the-leak-checks.md` explains why; do not turn raw HTML
  back on.

## Secrets and personal information

- The repository holds no secrets: no passwords, tokens, keys or private
  addresses. CI scans every commit.
- No patient information, ever, in any form. If an author asks for a case,
  a photograph of a patient, or a list of patients, stop and set
  `patient_information: true` as above.
- Staff names and contact details belong in a protected section, and only
  when the author confirms that the people named have agreed.

## The content editor

When `cms: true`, the content editor at `/admin` lets people edit pages in
the browser. Its settings are in `static/admin/config.yml`. Every section in
`site.yaml` needs a collection there: copy the nearest one and change its
`name`, `label`, `folder`, `description` and `preview_path`. The
collection's `folder` must match the section's path under `content/`.
For a named file, "Edit this page" uses its configured name. For other
pages it uses the source path within the collection. The description
states the section's access. For an emergency section, write "Emergency. Staff who have signed
in can read these pages, and so can anyone who scans a break-glass card for
this site." For a signed_in section, write "Signed in only. Staff who have
signed in can read these pages. A computer on the organisation's network
cannot open them until someone signs in." On a public site, the
collections of protected and emergency sections offer no tags field, and
on any site the collections of signed_in sections offer none. The
block at the top of that file is generated; never edit it.

When `cms: false`, `static/admin/` must not exist.

On a public site with protected or emergency sections, the server guards
`/admin` with the site's User role, because `config.yml` names every
section. On a protected site, `/admin` needs the User role like every other
page. A break-glass card never opens `/admin`, on any site. On a site that
is public in full, `/admin` is open; the cms-auth broker refuses anyone
without the site's role in the CMS app.

## Before you finish

Open the changed page with `make serve` and try the reader's task. Match the
check to the change. For a layout change, look at spacing and padding at
wide and narrow widths. For a control, try it with the keyboard and look
at its focused and active states. If a step falls short, keep the first
observation, revise the page and repeat the same step. A copy edit may need
only a reread of the rendered sentence.

When a build exposes a recurring difficulty, record the version, how to
repeat it, what happened and what you expected. Keep the first result
alongside the fix and its rerun in the project's existing work record. Use
a synthetic or already public example when reporting a shared problem. Keep credentials,
personal information and protected site content out of public reports.

Keep this site's decisions in its brief or instructions. Its server owner
handles changes to the site's deployment settings or routes. Direct a
reusable template or check fix to Block, a shared brand-pack fix to Label,
and a shared server build or routing fix to Machine. Propose a change to
guidance for all Backbar projects when the same lesson applies beyond this
site. Link the upstream change to the original finding. Keep that finding
open until the site takes the released fix and the same check passes, or
record the decision to keep the solution local.

Run `make check` and fix whatever it reports. If you changed `site.yaml`,
tell the author that the server owner needs to apply the change, and that
`make snippet` prints what they need.

## Files you must not edit

- The generated blocks at the top of `hugo.toml` and
  `static/admin/config.yml`, and `data/site.json`. Run `make access`
  instead.
- `_vendor/`, the brand pack modules, which change only with `make brands`.
- `themes/hextra/`, `assets/js/flexsearch.bundle.min.js` and the vendored
  files in `static/admin/`, which change only with their `VENDOR.md` entry.
- `.hugo-version`, which must match the server's Hugo.
- `.github/workflows/`, unless the server owner asks.
