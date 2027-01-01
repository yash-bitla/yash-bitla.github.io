# yashbitla.com

My personal site. A small static site: Markdown and TOML in, plain HTML out.

## Run it

```bash
python3.12 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python build.py --serve     # http://localhost:8000, rebuilds when a file changes
```

## Change it

| To change | Edit |
|---|---|
| The five sentences on the home page | `templates/index.html` |
| Jobs, projects, papers, links | `site.toml` |
| The photo | `static/yash.jpg` (square) |
| Layout | `templates/` |
| Colors and fonts | `static/style.css` |

## Add a project

Add a `[[projects]]` block to `site.toml`, above the others, and put its image in `static/img/`:

```toml
[[projects]]
name = "Project name"
field = "backend"              # one or two words, on the right side of the home page
line = "what it does, in a few lowercase words"
image = "/img/project.png"
image_alt = "What the image shows"
image_fit = "cover"            # or "contain" for a chart that must not be cropped
url = "https://github.com/yash-bitla/project"
summary = "What it is, in one or two sentences."
result = "The main measured result."
stack = "Python · Tool · Tool"
```

The home page shows the first 5, with `field` and `line`. `/projects/` shows all of them, with the picture and the full text.

## Write a post

Add a file to `content/posts/`. The file name becomes the URL: `hybrid-search.md` is served at `/blog/hybrid-search/`.

```markdown
---
title: The title
date: 2026-10-08
summary: One sentence for the post list and link previews.
category: Engineering        # or Personal. The label appears next to the date.
draft: true
---

The post, in Markdown. Code blocks, tables and footnotes work.
```

A post with `draft: true` is left out of the build. Use `python build.py --serve --drafts` to preview it. The home page shows the newest 3 posts, and `/blog/` shows all of them.

## Add a cafe

Add a block to `content/cafes.toml`. It appears on the map and in the list at `/cafes/`. A cafe without `lat` and `lon` is not shown.

```toml
[[cafes]]
name = "Elm Coffee Roasters"
area = "Pioneer Square"
city = "Seattle"               # the button on the map
lat = 47.60027
lon = -122.33129
```

The map is MapLibre GL JS 5.6.0, in `static/maplibre/`. The streets come from OpenFreeMap.

## Deploy

A push to `main` builds the site and publishes it to GitHub Pages (`.github/workflows/deploy.yml`).
