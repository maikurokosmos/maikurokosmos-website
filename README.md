# maikurokosmos.com

The website is plain HTML, CSS and JavaScript. Vercel serves the folder `site/` as it is (see `vercel.json`); nothing is built there.

| folder | what it is |
| --- | --- |
| `content/` | **the texts**, in the same tree as the site: `tech/`, `linguistics/`, `music/`, then their sub-folders, then the pages |
| `src/` | the homepage (`home.html`) and the styles and scripts of the pages and windows |
| `static/` | pictures, fonts, icons |
| `build/` | the scripts that make the site |
| `site/` | the finished site, made by the build. Never edit it by hand |

## Languages
Each page has two files side by side: `<page>.en.html` and `<page>.zh.html`. A folder's own page is `index.en.html` and `index.zh.html`.
Both languages end up in one page, and the button in the menu bar switches them. Old `/zh/...` addresses still work.

## Change something
1. Edit a file in `content/` (or `src/`).
2. `pip install beautifulsoup4 lxml` (once), then `python3 build/build.py`
3. Commit both the change and `site/`. A push to a branch gives a Vercel preview; the production branch is the live site.

- **Performance introductions**: `content/music/performances/introductions.json`, one entry per performance, `zh` and `en`. A blank line starts a new paragraph.
- **New Harry Potter chapter**: its two files under `content/linguistics/readings/harry-potter/<book>/`, its line in that folder's two `index` files, an `article(...)` line in `build/pages.py`, its abstract in `build/desk.py`.
- **New dataset page**: its two files in `content/tech/datasets/`, a card in the two `index` files there, its name in the list near the end of `build/pages.py`.
- Performances and the introduction to Harry Potter (chapter 0) open as windows on the homepage; they have no separate page.
- **Maikuro (pet and chat)** is hidden: `maikuro:true` in `window.KFEAT` in `src/home.html` brings it back.
