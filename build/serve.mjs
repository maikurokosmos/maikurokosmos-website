// Shows site/ on your own computer, with the same address rules as Vercel: node build/serve.mjs [port]
import http from 'node:http';
import {readFileSync, existsSync, statSync, createReadStream} from 'node:fs';
import {join, normalize} from 'node:path';
const root = join(import.meta.dirname, '..'), site = join(root, 'site'), rules = JSON.parse(readFileSync(join(root, 'vercel.json'))).redirects, port = +process.argv[2] || 4321;
const types = {html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', svg: 'image/svg+xml', webp: 'image/webp', png: 'image/png', woff2: 'font/woff2', ico: 'image/x-icon', webmanifest: 'application/manifest+json'};
http.createServer((q, r) => {
  const u = new URL(q.url, 'http://x'), go = to => { r.writeHead(307, {location: to}); r.end(); };
  let p; try { p = normalize(decodeURIComponent(u.pathname)).replaceAll('\\', '/'); } catch { p = '/404'; }
  for (const d of rules) {
    const m = new RegExp('^' + d.source.replace('/:path*', '(?:/(?<path>.*))?').replace(':name', '(?<name>[^/]+)') + '$').exec(p);
    if (m) return go(d.destination.replace(/:path\*|:name/g, k => m.groups?.[k.replace(/[:*]/g, '')] ?? ''));
  }
  if (p !== '/' && p.endsWith('/')) return go(p.slice(0, -1) + u.search);
  if (p.endsWith('.html')) return go((p.replace(/(\/index)?\.html$/, '') || '/') + u.search);
  const f = [p, p + '.html', p + '/index.html'].map(x => join(site, x)).find(x => existsSync(x) && statSync(x).isFile());
  r.writeHead(f ? 200 : 404, {'content-type': types[(f || '.html').split('.').pop()] || 'application/octet-stream'});
  createReadStream(f || join(site, '404.html')).pipe(r);
}).listen(port, () => console.log(`http://localhost:${port}`));
