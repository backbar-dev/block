---
title: The leak checks
summary: How every build proves that no page is shown to readers wider than its own, what else the checks refuse, and where the proof stops.
weight: 2
lastmod: 2026-12-05
---

The server's routes decide who may fetch each page. They cannot stop a page
that everyone may fetch from quoting a page that only staff may read, from
linking to it, or from listing it in the search index. The template's
checks close that gap at build time. `make check` runs them on the author's
computer, and the site's continuous integration runs the same command on
every push and pull request, together with a scan for secrets in the
repository's history.

## Ranking every file

The checks rank each kind of access by how few people may read it: public,
then emergency, then protected, then signed_in. A page may show only what
every one of its own readers may read. The checks therefore build the site
in full, rank every built file by the section it sits in, and then look for
each page that needs sign-in in every file that wider readers can fetch.
Those files include the other pages, the search index, the sitemap, the
feeds and the theme's scripts.

For each page that needs sign-in, the checks look for three things:

| What the checks look for | Why it matters |
|---|---|
| The page's address | A link or a search entry tells wider readers that the page exists and where it is. |
| The page's title, when it is long enough to be distinctive | A title alone can give away a procedure or a person. |
| Runs of seven or more plain words from the page's text | Copied text gives away the content itself. |

A section's landing page and the home page are exempt from the address and
title checks, because each is the door to what lies behind it and every
reader sees it. Nothing below a landing page may appear to wider readers.

The checks also follow every link in every built page, relative links
included, and refuse a link from a page into a section with fewer readers,
apart from a link to that section's landing page. They refuse a page that
loads an image or file that some of its readers cannot open, which is why
each image lives beside the page that shows it. A link from an emergency
page to a protected section's landing page passes with a warning, because a
person with a card who follows it is asked to sign in.

When the checks fail, they name each file, what it shows and which page it
came from, and say how to fix it.

## What else the checks refuse

The checks also keep a site in a shape that the leak check can read and
that the server can serve safely.

- The checks refuse a folder under `content/` that `site.yaml` does not
  list, and a section without a landing page.
- The checks refuse access, search or sitemap settings in `hugo.toml` or in
  a page's front matter that would undo what `site.yaml` decides. The
  settings that follow from `site.yaml` are written by `make access` into
  marked blocks, and the checks fail if those blocks are out of date.
- The checks refuse any page format other than Markdown, because they read
  Markdown only, and refuse content adapters, which can publish a page
  under any section.
- The checks refuse shortcodes that show another page's or file's content,
  and refuse scripts, styles, embedded pages and event attributes in a
  page.
- The checks refuse any script or style sheet loaded from another site.
  The theme, the search library, the brand packs and the editor are all
  kept in the repository, with their versions and checksums listed in
  `VENDOR.md`.
- The checks refuse any script in the built site other than the theme's
  own files, and any event attribute or `javascript:` address, as the next
  section describes.
- The checks accept only these kinds of file in `content/` and `static/`:
  Markdown, data and config files (YAML, TOML, JSON, CSV, plain text, web
  manifest), images (PNG, JPEG, GIF, WebP, AVIF, ICO and SVG), PDFs and
  fonts (WOFF, WOFF2). The server chooses a file's type from its extension,
  and some extensions, such as `.xsd`, `.rng` and `.xhtm`, are served as XML
  or XHTML, in which a browser runs script. The content editor's own files
  in `static/admin/` are the template's.
- The checks refuse an SVG, XML or XHTML file that could run script. A
  browser opens such a file as a document of the site's own, whatever
  Hugo's raw HTML setting is, and Hugo publishes a file from `static/` or
  beside a page as it stands. The checks read each one with a
  namespace-aware XML parser, in `content/`, `static/` and `assets/` and
  again in the built site, together with any other file that starts with
  `<` (after an optional byte-order mark), whatever its extension; HTML
  pages are read by the script check instead. They refuse a DOCTYPE or entity, a processing
  instruction such as a style sheet, an element that runs script or shows
  another document (script, foreignObject, iframe, embed, object and the
  like, under any prefix), a `<use>` that loads another file, an animation
  of a link's address or of an event attribute, an event attribute, and a `javascript:` or `data:`
  address. The one exception is an embedded raster image on `<image>`
  whose address is `data:image/png`, `data:image/jpeg`, `data:image/gif` or
  `data:image/webp`, which cannot run script; `data:image/svg+xml` is
  refused.
- The checks refuse tags and categories on pages that need sign-in on a
  public site, and on signed_in pages on any site, because a tag's page
  lists every page that carries it.
- The checks refuse a site marked as holding patient information, as
  [Who may read each section](who-may-read.md) describes.

## Raw HTML is off

An editor can publish a page through the content editor, so a page must not
be able to run script in a reader's browser. Hugo's raw HTML is therefore
off (`markup.goldmark.renderer.unsafe = false` in `hugo.toml`), and Hugo
drops any HTML typed into Markdown. Hugo 0.171.1 or later is needed,
because earlier versions let a shortcode's output carry a `javascript:`
address past that setting (GHSA-3gh5-7438-xc5j, CRM-013 in the platform's
regression register).

Five things keep the theme's shortcodes working, and safe, with raw HTML
off. Each holds in the build itself, because the server publishes a push
without waiting for continuous integration.

- Steps and details are written `{{%/* steps */%}}` and
  `{{%/* details */%}}`, as the theme's documentation shows, and every
  other shortcode is written `{{</* name */>}}`. The template's steps and
  details turn their text into a Markdown blockquote that the blockquote
  render hook renders as the theme's own markup, so a step's heading stays
  in the page's contents and search. Written with `<`, Hugo would put their
  text into the page as raw HTML. The template reads the content file at
  the shortcode's own position to tell which notation was used, so the
  spelling or spacing of the name does not matter. In the `<` notation it
  escapes every `<` and `&` in the text, so the text cannot carry markup,
  and it stops the build. The content editor writes each shortcode the right
  way.
- The template overrides the theme's cards, card and tabs, and has its own
  facts and fact. Each container shows only the cards, tabs or facts inside
  it, because the theme's versions put the text between their tags into the
  page unrendered. A shortcode written inside a callout, details, steps,
  tab or fact is not shown, and the checks refuse it.
- The theme's icon pastes its `attributes` parameter into the `<svg>` tag
  unescaped, so the template's icon ignores it, and the checks refuse it.
  Remote icons (`lucide:…`, `simple:…`) are off, so the build never fetches
  markup from a CDN and pastes it into a page.
- The theme's feature grid, hero container, gallery, file tree, PDF,
  Jupyter and asciinema shortcodes can carry raw HTML or a script address,
  so the template replaces each with one that stops the build.
- The link and image render hooks, and the card's image, drop a
  `javascript:`, `vbscript:` or `data:` address. The theme prints these
  addresses with `safeURL`, which skips Go's own check.

The leak check then proves the result on the built site. It reads every
HTML, XML, SVG and JSON file, including a feed's escaped HTML and the search
index's text, and treats nothing as inert. It refuses any `<script>` other
than the theme's files (`SCRIPT_FILES` in `scripts/site.py`, matched
exactly, with the editor's own files under `/admin/`), any `on…=`
attribute, any `srcdoc=`, any SVG animation of a link's address, and any
`javascript:`, `vbscript:` or HTML `data:` address. A second pass reads each
file as plain text, tag by tag, so that no difference between its parser and
a browser's can hide anything. It refuses an inline `<script>`, one with a
repeated attribute or a `src` that is not the theme's, an event attribute,
a script address (with entities decoded and spaces removed), `<base>`, a
CDATA section, `srcdoc=`, and a `<style>` inside `<svg>` or `<math>`. The case
`crm-013-shortcode-payloads` tries each of these through every shortcode
and through Markdown, and the build must carry none of them.

Validation refuses a page whose `url`, `aliases` or `slug` is not a path on
the site. Hugo 0.171.1 stops with an internal error on a `url` that is a
script address, so the build fails before anything is published.

A site that adds a script of its own, such as a small widget in a layout,
adds a pattern for its file to `SCRIPT_FILES` in the same change, so that
the reviewer sees it.

## Where the proof stops

The text comparison works on runs of seven or more plain words. A table, a
list or a short phrase copied from one page to another is not detected, and
neither is a phone number or a door code on its own. Authors therefore put
such facts only on the pages that are meant to show them, and the rules for
the assistant say so.

The checks prove what the built site shows. They do not prove that the
server enforces `site.yaml`; that depends on the server owner pasting in
the current routes.

## Testing the checks themselves

The template carries a set of deliberate mistakes in `testdata/cases/`.
Each case applies one mistake to a copy of the template, such as a public
page that links into a protected section, a relative link that does the
same, or an emergency page that loads an image from a protected section.
The test then confirms that `make check` catches it, and that the passing
variants still pass. The template's own continuous integration runs these
cases on every change, and `scripts/init.sh` removes them from each new
site.
