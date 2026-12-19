# CLAUDE.md — работа с сайтом 7expeditions.com

Репозиторий = живой сайт: пуш в `main` Render выкладывает сам за 1–2 минуты. О компании и доске задач — «7 Expeditions: о проекте» на Drive, кто за какую зону отвечает — живой список на сервере (`GET /api/profiles`). Здесь только сайт.

## Правила
- Тексты страниц — зона `texts`, лендинги — зона `landing`. Текст попадает в код уже вычитанным; слова владельца дословно не переписывать.
- Факты, цифры, названия — только от владельца или из первоисточника. Нет факта — нет блока.
- Разрешения на пуш не спрашивать: сделал, запушил, сообщил.

## Порядок правки
1. Минимальный дифф под задачу, ничего «заодно». Палитру, шрифты, структуру блоков и чужие тексты попутно не трогать.
2. Правил белую страницу — `python3 tools/ru/build.py`. Всегда — `npm run build` без ошибок (Node из `.node-version`). Правила лендингов сборка проверяет сама и пишет, что не так.
3. Дифф до пуша проверяет тот, кто правку не делал. `git fetch origin main && git rebase origin/main`, пуш в `main`. Секретов в репозитории нет никогда, `.gitignore` не ослаблять.
4. Живая страница и её картинки отдают 200, в HTML уже новое. Cloudflare держит старую версию до 5 минут.
5. Владельцу одной-двумя строками: что изменилось и ссылка.

Откат — `git revert` нужных коммитов и пуш в `main`. Историю `main` не переписывать (`push --force` нельзя), веток на GitHub не создавать: удалить их может только владелец.

## Где что править
- Цветные страницы (главная, `/expeditions/`, `/about/`, `/en/`, 404) — Astro: `src/pages/…`, стили `src/styles/home.css`.
- Белые страницы (экспедиции, статьи, `/faq/`, заглушки) — сборщик `tools/ru/`: тексты `tools/ru/content/`, свойства `PAGES` в `build.py`, стили `public/avtorskie-tury/assets/ru.css`, подробности в `tools/ru/README.md`. Собранные `public/<адрес>/index.html` пишет `build.py`, руками их не править.
- Лендинги под группы `/expeditions/<адрес>/` — `src/content/landings/<адрес>.yaml`. Поля — `src/content.config.ts`, правила — `src/lib/rules.ts`, разметка — `src/components/landing/*`, стили — `src/styles/landing.css`. Образцы — `src/content/examples/`, посмотреть: `KEEP_EXAMPLES=1 npm run build`, адрес `/x-examples/<имя>/`.
- Страница-рассказ об экспедиции (новый вид, владелец, 17.12.2026): дизайн белых страниц, вместо программы сцены и фото. `/zambia-tigerfish/`, `/fraser-tofino/`, `/great-north/`, `/sturgeon-day/`, `/iceland-heli-ski/`, `/alberta-national-parks/`, `/tuna-chinook/` и `/arnhem-land-barramundi/` — рукописный HTML в `public/<адрес>/index.html`, правится прямо в файле. Сборщик такую страницу не пишет: у `/fraser-tofino/` и `/sturgeon-day/` в `PAGES` стоит `handmade=True`, её текст в `content/` нужен только плиткам других страниц.
- Четыре лендинга готовым HTML, без YAML: правятся прямо в `public/expeditions/<адрес>/index.html`.
- Список и порядок экспедиций — `src/data/expeditions.json` (`"stub": true` — заглушка, `"hidden": true` — скрыта). Главная: экраны — `screens` в `src/pages/index.astro`, JSON-LD — `src/data/home.jsonld`.
- Каталог владельца — только лендинги и страницы туров, которые делаем для клиентов, но не показываем всем (все они закрыты от поиска). Сделал такую страницу — добавь строку в `catalogue.json` репозитория `7expeditions/base`, убрал — убери; раздел (черновик, лендинг, тур) владелец меняет сам. Каталог открывается только после входа: https://office.7expeditions.com/catalogue; прежний `/catalogue/` сайта переадресует туда.
- Адреса английские. Прежний адрес или удалённая страница — переадресация (`REDIRECTS` в `tools/ru/build.py`, `src/pages/fishing/`): хостинг продолжает отдавать удалённые файлы.
- Верх и подвал заданы дважды: `src/components/SiteMenu.astro` + `home.css` и `SECTIONS`, `FOOT`, `header()`, `footer()` в `build.py` + `ru.css`. Менять в обоих местах; боковое поле тоже (`--side` в `tokens.css` = `--pad` в `ru.css`).
- Имя компании — «Семь экспедиций», на `/en/` — Seven Expeditions. Лендинги пока ставят во вкладку и превью «7 Expeditions» (`Head.astro`).

## Оформление
- Палитра и отступы цветных страниц и лендингов — `src/styles/tokens.css`. Белые: #fff / #111 в `ru.css`, фото делает чёрно-белыми фильтр.
- Шрифт цветных и белых страниц — Geologica со своего сервера (`fonts="geo"` в `Base.astro`). Лендинги — Prata и Golos Text из Google Fonts.
- Скорость — актив: не добавлять CSS, JS, шрифты и запросы; целевой LCP около 1 с.
- Видео хиро `public/assets/hero.mp4`: без звуковой дорожки, H.264 yuv420p, ≤ 6 МБ, poster обязателен.

## Фото
- alt у любого фото содержательный, с географией по факту кадра.
- Белые страницы: `public/avtorskie-tury/img/<имя>-800.webp` и `-1600.webp`. Главная: `src/media/assets/`.
- Лендинги: `src/media/expeditions/<адрес>/img/…`, в YAML — адрес на сайте `/expeditions/<адрес>/img/…`. Не больше 1600 px по длинной стороне, jpeg качество около 78. `m` — отдельный кадр для телефона, `pos`/`mpos` — точка кадра.

## Поиск
- Белую страницу открывает `index=True` в `PAGES`; лендинг закрыт, пока в YAML нет открывающего `robots`. Карту сайта из открытых страниц пишет `tools/sitemap.mjs` после сборки.
- Открыл страницу — отправь её в IndexNow: `curl "https://api.indexnow.org/indexnow?url=https://7expeditions.com/<адрес>/&key=b6a9ccfa06d13dead87abf7bed65326d"` (ключ лежит в `public/`).
- JSON-LD, meta и alt совпадают с тем, что на странице: поменялись факты — поправь и их; JSON-LD после правки должен разбираться без ошибок.
