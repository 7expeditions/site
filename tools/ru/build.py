#!/usr/bin/env python3
"""Собирает белые страницы сайта (дизайн «Репортаж») из текстов в tools/ru/content/: разделы, поездки, статьи.
Страницы пишутся в public/<адрес>/index.html; в public/avtorskie-tury/ лежат общие фото, стили и шрифт.

Запуск из корня репозитория: python3 tools/ru/build.py
Тексты страниц — content/<имя>.txt (сверху title/description, после --- текст),
свойства страниц и меню — ниже в PAGES, SECTIONS, FOOT, TILES.

Разметка текста:
  # Заголовок H1 / SUB: строка под ним / LEAD: абзац на фото
  ## Подзаголовок раздела
  - пункт списка ("- Название: значение" в разделе «Коротко» даёт плашку фактов под фото)
  Утро. текст          (в разделе «Как проходит день» — шаги дня на линии)
  День 1. текст        (дни программы)
  IMG: файл | подпись  /  GALLERY: файл | подпись ; файл | подпись
  КАРТОЧКА: название + строка текста + META: дни | сезон   (плитки на главной)
  REVIEW: 0            (отзыв из REVIEWS)  /  REVIEWS (все отзывы)
  ## Частые вопросы    (строка с «?» в конце — вопрос, дальше ответ)
  [текст](/адрес/), **жирный**
Фото — public/avtorskie-tury/img/<имя>-800.webp и -1600.webp, стили и шрифт — public/avtorskie-tury/assets/.
"""
import html, json, os, re, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONTENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'content')
SITE = 'https://7expeditions.com'
WA = '17788553539'
UPDATED = 'декабрь 2026'
UPDATED_ISO = '2026-12-08'
CSS_V = '13'

# Дизайн v4 «Репортаж» (9.12.2026): белый фон, чёрный текст, все фото чёрно-белые (фильтр в ru.css), шрифт Geologica.
# Первый экран: заголовок и кнопка, под ними фото во всю ширину с подписью (подпись = alt), под фото вводный абзац.
# У страницы поездки layout — порядок разделов и их макеты;
# раздел, которого нет в layout, выводится простым макетом, так что новый текст не пропадёт.

# Верх один на весь сайт (владелец, 13.12.2026): название прописными с разрядкой слева, меню по центру, WhatsApp и Telegram словами справа;
# подвал: слева страницы столбиком, справа связь. Тот же вид на цветных страницах: src/components/SiteMenu.astro и src/styles/home.css.
# Структура сайта (владелец, 12.12.2026): разделов нет. Меню: «Экспедиции» (один список всего, что мы делаем) и «О нас».
# Статьи и частые вопросы — в подвале («Партнёрам» вернуть, когда страница будет готова). То же меню и подвал на цветных страницах: src/components/SiteMenu.astro.
# Список экспедиций (порядок плиток, заглушки) — src/data/expeditions.json; сама страница списка — src/pages/expeditions/index.astro.
SECTIONS = [('Экспедиции', '/expeditions/'), ('О нас', '/about/')]
FOOT = [('Статьи', '/articles/'), ('Частые вопросы', '/faq/')]  # «Партнёрам» вернуть, когда страница будет готова (15.12.2026)
BRAND = 'Семь экспедиций'
FOOT_LINE = 'Семь экспедиций · Ванкувер, Британская Колумбия, Канада · с 2009 года'
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": BRAND, "url": SITE + "/"}

STATS = [  # число и слова при нём — дословно из текста справки
    ('118', 'лет', 'возраст самого старого осетра нижнего Фрейзера', '1', ''),
    ('3 - 4', 'м', 'рыба длиной от 3 до 4 метров на нижнем Фрейзере изредка ещё попадается', '1', ''),
    ('53 500', '', 'по оценке на 2024 год, на изучаемом участке нижнего Фрейзера живёт около 53 500 рыб', '3', ''),
    ('1994', '', 'с этого года белого осетра в Британской Колумбии только отпускают', '9', ''),
]


PAGES = {
    'stati': dict(short='Статьи', path='public/articles/index.html', url='/articles/', kind='hub', section=None, hero=None,
        related=['/white-sturgeon/', '/what-is-heli-ski/'], wa='страницы «Статьи»', index=True),
    'voprosy': dict(short='Частые вопросы', path='public/faq/index.html', url='/faq/', kind='faq', section=None, hero=None,
        wa='страницы «Частые вопросы»', index=True, updated_iso='2026-12-11'),
    'osetr-na-den': dict(short='Осётр на один день', path='public/sturgeon-day/index.html', url='/sturgeon-day/', section='/expeditions/', crumb=('Экспедиции', '/expeditions/'),
        hero='osetr-troe-gory', hero_alt='Трое в реке Фрейзер держат крупного белого осетра, за ними горы со снегом',
        cta_img='vyvazhivanie-vershina', related=['/fraser-tofino/', '/white-sturgeon/'],
        wa='«Рыбалка на осетра на один день»', hero_y='62%', updated_iso='2026-12-09',
        brief_cta='Вадим Рубинов, Ванкувер. Возим гостей на Фрейзер с 2009 года.',
        measure=dict(img='osetr-gigant', alt='Рыболов стоит в реке Фрейзер рядом с огромным белым осетром', big='3,20', unit='м',
                     say='Самый крупный осётр, которого поймали наши гости', fish=320, man=180),
        itinerary=['Ванкувер', 'Река Фрейзер', 'Мишн', 'Хоуп'],
        layout=[('measure', 'белый осётр'), ('steps', 'как проходит день'), ('deep_gallery', 'правила'), ('calendar', 'когда ехать'),
                ('cols', ['кому подходит', 'что взять с собой']), ('faq', 'частые вопросы'), ('related', 'больше одного дня')],
        index=True),  # открыта для поиска, но в меню и списках её нет, пока не решено её место (владелец, 15.12.2026)
    'freyzer-tofino': dict(short='Неделя: Фрейзер и Тофино', path='public/fraser-tofino/index.html', url='/fraser-tofino/', section='/expeditions/', crumb=('Экспедиции', '/expeditions/'),
        hero='kanyon-dzhet', hero_alt='След лодки с водомётом в каньоне Фрейзера, удилища на корме, горы и облака',
        cta_img='tofino-bereg', related=['/heli-ski/', '/white-sturgeon/'],
        wa='«Неделя рыбалки: Фрейзер и Тофино»', index=True,
        layout=[('map', ''), ('bento', 'река', dict(label='Дни 1 - 4')), ('bento', 'океан', dict(light=True, label='Дни 5 - 7')),
                ('days', 'программа по дням'), ('cols', ['что можно поменять', 'почему'], dict(light=False))]),
    # Образец страницы экспедиции «Репортаж»: страница настроения, без расписания и «что входит» (владелец, 17.12.2026).
    # Закрыта от поиска и не стоит в списках, владелец смотрит по ссылке. Фото от лоджей и отелей с разрешения владельца (17.12.2026).
    'zambiya': dict(short='Замбия: тигровая рыба', path='public/zambia/index.html', url='/zambia/', section='/expeditions/', crumb=('Экспедиции', '/expeditions/'),
        hero='zambia-rybolov-gory', hero_alt='Рыболов с тигровой рыбой на Замбези, за ним горы на том берегу', hero_pos='70% 45%',
        cta_img='zambia-uzhin-bush', related=['/fraser-tofino/', '/heli-ski/'],
        wa='«Замбия: тигровая рыба»', updated_iso='2026-12-17', brief_last=True,
        measure=dict(img='zambia-tigr-lodka', alt='Рыболов в лодке держит тигровую рыбу, Нижний Замбези', big='7', unit='кг', say='Столько весит удачный трофей. Рекорд - 11.'),
        layout=[('chapter', 'сначала водопад'), ('measure', 'теперь рыба'), ('bento', 'лодж на берегу'), ('bento', 'день без удочек', dict(light=True)),
                ('chapter', 'финал', dict(notitle=True))]),
    'heliski': dict(short='Хели-ски', path='public/heli-ski/index.html', url='/heli-ski/', section='/expeditions/', crumb=('Экспедиции', '/expeditions/'), updated_iso='2026-12-10',
        hero='heli-vertolet-oblaka', hero_alt='Вертолёт над заснеженной вершиной среди облаков',
        cta_img='heli-sklon-fjord', related=['/what-is-heli-ski/'],
        wa='«Хели-ски туры»', index=True, itinerary=['Британская Колумбия', 'Аляска', 'Исландия', 'Камчатка'],
        layout=[('plain', 'где кататься'), ('plain', 'как идут дни'),
                ('photo_split', 'свой вертолёт', dict(img='heli-vertolet-sneg', alt='Вертолёт для хелиски на снежном склоне под вершиной')),
                ('plain', 'наш опыт'), ('plain', 'логистика'), ('faq', 'частые вопросы'), ('sources', 'источники')]),
    'belyy-osetr': dict(short='Белый осётр', path='public/white-sturgeon/index.html', url='/white-sturgeon/', section=None, crumb=('Статьи', '/articles/'),
        hero='osetr-osen', hero_alt='Трое рыболовов в реке Фрейзер держат огромного белого осетра перед отпуском',
        related=['/fraser-tofino/'], updated_iso='2026-12-09',
        wa='справки «Белый осётр реки Фрейзер»', index=True, article=True, stats=STATS,
        about={"@type": "Thing", "name": "Белый осётр", "alternateName": "Acipenser transmontanus",
               "sameAs": ["https://en.wikipedia.org/wiki/White_sturgeon"]}),
    'chto-takoe-heli-ski': dict(short='Что такое хели-ски', path='public/what-is-heli-ski/index.html', url='/what-is-heli-ski/', section=None, crumb=('Статьи', '/articles/'),
        hero='heli-pukhlyak', hero_alt='Лыжник в глубоком снегу на крутом склоне', updated_iso='2026-12-10',
        wa='статьи «Что такое хели-ски»', index=True, article=True,
        about={"@type": "Thing", "name": "Хели-ски", "alternateName": ["хелиски", "heli-skiing"],
               "sameAs": ["https://en.wikipedia.org/wiki/Heliskiing"]}),
}

# Плитки поездок (главная и «ещё поездки»)
# Заглушки (владелец, 12.12.2026: «если чего-то не хватает, ставь заглушки»): экспедиции с "stub": true
# в src/data/expeditions.json и страница «Партнёрам». Появился настоящий текст — убрать "stub" из списка,
# страницу завести в PAGES с текстом в content/.
T_EXP = ['Что это было: место, рыба или маршрут', 'Свои фото и ролик', 'Как это устроено и что можно поменять', 'Частые вопросы']
EXPEDITIONS = json.load(open(os.path.join(ROOT, 'src/data/expeditions.json'), encoding='utf-8'))
STUBS = [(e['url'], 'экспедиция', e['name'], ('Экспедиции', '/expeditions/'), T_EXP, []) for e in EXPEDITIONS if e.get('stub')] + [
    ('/partners/', 'страница для партнёров', 'Партнёрам', None,
     ['Кто мы: одна страница для банка, консьержа, клуба', 'Примеры поездок без цен', 'Как мы работаем с партнёром', 'Контакт для партнёров'], []),
]
STUB_URLS = {x[0] for x in STUBS}
for _u, _kind, _name, _crumb, _will, _rel in STUBS:
    PAGES['stub' + _u.strip('/').replace('/', '-')] = dict(
        short=_name, path='public' + _u + 'index.html', url=_u, kind='stub', section=_crumb[1] if _crumb else None, crumb=_crumb, hero=None,
        stub=dict(kind=_kind, will=_will), related=_rel, wa=f'страницы «{_name}»', index=False, trip=False)


def stub_doc(meta):
    """Текст страницы-заглушки: название и пометка, что содержания пока нет."""
    n = meta['short']
    return dict(title=f'{n} (заглушка)', description=f'Заглушка: {meta["stub"]["kind"]}. Содержания пока нет.', h1=n,
                sub=f'Заглушка: {meta["stub"]["kind"]}', lead='', sections=[])


TILES = {
    '/sturgeon-day/': dict(img='vyvazhivanie-gid', alt='Рыболов в лодке вываживает осетра, гид подсказывает, впереди горы со снегом'),
    '/fraser-tofino/': dict(img='tofino-ostrova-gora', alt='Залив Клейоквот у Тофино: острова с лесом и гора в облаках'),
    '/white-sturgeon/': dict(img=None, alt=''),
    '/what-is-heli-ski/': dict(img='heli-lyzhnik', alt='Лыжник на склоне под скалистой вершиной'),
    '/heli-ski/': dict(img='heli-vertolet-sneg', alt='Вертолёт для хелиски на снежном склоне под вершиной'),
    '/faq/': dict(img=None, alt=''),
    '/kanada/': dict(img='osetr-pyatero', alt='Пятеро в реке Фрейзер держат огромного белого осетра, за ними лес и горы, у берега лодка'),
    '/rybalka/': dict(img='vyvazhivanie-kanyon', alt='Вываживание осетра в каньоне у Хоупа'),
    '/expeditions/': dict(img='ekspeditsiya-lager', alt='Палаточный лагерь экспедиции на берегу океана с чёрным вулканическим песком'),
}

REVIEWS = [  # настоящие отзывы со страницы /we-speak-russian, дословно; ссылка только проверенная (8.12.2026)
    dict(text='Очень понравилось. За 6 часов поймали 6 осетров. Причем последний был «нечипованный» и просто огромный. Большое спасибо Вадиму за профессиональное отношение к проведению рыбалки.',
         who='Гедзь Геннадий, май 2018, компания друзей, 2 человека', src=None),
    dict(text='С огромным удовольствием порыбачили в компании друзей и Вадима на р.Фрейзер и в Тофино на острове Ванкувер. Остров покарил девственной природой,невероятный океан и отдых в горячих источниках. Посетили столицу Британской Колумбии г.Виктория. Сады Бутчера не оставили равнодушными даже мужчин) Спасибо большое Вадиму и его команде за организацию нашего путешествия. Вернемся ещё.',
         who='Ольга, Тарту, Эстония, сентябрь 2017',
         src='https://www.tripadvisor.ca/ShowUserReviews-g154943-d12231205-r539677883-Best_Vancouver_Tours-Vancouver_British_Columbia.html'),
    dict(text='Хочу выразить огромную благодарность Вадиму и всем-всем участвовавшим в организации нашей поездки. Думаю, что судить о той или иной компании можно и нужно по форс-мажорным обстоятельствам (желательно путешествовать без приключений, но жизнь есть жизнь). Так уж получилось, что где-то в переписке вся программа сместилась на один день и выяснилось это в день первой экскурсии… Вадим с коллегами оперативно решили эту проблему, а это не так просто учитывая размер нашей группы. Так что все прошло гладко и оставило наилучшие воспоминания. Ещё раз большое спасибо и удачи в вашем бизнесе!',
         who='Алекс Б., от имени компании из 12 человек, август 2018', src=None),
]

esc = lambda s: html.escape(s, quote=True)


def inline(s):
    s = esc(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', s)
    s = re.sub(r'(?<!["=])(https?://[^\s<]+)', lambda m: f'<a href="{m.group(1)}" rel="nofollow">{m.group(1)}</a>', s)
    return s


def plain(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)


def wa_link(label):
    """Просто открывает чат в WhatsApp, без заготовленного текста (владелец 09.12.2026)."""
    return f'https://wa.me/{WA}'


def picture(name, alt, sizes='100vw', eager=False, style=''):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    st = f' style="{style}"' if style else ''
    return (f'<img src="/avtorskie-tury/img/{name}-1600.webp" srcset="/avtorskie-tury/img/{name}-800.webp 800w, /avtorskie-tury/img/{name}-1600.webp 1600w" '
            f'sizes="{sizes}" alt="{esc(alt)}" {load} decoding="async"{st}>')


def wa_btn(wa, text='Написать в WhatsApp', cls='btn btn-wa'):
    return f'<a class="{cls}" href="{wa}" rel="nofollow">{WA_ICON}{text}</a>'


# ---------- разбор текста ----------
def parse(text):
    head, _, body = text.partition('\n---\n')
    info = dict((k.strip(), v.strip()) for k, v in (l.split(':', 1) for l in head.strip().splitlines() if ':' in l))
    doc = dict(title=info.get('title', ''), description=info.get('description', ''), h1='', sub='', lead='', sections=[])
    cur = dict(title=None, blocks=[], faq=[], cards=[])
    doc['sections'].append(cur)
    lines = [l.rstrip() for l in body.strip().splitlines()]
    i = 0
    while i < len(lines):
        l = lines[i].strip(); i += 1
        if not l:
            continue
        if l.startswith('# '):
            doc['h1'] = l[2:].strip(); continue
        if l.startswith('SUB:'):
            doc['sub'] = l[4:].strip(); continue
        if l.startswith('LEAD:'):
            doc['lead'] = l[5:].strip(); continue
        if l.startswith('PRE:'):
            doc['pre'] = l[4:].strip(); continue
        if l.startswith('## '):
            cur = dict(title=l[3:].strip(), blocks=[], faq=[], cards=[])
            doc['sections'].append(cur); continue
        t = (cur['title'] or '').lower()
        if t.startswith('частые вопросы') and l.endswith('?'):
            ans = []
            while i < len(lines) and lines[i].strip() and not lines[i].strip().endswith('?') and not lines[i].startswith('## '):
                ans.append(lines[i].strip()); i += 1
            cur['faq'].append((l, ' '.join(ans))); continue
        if l.startswith('КАРТОЧКА:'):
            body_, meta = [], []
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(('КАРТОЧКА:', '## ')):
                x = lines[i].strip(); i += 1
                if x.startswith('META:'):
                    meta = [m.strip() for m in x[5:].split('|') if m.strip()]
                else:
                    body_.append(x)
            cur['cards'].append(dict(title=l[9:].strip(), text=' '.join(body_), meta=meta)); continue
        if l.startswith('REVIEW:'):
            cur['blocks'].append(('review', [int(x) for x in l[7:].split(',')])); continue
        if l == 'REVIEWS':
            cur['blocks'].append(('review', list(range(len(REVIEWS))))); continue
        if l.startswith('IMG:'):
            n, a = [x.strip() for x in l[4:].split('|', 1)]
            cur['blocks'].append(('img', (n, a))); continue
        if l.startswith('GALLERY:'):
            cur['blocks'].append(('gallery', [[x.strip() for x in it.split('|', 1)] for it in l[8:].split(';')])); continue
        m = re.match(r'^((?:День|Дни)\s+[\d–-]+)\.\s*(.*)$', l)
        if m:
            add(cur, 'days', (m.group(1), m.group(2))); continue
        m = re.match(r'^([А-ЯЁ][а-яё]+(?: [а-яё]+)?)\.\s+(.*)$', l)
        if m and ('день' in t) and 'по дням' not in t and 'по порядку' not in t and len(m.group(1)) < 22:
            add(cur, 'steps', (m.group(1), m.group(2))); continue
        if l.startswith('- '):
            add(cur, 'ul', l[2:].strip()); continue
        cur['blocks'].append(('p', l))
    return doc


def add(sec, kind, item):
    if sec['blocks'] and sec['blocks'][-1][0] == kind:
        sec['blocks'][-1][1].append(item)
    else:
        sec['blocks'].append((kind, [item]))



WA_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4C2.7 15.6 2.2 13.8 2.2 12 2.2 6.6 6.6 2.2 12 2.2c2.6 0 5.1 1 6.9 2.9 1.8 1.8 2.9 4.3 2.9 6.9 0 5.4-4.4 9.8-9.8 9.8zm8.4-18.2C18.2 1.3 15.2 0 12 0 5.4 0 0 5.4 0 12c0 2.1.6 4.2 1.6 6L0 24l6.2-1.6c1.8 1 3.8 1.5 5.8 1.5 6.6 0 12-5.4 12-12 0-3.2-1.2-6.2-3.6-8.3z"/></svg>')
CHEV = '<svg viewBox="0 0 10 6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
BURGER = '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="b-open" d="M3 6.5h18M3 12h18M3 17.5h18" stroke="currentColor" stroke-width="1.4" fill="none"/><path class="b-close" d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="1.4" fill="none"/></svg>'
TG = 'VadimRubinov'
ARR = '<svg class="arr" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 12h17M14 6l6 6-6 6"/></svg>'
PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4v16M4 12h16"/></svg>'


def picture(name, alt, sizes='100vw', eager=False, cls='ph', style=''):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    st = f' style="{style}"' if style else ''
    return (f'<img class="{cls}" src="/avtorskie-tury/img/{name}-1600.webp" srcset="/avtorskie-tury/img/{name}-800.webp 800w, /avtorskie-tury/img/{name}-1600.webp 1600w" '
            f'sizes="{sizes}" alt="{esc(alt)}" {load} decoding="async"{st}>')


def wa_btn(wa, text='Написать в WhatsApp', cls='btn btn-r', label=''):
    al = f' aria-label="{label}"' if label else ''
    return f'<a class="{cls}" href="{wa}" rel="nofollow"{al}>{WA_ICON}<span>{text}</span></a>'


def sec_by(doc, prefix):
    for s in doc['sections']:
        if (s['title'] or '').lower().startswith(prefix):
            return s
    return None


def paras(sec, cls=''):
    c = f' class="{cls}"' if cls else ''
    return ''.join(f'<p{c}>{inline(v)}</p>' for k, v in sec['blocks'] if k == 'p')


def blocks_of(sec, kind):
    return [v for k, v in sec['blocks'] if k == kind]


def faq(items):
    return '<div class="faq">' + ''.join(f'<details><summary>{inline(q)}{PLUS}</summary><p>{inline(a)}</p></details>' for q, a in items) + '</div>'


def quote(n, cls=''):
    r = REVIEWS[n]
    src = f' · <a href="{r["src"]}" rel="nofollow noopener" target="_blank">отзыв на Tripadvisor</a>' if r['src'] else ''
    return f'<figure class="quote {cls}"><blockquote>«{esc(r["text"])}»</blockquote><figcaption>{esc(r["who"])}{src}</figcaption></figure>'


def review_bands(sec):
    out = ''
    for idx in blocks_of(sec, 'review'):
        for n in idx:
            out += f'<section class="sec deep"><div class="wrap">{quote(n, "one")}</div></section>'
    return out


def generic(sec):
    """Раздел без своего макета: заголовок и текст как есть."""
    out = []
    for kind, val in sec['blocks']:
        if kind == 'p':
            out.append(f'<p>{cite(inline(val))}</p>')
        elif kind == 'ul':
            out.append('<ul>' + ''.join(f'<li>{cite(inline(x))}</li>' for x in val) + '</ul>')
        elif kind in ('steps', 'days'):
            out.append('<ul>' + ''.join(f'<li><b>{esc(a)}.</b> {inline(b)}</li>' for a, b in val) + '</ul>')
        elif kind == 'img':
            out.append(f'<figure style="margin:32px 0">{picture(val[0], val[1], "(max-width: 900px) 100vw, 900px")}</figure>')
        elif kind == 'gallery':
            out.append('<div class="strip">' + ''.join(picture(n, a, '(max-width: 600px) 80vw, 440px') for n, a in val) + '</div>')
    f = faq(sec['faq']) if sec['faq'] else ''
    return (f'<section class="sec"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2>'
            f'<div class="muted read">{"".join(out)}{f}</div></div></div></section>' + review_bands(sec))


# ---------- рисунки ----------
def scale_svg():
    """Белый осётр 3,20 м и человек 1,80 м в одном масштабе (1 единица = 1 см)."""
    scutes = ''.join(f'<path d="M{x},{y} l3,-3 l3,3 l-3,1.5 z"/>' for x, y in
                     [(52, 6), (68, 5), (84, 4.5), (100, 4), (116, 4), (132, 4.3), (148, 5), (164, 6), (180, 7.5), (196, 9)])
    return f'''<svg viewBox="-6 -14 396 250" role="img" aria-label="Белый осётр длиной 3,20 метра в масштабе рядом с человеком ростом 1,80 метра">
<g font-family="Geologica, sans-serif" font-size="7.5" fill="rgba(255,255,255,.86)">
<line x1="-4" y1="14" x2="70" y2="14" stroke="rgba(255,255,255,.5)" stroke-width=".5" stroke-dasharray="2 2"/><text x="0" y="8">1,80 м</text>
<line x1="-4" y1="194" x2="390" y2="194" stroke="rgba(255,255,255,.35)" stroke-width=".5"/>
<line x1="56" y1="206" x2="376" y2="206" stroke="rgba(255,255,255,.55)" stroke-width=".6"/>
<line x1="56" y1="206" x2="376" y2="206" stroke="rgba(255,255,255,.6)" stroke-width="4" stroke-dasharray=".5 9.5"/>
<line x1="56" y1="206" x2="376" y2="206" stroke="rgba(255,255,255,.9)" stroke-width="8" stroke-dasharray=".7 49.3"/>
<g stroke="#c51f26" stroke-width="1.2"><line x1="56" y1="200" x2="56" y2="214"/><line x1="156" y1="200" x2="156" y2="214"/><line x1="256" y1="200" x2="256" y2="214"/><line x1="356" y1="200" x2="356" y2="214"/></g>
<line x1="376" y1="140" x2="376" y2="214" stroke="#c51f26" stroke-width=".8" stroke-dasharray="2 2"/>
<text x="56" y="226" text-anchor="middle">0</text><text x="156" y="226" text-anchor="middle">1 м</text><text x="256" y="226" text-anchor="middle">2 м</text><text x="356" y="226" text-anchor="middle">3 м</text>
<text x="376" y="134" text-anchor="end" fill="#fff">3,20 м</text>
</g>
<g transform="translate(6,14)" fill="rgba(255,255,255,.92)"><circle cx="20" cy="11" r="10"/><path d="M7,25 H33 C36,25 38,27 38,30 L41,96 H35 L31,52 V180 H23 V108 H17 V180 H9 V52 L5,96 H-1 L2,30 C2,27 4,25 7,25 Z"/></g>
<g transform="translate(56,150)" stroke="#fff" stroke-width=".9" stroke-linejoin="round" stroke-linecap="round">
<path d="M0,24 C6,18 20,11 40,9 C68,6 96,4 124,5 C172,8 222,13 262,19 C284,15 304,7 320,0 C316,11 306,23 297,28 L303,43 C292,38 279,33 264,30 C228,35 180,41 130,43 C90,44 56,42 32,36 C18,33 7,29 0,24 Z" fill="rgba(27,117,186,.32)"/>
<path d="M214,13 L231,3 L243,15 M226,36 L237,47 L246,33 M164,41 L175,51 L184,41 M48,38 L62,55 L73,40" fill="rgba(27,117,186,.32)"/>
<path d="M44,12 C39,22 41,31 48,38 M12,30 l-1,7 M16,31 l0,7 M20,32 l1,7 M24,33 l2,6" fill="none"/>
<circle cx="24" cy="17" r="1.6" fill="#fff" stroke="none"/>
<g fill="#fff" stroke="none">{scutes}</g>
<path d="M52,23 C110,22 190,22 258,24 M62,39 C110,40 170,38 222,35" fill="none" stroke-dasharray="2 3.5" stroke-width="1"/>
</g></svg>'''


CAL = ['w', 'w', 's', 's', 's', 'u', 'u', 'a', 'a', 'a', 'a', 'w']
MONTHS = ['янв', 'фев', 'мар', 'апр', 'май', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек']


def calendar():
    cells = ''.join(f'<i class="{c}"></i>' for c in CAL)
    names = ''.join(f'<span>{m}</span>' for m in MONTHS)
    return (f'<div class="cal" role="img" aria-label="Где осётр на Фрейзере по месяцам; удобнее всего ехать с весны до поздней осени">'
            f'<span class="best" style="grid-column:3 / span 9"></span><span style="grid-column:12"></span>{cells}{names}</div>'
            '<div class="legend"><span><i style="background:#12293a;border:1px solid rgba(255,255,255,.3)"></i>Зимой: стоит в глубоких ямах</span>'
            '<span><i style="background:rgba(27,117,186,.55)"></i>Весной: спускается за мелкой рыбой</span>'
            '<span><i style="background:rgba(27,117,186,.32)"></i>Летом: держится спокойнее</span>'
            '<span><i style="background:#1b75ba"></i>С августа: идёт вверх по реке вслед за лососем</span>'
            '<span><i class="line"></i>Удобнее всего ехать</span></div>')


def route_map():
    return '''<div class="wrap" style="padding-top:clamp(64px,8vw,110px)">
<div class="map-legend"><span><i style="width:26px;height:4px;background:#1b75ba;display:block"></i>река</span><span><i style="width:26px;border-top:2px dashed #fff;display:block"></i>дорога и паром</span><span><i style="width:26px;border-top:2px dotted #c51f26;display:block"></i>перелёт</span></div>
<div class="map-box"><div class="map"><svg viewBox="0 0 1100 380" role="img" aria-label="Маршрут: Ванкувер, лодж в Агассизе, каньон у Хоупа, паром на остров Ванкувер, Cathedral Grove, Тофино, Hot Springs Cove, перелёт в Ванкувер">
<g font-family="Geologica, sans-serif" font-size="13" fill="rgba(255,255,255,.7)"><text x="40" y="40">Тихий океан</text><text x="500" y="356">Пролив Джорджия</text><text x="780" y="120">Долина Фрейзера</text></g>
<path d="M640,230 C720,215 780,212 860,206 C920,201 960,190 1020,176" fill="none" stroke="#1b75ba" stroke-width="7" stroke-linecap="round"/>
<path d="M640,230 C590,250 540,262 480,250 C420,238 380,230 330,232 C260,236 200,250 150,262" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="7 7"/>
<path d="M150,262 C140,220 120,170 108,140" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="2 6"/>
<path d="M150,262 C300,360 500,350 640,230" fill="none" stroke="#c51f26" stroke-width="2" stroke-dasharray="1.5 6" stroke-linecap="round"/>
<g font-family="Geologica, sans-serif" fill="#fff">
<circle cx="640" cy="230" r="9" fill="#08141d" stroke="#fff" stroke-width="3"/><text x="618" y="200" font-size="18" font-weight="700" text-anchor="end">Ванкувер</text><text x="618" y="218" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="end">день 1 · день 8</text>
<circle cx="860" cy="206" r="9" fill="#1b75ba" stroke="#fff" stroke-width="3"/><text x="860" y="244" font-size="18" font-weight="700" text-anchor="middle">Агассиз</text><text x="860" y="262" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="middle">Fraser River Lodge · дни 1 - 3</text>
<circle cx="1020" cy="176" r="9" fill="#1b75ba" stroke="#fff" stroke-width="3"/><text x="1020" y="150" font-size="18" font-weight="700" text-anchor="middle">Хоуп</text><text x="1020" y="214" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="middle">каньон · день 4</text>
<circle cx="480" cy="250" r="6" fill="#08141d" stroke="#fff" stroke-width="2"/><text x="480" y="232" font-size="13" font-weight="600" text-anchor="middle">паром</text>
<circle cx="330" cy="232" r="6" fill="#08141d" stroke="#fff" stroke-width="2"/><text x="330" y="214" font-size="13" font-weight="600" text-anchor="middle">Cathedral Grove</text><text x="330" y="256" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="middle">день 5</text>
<circle cx="150" cy="262" r="9" fill="#fff" stroke="#fff" stroke-width="3"/><text x="136" y="294" font-size="18" font-weight="700" text-anchor="end">Тофино</text><text x="136" y="312" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="end">Wickaninnish Inn</text><text x="136" y="327" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)" text-anchor="end">дни 5 - 7</text>
<circle cx="108" cy="140" r="6" fill="#08141d" stroke="#fff" stroke-width="2"/><text x="128" y="136" font-size="13" font-weight="600">Hot Springs Cove</text><text x="128" y="154" font-size="12" font-family="Geologica, sans-serif" fill="rgba(255,255,255,.75)">день 7</text>
</g></svg></div></div>
<script>(function(){var m=document.querySelector('.map');if(m&&m.scrollWidth>m.clientWidth)m.scrollLeft=(m.scrollWidth-m.clientWidth)/2})();</script></div>'''


TOPO = ('<svg class="topo" aria-hidden="true" viewBox="-300 -300 600 600" fill="none" stroke="#1b75ba" stroke-opacity=".22">' +
        ''.join(f'<path d="M0,-100 C60,-110 120,-60 110,0 C100,70 40,110 -20,100 C-90,90 -120,30 -100,-30 C-85,-80 -50,-95 0,-100 Z" transform="rotate({r}) scale({k})" vector-effect="non-scaling-stroke"/>'
                for r, k in [(0, .35), (8, .7), (14, 1.05), (20, 1.45), (24, 1.9), (28, 2.4), (31, 2.95)]) + '</svg>')

FOREST = ('<div class="forest">'
          '<figure><svg viewBox="0 0 240 150" aria-hidden="true"><rect width="240" height="150" fill="#f6f8fa"/><path d="M0,120 C60,100 120,70 240,40" fill="none" stroke="#c9d3dc" stroke-width="1.5" stroke-dasharray="3 6"/><rect width="240" height="150" fill="#ffffff" fill-opacity=".55"/></svg><figcaption>Открытый склон</figcaption></figure>'
          '<figure><svg viewBox="0 0 240 150" aria-hidden="true"><rect width="240" height="150" fill="#f6f8fa"/><path d="M0,120 C60,100 120,70 240,40" fill="none" stroke="#1b75ba" stroke-width="2"/><g fill="#0b1a24"><path d="M30,116 l10,-34 l10,34 z"/><path d="M70,104 l9,-30 l9,30 z"/><path d="M104,92 l11,-38 l11,38 z"/><path d="M148,76 l9,-30 l9,30 z"/><path d="M184,62 l10,-34 l10,34 z"/><path d="M218,50 l8,-26 l8,26 z"/></g></svg><figcaption>Среди деревьев</figcaption></figure>'
          '</div>')

GROWTH = '''<figure class="chart"><svg viewBox="0 0 640 250" role="img" aria-label="Рост белого осетра: около 50 см к пяти годам, затем около 5 см в год до 25 лет, дальше медленнее; самцы созревают в 11 - 22 года, самки к 26 годам и позже">
<g font-family="Geologica, sans-serif" font-size="12" fill="#55606b">
<rect x="132" y="20" width="132" height="190" fill="#1b75ba" fill-opacity=".1"/><rect x="300" y="20" width="300" height="190" fill="#c51f26" fill-opacity=".06"/>
<text x="140" y="40">самцы: 11 - 22</text><text x="308" y="40">самки: 26 и позже</text>
<line x1="40" y1="210" x2="620" y2="210" stroke="#0b1a24"/><line x1="40" y1="20" x2="40" y2="210" stroke="#0b1a24"/>
<text x="36" y="230">0</text><text x="96" y="230">5</text><text x="272" y="230">25</text><text x="566" y="230">50 лет</text>
<text x="8" y="174">50</text><text x="0" y="104">150</text><text x="8" y="34">см</text>
<line x1="40" y1="100" x2="276" y2="100" stroke="#c9d3dc" stroke-dasharray="3 4"/><line x1="40" y1="170" x2="100" y2="170" stroke="#c9d3dc" stroke-dasharray="3 4"/>
<text x="420" y="56" fill="#0b1a24">дальше медленнее</text></g>
<path d="M40,210 C60,190 80,178 100,170 L280,100" fill="none" stroke="#0b1a24" stroke-width="3" stroke-linecap="round"/>
<path d="M280,100 C380,74 480,62 600,56" fill="none" stroke="#0b1a24" stroke-width="3" stroke-dasharray="2 7" stroke-linecap="round"/>
<circle cx="100" cy="170" r="5" fill="#1b75ba"/><circle cx="280" cy="100" r="5" fill="#1b75ba"/></svg></figure>'''

RIVER = ('<div class="river" role="img" aria-label="Нижний Фрейзер от устья вверх: Мишн, Чилливак, Агассиз, Хоуп">'
         '<span class="mouth">устье</span><span class="cpr" style="left:22%">мост CPR</span>'
         '<i style="left:22%"></i><span style="left:22%">Мишн</span><i style="left:48%"></i><span style="left:48%">Чилливак</span>'
         '<i style="left:70%"></i><span style="left:70%">Агассиз</span><i style="right:0;background:#0b1a24"></i><span class="end">Хоуп</span></div>')


# ---------- общие части ----------
def crumbs(meta):
    """Путь над заголовком: «Семь экспедиций / раздел»."""
    name, url = meta.get('crumb') or (None, None)
    tail = (f' / <a href="{url}">{esc(name)}</a>' if url else f' / {esc(name)}') if name else ''
    return f'<p class="crumbs"><a href="/">{BRAND}</a>{tail}</p>'


def header(meta, wa):
    cur = meta.get('section')
    links = ''.join(f'<a href="{u}"' + (' aria-current="page"' if u == cur else '') + f'>{esc(name)}</a>' for name, u in SECTIONS)
    return f'''<a class="skip" href="#main">Перейти к основному тексту</a>
<header class="top" id="top"><div class="wrap">
<a class="brand" href="/"><span class="w1">Семь&nbsp;</span><span class="w2">экспедиций</span></a>
<nav class="nav" aria-label="Разделы">{links}</nav>
<span class="msg"><a href="{wa}" rel="nofollow">WhatsApp</a><a href="https://t.me/{TG}" rel="nofollow">Telegram</a></span>
<button class="burger" type="button" aria-label="Меню" aria-expanded="false" aria-controls="mnav">{BURGER}</button>
</div>
<nav class="mnav" id="mnav" aria-label="Меню">{links}{wa_btn(wa)}</nav>
</header>'''


def footer(wa, cta_off=False, docs=None):
    docs = docs or {}
    links = ''.join(f'<a href="{u}">{esc(n)}</a>' for n, u in SECTIONS + FOOT)
    mbar = '' if cta_off else f'<div class="mbar hide" id="mbar">{wa_btn(wa)}</div>'
    return f'''<footer class="foot"><div class="wrap">
<div class="fcols"><nav aria-label="Страницы сайта">{links}</nav>
<nav aria-label="Связаться"><a href="{wa}" rel="nofollow">WhatsApp</a><a href="https://t.me/{TG}" rel="nofollow">Telegram</a><a class="mail" href="mailto:explore@7expeditions.com">explore@7expeditions.com</a></nav></div>
<p class="small"><span>{FOOT_LINE}</span><a href="/en/" hreflang="en" lang="en">EN</a></p>
</div></footer>
{mbar}
<script>
(function(){{var t=document.getElementById('top'),b=t.querySelector('.burger'),m=document.getElementById('mbar');
function s(){{t.classList.toggle('solid',window.scrollY>40);if(m)m.classList.toggle('hide',window.scrollY<120)}}
s();window.addEventListener('scroll',s,{{passive:true}});
b.addEventListener('click',function(){{var o=t.classList.toggle('menu-open');b.setAttribute('aria-expanded',o);document.body.style.overflow=o?'hidden':''}});
t.querySelectorAll('.mnav a').forEach(function(a){{a.addEventListener('click',function(){{t.classList.remove('menu-open');document.body.style.overflow=''}})}});}})();
</script>'''


def cta(wa, img=None):
    pic = picture(img, '', '100vw') if img else ''
    return f'''<section class="cta" id="svyaz">{pic}<div class="wrap">
<h2>Спросить о поездке</h2>
<p>Напишите в WhatsApp, сколько вас, когда хотите поехать и что вас интересует. Ответим по-русски.</p>
{wa_btn(wa)}
<p class="sign it">Вадим Рубинов, Ванкувер</p>
</div></section>'''


def head_html(meta, doc, ld):
    url = SITE + meta['url']
    robots = 'index, follow' if meta.get('index') else 'noindex, nofollow'  # открыта для поиска, если index=True в PAGES (владелец, 15.12.2026)
    alt = ''.join(f'\n<link rel="alternate" hreflang="{h}" href="{u}">' for h, u in meta.get('alternates', []))
    ldjson = '\n'.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    h = meta.get('hero')
    og_img = f'{SITE}/avtorskie-tury/img/{h}-1600.webp' if h else f'{SITE}/og-home.jpg'
    pre_img = (f'\n<link rel="preload" as="image" href="/avtorskie-tury/img/{h}-1600.webp" imagesrcset="/avtorskie-tury/img/{h}-800.webp 800w, /avtorskie-tury/img/{h}-1600.webp 1600w" imagesizes="100vw">' if h else '')
    return f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(doc["title"])}</title>
<meta name="description" content="{esc(doc["description"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">{alt}
<meta name="theme-color" content="#ffffff">
<meta property="og:type" content="{'article' if meta.get('article') else 'website'}">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{esc(doc["title"])}">
<meta property="og:description" content="{esc(doc["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:image" content="{og_img}">
<link rel="icon" href="/favicon.ico">
<link rel="preload" href="/avtorskie-tury/assets/fonts/geologica-cyrillic-500-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/avtorskie-tury/assets/fonts/geologica-cyrillic-300-normal.woff2" as="font" type="font/woff2" crossorigin>{pre_img}
<link rel="stylesheet" href="/avtorskie-tury/assets/ru.css?v={CSS_V}">
{ldjson}
</head>'''


def hero_pic(meta):
    """Фото первого экрана во всю ширину; подпись повторяет alt и скрыта от экранного диктора."""
    if not meta.get('hero'):
        return ''
    img = picture(meta['hero'], meta['hero_alt'], '100vw', eager=True, style='object-position:' + meta.get('hero_pos', 'center ' + meta.get('hero_y', '50%')))
    return f'<figure class="hero-pic"><div class="wrap">{img}<figcaption aria-hidden="true">{esc(meta["hero_alt"])}</figcaption></div></figure>'


def standfirst(doc):
    """Вводный абзац; над ним строка PRE: (например, ссылка для новичков на статью)."""
    pre = f'<p class="pre">{inline(doc["pre"])}</p>' if doc.get('pre') else ''
    return f'<section class="standfirst"><div class="wrap">{pre}<p>{inline(doc["lead"])}</p></div></section>' if doc['lead'] else ''


MONO_SEG = re.compile(r'<svg\b.*?</svg>|<div class="(?:legend|map-legend)">.*?</div>', re.S)


def mono(html_):
    """Рисунки (мерная лента, карта, календарь, графики) переводятся в ч/б: синий и красный — в чёрный, белое на тёмном — в чёрное на белом."""
    def fix(m):
        x = m.group(0)
        for a, b in (('#1b75ba', '#111'), ('#c51f26', '#111'), ('#08141d', '#fff'), ('#12293a', '#e4e4e4'),
                     ('rgba(27,117,186,', 'rgba(17,17,17,'), ('rgba(255,255,255,', 'rgba(17,17,17,'),
                     ('"#fff"', '"#111"'), (':#fff', ':#111'), (' #fff', ' #111')):
            x = x.replace(a, b)
        return x
    return MONO_SEG.sub(fix, html_)


def shell(meta, doc, wa, body, cta_off=False, cls='', docs=None):
    c = f' class="{cls}"' if cls else ''
    return f'''{head_html(meta, doc, ld_base(meta, doc))}
<body{c}>
{header(meta, wa)}
<main id="main">
{mono(body)}
</main>
{STUB_CSS}
{footer(wa, cta_off, docs or DOCS)}
</body>
</html>
'''


def tile(url, title, text, tag_l, tag_r, foot, cls='photo', sizes='(max-width: 760px) 100vw, 50vw', all_docs=None):
    cfg = TILES[url]
    if not cfg['img']:
        return (f'<a class="trip ref" href="{url}"><span class="tag"><span>{esc(tag_l)}</span></span>'
                f'<span><h3>{esc(title)}</h3><p>{inline(text)}</p></span><span class="foot" style="border:0;padding:0;margin:0;justify-content:flex-end">{ARR}</span></a>')
    return (f'<a class="trip {cls}" href="{url}">{picture(cfg["img"], cfg["alt"], sizes, cls="ph")}'
            f'<span class="tag"><span>{esc(tag_l)}</span><span>{esc(tag_r)}</span></span>'
            f'<span><h3>{esc(title)}</h3><p>{inline(text)}</p><span class="foot"><span>{esc(foot)}</span>{ARR}</span></span></a>')


# ---------- главная ----------
def home(meta, doc):
    wa = wa_link(meta['wa'])
    out = [f'''<section class="hero"><div class="wrap"><div class="hh">
<h1>{inline(doc['h1'])}</h1>
<div class="side"><p class="sub">{inline(doc['sub'])}</p>
<div class="actions"><a class="btn btn-g" href="#poezdki">Все поездки</a></div></div>
</div></div></section>
{hero_pic(meta)}
{standfirst(doc)}''',
           f'''<section class="sec scale" aria-label="Самый крупный осётр у наших гостей" style="border-bottom:1px solid rgba(255,255,255,.1)"><div class="wrap">
<div class="row"><p class="big">3,20<span>м</span></p><p class="say it">Такой длины был самый большой осётр, которого поймали наши гости.</p></div>
{scale_svg()}
</div></section>''']
    fish, heli, work = sec_by(doc, 'рыбалка'), sec_by(doc, 'хелиски'), sec_by(doc, 'как мы работаем')
    rev = sec_by(doc, 'отзывы')
    if fish:
        urls = ['/sturgeon-day/', '/fraser-tofino/', '/white-sturgeon/']
        cs = list(zip(urls, fish['cards']))
        def mk(n, u, c, cls, sizes):
            m = c['meta'] + ['', '']
            if not TILES[u]['img']:
                return tile(u, c['title'], c['text'], m[0], '', '', all_docs=None)
            return tile(u, c['title'], c['text'], f'{n:02d}', m[0], m[1], cls, sizes)
        big = mk(1, *cs[0], 'big', '(max-width: 1100px) 100vw, 60vw') if cs else ''
        rest = ''.join(mk(n, u, c, 'photo', '(max-width: 760px) 100vw, 40vw') for n, (u, c) in enumerate(cs[1:], 2))
        out.append(f'''<section class="sec" id="poezdki"><div class="wrap">
<div class="intro"><div><p class="eyebrow">01</p><h2 class="xl">{esc(fish['title'])}</h2></div><div class="muted">{paras(fish)}</div></div>
<div class="tiles">{big}<div class="col">{rest}</div></div>
</div></section>''')
        out.append(f'<div class="pano">{picture("dzhet-na-reke", "Лодка с водомётом на реке Фрейзер, лес и горы", "100vw")}</div>')
    if heli:
        ps = [v for k, v in heli['blocks'] if k == 'p']
        first, rest = (re.split(r'(?<=\.)\s', ps[0], maxsplit=1) + [''])[:2] if ps else ('', '')
        more = ''.join(f'<p>{inline(x)}</p>' for x in ([rest] if rest else []) + ps[1:])
        c = heli['cards'][0] if heli['cards'] else None
        card = ''
        if c:
            card = (f'<a class="card-link" href="/heli-ski/"><span class="pic">{picture(TILES["/heli-ski/"]["img"], TILES["/heli-ski/"]["alt"], "200px")}</span>'
                    f'<span class="txt"><b>{esc(c["title"])}</b><span class="muted">{inline(c["text"])}</span><span class="meta">{esc(" · ".join(c["meta"]))}{ARR}</span></span></a>')
        out.append(f'''<section class="sec light heli-home" id="heliski"><div class="wrap"><div class="row">
<div><p class="eyebrow">02</p><h2 class="xl">{esc(heli['title'])}</h2>
<p class="it" style="margin:32px 0 0;max-width:540px;font-size:clamp(22px,2vw,29px);line-height:1.3;color:var(--blue)">{inline(first)}</p>
<div class="muted" style="margin-top:24px;max-width:560px">{more}</div>{card}</div>
<div class="tall">{picture("heli-pukhlyak", "Лыжник в глубоком пухляке", "(max-width: 900px) 100vw, 45vw")}</div>
</div></div></section>''')
    if work:
        ps = [v for k, v in work['blocks'] if k == 'p']
        body, ours, yours, note = [], None, None, None
        for p in ps:
            m = re.match(r'^В Канаде всё на нас: (.+?)\.\s+(.*?)\s*От вас нужны только (.+?)\.$', p)
            if m:
                ours = [x.strip() for x in m.group(1).split(',')]
                if m.group(2):
                    body.append(m.group(2))
                yours = m.group(3).split(', ')
                yours = yours[:-1] + yours[-1].rsplit(' и ', 1)
            elif p.startswith('И всё общение'):
                note = p
            else:
                body.append(p)
        cap = lambda x: x[:1].upper() + x[1:]
        boxes = ''
        if ours and yours:
            boxes = (f'<div class="boxes"><div class="dark"><p class="eyebrow">В Канаде всё на нас</p><ul>{"".join(f"<li>{esc(cap(x))}</li>" for x in ours)}</ul></div>'
                     f'<div class="line"><p class="eyebrow">От вас нужны только</p><ul>{"".join(f"<li>{esc(cap(x))}</li>" for x in yours)}</ul>'
                     + (f'<p class="note it">{inline(note)}</p>' if note else '') + '</div></div>')
        else:
            body = ps
        out.append(f'''<section class="sec light" style="padding-top:0"><div class="wrap"><div class="work row">
<div><p class="eyebrow">03</p><h2 class="l" style="margin-bottom:28px">{esc(work['title'])}</h2><div class="muted" style="max-width:580px">{''.join(f'<p>{inline(x)}</p>' for x in body)}</div></div>
<div>{boxes}</div></div></div></section>''')
    if rev:
        out.append(f'''<section class="sec deep"><div class="wrap"><h2 class="l" style="margin-bottom:56px">{esc(rev['title'])}</h2>
<div class="quotes">{''.join(quote(n, 's' if n == 0 else '') for n in range(len(REVIEWS)))}</div></div></section>''')
    out.append(cta(wa, 'kanyon-dzhet'))
    return shell(meta, doc, wa, '\n'.join(out), cls='home')


# ---------- страница поездки ----------
def lay_split_scale(sec, meta, docs):
    return (f'<section class="sec"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>'
            f'<div class="scale inline">{scale_svg()}</div></div></section>' + review_bands(sec))


def lay_steps(sec, meta, docs):
    items, n = [], 0
    for kind, val in sec['blocks']:
        if kind == 'steps':
            for a, b in val:
                n += 1
                items.append(f'<li><span class="num">{n:02d}</span><h3>{esc(a)}</h3><p>{inline(b)}</p></li>')
        elif kind == 'img':
            items.append(f'<li class="pic">{picture(val[0], val[1], "(max-width: 1400px) 100vw, 1320px")}</li>')
    other = ''.join(f'<p>{inline(v)}</p>' for k, v in sec['blocks'] if k == 'p')
    return (f'<section class="sec light"><div class="wrap"><h2 class="xl" style="margin-bottom:64px">{inline(sec["title"])}</h2>'
            f'{f"<div class=muted style=max-width:760px;margin-bottom:40px>{other}</div>" if other else ""}<ol class="steps">{"".join(items)}</ol></div></section>' + review_bands(sec))


def lay_measure(sec, meta, docs):
    """Рыба в цифрах: текст, настоящее фото рыбы и крупная цифра; с fish и man в measure ещё мерная полоса «человек — рыба» в одном масштабе.
    Фото из GALLERY раздела идут лентой ниже."""
    m = meta['measure']
    bars = ''
    if m.get('fish'):
        k = m['man'] / m['fish'] * 100
        fmt = lambda cm: f'{cm // 100},{cm % 100:02d} м'
        ticks = ''.join(f'<span style="left:{x * 100 / m["fish"]:.3f}%">{x // 100}{" м" if x else ""}</span>' for x in range(0, m['fish'] + 1, 100))
        bars = (f'<div class="bars" role="img" aria-label="В одном масштабе: человек {fmt(m["man"])}, осётр {fmt(m["fish"])}">'
                f'<p style="width:{k:.2f}%"><span>Человек</span><b>{fmt(m["man"])}</b></p><i style="width:{k:.2f}%"></i>'
                f'<p><span>Осётр</span><b>{fmt(m["fish"])}</b></p><i class="fish"></i>'
                f'<div class="ruler">{ticks}</div></div>')
    strip = ''.join('<div class="strip">' + ''.join(picture(n, a, '(max-width: 600px) 80vw, 440px') for n, a in g) + '</div>' for g in blocks_of(sec, 'gallery'))
    return (f'<section class="sec"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>'
            f'<div class="measure"><figure>{picture(m["img"], m["alt"], "(max-width: 900px) 100vw, 58vw")}<figcaption>{esc(m["alt"])}</figcaption></figure>'
            f'<div class="side"><p class="big">{m["big"]}<span>{m["unit"]}</span></p><p class="say">{esc(m["say"])}</p>{bars}</div></div>'
            f'{strip}</div></section>' + review_bands(sec))


def lay_faq(sec, meta, docs):
    return (f'<section class="sec light" id="voprosy"><div class="wrap"><div class="row">'
            f'<div style="flex:1 1 340px"><h2 class="l">{inline(sec["title"])}</h2></div>'
            f'<div style="flex:2 1 560px">{paras(sec)}{faq(sec["faq"])}</div></div></div></section>' + review_bands(sec))


def lay_deep_gallery(sec, meta, docs):
    strip = ''.join(f'<div class="strip{" grid4" if len(g) == 4 else ""}">' + ''.join(picture(n, a, '(max-width: 600px) 80vw, 440px') for n, a in g) + '</div>' for g in blocks_of(sec, 'gallery'))
    return (f'<section class="sec deep"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>{strip}</div></section>' + review_bands(sec))


def lay_calendar(sec, meta, docs):
    return (f'<section class="sec"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>{calendar()}</div></section>' + review_bands(sec))


def col(sec, cls='m'):
    body = ''
    for kind, val in sec['blocks']:
        if kind == 'p':
            body += f'<p>{inline(val)}</p>'
        elif kind == 'ul':
            body += '<ul class="ticks">' + ''.join(f'<li>{inline(x)}</li>' for x in val) + '</ul>'
    f = faq(sec['faq']) if sec['faq'] else ''
    if sec['faq']:
        return f'<section><p class="faq-cap">{esc(sec["title"])}</p>{body}{f}</section>'
    return f'<section><h2 class="{cls}">{inline(sec["title"])}</h2><div class="muted read">{body}</div></section>'


def lay_cols(secs, light=True, cls='two'):
    t = 'light' if light else ''
    return f'<section class="sec {t}"><div class="wrap"><div class="{cls}">{"".join(col(s) for s in secs)}</div></div></section>' + ''.join(review_bands(s) for s in secs)


def tiles(urls, docs):
    cards = []
    for u in urls:
        d, t = docs[u], TILES.get(u, dict(img=None, alt=''))
        name = esc(plain(d["h1"]))
        if t['img']:
            cards.append(f'<a class="trip" href="{u}">{picture(t["img"], t["alt"], "(max-width: 760px) 100vw, 50vw")}'
                         f'<span><h3>{name}</h3><p>{esc(d["description"])}</p></span></a>')
        else:
            badge = ('<span class="n">118<small>лет</small></span>' if u == '/white-sturgeon/'
                     else '<span class="stub-tag">заглушка</span>' if u in STUB_URLS else '')
            # вместо фото — блок того же размера: заголовки соседних плиток на одной высоте (13.12.2026)
            cards.append(f'<a class="trip ref{" stub" if u in STUB_URLS else ""}" href="{u}"><span class="ref-pic">{badge}</span>'
                         f'<span><h3>{name}</h3><p>{esc(d["description"])}</p></span></a>')
    return f'<div class="related">{"".join(cards)}</div>'


def rel_tiles(meta, docs):
    return tiles(meta.get('related', []), docs)


def group_tiles(meta, docs):
    """Плитки раздела по группам (meta['groups']) или одним списком (meta['related'])."""
    if not meta.get('groups'):
        return f'<section class="sec"><div class="wrap">{rel_tiles(meta, docs)}</div></section>' if meta.get('related') else ''
    return ''.join(f'<section class="sec"><div class="wrap"><h2 class="grp">{esc(h)}</h2>{tiles(us, docs)}</div></section>'
                   for h, us in meta['groups'])


STUB_CSS = ('<style>.stub-note{border:1px dashed var(--grey);padding:28px 32px;margin:0 0 8px;max-width:820px}'
            '.stub-note b{display:block;font:500 13px var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--grey);margin-bottom:12px}'
            '.stub-note ul{margin:14px 0 0;padding-left:20px}.stub-note li{margin:6px 0}'
            '.stub-ph{margin-top:clamp(28px,5vh,56px);background:#e9e9e9;aspect-ratio:16/7;display:flex;align-items:center;justify-content:center;color:#8a8a8a;font:500 14px var(--sans);letter-spacing:.14em;text-transform:uppercase}'
            '.stub-tag{font:500 12px var(--sans);letter-spacing:.14em;text-transform:uppercase;opacity:.6}.trip.ref.stub{background:#6e6e6e}'
            'h2.grp{font:500 clamp(22px,2.4vw,30px)/1.15 var(--sans);letter-spacing:-.015em;margin:0 0 22px}</style>')


def stub_note(meta):
    st = meta.get('stub')
    if not st:
        return ''
    will = ''.join(f'<li>{esc(x)}</li>' for x in st['will'])
    return (f'<section class="sec"><div class="wrap"><div class="stub-note"><b>Заглушка · {esc(st["kind"])}</b>'
            f'Содержания пока нет. Здесь будет:<ul>{will}</ul></div></div></section>')


def stub_page(meta, doc, all_docs):
    """Страница-заглушка: место страницы в структуре видно, содержания нет."""
    wa = wa_link(meta['wa'])
    out = f'''<section class="hero"><div class="wrap">
{crumbs(meta)}
<div class="hh"><h1>{inline(doc['h1'])}</h1>
<div class="side"><p class="sub">{inline(doc['sub'])}</p></div></div>
</div></section>
<div class="wrap"><div class="stub-ph">место для фото</div></div>
{stub_note(meta)}
{group_tiles(meta, all_docs)}
{cta(wa)}'''
    return shell(meta, doc, wa, out)


def lay_related(sec, meta, docs):
    title = esc(sec['title']) if sec else 'Другие поездки'
    body = f'<div class="muted read" style="max-width:760px;margin:-16px 0 40px">{paras(sec)}</div>' if sec else ''
    return f'<section class="sec"><div class="wrap"><h2 class="m" style="margin-bottom:40px">{title}</h2>{body}{rel_tiles(meta, docs)}</div></section>'


def lay_bento(sec, meta, docs, light=False, label=''):
    imgs = [x for g in blocks_of(sec, 'gallery') for x in g]
    bento = f'<div class="bento{" four" if len(imgs) == 4 else ""}">' + ''.join(picture(n, a, '(max-width: 900px) 100vw, 45vw') for n, a in imgs) + '</div>'
    txt = f'<div>{f"<p class=eyebrow>{esc(label)}</p>" if label else ""}<h2 class="l" style="margin-bottom:28px">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>'
    inner = (bento + txt) if light else (txt + bento)
    wrapcls = 'row' + (' rev' if light else '')
    return (f'<section class="sec{" light" if light else ""}"><div class="wrap"><div class="{wrapcls}" style="{"flex-wrap:wrap-reverse" if light else ""}">{inner}</div></div></section>' + review_bands(sec))


def lay_days(sec, meta, docs):
    items = ''.join(f'<li><p class="d">{esc(re.sub(r"[0-9–-]+", "", a).strip())}</p><p class="n">{esc(re.sub(r"^[^0-9]+", "", a))}</p><p>{inline(b)}</p></li>'
                    for g in blocks_of(sec, 'days') for a, b in g)
    return (f'<section class="sec"><div class="wrap"><h2 class="xl" style="margin-bottom:56px">{inline(sec["title"])}</h2><ol class="days">{items}</ol></div></section>' + review_bands(sec))


def lay_year(sec, meta, docs):
    m = re.search(r'(1[89]\d\d|20\d\d)', ' '.join(blocks_of(sec, 'p')))
    year = m.group(1) if m else ''
    return (f'<section class="sec light y1965">{TOPO}<div class="wrap"><div class="row" style="align-items:flex-start">'
            f'<p class="year" aria-hidden="true">{year}</p><div style="padding-top:24px"><h2 class="l" style="margin-bottom:24px">{inline(sec["title"])}</h2><div class="muted read">{paras(sec)}</div></div>'
            f'</div></div></section>' + review_bands(sec))


def lay_descent(sec, meta, docs):
    items, n = [], 0
    for g in blocks_of(sec, 'steps'):
        for a, b in g:
            n += 1
            items.append(f'<li><span class="num">{n:02d}</span><div><h3>{esc(a)}</h3><p>{inline(b)}</p></div></li>')
    trio = ''.join('<div class="trio">' + ''.join(picture(nm, al, '(max-width: 900px) 100vw, 33vw') for nm, al in g) + '</div>' for g in blocks_of(sec, 'gallery'))
    return (f'<section class="sec mist"><div class="wrap"><h2 class="xl" style="margin-bottom:64px">{inline(sec["title"])}</h2>'
            f'<ol class="descent">{"".join(items)}</ol>{trio}</div></section>' + review_bands(sec))


def lay_chapter(sec, meta, docs, label='', notitle=False):
    """Глава репортажа: заголовок и текст, под ними фото раздела: три — в ряд (.trio), одно — во всю ширину с подписью, иначе лентой.
    notitle: заголовок раздела в тексте служебный (например «Финал»), на странице его нет."""
    imgs = [x for g in blocks_of(sec, 'gallery') for x in g] + [v for k, v in sec['blocks'] if k == 'img']
    eb = f'<p class="eyebrow">{esc(label)}</p>' if label else ''
    h2 = '' if notitle else f'<h2 class="l">{inline(sec["title"])}</h2>'
    text = f'<div class="row"><div>{eb}{h2}</div><div class="muted read">{paras(sec)}</div></div>'
    if len(imgs) == 1:
        n, a = imgs[0]
        fig = f'<figure class="hero-pic"><div class="wrap">{picture(n, a, "100vw")}<figcaption aria-hidden="true">{esc(a)}</figcaption></div></figure>'
        return f'<section class="sec"><div class="wrap">{text}</div>{fig}</section>' + review_bands(sec)
    elif len(imgs) == 3:
        pics = '<div class="trio">' + ''.join(picture(n, a, '(max-width: 900px) 100vw, 33vw') for n, a in imgs) + '</div>'
    elif imgs:
        pics = '<div class="strip">' + ''.join(picture(n, a, '(max-width: 600px) 80vw, 440px') for n, a in imgs) + '</div>'
    else:
        pics = ''
    return f'<section class="sec"><div class="wrap">{text}{pics}</div></section>' + review_bands(sec)


def lay_photo_split(sec, meta, docs, img='', alt=''):
    return (f'<section class="photo-split"><div class="pic">{picture(img, alt, "(max-width: 900px) 100vw, 50vw")}</div>'
            f'<div class="txt"><h2>{inline(sec["title"])}</h2><div class="muted read" style="font-size:18px">{paras(sec)}</div></div></section>' + review_bands(sec))


def lay_forest(sec, meta, docs):
    return (f'<section class="sec light"><div class="wrap"><div class="row" style="align-items:center"><div><h2 class="l" style="margin-bottom:24px">{inline(sec["title"])}</h2>'
            f'<div class="muted read">{paras(sec)}</div></div>{FOREST}</div></div></section>' + review_bands(sec))


def lay_sources(sec, meta, docs):
    """Источники на странице поездки: «N. Название: адрес» -> ссылка с названием, как в справке."""
    items = []
    for v in blocks_of(sec, 'p') + [x for u in blocks_of(sec, 'ul') for x in u]:
        v = re.sub(r'^\d+\.\s*', '', v)
        m = re.match(r'^(.*?):\s*(https?://\S+)$', v)
        items.append(f'<li><a href="{m.group(2)}" rel="nofollow">{esc(m.group(1))}</a></li>' if m else f'<li>{inline(v)}</li>')
    return (f'<section class="sec"><div class="wrap"><div class="row"><h2 class="l">{inline(sec["title"])}</h2>'
            f'<div class="muted read"><ol class="sources">{"".join(items)}</ol></div></div></div></section>')


LAYOUTS = dict(sources=lay_sources, measure=lay_measure, faq=lay_faq, split_scale=lay_split_scale, steps=lay_steps, deep_gallery=lay_deep_gallery, calendar=lay_calendar,
               related=lay_related, bento=lay_bento, days=lay_days, year=lay_year, descent=lay_descent,
               photo_split=lay_photo_split, forest=lay_forest, chapter=lay_chapter, plain=lambda sec, meta, docs: generic(sec))


def page(meta, doc, all_docs):
    if meta.get('article'):
        return article(meta, doc, all_docs)
    wa = wa_link(meta['wa'])
    short = sec_by(doc, 'коротко')
    facts = ''
    if short:
        items = [b for v in blocks_of(short, 'ul') for b in v]
        cap = lambda v: (v[:1].upper() + v[1:]).rstrip('.')
        cells = ''.join(f'<div><dt>{inline(x.split(":", 1)[0])}</dt><dd>{inline(cap(x.split(":", 1)[1].strip()))}</dd></div>' if ':' in x else f'<div><dd>{inline(cap(x))}</dd></div>' for x in items)
        foot = (f'<div class="brief-foot">{wa_btn(wa)}<p>{esc(meta["brief_cta"])}</p></div>' if meta.get('brief_cta') else '')
        facts = (f'<section class="brief" aria-labelledby="korotko"><div class="wrap"><h2 id="korotko" class="cap">{esc(short["title"])}</h2>'
                 f'<dl class="facts">{cells}</dl>{foot}</div></section>')
    hero = f'''<section class="hero"><div class="wrap">
{crumbs(meta)}
<div class="hh"><h1>{inline(doc['h1'])}</h1>
<div class="side"><p class="sub">{inline(doc['sub'])}</p></div></div>
</div></section>
{hero_pic(meta)}
{standfirst(doc)}'''
    # brief_last: справка «Коротко» не под первым фото, а в конце страницы, перед связью (страница-репортаж, владелец 17.12.2026)
    out, used = ([hero] if meta.get('brief_last') else [hero, facts]), {id(short)}
    for step in meta.get('layout', []):
        kind, keys = step[0], step[1]
        opts = step[2] if len(step) > 2 else {}
        if kind == 'map':
            out.append(route_map()); continue
        if kind == 'cols':
            secs = [s for s in (sec_by(doc, k) for k in keys) if s]
            used.update(id(s) for s in secs)
            out.append(lay_cols(secs, opts.get('light', True), opts.get('cls', 'two')))
            continue
        s = sec_by(doc, keys)
        if kind == 'related':
            if s:
                used.add(id(s))
            out.append(lay_related(s, meta, all_docs)); continue
        if not s:
            continue
        used.add(id(s))
        out.append(LAYOUTS[kind](s, meta, all_docs, **opts))
    if meta.get('brief_last') and facts:
        out.append(facts)
    rest = [s for s in doc['sections'] if id(s) not in used and s['title']]
    out.extend(generic(s) for s in rest)
    if 'related' not in [st[0] for st in meta.get('layout', [])] and meta.get('related'):
        out.append(lay_related(None, meta, all_docs))
    if meta.get('groups'):
        out.append(group_tiles(meta, all_docs))
    # отдельной строкой ниже плиток, чтобы не читалась как подпись к одной из них (13.12.2026)
    out.append(f'<div class="wrap"><p class="updated dark-updated" style="margin:0;padding:clamp(56px,6vw,88px) 0 0">Обновлено: {UPDATED}</p></div>')
    out.append(cta(wa, meta.get('cta_img')))
    return shell(meta, doc, wa, '\n'.join(out))


# ---------- раздел и вопросы ----------
def hub(meta, doc, all_docs):
    """Страница раздела: заголовок, фото, вводный абзац и плитки страниц раздела."""
    wa = wa_link(meta['wa'])
    out = f'''<section class="hero"><div class="wrap">
{crumbs(meta)}
<div class="hh"><h1>{inline(doc['h1'])}</h1>
<div class="side"><p class="sub">{inline(doc['sub'])}</p></div></div>
</div></section>
{hero_pic(meta)}
{standfirst(doc) if doc.get('lead') else ''}
{stub_note(meta)}
{group_tiles(meta, all_docs)}
{cta(wa, meta.get('cta_img'))}'''
    return shell(meta, doc, wa, out)


def faq_page(meta, doc, all_docs):
    """Отдельная страница частых вопросов."""
    wa = wa_link(meta['wa'])
    qa = sec_by(doc, 'частые вопросы')
    more = ''.join(f'<p style="margin-top:40px">{inline(v)}</p>' for s_ in doc['sections'] if s_ is not qa for k, v in s_['blocks'] if k == 'p')
    out = f'''<section class="hero"><div class="wrap">
{crumbs(meta)}
<div class="hh"><h1>{inline(doc['h1'])}</h1>
<div class="side"><p class="sub">{inline(doc['sub'])}</p></div></div>
</div></section>
<section class="sec" id="voprosy"><div class="wrap"><div class="row">
<div style="flex:1 1 340px"><p class="updated" style="margin:0">Обновлено: {UPDATED}</p></div>
<div style="flex:2 1 560px">{faq(qa['faq'])}{more}</div></div></div></section>
{cta(wa)}'''
    return shell(meta, doc, wa, out)


# ---------- справка ----------
def cite(html_):
    return re.sub(r'\s?((?:\[\d+\])+)', lambda m: '<sup>' + ' '.join(re.findall(r'\d+', m.group(1))) + '</sup>', html_)




def article(meta, doc, all_docs):
    wa = wa_link(meta['wa'])
    body, toc = [], []
    first = doc['sections'][0]
    bl = first['blocks']
    i = 0
    while i < len(bl):
        kind, val = bl[i]; i += 1
        if kind == 'p':
            m = re.match(r'^\*\*(.+?)\.\*\*\s*(.*)$', val)
            if m:
                t = m.group(1); sid = slug(t); toc.append((sid, t))
                body.append(f'<h2 id="{sid}">{esc(t)}</h2>')
                if m.group(2):
                    body.append(f'<p>{cite(inline(m.group(2)))}</p>')
                if 'растёт' in t.lower():
                    body.append(GROWTH)
                if t.lower().startswith('где ловят'):
                    body.append(RIVER)
                if 'сезон' in t.lower() and i < len(bl) and bl[i][0] == 'ul':
                    cards = ''.join(f'<div><b>{esc(x.split(":", 1)[0])}</b>{cite(inline(x.split(":", 1)[1].strip()))}</div>' for x in bl[i][1])
                    body.append(f'<div class="seasons">{cards}</div>'); i += 1
                continue
            if (val.startswith('Выше моста') or val.startswith('Ниже моста')) and i < len(bl) and bl[i][0] == 'ul':
                box = f'<div><p>{cite(inline(val))}</p><ul>{"".join(f"<li>{cite(inline(x))}</li>" for x in bl[i][1])}</ul></div>'
                i += 1
                if body and body[-1].startswith('<div class="rules">'):
                    body[-1] = body[-1][:-6] + box + '</div>'
                else:
                    body.append(f'<div class="rules">{box}</div>')
                continue
            links = re.findall(r'\[([^\]]+)\]\(([^)\s]+)\)', val)
            if links and val.startswith('Поездки'):
                lead = val.split(':', 1)[0]
                body.append(f'<p style="margin-top:56px">{esc(lead)}:</p><div class="go" style="margin-top:0">' + ''.join(f'<a href="{u}">{esc(t)}{ARR}</a>' for t, u in links) + '</div>')
                continue
            body.append(f'<p>{cite(inline(val))}</p>')
        elif kind == 'ul':
            body.append('<ul>' + ''.join(f'<li>{cite(inline(x))}</li>' for x in val) + '</ul>')
        elif kind == 'img':
            body.append(f'<figure>{picture(val[0], val[1], "(max-width: 900px) 100vw, 820px")}</figure>')
    qa = sec_by(doc, 'частые вопросы')
    if qa and qa['faq']:
        toc.append(('voprosy', qa['title']))
        body.append(f'<h2 id="voprosy">{esc(qa["title"])}</h2>{faq(qa["faq"])}')
    src = sec_by(doc, 'источники')
    if src:
        toc.append(('istochniki', src['title']))
        items = []
        for v in blocks_of(src, 'p') + [x for u in blocks_of(src, 'ul') for x in u]:
            v = re.sub(r'^\d+\.\s*', '', v)
            m = re.match(r'^(.*?):\s*(https?://\S+)$', v)
            items.append(f'<li><a href="{m.group(2)}" rel="nofollow">{esc(m.group(1))}</a></li>' if m else f'<li>{inline(v)}</li>')
        body.append(f'<h2 id="istochniki" class="cap" style="margin-top:72px">{esc(src["title"])}</h2><ol class="sources">{"".join(items)}</ol>')
    stats = ''.join(f'<div><b class="{c}">{n}{f"<small>{u}</small>" if u else ""}</b><p>{esc(t)} <sup style="color:var(--sky)">{s}</sup></p></div>' for n, u, t, s, c in meta.get('stats', []))
    latin = re.search(r'\(([A-Z][a-z]+ [a-z]+)\)', doc['lead'] + ' ' + ' '.join(blocks_of(first, 'p')))
    nsrc = len(blocks_of(src, 'p') + [x for u in blocks_of(src, 'ul') for x in u]) if src else 0
    words = len(re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', ''.join(body))))
    out = f'''<section class="art-hero"><div class="wrap">
{crumbs(meta)}
{f'<p class="latin">{latin.group(1)}</p>' if latin else ''}
<h1>{inline(doc['h1'])}</h1>
<p class="sub">{inline(doc['sub'])}</p>
<p class="lead">{inline(doc['lead'])}</p>
<p class="meta"><span>Справка</span><span>{max(1, round(words / 180))} минут чтения</span><span>{nsrc} источников</span><span>Обновлено: {UPDATED}</span></p>
</div></section>
{hero_pic(meta)}
{f'<section class="deep" aria-label="Главные цифры"><div class="wrap"><div class="stats">{stats}</div></div></section>' if stats else ''}
<div class="sec light"><div class="wrap art-wrap">
<nav class="toc" aria-label="Содержание">{''.join(f'<a href="#{a}">{esc(b)}</a>' for a, b in toc)}</nav>
<article class="art">{''.join(body)}<p class="updated">Обновлено: {UPDATED}</p></article>
</div></div>'''
    return shell(meta, doc, wa, out, cta_off=True)


def ld_base(meta, doc):
    url = SITE + meta['url']
    upd = meta.get('updated_iso', UPDATED_ISO)
    person = {"@type": "Person", "name": "Вадим Рубинов", "address": {"@type": "PostalAddress", "addressLocality": "Vancouver", "addressRegion": "BC", "addressCountry": "CA"}}
    img = SITE + (f"/avtorskie-tury/img/{meta['hero']}-1600.webp" if meta.get('hero') else '/og-home.jpg')
    if meta.get('article'):
        main = {"@context": "https://schema.org", "@type": "Article", "headline": plain(doc['h1']), "description": doc['description'], "inLanguage": "ru",
                "url": url, "mainEntityOfPage": url, "datePublished": UPDATED_ISO, "dateModified": upd, "image": img,
                "author": {"@type": "Person", "name": "Вадим Рубинов", "address": person["address"]},
                "publisher": ORG,
                "about": meta.get('about', {"@type": "Thing", "name": plain(doc['h1'])}),
                "citation": [m.group(1) for m in re.finditer(r'(https?://\S+)', ' '.join(x for s_ in doc['sections'] if (s_['title'] or '').lower().startswith('источники') for x in blocks_of(s_, 'p')))]}
    else:
        main = {"@context": "https://schema.org", "@type": "WebPage", "name": plain(doc['h1']), "description": doc['description'], "inLanguage": "ru",
                "url": url, "dateModified": upd, "image": img, "publisher": ORG}
    ld = [main]
    if not meta.get('kind') and not meta.get('article') and meta.get('trip', True):
        trip = {"@context": "https://schema.org", "@type": "TouristTrip", "name": plain(doc['h1']), "description": doc['description'],
                "url": url, "image": img, "inLanguage": "ru",
                "provider": {"@type": "Organization", "@id": SITE + "/#org", "name": BRAND, "url": SITE + "/", "foundingDate": "2009",
                             "founder": {"@type": "Person", "name": "Вадим Рубинов"},
                             "address": {"@type": "PostalAddress", "addressLocality": "Vancouver", "addressRegion": "BC", "addressCountry": "CA"},
                             "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "url": wa_link(meta['wa']), "availableLanguage": ["ru", "en"]}}}
        if meta.get('itinerary'):
            trip["itinerary"] = {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i, "item": {"@type": "Place", "name": n}} for i, n in enumerate(meta['itinerary'], 1)]}
        ld.append(trip)
    faqs = [x for s in doc['sections'] for x in s['faq']]
    if faqs:
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "ru", "mainEntity": [
            {"@type": "Question", "name": plain(q), "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faqs]})
    path = [(BRAND, SITE + '/')]
    cn, cu = meta.get('crumb') or (None, None)
    if cn and cu:
        path.append((cn, SITE + cu))
    path.append((meta.get('short') or plain(doc['h1']), url))
    ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(path, 1)]})
    return ld


def slug(s):
    tr = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', ['a','b','v','g','d','e','e','zh','z','i','y','k','l','m','n','o','p','r','s','t','u','f','h','ts','ch','sh','sch','','y','','e','yu','ya']))
    return re.sub(r'[^a-z0-9]+', '-', ''.join(tr.get(c, c) for c in (s or '').lower())).strip('-')


PAGES_BY_URL = {m['url']: m for m in PAGES.values()}
DOCS = {}
KINDS = dict(home=lambda meta, doc, docs: home(meta, doc), hub=hub, faq=faq_page, stub=stub_page)


REDIRECTS = {x: '/expeditions/' for x in ('public/avtorskie-tury/index.html', 'public/kanada/index.html',
                                          'public/rybalka/index.html', 'public/otchety/index.html', 'public/ekspeditsii/index.html')}
# Убранные 12.12.2026 заглушки: хостинг продолжает отдавать удалённые файлы, поэтому на их месте стоят переадресации.
REDIRECTS.update({f'public/{x}/index.html': '/expeditions/' for x in (
    'dalnyaya-rybalka-3', 'primer-ekspeditsii-1', 'primer-ekspeditsii-2', 'primer-ekspeditsii-3',
    'otchety/primer-1', 'otchety/primer-2', 'otchety/primer-3')})
REDIRECTS.update({f'public/{x}/index.html': '/articles/' for x in ('tunets', 'losos', 'paltus', 'reka-freyzer', 'tofino')})
# Временная «О нас» перенесена на /about/ 17.12.2026.
REDIRECTS['public/about-new/index.html'] = '/about/'
# Адреса до 13.12.2026 (транслит): отправляют на английские.
REDIRECTS.update({f'public/{a}/index.html': f'/{b}/' for a, b in (
    ('osetr-na-den', 'sturgeon-day'), ('freyzer-tofino', 'fraser-tofino'), ('belyy-osetr', 'white-sturgeon'),
    ('chto-takoe-heli-ski', 'what-is-heli-ski'), ('stati', 'articles'), ('voprosy', 'faq'), ('partneram', 'partners'),
    ('rybalka-na-tuntsa', 'bluefin-tuna'), ('dalnyaya-rybalka-2', 'fishing-2'),
    ('ekspeditsiya-1', 'expedition-1'), ('ekspeditsiya-2', 'expedition-2'), ('ekspeditsiya-3', 'expedition-3'))})


def main():
    docs = DOCS
    for key, meta in PAGES.items():
        f = os.path.join(CONTENT, key + '.txt')
        docs[meta['url']] = parse(open(f, encoding='utf-8').read()) if os.path.exists(f) else stub_doc(meta)
    for key, meta in PAGES.items():
        doc = docs[meta['url']]
        out = os.path.join(ROOT, meta['path'])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(KINDS.get(meta.get('kind'), page)(meta, doc, docs))
        print('ok', meta['path'], len(doc['title']), 'знаков в title,', len(doc['description']), 'в description')
    for path, to in REDIRECTS.items():  # прежние адреса
        os.makedirs(os.path.dirname(os.path.join(ROOT, path)), exist_ok=True)
        open(os.path.join(ROOT, path), 'w', encoding='utf-8').write(
            f'<!DOCTYPE html>\n<html lang="ru">\n<head>\n<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
            f'<meta http-equiv="refresh" content="0; url={to}">\n<link rel="canonical" href="{SITE}{to}">\n<title>Семь экспедиций</title>\n</head>\n'
            f'<body><a href="{to}">Перейти</a></body>\n</html>\n')
        print('ok', path, '→', to)


if __name__ == '__main__':
    main()
