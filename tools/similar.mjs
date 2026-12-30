// Похожие экспедиции в конце каждой страницы экспедиции (владелец, 22.12.2026). Руками ссылки не ведём:
// после сборки берём src/data/expeditions.json, сначала тот же kind (Рыбалка, Хели-ски, Путешествие), потом остальные, по кругу от текущей.
// Новая запись в expeditions.json сама появляется в блоках, скрытые и заглушки не показываем. На самой скрытой странице блок есть.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const COUNT = 3;
const list = JSON.parse(readFileSync('src/data/expeditions.json', 'utf8')).filter(e => !e.stub);
const esc = s => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
const src = (n, w) => `/avtorskie-tury/img/${n}-${w}.webp`;
const CSS = `<style>.sim{padding:clamp(56px,6vw,96px) 0 0}.sim .g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.sim .g a{text-decoration:none;color:var(--ink)}.sim img{width:100%;height:auto;aspect-ratio:4/3;object-fit:cover;display:block}.sim .g span{display:block;margin-top:14px;font:500 18px/1.3 var(--sans)}
.sim .g a:hover span{text-decoration:underline;text-underline-offset:4px}.sim .t{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:10px 32px;margin-bottom:28px}.sim h2{font:500 clamp(24px,2.2vw,32px)/1.2 var(--sans);letter-spacing:-.015em;margin:0}.sim .t a{font:400 15px var(--sans);color:var(--ink)}
@media(max-width:700px){.sim .g{grid-template-columns:1fr;gap:14px}.sim .g a{display:grid;grid-template-columns:40% 1fr;gap:16px;align-items:center}.sim .g span{margin:0;font-size:17px}}</style>`;
list.forEach((e, i) => {
  const rest = [...list.slice(i + 1), ...list.slice(0, i)].filter(x => !x.hidden);
  const pick = [...rest.filter(x => x.kind === e.kind), ...rest.filter(x => x.kind !== e.kind)].slice(0, COUNT);
  const file = join('dist', e.url, 'index.html');
  const html = readFileSync(file, 'utf8');
  if (html.split('</main>').length !== 2) throw new Error(`${e.url}: нужен ровно один </main>, похожие экспедиции не поставлены`);
  const tiles = pick.map(x => `<a href="${x.url}"><img class="ph" src="${src(x.img, 800)}" alt="${esc(x.alt)}" width="800" height="600" loading="lazy" decoding="async"><span>${esc(x.name)}</span></a>`).join('');
  const block = `${CSS}<section class="sim"><div class="wrap"><div class="t"><h2>Ещё примеры экспедиций</h2><a href="/expeditions/">Все экспедиции</a></div><div class="g">${tiles}</div></div></section>\n`;
  writeFileSync(file, html.replace('</main>', () => block + '</main>'));
});
console.log(`Похожие экспедиции: ${list.length} страниц`);
