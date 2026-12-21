# Starter site

This site uses [Block](https://github.com/backbar-dev/block).
`site.yaml` records its intended address and who may read each section.
Run `make serve` for a local preview. Before publishing, check the
[hosting requirements](docs/DEPLOYING.md#before-you-start) with the
server owner.

## Editing

- **In the browser:** once the server owner has connected the editor,
  open `/admin` on the site and sign in. The editor saves changes to this
  repository in your name.
- **With an assistant:** open this repository with your assistant, which
  follows `AGENTS.md`. Run `make check` before every commit.

`docs/CONTENT.md` explains how pages, sections and images work, and
`docs/COPY.md` describes the site's writing style.

## Everyday commands

| Command | What it does |
|---|---|
| `make serve` | Shows the site at http://localhost:1313. If a page in a new folder is missing, [restart the preview](docs/CONTENT.md#previewing). |
| `make check` | Validates the site settings and checks a temporary build for leaks. `make build` writes the site to `public/`. CI also scans Git history for secrets. |
| `make access` | Rewrites the settings that follow from `site.yaml`. |
| `make snippet` | Prints what the server owner adds to the server. |

## Changing who may read a section

Change `site.yaml`, run `make access` and `make check`, then send the output
of `make snippet` to the server owner. `docs/DEPLOYING.md` explains why a
section that has become protected should hold nothing confidential until
the server owner has applied the change. AGENTS.md explains when a section
should be emergency, open to break-glass cards.
