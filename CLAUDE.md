# CLAUDE.md — работа с сайтом 7expeditions.com

Репозиторий = живой сайт: пуш в `main` Render выкладывает сам за 1–2 минуты. О компании, зонах и доске задач — «7 Expeditions: о проекте» на Drive; здесь только сайт.

## Кто что делает
- Тексты страниц (новые и правки) — зона `texts`: карточка на доске сервера, порядок в `/opt/data/fedor/INTAKE.md`. В код текст попадает уже вычитанным. Слова владельца дословно не переписывать.
- Страницы под группы (лендинги) — зона `landing` (Линда), порядок в `/opt/data/landing/INTAKE.md`. После пуша живую страницу проверяет профиль `landing-audit`: его запускает Линда (`run.sh page-audit`).
- Остальное (код, вёрстка, цветные и белые страницы) — зона `claude`: карточка исполнителю `claude`, порядок в `/opt/data/claude/INTAKE.md`. До пуша дифф проверяет помощник, который правку не делал; живую страницу после пуша проверяет сам исполнитель.
- Факты, цифры, названия — только от владельца или из первоисточника. Нет факта — нет блока; ничего не выдумывать.
- К владельцу — только деньги, ключи и доступы. Разрешения на пуш не спрашивать: сделал, запушил, сообщил.

## Порядок правки
1. Минимальный дифф под задачу, ничего «заодно». Палитру, шрифты, структуру блоков и чужие тексты попутно не трогать.
2. Правил белую страницу — `python3 tools/ru/build.py`. Всегда — `npm run build` без ошибок (Node из `.node-version`). Посмотреть локально: `npx astro preview`.
3. `git fetch origin main && git rebase origin/main`, пуш в `main`. Секретов в репозитории нет никогда, `.gitignore` не ослаблять.
4. Проверить живую страницу: она и её картинки отдают 200 и в HTML уже новое. Cloudflare держит старую версию до 5 минут.
5. Владельцу одной-двумя строками: что изменилось и ссылка.

Откат — `git revert` нужных коммитов и пуш в `main`: история `main` хранит каждое прежнее состояние сайта. Поэтому историю `main` не переписывать (`push --force` нельзя) и веток на GitHub не создавать: удалить их может только владелец.

## Страницы
Два уровня: главная → «Экспедиции» `/expeditions/` → страница экспедиции. Адреса английские; прежние адреса (транслит, старые разделы) — переадресации: `REDIRECTS` в `tools/ru/build.py` и `src/pages/fishing/`.

| Вид | Страницы | Где править |
|---|---|---|
| Цветные (Astro) | главная, `/expeditions/`, `/about/`, `/en/`, 404, служебный `/catalogue/` | `src/pages/…`, стили `src/styles/home.css` |
| Белые «Репортаж» | экспедиции `/fraser-tofino/`, `/heli-ski/`, `/sturgeon-day/`, `/zambia/` (образец страницы-репортажа, закрыта, по ссылке); статьи `/articles/`, `/white-sturgeon/`, `/what-is-heli-ski/`; `/faq/`; заглушки | тексты `tools/ru/content/`, свойства `PAGES` в `tools/ru/build.py`, стили `public/avtorskie-tury/assets/ru.css`; подробности в `tools/ru/README.md` |
| Лендинги под группы | `/expeditions/<адрес>/` | `src/content/landings/<адрес>.yaml` |
| Старые лендинги как есть | `public/expeditions/<адрес>/index.html` (alberta-rockies-indigenous, alberta-rockies-alaska-indigenous, tuna-chinook-2027-21g, northeast-us-tuna-chinook) | готовый HTML |

- Собранные белые страницы `public/<адрес>/index.html` руками не править: их пишет `build.py`. Имена файлов в `tools/ru/content/` остались транслитом.
- Список и порядок экспедиций — `src/data/expeditions.json` (плитки — `src/components/ExpTiles.astro`). `"stub": true` — заглушка, `"hidden": true` — скрыта; ни те ни другие в список не выводятся. Сейчас скрыта `/sturgeon-day/`.
- Главная: три экрана-примера — массив `screens` в `src/pages/index.astro` (подпись — `note`); третий, «Экспедиция под заказ», ведёт в `/expeditions/`, пока у неё нет страницы. JSON-LD главной — `src/data/home.jsonld`.
- Верх и подвал одинаковы на цветных и белых страницах, но заданы дважды: `src/components/SiteMenu.astro` + `home.css` и `SECTIONS`, `FOOT`, `header()`, `footer()` в `build.py` + `ru.css`. Менять в обоих местах; боковое поле тоже (`--side` в `tokens.css` = `--pad` в `ru.css`). «Партнёрам» `/partners/` убрана из подвала, пока она заглушка.
- Таблицу `/catalogue/` (`src/data/catalogue.html`) ведут руками: добавил, закрыл или убрал страницу — поправь строку.
- Имя компании на сайте — «Семь экспедиций», на `/en/` — Seven Expeditions. Лендинги пока ставят во вкладку и превью «7 Expeditions» (`Head.astro`).

## Оформление
- Цветные страницы и лендинги: палитра #F1EDE4 / #221E18 / #8A8071 / #CFC8BA и отступы — `src/styles/tokens.css`. Белые: #fff / #111 в `ru.css`, фото делает чёрно-белыми фильтр.
- Шрифт цветных и белых страниц — Geologica со своего сервера (`public/avtorskie-tury/assets/fonts`; в `Base.astro` это `fonts="geo"`). Лендинги — Prata и Golos Text из Google Fonts (в `Base.astro` по умолчанию).
- Скорость — актив: не добавлять CSS, JS, шрифты и запросы; целевой LCP около 1 с.
- Видео хиро (`public/assets/hero.mp4`): без звуковой дорожки, H.264 yuv420p, ≤ 6 МБ, poster обязателен.

## Поиск
- Открыты: главная, `/expeditions/`, `/about/`, `/en/`, `/fraser-tofino/`, `/heli-ski/`, `/white-sturgeon/`, `/what-is-heli-ski/`, `/faq/`, `/articles/`, `/sturgeon-day/` (в меню и списках её нет, пока не решено место; владелец, 15.12.2026). Остальное закрыто: заглушки, лендинги, служебные.
- Белую страницу открывает `index=True` в `PAGES`; лендинг закрыт, пока в YAML нет открывающего `robots`.
- Карту сайта после сборки пишет `tools/sitemap.mjs`: в ней только открытые страницы.
- Открыл страницу — отправь её в IndexNow: `curl "https://api.indexnow.org/indexnow?url=https://7expeditions.com/<адрес>/&key=b6a9ccfa06d13dead87abf7bed65326d"` (ключ лежит в `public/`).
- JSON-LD, meta и alt должны совпадать с тем, что на странице: поменялись факты — поправь и их; после правки JSON-LD должен разбираться без ошибок.

## Лендинг
- Содержание — `src/content/landings/<адрес>.yaml` (имя файла = адрес), схема полей — `src/content.config.ts`, разметка — `src/components/landing/*`, стили — `src/styles/landing.css`.
- Образцы: `src/content/examples/example-min.yaml` и `example-max.yaml`. Порядок: обложка, анонс по дням, карта, «Почему именно сюда», программа. Сборка проверяет их, но на сайт не кладёт; посмотреть: `KEEP_EXAMPLES=1 npm run build`, страницы `/x-examples/<имя>/`.
- Шапка: `title`, `description`, `robots`, `canonical`, `og` (`title`, `description`, `image` — полный адрес, `locale`), `jsonld`, `favicon: false` — без фавикона. Имя компании во вкладку, в превью и поверх обложки ставит шаблон: в `title` и `og.title` его не пишут.
- Блоки: `cover`, `lead`, `summary`, `map`, `why`, `heading`, `day`, `photo` (mods: portrait, fit, wide), `trio`, `diptych` (панель без `pic` — подложка, `full: true` — фото целиком), `notes`, `placeholder`. Контакт и подвал добавляет шаблон.
- Сборка падает, если:
  - первый блок не `cover`; в `diptych` не 1–3 панели; в `trio` не 3 фото;
  - файла фото (`src`, `m`, карта, `og.image`) нет в `src/media` или `public`;
  - между двумя фото-блоками (`cover`, `photo`, `trio`, `diptych`, `map`, `placeholder`) больше двух абзацев. Считаются абзацы `day`, `notes`, `summary`, `lead`; не считаются заголовки, подписи, `stay`, `why`;
  - не заполнены `description`, `canonical`, `og.title`, `og.description`, `og.image`;
  - страница тяжелее 10 МБ (HTML + самый крупный вариант каждого фото).
- Сборка предупреждает, если нет блока `why` или остались `placeholder`. Четыре прежних лендинга (`LEGACY` в `src/lib/rules.ts`) вместо ошибок получают предупреждения, и имени компании шаблон им не ставит.
- Фото лендинга: `src/media/expeditions/<адрес>/img/…`, в YAML пишется адрес на сайте `/expeditions/<адрес>/img/…`. Не больше 1600 px по длинной стороне, jpeg качество около 78. `m` — отдельный кадр для телефона, `pos`/`mpos` — точка кадра. Webp разных ширин делает Astro, оригиналы копируются в `dist` по тем же адресам.

## Фото остальных страниц
- Белые: `public/avtorskie-tury/img/<имя>-800.webp` и `-1600.webp`.
- Главная: `src/media/assets/`.
- alt у любого фото содержательный, с географией по факту кадра.

Отвечать по-русски, коротко, по делу.
