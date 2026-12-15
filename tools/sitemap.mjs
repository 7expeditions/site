// Карта сайта собирается после сборки из dist/: в неё входят только страницы, открытые для поиска
// (нет noindex в meta robots, нет переадресации, не закрыты в robots.txt). Открыли или закрыли страницу — карта меняется сама.
// lastmod — dateModified из JSON-LD страницы, если он есть. Владелец, 15.12.2026.
import { readFileSync, writeFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join } from 'node:path';
const SITE = 'https://7expeditions.com';
const DIST = 'dist';
const disallow = readFileSync(join(DIST, 'robots.txt'), 'utf8').split('\n')
  .filter(l => l.startsWith('Disallow:')).map(l => l.slice(9).trim()).filter(Boolean);
const urls = [];
(function walk(dir, rel) {
  for (const f of readdirSync(dir)) {
    const p = join(dir, f);
    if (statSync(p).isDirectory()) { walk(p, rel + f + '/'); continue; }
    if (f !== 'index.html') continue;
    const url = rel;
    if (disallow.some(d => url.startsWith(d))) continue;
    const head = readFileSync(p, 'utf8').split('</head>')[0];
    const robots = (head.match(/<meta[^>]+name="robots"[^>]+content="([^"]*)"/i) || [])[1] || '';
    if (/noindex/i.test(robots) || /http-equiv="refresh"/i.test(head)) continue;
    const mod = (head.match(/"dateModified":\s*"([0-9-]{10})/) || [])[1];
    urls.push({ loc: SITE + url, mod });
  }
})(DIST, '/');
urls.sort((a, b) => a.loc.length - b.loc.length || a.loc.localeCompare(b.loc));
const xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
  + urls.map(u => `  <url><loc>${u.loc}</loc>${u.mod ? `<lastmod>${u.mod}</lastmod>` : ''}</url>`).join('\n')
  + '\n</urlset>\n';
writeFileSync(join(DIST, 'sitemap.xml'), xml);
console.log(`sitemap.xml: ${urls.length} страниц`);
