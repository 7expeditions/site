// Яндекс Метрика: после сборки ставит счётчик на страницы, открытые для поиска (список берёт из dist/sitemap.xml).
// Закрытые страницы и лендинги групп не считаем. Вебвизора и карты кликов нет: клиенты ценят закрытость.
// Цели (WhatsApp, Telegram, почта) заведены в самой Метрике и работают через trackLinks. Владелец, 22.12.2026.
// Европа (по часовому поясу браузера, без запросов наружу): сначала плашка, счётчик только после «Да».
// Остальные плашку не видят; на /privacy/ её нет, там кнопка. Выбор — localStorage 'ym-ok' (1 / 0), меняется кнопкой на /privacy/ (COOKIE_BTN в tools/ru/build.py).
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
const ID = 115266896;
const SITE = 'https://7expeditions.com';
const DIST = 'dist';
// Пояс не определился — тоже спрашиваем.
const ASK = String.raw`/^$|^UTC$|^Etc\/UTC$|^(CET|MET|EET|WET|GB|Eire|Portugal|Poland|Iceland)$|^Europe\/(?!Moscow|Kaliningrad|Samara|Saratov|Ulyanovsk|Astrakhan|Volgograd|Kirov|Simferopol|Minsk|Istanbul)|^Atlantic\/(Reykjavik|Canary|Madeira|Azores|Faroe|Faeroe)|^Asia\/(Nicosia|Famagusta)|^Africa\/Ceuta|^Arctic\//`;
const code = en => {
  const t = en
    ? ['Cookies', 'May we count visits with Yandex Metrica cookies?', '/privacy/#en', 'Details', 'Yes', 'No']
    : ['Cookies', 'Можно считать посещения с помощью cookies Яндекс Метрики?', '/privacy/', 'Подробнее', 'Да', 'Нет'];
  const btn = 'font:inherit;color:inherit;background:none;border:1px solid #999;border-radius:0;padding:7px 12px;cursor:pointer';
  const bar = `<span style="flex:1 1 170px;min-width:0">${t[1]} <a href="${t[2]}" style="color:inherit">${t[3]}</a></span><button type="button" style="${btn}">${t[4]}</button><button type="button" style="${btn}">${t[5]}</button>`;
  return `<script>(function(){var v=null,z='';try{v=localStorage.getItem('ym-ok')}catch(e){}try{z=Intl.DateTimeFormat().resolvedOptions().timeZone||''}catch(e){}
function go(){(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js?id=${ID}','ym');ym(${ID},'init',{referrer:document.referrer,url:location.href,clickmap:false,webvisor:false,accurateTrackBounce:true,trackLinks:true})}
if(v==='0')return;if(v==='1'||!${ASK}.test(z))return go();
addEventListener('DOMContentLoaded',function(){if(document.getElementById('ym-btn'))return;var d=document.createElement('div');d.id='ym-ask';d.setAttribute('role','region');d.setAttribute('aria-label','${t[0]}');
d.style.cssText='position:fixed;z-index:60;left:12px;bottom:'+(innerWidth<768?92:12)+'px;box-sizing:border-box;width:calc(100% - 24px);max-width:440px;display:flex;flex-wrap:wrap;gap:10px;align-items:center;padding:12px 14px;background:#fff;color:#111;border:1px solid #ddd;font:400 13px/1.45 Geologica,sans-serif';
d.innerHTML='${bar}';document.body.appendChild(d);var b=d.querySelectorAll('button');
function set(x){try{localStorage.setItem('ym-ok',x)}catch(e){}d.remove();if(x==='1')go()}
b[0].onclick=function(){set('1')};b[1].onclick=function(){set('0')}})})();</script>\n`;
};
const pages = [...readFileSync(join(DIST, 'sitemap.xml'), 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1].slice(SITE.length));
if (!pages.includes('/privacy/')) pages.push('/privacy/');  // закрыта от поиска, но кнопке отказа нужен счётчик
for (const p of pages) {
  const file = join(DIST, p, 'index.html');
  const html = readFileSync(file, 'utf8');
  if (html.split('</head>').length !== 2) throw new Error(`${p}: нужен ровно один </head>, счётчик Метрики не поставлен`);
  writeFileSync(file, html.replace('</head>', () => code(/<html[^>]*lang="en"/.test(html)) + '</head>'));
}
console.log(`Метрика: ${pages.length} страниц`);
