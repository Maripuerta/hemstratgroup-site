"""
Builds hemstratgroup.org  /  Construye el sitio de Hemispheric Strategies Group.

    python3 build.py

Reads:   site.yml, team.yml, content/en/*.md, content/es/*.md, content/<lang>/insights/*.md
Writes:  site/   (this folder is what gets published)
"""
import os, re, html, shutil, hashlib, datetime
import yaml, markdown

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'site')
SITE = yaml.safe_load(open(os.path.join(ROOT, 'site.yml'), encoding='utf-8'))
TEAM = yaml.safe_load(open(os.path.join(ROOT, 'team.yml'), encoding='utf-8'))['people']
LANGS = ['en', 'es']
MD_EXT = ['extra', 'md_in_html', 'sane_lists', 'smarty']
V = hashlib.md5(b''.join(open(os.path.join(ROOT, 'assets', f), 'rb').read()
                         for f in ('style.css', 'site.js'))).hexdigest()[:8]
MONTHS = {'en': ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
                 'September', 'October', 'November', 'December'],
          'es': ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto',
                 'septiembre', 'octubre', 'noviembre', 'diciembre']}
T = {  # interface words
    'en': {'read': 'Read', 'more': 'Learn more', 'by': 'By', 'orig': 'Originally published in',
           'all_insights': 'All insights', 'switch': 'Español', 'menu': 'Menu', 'rights': 'All rights reserved.',
           'contact_us': 'Contact us', 'notfound': 'Page not found', 'back': 'Back to the home page'},
    'es': {'read': 'Leer', 'more': 'Ver más', 'by': 'Por', 'orig': 'Publicado originalmente en',
           'all_insights': 'Todos los análisis', 'switch': 'English', 'menu': 'Menú', 'rights': 'Todos los derechos reservados.',
           'contact_us': 'Contáctenos', 'notfound': 'Página no encontrada', 'back': 'Volver al inicio'},
}

# simple line icons (24x24) used on cards; key names can be used in content as  icon: politics
ICONS = {
    'politics': '<path d="M3 21h18M5 21V10m4 11V10m6 11V10m4 11V10M2 10h20L12 3z"/>',
    'economy': '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-7"/><path d="M16 7h4v4"/>',
    'geo': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
    'situation': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/><path d="M8 11h6M11 8v6"/>',
    'paper': '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    'ngo': '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c0-3.5 2.7-6 6-6s6 2.5 6 6M14 14.5c.6-.3 1.3-.5 2-.5 3.3 0 6 2.5 6 6"/>',
    'seminar': '<rect x="3" y="4" width="18" height="12" rx="1"/><path d="M8 20h8M12 16v4"/><path d="M7 9h6M7 12h10"/>',
    'strategy': '<path d="M12 2l3 6 6 .9-4.5 4.3 1 6.3L12 16.5 6.5 19.5l1-6.3L3 8.9 9 8z"/>',
    'data': '<rect x="4" y="12" width="3" height="8"/><rect x="10.5" y="7" width="3" height="13"/><rect x="17" y="3" width="3" height="17"/>',
    'briefcase': '<rect x="3" y="7" width="18" height="13" rx="1"/><path d="M9 7V4h6v3M3 13h18"/>',
    'book': '<path d="M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z"/>',
    'quote': '<path d="M7 7h4v5c0 3-2 5-4 5M14 7h4v5c0 3-2 5-4 5"/>',
    'mic': '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    'court': '<path d="M12 3v18M5 21h14M6 8h12M6 8l-3 6h6zM18 8l-3 6h6z"/>',
}


def icon(name):
    p = ICONS.get(name or '', ICONS['geo'])
    return (f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>')


def read_md(path):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n?(.*)$', text, re.S)
    if not m:
        return {}, text
    return (yaml.safe_load(m.group(1)) or {}), m.group(2)


def md(text):
    return markdown.markdown(str(text or ''), extensions=MD_EXT)


def mdi(text):
    """inline markdown (no surrounding <p>)"""
    return re.sub(r'^<p>(.*)</p>$', r'\1', md(text).strip(), flags=re.S)


def esc(s):
    return html.escape(str(s or ''), quote=True)


def url(lang, slug):
    return f'/{lang}/' if slug in ('', 'index', 'home') else f'/{lang}/{slug}/'


def fmt_date(d, lang):
    if isinstance(d, str):
        try:
            d = datetime.date.fromisoformat(d)
        except ValueError:
            return d
    if not isinstance(d, datetime.date):
        return str(d or '')
    m = MONTHS[lang][d.month - 1]
    return f'{m} {d.day}, {d.year}' if lang == 'en' else f'{d.day} de {m} de {d.year}'


def link_attrs(href):
    return ' target="_blank" rel="noopener"' if str(href).startswith('http') else ''


# ---------------------------------------------------------------- sections
def r_cards(sec, lang):
    out = []
    for it in sec.get('items') or []:
        title = esc(it.get('title'))
        if it.get('link'):
            title = f'<a href="{esc(it["link"])}"{link_attrs(it["link"])}>{title}</a>'
        body = ''
        if it.get('text'):
            body += f'<div class="card-text">{md(it["text"])}</div>'
        if it.get('list'):
            body += '<ul class="ticks">' + ''.join(f'<li>{mdi(x)}</li>' for x in it['list']) + '</ul>'
        more = ''
        if it.get('link'):
            more = (f'<a class="more" href="{esc(it["link"])}"{link_attrs(it["link"])}>'
                    f'{esc(it.get("link_label") or T[lang]["more"])} →</a>')
        sub = f'<p class="card-sub">{esc(it["subtitle"])}</p>' if it.get('subtitle') else ''
        out.append(f'<article class="card">{icon(it.get("icon"))}<h3>{title}</h3>{sub}{body}{more}</article>')
    cols = sec.get('columns', 4 if len(out) % 4 == 0 and len(out) >= 4 else 3)
    return f'<div class="cards cols-{cols}">{"".join(out)}</div>'


def r_records(sec, lang):
    """publications / experience: a clean list with venue and year"""
    out = []
    for it in sec.get('items') or []:
        title = esc(it.get('title'))
        if it.get('link'):
            title = f'<a href="{esc(it["link"])}"{link_attrs(it["link"])}>{title}</a>'
        meta = ' · '.join(esc(x) for x in (it.get('venue'), it.get('year')) if x)
        who = f'<span class="rec-who">{esc(it["authors"])}</span>' if it.get('authors') else ''
        note = f'<p class="rec-note">{mdi(it["text"])}</p>' if it.get('text') else ''
        out.append(f'<li class="rec">{icon(it.get("icon") or sec.get("icon") or "paper")}'
                   f'<div><p class="rec-title">{title}</p><p class="rec-meta">{who}{meta}</p>{note}</div></li>')
    return f'<ul class="records">{"".join(out)}</ul>'


def r_quotes(sec, lang):
    out = []
    for it in sec.get('items') or []:
        title = esc(it.get('title'))
        if it.get('link'):
            title = f'<a href="{esc(it["link"])}"{link_attrs(it["link"])}>{title}</a>'
        who = f'<p class="q-who">{esc(it["person"])}</p>' if it.get('person') else ''
        out.append(f'<article class="quote"><p class="q-outlet">{esc(it.get("outlet"))}</p>'
                   f'<p class="q-title">{title}</p>{who}</article>')
    return f'<div class="quotes">{"".join(out)}</div>'


def initials(name):
    parts = [p for p in re.split(r'\s+', name) if p[:1].isupper() and len(p) > 2]
    return (parts[0][0] + parts[-1][0]) if len(parts) > 1 else name[:2]


def person_card(p, lang, full=True):
    photo = (f'<img src="{esc(p["photo"])}" alt="{esc(p["name"])}" loading="lazy">' if p.get('photo')
             else f'<span class="avatar">{esc(initials(p["name"]))}</span>')
    role = esc(p.get(f'role_{lang}') or p.get('role_en'))
    bio = md(p.get(f'bio_{lang}') or p.get('bio_en')) if full else ''
    name = esc(p['name'])
    if p.get('link'):
        name = f'<a href="{esc(p["link"])}"{link_attrs(p["link"])}>{name}</a>'
    return (f'<article class="person{" lead" if p.get("lead") else ""}"><div class="photo">{photo}</div>'
            f'<div><h3>{name}</h3><p class="role">{role}</p>{bio}</div></article>')


def r_team(sec, lang):
    people = [p for p in TEAM if not sec.get('only_lead') or p.get('lead')]
    full = not sec.get('short')
    return f'<div class="people{" short" if not full else ""}">' + ''.join(person_card(p, lang, full) for p in people) + '</div>'


def r_cta(sec, lang):
    btn = ''
    if sec.get('button'):
        b = sec['button']
        btn = f'<a class="btn light" href="{esc(b["link"])}"{link_attrs(b["link"])}>{esc(b["label"])}</a>'
    return f'<div class="cta-inner"><p>{mdi(sec.get("text"))}</p>{btn}</div>'


def r_insights(sec, lang):
    posts = POSTS[lang][:sec.get('limit', 99)]
    return '<div class="posts">' + ''.join(post_teaser(p, lang) for p in posts) + '</div>'


def r_text(sec, lang):
    return f'<div class="prose">{md(sec.get("text"))}</div>'


RENDER = {'cards': r_cards, 'records': r_records, 'quotes': r_quotes, 'team': r_team,
          'cta': r_cta, 'insights': r_insights, 'text': r_text}


def render_sections(sections, lang):
    out = []
    for i, sec in enumerate(sections or []):
        kind = sec.get('kind', 'cards')
        head = ''
        if sec.get('title') and kind != 'cta':
            head += f'<h2>{esc(sec["title"])}</h2>'
        if sec.get('intro'):
            head += f'<div class="intro">{md(sec["intro"])}</div>'
        cls = f'sec sec-{kind}' + (' tint' if sec.get('tint') else '')
        sid = f' id="{esc(sec["id"])}"' if sec.get('id') else ''
        foot = ''
        if sec.get('link'):
            foot = f'<p class="sec-more"><a href="{esc(sec["link"])}">{esc(sec.get("link_label") or T[lang]["more"])} →</a></p>'
        out.append(f'<section class="{cls}"{sid}><div class="wrap">{head}{RENDER[kind](sec, lang)}{foot}</div></section>')
    return ''.join(out)


# ---------------------------------------------------------------- layout
def logo_img(white=False):
    f = 'logo-white.png' if white else 'logo.png'
    return f'<img src="/assets/img/{f}" alt="{esc(SITE["name"])}" width="779" height="203">'


def page_html(lang, slug, title, body, meta, alt_url):
    s = SITE
    L = s['lang'][lang]
    nav = ''
    for item in L['menu']:
        href = url(lang, item['slug'])
        cur = ' aria-current="page"' if item['slug'] == slug else ''
        nav += f'<li><a href="{href}"{cur}>{esc(item["label"])}</a></li>'
    other = 'es' if lang == 'en' else 'en'
    nav += f'<li class="lang"><a href="{alt_url}" hreflang="{other}" lang="{other}">{T[lang]["switch"]}</a></li>'
    desc = esc(meta.get('description') or L['description'])
    full_title = esc(s['name']) if slug == 'index' else f'{esc(title)} · {esc(s["name"])}'
    hero = meta.get('_hero', '')
    band = '' if hero or meta.get('no_band') else (
        f'<header class="band"><div class="wrap"><p class="kicker">{esc(meta.get("kicker") or s["name"])}</p>'
        f'<h1>{esc(title)}</h1>{"<p class=lede>" + mdi(meta["lede"]) + "</p>" if meta.get("lede") else ""}</div></header>')
    social = ''.join(f'<a href="{esc(x["link"])}" target="_blank" rel="noopener">{esc(x["label"])}</a>'
                     for x in s.get('social', []))
    privacy = url(lang, 'privacy')
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="alternate" hreflang="{other}" href="{s["url"]}{alt_url}">
<link rel="icon" href="/assets/favicon.ico" sizes="any"><link rel="icon" href="/assets/favicon-64.png" type="image/png"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@500;600;700&family=Montserrat:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v={V}">
<meta property="og:title" content="{full_title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:image" content="{s["url"]}/assets/img/share.jpg"><meta name="twitter:card" content="summary_large_image">
</head>
<body class="page-{slug}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap top-in">
<a class="brand" href="{url(lang, 'index')}" aria-label="{esc(s["name"])}">{logo_img()}</a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav">{T[lang]["menu"]}</button>
<nav id="nav"><ul>{nav}</ul></nav>
</div></header>
<main id="main">{hero}{band}{body}</main>
<footer class="foot"><div class="wrap foot-in">
<div><p class="foot-logo">{logo_img(white=True)}</p><p>{esc(L["footer_tag"])}</p></div>
<div><p><a href="mailto:{s["email"]}">{s["email"]}</a></p><p>{esc(s["phone"])}</p><p>{esc(s["location"])}</p></div>
<div class="foot-links">{social}<a href="{privacy}">{esc(L["privacy_label"])}</a></div>
</div><p class="wrap copy">© {datetime.date.today().year} {esc(s["legal_name"])} · {T[lang]["rights"]}</p></footer>
<script src="/assets/site.js?v={V}"></script>
</body>
</html>
'''


def hero_html(h, lang):
    btns = ''.join(f'<a class="btn{" ghost" if i else ""}" href="{esc(b["link"])}">{esc(b["label"])}</a>'
                   for i, b in enumerate(h.get('buttons', [])))
    return (f'<section class="hero"><div class="wrap hero-in"><div>'
            f'<p class="kicker">{esc(h.get("kicker"))}</p><h1>{mdi(h["headline"])}</h1>'
            f'<p class="lede">{mdi(h.get("text"))}</p><div class="btns">{btns}</div></div>'
            f'<div class="hero-art" aria-hidden="true"><img src="/assets/img/planet-mauve.png" alt="" width="640" height="640"></div>'
            f'</div></section>')


def write(path, text):
    full = os.path.join(OUT, path.lstrip('/'))
    if full.endswith('/'):
        full += 'index.html'
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(text)


# ---------------------------------------------------------------- insights (blog)
POSTS = {}


def load_posts():
    for lang in LANGS:
        posts = []
        folder = os.path.join(ROOT, 'content', lang, 'insights')
        for f in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            if not f.endswith('.md'):
                continue
            meta, body = read_md(os.path.join(folder, f))
            if meta.get('draft'):
                continue
            meta['slug'] = meta.get('slug') or re.sub(r'^\d{4}-\d{2}-\d{2}-', '', f[:-3])
            meta['body'] = body
            posts.append(meta)
        posts.sort(key=lambda p: str(p.get('date', '')), reverse=True)
        POSTS[lang] = posts


def post_teaser(p, lang):
    href = url(lang, 'insights/' + p['slug'])
    return (f'<article class="post-card"><p class="post-meta">{esc(p.get("topic", ""))}'
            f'{" · " if p.get("topic") else ""}{fmt_date(p.get("date"), lang)}</p>'
            f'<h3><a href="{href}">{esc(p["title"])}</a></h3>'
            f'<p class="post-by">{T[lang]["by"]} {esc(p.get("author", ""))}</p>'
            f'<p>{mdi(p.get("summary", ""))}</p><a class="more" href="{href}">{T[lang]["read"]} →</a></article>')


def build_posts():
    for lang in LANGS:
        other = 'es' if lang == 'en' else 'en'
        for p in POSTS[lang]:
            alt = url(other, 'insights/' + p['slug']) if any(q['slug'] == p['slug'] for q in POSTS[other]) else url(other, 'insights')
            orig = ''
            if p.get('original'):
                o = p['original']
                orig = (f'<p class="orig">{T[lang]["orig"]} <a href="{esc(o["link"])}" target="_blank" rel="noopener">'
                        f'<em>{esc(o["outlet"])}</em></a>{", " + esc(o["date"]) if o.get("date") else ""}.</p>')
            body = (f'<section class="sec"><div class="wrap narrow"><p class="post-meta">{T[lang]["by"]} {esc(p.get("author", ""))} · '
                    f'{fmt_date(p.get("date"), lang)}</p><div class="prose">{md(p["body"])}</div>{orig}'
                    f'<p class="sec-more"><a href="{url(lang, "insights")}">← {T[lang]["all_insights"]}</a></p></div></section>')
            meta = {'kicker': p.get('topic') or 'Insights', 'description': p.get('summary')}
            write(url(lang, 'insights/' + p['slug']), page_html(lang, 'insights', p['title'], body, meta, alt))


# ---------------------------------------------------------------- main
def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    load_posts()
    pages = 0
    for lang in LANGS:
        folder = os.path.join(ROOT, 'content', lang)
        for f in sorted(os.listdir(folder)):
            if not f.endswith('.md'):
                continue
            slug = f[:-3]
            meta, body = read_md(os.path.join(folder, f))
            other = 'es' if lang == 'en' else 'en'
            alt = url(other, slug) if os.path.exists(os.path.join(ROOT, 'content', other, f)) else url(other, 'index')
            if meta.get('hero'):
                meta['_hero'] = hero_html(meta['hero'], lang)
            content = ''
            if body.strip():
                content += f'<section class="sec"><div class="wrap narrow prose">{md(body)}</div></section>'
            content += render_sections(meta.get('sections'), lang)
            write(url(lang, slug), page_html(lang, slug, meta.get('title', slug), content, meta, alt))
            pages += 1
    build_posts()

    # root: send visitors to their language (English by default)
    root = '''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Hemispheric Strategies Group</title>
<script>var l=(navigator.language||'en').slice(0,2)=='es'?'/es/':'/en/';location.replace(l);</script>
<meta http-equiv="refresh" content="0; url=/en/"><link rel="canonical" href="/en/"></head>
<body><p><a href="/en/">English</a> · <a href="/es/">Español</a></p></body></html>'''
    write('/index.html', root)

    # 404
    nf = f'<section class="sec"><div class="wrap narrow"><p><a href="/en/">{T["en"]["back"]}</a> · <a href="/es/">{T["es"]["back"]}</a></p></div></section>'
    write('/404.html', page_html('en', '404', T['en']['notfound'], nf, {'kicker': '404'}, '/es/'))

    # redirects from the old Sitejet addresses (Apache / LiteSpeed)
    red = SITE.get('redirects', {})
    lines = ['# Built by build.py — do not edit here; edit "redirects" in site.yml',
             'DirectoryIndex index.html', 'ErrorDocument 404 /404.html', 'Options -Indexes',
             'RewriteEngine On',
             'RewriteCond %{HTTPS} off', 'RewriteRule ^(.*)$ https://%{HTTP_HOST}/$1 [L,R=301]',
             'RewriteCond %{HTTP_HOST} ^www\\.(.+)$ [NC]', 'RewriteRule ^(.*)$ https://%1/$1 [L,R=301]']
    for old, new in red.items():
        lines.append(f'RedirectMatch 301 ^{re.escape(old.rstrip("/"))}/?$ {new}')
    write('/.htaccess', '\n'.join(lines) + '\n')

    # sitemap
    urls = []
    for dp, _, fs in os.walk(OUT):
        for f in fs:
            if f == 'index.html' and '/assets' not in dp:
                rel = dp[len(OUT):].replace(os.sep, '/') + '/'
                if rel != '/':
                    urls.append(SITE['url'] + rel)
    write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'<url><loc>{u}</loc></url>\n' for u in sorted(urls)) + '</urlset>\n')
    write('/robots.txt', f'User-agent: *\nAllow: /\nSitemap: {SITE["url"]}/sitemap.xml\n')
    print(f'Built {pages} pages + {sum(len(v) for v in POSTS.values())} insights into site/')


if __name__ == '__main__':
    main()
