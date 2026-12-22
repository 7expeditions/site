// Яндекс Метрика: после сборки ставит счётчик на страницы, открытые для поиска (список берёт из dist/sitemap.xml).
// Закрытые страницы и лендинги групп не считаем. Вебвизора и карты кликов нет: клиенты ценят закрытость.
// Цели (WhatsApp, Telegram, почта) заведены в самой Метрике и работают через trackLinks. Владелец, 22.12.2026.
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const ID = 115266896;
const SITE = 'https://7expeditions.com';
const DIST = 'dist';
const CODE = `<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=${ID}','ym');ym(${ID},'init',{referrer:document.referrer,url:location.href,clickmap:false,webvisor:false,accurateTrackBounce:true,trackLinks:true});</script>\n`;
const pages = [...readFileSync(join(DIST, 'sitemap.xml'), 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1].slice(SITE.length));
for (const p of pages) {
  const file = join(DIST, p, 'index.html');
  const html = readFileSync(file, 'utf8');
  if (html.split('</head>').length !== 2) throw new Error(`${p}: нужен ровно один </head>, счётчик Метрики не поставлен`);
  writeFileSync(file, html.replace('</head>', () => CODE + '</head>'));
}
console.log(`Метрика: ${pages.length} страниц`);
