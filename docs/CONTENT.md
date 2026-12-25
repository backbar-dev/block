# Adding pages

Every page is a Markdown file under `content/`. The folders directly under
`content/` are the site's sections, and each one is listed in `site.yaml`
with its access. AGENTS.md explains how to decide that access.

## A page

A page is a folder holding `index.md`, with any images beside it:

```
content/guidelines/parking/
  index.md
  car-park-entrance.jpg
```

`index.md` starts with its front matter:

```markdown
---
title: Parking and getting here
weight: 1
---

Visitors can park in the basement car park from 7 am to 7 pm.
```

- `title` is shown at the top of the page, in the browser tab and in the
  navigation.
- `weight` orders pages within their section; lower numbers are listed
  first.
- `linkTitle` is an optional shorter title for the navigation.

The page's address follows its folder: the page above is served at
`/guidelines/parking/`.

### Bringing a public page into an existing site

Check `site.yaml` on both sites. The original section and the destination
must both be public for these steps. Copy the whole page folder into the
destination section. Keep the existing site settings. If the folder name
is taken, choose a new name and update the links to the page.

Run `make check` and [preview the page](#previewing). Open a link to a
heading on a phone and check the pictures. Follow each link in the text.
Check that the destination gives the instructions the reader needs.

Two sites can use `/guidelines/launch/` for different instructions. If the
reader needs the original instructions, copy that public page under an
unused name and change the link. If an address changes, [keep printed
links working](DEPLOYING.md#moving-a-public-site-to-a-static-host).

## A section

A section is a folder directly under `content/` with an `_index.md`, which
is the section's landing page:

```markdown
---
title: Guidelines
weight: 1
---

The organisation publishes these guidelines for the public and for
colleagues at other organisations.
```

Add the section to `site.yaml` with its access and reason, add its
collection to `static/admin/config.yml` if the site uses the content editor,
and add it to the navigation bar in `hugo.toml` if readers should find it
there. Then run `make access` and `make check`.

## Images

Put an image in the page's folder and refer to it by its file name:

```markdown
![The car park entrance is on Smith Street.](car-park-entrance.jpg)
```

The build resizes the image and converts it to WebP. The text in the square
brackets describes the image for people who cannot see it; write it as a
sentence. Never include a photograph of a patient.

Keep every image in its page's folder. An image from another section
reaches only that section's readers, and `make check` fails if a page shows
an image that some of its readers cannot open.

## Links

- Link to another page by its address: `[the parking guide](/guidelines/parking/)`.
- A public page may link to the landing page of a protected or emergency
  section (such as `/staff/`) but never to a page inside it.
- An emergency page may link to a protected section's landing page, but
  never to a page inside it. A person with a card is asked to sign in at
  any protected page.
- Files for download, such as a PDF, go in the page's folder and are linked
  by file name in the same way as images.

## The theme's building blocks

The theme (Hextra) provides callouts, cards, tabs, steps and collapsible
details as shortcodes. The content editor has a button for each. In
Markdown:

```markdown
{{< callout type="warning" >}}
  If the car park is full, use the street parking on Smith Street.
{{< /callout >}}
```

Write each shortcode with `<` and `>`, as above, except steps and
details, which take `%`, as the theme's documentation shows. Hugo drops
HTML typed into a page, and `make check` refuses a shortcode written the
wrong way. A shortcode placed inside a callout, details, steps, tab or fact
is not shown, so place it before or after instead.

The theme's documentation at https://imfing.github.io/hextra/docs/guide/shortcodes/
lists them all. The feature grid, hero container, gallery, file tree, PDF,
Jupyter and asciinema shortcodes are not available on this site, and nor
are the maths, diagram and image-zoom features, which load scripts from a
CDN.

## Previewing

`make serve` shows the site at http://localhost:1313 and updates the
preview as you edit existing pages.

If you create a page and its parent folder together, the preview may
return a 404 even after you save the page. Press Control-C in the terminal
running `make serve`. Run `make serve` again and reload the page.

Run `make check` before every commit to validate the settings and check
a temporary build for leaks. CI also scans Git history for secrets.

## The In short box

Put the few facts a reader needs first at the top of a page, in the In
short box. Each fact has an icon from the theme's set (such as `clock`,
`phone`, `calendar`, `beaker` or `information-circle`), a short label, and
the fact itself:

```
{{</* facts */>}}
{{</* fact icon="clock" label="Food" */>}}A light meal up to six hours before{{</* /fact */>}}
{{</* fact icon="beaker" label="Clear fluids" */>}}Until one hour before{{</* /fact */>}}
{{</* /facts */>}}
```

Keep each fact to a few words; the page below says the rest in full.
