// Turns every content/**/*.en.mdx and *.zh.mdx into HTML: node build/mdx.mjs <out.json>
// The parts you can use in an article (Compare, Row, Cell, Hl, Heading, Callout, Figure, LinkTag, Live) are defined here; no import lines needed.
import {evaluate} from '@mdx-js/mdx';
import gfm from 'remark-gfm';
import smarty from 'remark-smartypants';
import {parse} from 'yaml';
import {h, Fragment, toChildArray} from 'preact';
import * as runtime from 'preact/jsx-runtime';
import {renderToStaticMarkup} from 'preact-render-to-string';
import {readFileSync, writeFileSync, readdirSync} from 'node:fs';
import {join, relative, sep} from 'node:path';

const root = join(import.meta.dirname, '..', 'content');
const cls = (...a) => a.filter(Boolean).join(' ');
const text = c => toChildArray(c).map(x => typeof x === 'object' ? text(x.props.children) : String(x)).join('');
const parts = lang => ({
  // <Fragment slot="note"> inside a <Row> is the note under the two cells
  Fragment: p => h(Fragment, null, p.children),
  Compare: p => h('div', {class: 'cmp'}, (p.labelLeft || p.labelRight) && h('div', {class: 'cmp-head'}, h('span', null, p.labelLeft), h('span', null, p.labelRight)), p.children),
  Row: p => {
    const all = toChildArray(p.children), note = all.filter(c => c.props?.slot === 'note');
    return h('div', {class: 'cmp-row'}, h('div', {class: 'cmp-cols'}, all.filter(c => !note.includes(c))),
      note.length ? h('div', {class: 'cmp-note'}, note) : p.note && h('p', {class: 'cmp-note'}, p.note));
  },
  Cell: p => h('div', {class: 'cmp-cell'}, p.children),
  Hl: p => h('mark', {class: cls('hl', p.c && `hl--${p.c}`)}, p.children),
  Heading: p => h(`h${p.level || 2}`, {id: p.id}, p.children),
  Callout: p => h('aside', {class: `callout callout--${p.type || 'note'}`}, p.title && h('p', {class: 'callout-title'}, p.title), h('div', {class: 'callout-body'}, p.children)),
  Figure: p => h('figure', {class: 'figure'}, h('img', {src: p.src, alt: p.alt || ''}), p.caption && h('figcaption', null, p.caption)),
  LinkTag: p => h('a', {class: 'link-tag', href: p.href}, p.label || (lang === 'zh' ? '视频链接' : 'video')),
  // numbers that follow the Hugging Face datasets: posts, topics, last
  Live: p => h('span', {class: `kn kn-${p.show}`}, `{{${p.show}}}`),
});

const out = [];
const files = readdirSync(root, {recursive: true, withFileTypes: true}).filter(f => f.isFile() && /\.mdx?$/.test(f.name)).map(f => relative(root, join(f.parentPath, f.name)).split(sep).join('/')).sort();
for (const file of files) {
  const m = /^(.*)\.(en|zh)\.mdx?$/.exec(file);
  if (!m) throw new Error(`content/${file}: the name must end in .en.mdx or .zh.mdx`);
  try {
    const src = readFileSync(join(root, file), 'utf8').replace(/\r\n/g, '\n'), fm = /^---\n([\s\S]*?\n)?---(?:\n|$)/.exec(src);
    if (!fm) throw new Error('it must start with a block between two --- lines');
    const body = src.slice(fm[0].length).replace(/^import .* from ['"].*\.astro['"];?\n/gm, '');
    const {default: Page} = await evaluate(body, {...runtime, Fragment, remarkPlugins: [gfm, smarty]});
    out.push({path: m[1].replace(/\/index$/, ''), folder: /\/index$/.test(m[1]), lang: m[2], meta: parse(fm[1] || "") || {}, html: renderToStaticMarkup(h(Page, {components: parts(m[2])}))});
  } catch (e) {
    console.error(`\ncontent/${file}: ${e.reason || e.message}${e.line ? ` (line ${e.line} below the header)` : ''}\n`);
    process.exit(1);
  }
}
writeFileSync(process.argv[2], JSON.stringify(out));
console.log(out.length, 'texts');
