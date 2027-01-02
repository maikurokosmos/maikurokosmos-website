# maikurokosmos.com

Texts are MDX, performances come from the Google Sheet, and Vercel builds the site at every push. Merging into `main` updates www.maikurokosmos.com; any other branch gets a test address.

| folder | what it is |
| --- | --- |
| `content/` | **the texts**, in the same tree as the site: `tech/`, `linguistics/`, `music/`, then the folders, then the pages |
| `src/` | the homepage (`home.html`) and the styles and scripts of the pages and windows |
| `static/` | pictures, fonts, icons |
| `build/` | the scripts that turn all this into `site/` |
| `podcast/` | the podcast covers (3000x3000), English and Chinese; not on the website yet |

## Write an article
Put two files into a folder of `content/`: `<name>.en.mdx` and `<name>.zh.mdx`. The name becomes the address. With only one language, both versions of the site show it.

```mdx
---
title: "my first report"
date: "2027-01-03"
blurb: "one sentence for the lists"
tags: ["ai", "control"]
draft: true
---

Your text, in Markdown.
```

Take `draft: true` away to show it. The folder lists, the windows, the latest posts and the homepage fill themselves.

| header line | use |
| --- | --- |
| `abstract` | the sentence under the title in the homepage lists, instead of `blurb` |
| `name` | a different title in lists |
| `chip`, `order` | the yellow label, and the place in the folder's list |
| `homepage: false`, `latest: false` | leave it out of the homepage, or of the section's latest list |
| `chapter`, `next` | Harry Potter chapters: the number, and the title of the next one (shown in the notebook) |
| `type`, `languages`, `original` | lyrics: `adaptation` or `original`, the languages, and the credit of the song |
| `live` | datasets: the date follows Hugging Face |

A Harry Potter chapter goes into its book's folder, such as `02-chamber-of-secrets/`.

### Parts you can use in an article
No import lines needed (old ones are ignored).

```mdx
<Compare labelLeft="English original" labelRight="Chinese translation">
  <Row>
    <Cell>as <Hl c="1">unDursleyish</Hl> as it was possible to be</Cell>
    <Cell>与德思礼一家的为人处事<Hl c="1">完全不一样</Hl></Cell>
    <Fragment slot="note">A note under both cells.</Fragment>
  </Row>
</Compare>

<Callout type="warning" title="discontinued">A box. Types: note, tip, warning, conclusion.</Callout>

<Heading level={2} id="license">a heading with a fixed address</Heading>

<Figure src="/img/picture.webp" alt="what it shows" caption="a caption" />

- a video <LinkTag href="https://..." />
```

Write `\{` and `\<` for these characters in normal text.

## Performances
The list is the Google Sheet (its address is in `build/content.py`), read at every deployment. It must stay shared with "anyone with the link". A change in the sheet shows after the next deployment. If Google can't be reached, the build uses `content/music/performances/sheet-copy.csv`.

For an introduction, add `content/music/performances/<name>.en.mdx` and `.zh.mdx`, where the name is the English title in lowercase with `-` between words. The text replaces the description from the sheet on the performance's own page. `summary` in the header is the short line in the lists.

## Contact window
The form (`src/contact.js`, `src/contact.css`) goes to `api/contact.js`, a Vercel function that sends it to info@maikurokosmos.com through [Resend](https://resend.com). It needs two things, once:
1. In Resend, add the domain `maikurokosmos.com` and copy the DNS records it shows to where the domain is managed. Messages come from `website@maikurokosmos.com`, which needs no mailbox.
2. In Vercel, Settings, Environment Variables: `RESEND_API_KEY` with a Resend key that can only send. Then redeploy.

Without the key, the window keeps the text and offers to open it in the visitor's own mail program.

Both emails are designed in `email/template.mjs`. `npm run emails` writes them to `.build/emails/`: `incoming.html` (a message as it arrives) and `reply.html` (write a reply, copy it, paste it into your mailbox). Their pictures are loaded from www.maikurokosmos.com.

## On your own computer
Needs Node 22 and Python 3.12 or newer. `npm run setup` once, then `npm run dev` and open http://localhost:4321.

**Maikuro (pet and chat)** is hidden: `maikuro:true` in `window.KFEAT` in `src/home.html` brings it back.
