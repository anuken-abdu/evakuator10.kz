# -*- coding: utf-8 -*-
"""Сайт эвакуатора в Костанае: src/ → dist/. Запуск: python3 src/build.py (Vercel запускает сам, только чистый Python).
Тексты — src/data.py. Фото — orig/ → python3 src/images.py."""
import json, re, shutil, sys, html, os, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data import *

ROOT = Path(__file__).resolve().parent.parent; DIST = ROOT / "dist"; IMG = ROOT / "assets" / "img"
VER = "2911261"
E = html.escape
PREVIEW = os.environ.get("EVK_PREVIEW") == "1"   # только для локальной проверки дизайна: подставляет тестовые контакты
if PREVIEW:
    BRAND = BRAND or "Эвакуатор Костанай"; SITE_URL = SITE_URL or "https://www.example.kz"
    PHONE_DISPLAY = PHONE_DISPLAY or "8 700 000 00 00"; PHONE_TEL = PHONE_TEL or "+77000000000"; WA_NUMBER = WA_NUMBER or "77000000000"
miss = [k for k in ("BRAND", "SITE_URL", "PHONE_DISPLAY", "PHONE_TEL", "WA_NUMBER") if not globals()[k]]
if miss: sys.exit("Заполните в src/data.py: " + ", ".join(miss) + " — без них сайт не собирается.")
SITE_URL = SITE_URL.rstrip("/")
SV = {s["slug"]: s for s in SERVICES}
WA = f"https://wa.me/{WA_NUMBER}"
def wa(text): return WA + "?text=" + urllib.request.quote(text)
HELLO = "Здравствуйте! Нужен эвакуатор."
INDEXNOW_KEY = "kst" + __import__("hashlib").md5((SITE_URL or "preview").encode()).hexdigest()[:24]   # ключ для Bing/IndexNow — ChatGPT ищет через Bing
POLICY = "/politika/"

_P = {
 "phone": '<path d="M5 3h4l2 5-3 2a11 11 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
 "up": '<path d="M12 20V5M5 12l7-7 7 7"/>', "back": '<path d="M20 12H5M12 5l-7 7 7 7"/>', "x": '<path d="M5 5l14 14M19 5L5 19"/>',
 "menu": '<path d="M3 7h18M3 12h18M3 17h18"/>', "send": '<path d="M3 11l18-8-8 18-2-8z"/>', "arr": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
 "head": '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><path d="M4 14h3v6H5a1 1 0 0 1-1-1zM20 14h-3v6h2a1 1 0 0 0 1-1z"/><path d="M17 20c0 1.2-1.8 2-4 2"/>',
}
def ic(n): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_P[n]}</svg>'
WA_IC = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.2-.2.3-.8 1-.9 1.1-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5.3-.5c.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zm8.4-18.2A11.8 11.8 0 0 0 1.7 17.8L0 24l6.4-1.7A11.8 11.8 0 0 0 24 12a11.7 11.7 0 0 0-3.6-8.4z"/></svg>'

# ---------------------------------------------------------------- фото (заглушка того же размера, пока файла нет)
def _has(p): return (ROOT / p.lstrip("/")).with_name(Path(p).name + "-800.webp").exists()
def pic(p, alt, sizes, w=1200, h=900, eager=False, cls=""):
    if p and _has(p):
        pr = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return (f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{p}-800.webp" srcset="{p}-480.webp 480w, {p}-800.webp 800w, {p}-1200.webp 1200w" '
                f'sizes="{sizes}" alt="{E(alt)}" width="{w}" height="{h}" {pr} decoding="async">')
    return f'<span class="noph{" " + cls if cls else ""}" role="img" aria-label="{E(alt)}"></span>'
def svc_img(slug): return f"/assets/img/uslugi/{slug}"
def hero_pic(alt):
    pc = IMG / "hero" / "pc-1200.webp"; mob = IMG / "hero" / "mob-800.webp"
    if not pc.exists(): return '<span class="hero-bg noph" aria-hidden="true"></span>', ""
    sm = '<source media="(max-width: 767px)" srcset="/assets/img/hero/mob-480.webp 480w, /assets/img/hero/mob-800.webp 800w" sizes="100vw">' if mob.exists() else ""
    h = (f'<picture class="hero-bg">{sm}<img src="/assets/img/hero/pc-1200.webp" srcset="/assets/img/hero/pc-800.webp 800w, /assets/img/hero/pc-1200.webp 1200w, /assets/img/hero/pc-1920.webp 1920w" '
         f'sizes="100vw" alt="{E(alt)}" width="1920" height="1080" fetchpriority="high" decoding="async"></picture>')
    pre = (f'<link rel="preload" as="image" href="/assets/img/hero/mob-800.webp" imagesrcset="/assets/img/hero/mob-480.webp 480w, /assets/img/hero/mob-800.webp 800w" imagesizes="100vw" media="(max-width: 767px)">\n' if mob.exists() else "") + \
          f'<link rel="preload" as="image" href="/assets/img/hero/pc-1200.webp" imagesrcset="/assets/img/hero/pc-800.webp 800w, /assets/img/hero/pc-1200.webp 1200w, /assets/img/hero/pc-1920.webp 1920w" imagesizes="100vw"{" media=" + chr(34) + "(min-width: 768px)" + chr(34) if mob.exists() else ""}>\n'
    return h, pre

def minify_css(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S); s = re.sub(r"\s*\n\s*", "", s)
    return re.sub(r"\s*([{};,>])\s*", r"\1", s).replace(";}", "}")
CSS = minify_css((ROOT / "src" / "styles.css").read_text(encoding="utf-8"))

def gtag():
    if not TAG_ID and not GADS_ID: return ""
    main = TAG_ID or GADS_ID
    cfg = f"  gtag('config', '{main}');\n" + (f"  gtag('config', '{GADS_ID}');\n" if GADS_ID and GADS_ID != main else "") + (f"  gtag('config', '{TAG_GA}');\n" if TAG_GA else "")
    t = ("<!-- Google tag (gtag.js) -->\n" f'<script async src="https://www.googletagmanager.com/gtag/js?id={main}"></script>\n'
         "<script>\n  window.dataLayer = window.dataLayer || [];\n  function gtag(){dataLayer.push(arguments);}\n  gtag('js', new Date());\n\n" + cfg + "</script>\n")
    if GADS_ID and GADS_LABEL:
        t += ("<script>\n  function gtag_report_conversion(url) {\n    var done = false;\n    var callback = function () { if (done) return; done = true; if (typeof(url) != 'undefined') { window.location = url; } };\n"
              f"    if (typeof gtag === 'function') {{ gtag('event', 'conversion', {{ 'send_to': '{GADS_ID}/{GADS_LABEL}', 'transport_type': 'beacon', 'event_callback': callback }}); }}\n"
              "    setTimeout(callback, 800);\n    return false;\n  }\n</script>\n")
    return t

H24_TXT = " Работаем круглосуточно." if H24 else ""
def price_answer():
    if not PRICES: return COMMON_FAQ[0][1]
    return "; ".join(f"{a} — {b}" for a, b in PRICES[:3]) + ". Точную сумму называем по телефону или в WhatsApp до выезда."
FAQ_MAIN = [(COMMON_FAQ[0][0], price_answer())] + COMMON_FAQ[1:] + ([("Работаете ночью и в выходные?", "Да, работаем круглосуточно, без выходных.")] if H24 else [])
def price_table():
    if not PRICES: return ""
    return '<ul class="pt">' + "".join(f"<li><span>{E(a)}</span><b>{E(b)}</b></li>" for a, b in PRICES) + "</ul>"
def org():
    return {"@type": "AutomotiveBusiness", "@id": SITE_URL + "/#org", "name": BRAND, "url": SITE_URL + "/", "telephone": PHONE_TEL,
            "description": f"Эвакуатор {CITY_IN}: легковые, грузовые и спецтехника по городу, {REGION_PO} и по всему Казахстану.",
            "image": SITE_URL + "/assets/og.png", "logo": SITE_URL + "/assets/icon-512.png",
            "address": {"@type": "PostalAddress", "addressLocality": CITY, "addressRegion": REGION, "addressCountry": "KZ"},
            "geo": {"@type": "GeoCoordinates", "latitude": GEO[0], "longitude": GEO[1]},
            "areaServed": [{"@type": "City", "name": CITY}, {"@type": "AdministrativeArea", "name": REGION}, {"@type": "Country", "name": "Казахстан"}]
                          + [{"@type": "City", "name": t[1]} for t in TOWNS] + [{"@type": "City", "name": r[1]} for r in ROUTES],
            "sameAs": [WA], "currenciesAccepted": "KZT",
            **({"openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}} if H24 else {}),
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Услуги эвакуатора", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["h1"], "url": f"{SITE_URL}/{s['slug']}/"}} for s in SERVICES]}}
def crumbs_ld(items): return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE_URL + u} for i, (n, u) in enumerate(items)]}
def faq_ld(faq): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}

def logo():
    inner = '<img src="/assets/logo.webp" alt="" width="180" height="44" decoding="async">' if (ROOT / "assets" / "logo.webp").exists() else f'<b>{E(BRAND)}</b>'
    return f'<a class="logo" href="/" aria-label="{E(BRAND)} — на главную">{inner}</a>'

NAV = [("Услуги", "/uslugi/"), ("Грузовые", "/gruzovoy-evakuator/"), ("Межгород", "/mezhgorod/"), ("Область", "/oblast/"), ("Цены", "/ceny/"), ("Статьи", "/stati/"), ("Контакты", "/kontakty/")]
def header(cur):
    nav = "".join(f'<a href="{u}"{" aria-current=page" if cur == u or (u != "/" and cur.startswith(u) and u not in ("/gruzovoy-evakuator/",)) else ""}>{n}</a>' for n, u in NAV)
    return f'''<a class="skip" href="#main">К содержимому</a>
<header class="hd"><div class="w hd-in">{logo()}
<nav class="nav" aria-label="Главное меню">{nav}</nav>
<div class="hd-r"><a class="hd-tel" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><a class="hd-ic" href="tel:{PHONE_TEL}" aria-label="Позвонить {PHONE_DISPLAY}">{ic("phone")}</a>
<button class="burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="drawer">{ic("menu")}</button></div></div></header>
<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Меню" hidden><div class="d-p">
<div class="d-x">{logo()}<button type="button" data-close aria-label="Закрыть меню">{ic("x")}</button></div>
<nav aria-label="Меню"><a href="/">Главная</a>{"".join(f'<a href="{u}">{n}</a>' for n, u in NAV)}<a href="/voprosy/">Вопросы</a></nav>
<div class="d-bt"><a class="btn" href="tel:{PHONE_TEL}">{ic("phone")}Позвонить</a><a class="btn line" href="{wa(HELLO)}" target="_blank" rel="noopener">{WA_IC}WhatsApp</a></div></div></div>'''

def footer():
    col = lambda g: "".join(f'<a href="/{s["slug"]}/">{s["name"]}</a>' for s in SERVICES if s["g"] == g)
    rts = "".join(f'<a href="/mezhgorod/kostanay-{r[0]}/">{CITY} — {r[1]}</a>' for r in ROUTES[:9]) + '<a href="/mezhgorod/">Все направления</a>'
    tws = "".join(f'<a href="/oblast/{t[0]}/">{t[1]}</a>' for t in TOWNS)
    return f'''<footer class="ft"><div class="w">
<div class="ft-top"><div class="ft-a">{logo()}<p>Эвакуатор {CITY_IN}: легковые, грузовые и спецтехника. Город, область и межгород по всему Казахстану.</p>
<a class="ft-tel" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><a href="{wa(HELLO)}" target="_blank" rel="noopener">Написать в WhatsApp</a></div>
<div><p class="ft-h">Легковые</p>{col("leg")}<p class="ft-h ft-h2">Особые случаи</p>{col("drug")}</div>
<div><p class="ft-h">Грузовые</p>{col("gruz")}</div>
<div><p class="ft-h">Межгород</p>{rts}</div>
<div><p class="ft-h">Область</p>{tws}<p class="ft-h ft-h2">Ещё</p><a href="/ceny/">Цены</a><a href="/stati/">Статьи</a><a href="/voprosy/">Вопросы</a><a href="/kontakty/">Контакты</a><a href="{POLICY}">Политика конфиденциальности</a></div></div>
<div class="bt"><span>© {E(BRAND)}, {CITY}</span><a href="https://www.anuken.kz" target="_blank" rel="noopener">Разработка и продвижение Anuken.kz</a></div>
</div></footer>'''

CHAT_Q = ["Сколько стоит эвакуатор?", "Есть грузовой эвакуатор?", "Возите в другой город?", "Как быстро приедете?"]
def flo():
    q = "".join(f"<button type=button>{x}</button>" for x in CHAT_Q)
    return f'''<div class="flo"><a class="sm" href="/" data-back aria-label="Назад" title="Назад">{ic("back")}</a>
<button class="sm" type="button" data-top hidden aria-label="Наверх" title="Наверх">{ic("up")}</button>
<button class="flo-c" type="button" data-chat aria-label="Онлайн-консультант">{ic("head")}<span>Консультант</span></button></div>
<template id="chat-t"><section class="chat" id="chat" aria-label="Онлайн-консультант">
<div class="chat-h"><span class="av">{ic("head")}</span><span><b>Консультант</b><small>ИИ-помощник, ответит сразу</small></span><button type="button" data-chat-x aria-label="Закрыть чат">{ic("x")}</button></div>
<div class="chat-l" aria-live="polite"></div><div class="chat-q">{q}</div>
<form class="chat-f"><label class="sr" for="cq">Ваш вопрос</label><input id="cq" name="q" autocomplete="off" placeholder="Ваш вопрос" maxlength="500"><button type="submit" aria-label="Отправить">{ic("send")}</button></form>
<a class="chat-w" href="{wa(HELLO)}" target="_blank" rel="noopener">{WA_IC}Написать диспетчеру в WhatsApp</a></section></template>'''

SITEMAP = []; LONG = []
_SHORT = r"(?<![\w])(в|во|и|с|со|к|о|об|у|а|на|по|за|от|до|из|не|без|для|при|под|или|но|что|как)\s(?=\S)"
def typo(h):
    def t(m):
        x = re.sub(_SHORT, lambda k: k.group(1) + " ", m.group(0), flags=re.I)
        x = re.sub(r"(?<=\d) (?=\d)", " ", x)
        return x.replace(" —", " —")
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<template\b.*?</template>)", h, flags=re.S)
    return "".join(p if p.startswith(("<script", "<style", "<template")) else re.sub(r"(?<=>)[^<]+", t, p) for p in parts)

def page(path, title, desc, body, cur="", ld=None, noindex=False, og_type="website", preload=""):
    if len(title) > 60 or len(desc) > 160: LONG.append((path, len(title), len(desc)))
    url = SITE_URL + (path if path != "/404.html" else "/")
    cfg = json.dumps({"wa": WA_NUMBER, "tel": PHONE_TEL, "phone": PHONE_DISPLAY, "hello": HELLO}, ensure_ascii=False)
    graph = [org(), {"@type": "WebSite", "@id": SITE_URL + "/#site", "url": SITE_URL + "/", "name": BRAND, "inLanguage": "ru"}] + (ld or [])
    doc = f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
{gtag()}<script>document.documentElement.className+=" js"</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{f'<meta name="google-site-verification" content="{GSC_META}" />' + chr(10) if GSC_META else ""}<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{"" if path == "/404.html" else f'<link rel="canonical" href="{url}">'}
{'<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">'}
<meta name="theme-color" content="#0f1012">
<meta property="og:type" content="{og_type}"><meta property="og:locale" content="ru_KZ"><meta property="og:site_name" content="{E(BRAND)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE_URL}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="KZ-KUS"><meta name="geo.placename" content="{CITY}"><meta name="geo.position" content="{GEO[0]};{GEO[1]}"><meta name="ICBM" content="{GEO[0]}, {GEO[1]}">
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48"><link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/tenor-sans-cyrillic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/commissioner-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
{preload}<style>{CSS}</style>
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>
</head>
<body>
{header(cur or path)}
<main id="main">
{body}
</main>
{footer()}
{flo()}
<script>window.__C={cfg}</script>
<script src="/assets/app.js?v={VER}" defer></script>
</body>
</html>
'''
    head, sep, rest = doc.partition("<body>")
    doc = head + sep + typo(rest)
    if GADS_ID and GADS_LABEL:
        doc = re.sub(r'<a ((?:(?!onclick)[^>])*?)href="tel:([^"]+)"', lambda m: f'<a {m.group(1)}href="tel:{m.group(2)}" onclick="return gtag_report_conversion(&#39;tel:{m.group(2)}&#39;)"', doc)
        doc = re.sub(r'<a ((?:(?!onclick)[^>])*?)href="(https://wa\.me/[^"]+)"', lambda m: f'<a {m.group(1)}href="{m.group(2)}" onclick="gtag_report_conversion()"', doc)
    out = DIST / path.strip("/") / "index.html" if path != "/404.html" else DIST / "404.html"
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text(doc, encoding="utf-8")
    if path != "/404.html" and not noindex: SITEMAP.append(path)

# ---------------------------------------------------------------- блоки
def crumbs(items, light=True):
    out = []
    for i, (n, u) in enumerate(items):
        out.append(f'<span aria-current="page">{E(n)}</span>' if i == len(items) - 1 else f'<a href="{u}">{E(n)}</a><span aria-hidden="true">/</span>')
    return f'<nav class="crumbs{" lt" if light else ""}" aria-label="Хлебные крошки">{"".join(out)}</nav>'
def sh(title, sub="", tag="h2", link=None):
    l = f'<a class="more" href="{link[1]}">{link[0]}{ic("arr")}</a>' if link else ""
    return f'<div class="sh"><div><{tag}>{title}</{tag}>{f"<p>{sub}</p>" if sub else ""}</div>{l}</div>'
def call_btns(msg=HELLO, light=False):
    return (f'<div class="act"><a class="btn" href="tel:{PHONE_TEL}">{ic("phone")}Позвонить</a>'
            f'<a class="btn {"wl" if light else "line"}" href="{wa(msg)}" target="_blank" rel="noopener">{WA_IC}WhatsApp</a></div>')
def gcols(n): return 4 if n % 4 == 0 and (n >= 8 or n == 4) else 3
def card(s):
    return (f'<a class="pc" href="/{s["slug"]}/"><span class="pc-i">{pic(svc_img(s["slug"]), s["h1"], "(max-width: 759px) 82vw, (max-width: 1023px) 33vw, 25vw")}</span>'
            f'<span class="pc-t"><b>{s["name"]}</b><span>{s["short"]}</span></span></a>')
def cards(slugs, row=True): return f'<div class="grid c{gcols(len(slugs))}{" row" if row else ""}">' + "".join(card(SV[x]) for x in slugs) + "</div>"
def tiles(items):
    """Текстовые плитки одинакового размера: направления межгорода, города области."""
    if len(items) % 3 and len(items) % 4: items = items[: len(items) - len(items) % 4]   # ряды всегда полные
    return f'<ul class="tl c{gcols(len(items))}">' + "".join(f'<li><a href="{u}"><b>{E(t)}</b><span>{E(s)}</span></a></li>' for t, s, u in items) + "</ul>"
def route_tiles(skip="", limit=None): return tiles([(f"{CITY} — {r[1]}", "Туда и обратно", f"/mezhgorod/kostanay-{r[0]}/") for r in ROUTES if r[0] != skip][:limit])
def town_tiles(skip=""): return tiles([(t[1], f"Эвакуатор в {t[2]}", f"/oblast/{t[0]}/") for t in TOWNS if t[0] != skip])
def gruz_list(): return '<ul class="rl">' + "".join(f'<li><a href="/{x}/"><b>{SV[x]["name"]}</b><span>{SV[x]["short"]}</span>{ic("arr")}</a></li>' for x in GRUZ) + "</ul>"
def rows(items): return '<ul class="rows">' + "".join(f"<li>{E(x)}</li>" for x in items) + "</ul>"
def cells(items, cls="c4"): return f'<ul class="cells {cls}">' + "".join(f"<li><h3>{E(h)}</h3><p>{E(p)}</p></li>" for h, p in items) + "</ul>"
def faq_html(faq): return '<div class="faq">' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in faq) + "</div>"
def articles_html(skip=""):
    a = [x for x in ARTICLES if x["slug"] != skip]
    return f'<div class="arts c{gcols(len(a)) if len(a) % 3 and len(a) % 4 == 0 else 3}">' + "".join(f'<a class="ar" href="/stati/{x["slug"]}/"><b>{E(x["title"])}</b><span>{E(x["lead"])}</span><i>Читать{ic("arr")}</i></a>' for x in a[:3]) + "</div>"

def quiz(tip="", kuda="", ctx=""):
    fs = ""
    for i, (key, q, opts) in enumerate(QUIZ):
        pre = tip if key == "tip" else kuda if key == "kuda" else ""
        o = "".join(f'<label><input type="radio" name="{key}" value="{E(x)}"{" checked" if x == pre else ""}><span>{E(x)}</span></label>' for x in opts)
        fs += f'<fieldset class="qs{" on" if i == 0 else ""}"><legend>{q}</legend><div class="opts">{o}</div></fieldset>'
    return f'''<form class="qz" id="qz" novalidate data-ctx="{E(ctx)}"><div class="qz-bar" aria-hidden="true"><i></i></div>
{fs}<fieldset class="qs qs-f"><legend>Откуда и куда?</legend>
<label>Откуда<span class="geo-in"><input name="otkuda" data-msg="Откуда" placeholder="Адрес или место на трассе"><button type="button" class="geo-b" data-geo-fill aria-label="Подставить моё местоположение" title="Моё местоположение">{ic("pin")}</button></span></label>
<label>Куда<input name="kudaadr" data-msg="Куда" placeholder="Адрес или город"></label>
<label>Машина<input name="avto" data-msg="Машина" placeholder="Марка и модель"></label>
<label>Телефон<input name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 7__ ___ __ __" required></label>
<button class="btn full" type="submit">{WA_IC}Отправить в WhatsApp</button>
<small class="full">Нажимая кнопку, вы соглашаетесь с <a href="{POLICY}">политикой конфиденциальности</a>.</small></fieldset>
<div class="qz-nav"><button type="button" class="lnk" data-prev disabled>{ic("back")}Назад</button><button type="button" class="btn sm2" data-next>Дальше{ic("arr")}</button></div></form>'''
def calc(tip="", kuda="", ctx="", title="Узнайте цену до выезда"):
    return f'''<section class="calc" id="zayavka"><div class="w calc-in"><div class="calc-t"><h2>{title}</h2>
<p>Ответьте на три вопроса — диспетчер назовёт стоимость и время подачи. Срочно — звоните.</p>
<a class="calc-tel" href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>
<p class="geo-p"><button type="button" class="lnk" data-geo>{ic("pin")}Отправить геолокацию</button><span>Откроем WhatsApp с точкой на карте — диспетчер увидит, где машина.</span></p></div><div>{quiz(tip, kuda, ctx)}</div></div></section>'''

def phero(cr, h1, lead, img="", msg=HELLO):
    bg = pic(img, h1, "100vw", eager=True, cls="ph-bg") if img else '<span class="ph-bg noph" aria-hidden="true"></span>'
    return f'''<section class="phero">{bg}<div class="w phero-in">{crumbs(cr)}<h1>{h1}</h1><p class="lead">{lead}</p>{call_btns(msg, True)}</div></section>'''
def frow(): return '<ul class="frow">' + "".join(f"<li><b>{h}</b><span>{p}</span></li>" for h, p in FACTS) + "</ul>"

# ---------------------------------------------------------------- страницы
GRUZ = [s["slug"] for s in SERVICES if s["g"] == "gruz"]
def build_home():
    bg, pre = hero_pic(f"Эвакуатор {CITY_IN}")
    body = f"""<section class="hero">{bg}<div class="w hero-in"><h1>Эвакуатор {CITY_IN} и по всему Казахстану</h1>
<p class="lead">Эвакуатор {CITY_IN}: легковые машины, внедорожники, грузовики и спецтехника. Работаем по городу, {REGION_PO} и возим межгород по всему Казахстану. Цену называем до выезда.{H24_TXT}</p>
{call_btns(light=True)}</div><div class="w hero-f">{frow()}</div></section>
<section class="s"><div class="w">{sh("Что перевозим", "Легковые и мото, грузовые и спецтехника, сложные случаи.", link=("Все услуги", "/uslugi/"))}{cards([s["slug"] for s in SERVICES])}</div></section>
<section class="s dark"><div class="w split"><div>{sh("Грузовые эвакуаторы", f"Грузовики, автобусы, тягачи, спецтехника и сельхозтехника — {CITY_IN}, по области и по всему Казахстану.")}{call_btns("Здравствуйте! Нужен грузовой эвакуатор.", True)}</div>
{gruz_list()}</div></section>
<section class="s"><div class="w">{sh("Межгород из Костаная", "Перевозим машины в любой город Казахстана и обратно.", link=("Все направления", "/mezhgorod/"))}{route_tiles(limit=HOME_ROUTES)}</div></section>
<section class="s soft"><div class="w">{sh("Как мы работаем")}{cells(STEPS)}</div></section>
{calc(ctx="Главная")}
<section class="s"><div class="w split"><div>{sh("От чего зависит цена", "Точную сумму называем до выезда.", link=("Подробнее о ценах", "/ceny/"))}</div>{cells(PRICE_FACTORS, "c2")}</div></section>
<section class="s soft"><div class="w">{sh(f"Эвакуатор по {REGION_PO}", link=("Все города", "/oblast/"))}{town_tiles()}</div></section>
<section class="s"><div class="w split"><div>{sh("Частые вопросы", link=("Все вопросы", "/voprosy/"))}</div>{faq_html(FAQ_MAIN)}</div></section>
<section class="s soft"><div class="w">{sh("Статьи", link=("Все статьи", "/stati/"))}{articles_html()}</div></section>"""
    page("/", f"Эвакуатор {CITY_IN} {'круглосуточно — легковые и грузовые' if H24 else '— легковые, грузовые, межгород'}", f"Эвакуатор {CITY_IN}: легковые, внедорожники, грузовики и спецтехника. Город, область и межгород по всему Казахстану. Цена до выезда.",
         body, "/", [faq_ld(FAQ_MAIN)], preload=pre)

def build_services_index():
    cr = [("Главная", "/"), ("Услуги", "/uslugi/")]
    secs = f'<section class="s"><div class="w">{sh("Все услуги", "Легковые и мото, грузовые и спецтехника, сложные случаи и межгород.")}{cards([s["slug"] for s in SERVICES], row=False)}</div></section>' + \
        f'<section class="s dark"><div class="w split"><div>{sh("Грузовые эвакуаторы", "Грузовики, автобусы, тягачи, спецтехника и сельхозтехника.")}</div>{gruz_list()}</div></section>'
    body = phero(cr, f"Услуги эвакуатора {CITY_IN}", f"Эвакуация легковых машин, внедорожников, мотоциклов, грузовиков, тягачей, спецтехники и сельхозтехники {CITY_IN}, по области и по всему Казахстану.", svc_img("evakuaciya-legkovyh")) + secs + calc(ctx="Услуги")
    page("/uslugi/", f"Услуги эвакуатора {CITY_IN} | {BRAND}"[:60], f"Все услуги эвакуатора {CITY_IN}: легковые, внедорожники, мото, грузовые, тягачи, спецтехника, сельхозтехника, после ДТП, межгород.", body, "/uslugi/", [crumbs_ld(cr)])

def build_services():
    for s in SERVICES:
        path = f"/{s['slug']}/"; cr = [("Главная", "/"), ("Услуги", "/uslugi/"), (s["name"], path)]
        faq = s["faq"] + COMMON_FAQ[:max(0, 4 - len(s["faq"]))]
        same = [x["slug"] for x in SERVICES if x["g"] == s["g"] and x["slug"] != s["slug"]][:3]
        if len(same) < 3: same += [x["slug"] for x in SERVICES if x["slug"] not in same and x["slug"] != s["slug"]][: 3 - len(same)]
        tip = {"leg": "Легковая", "gruz": "Грузовик"}.get(s["g"], "")
        tip = {"evakuaciya-vnedorozhnikov": "Внедорожник", "evakuaciya-mikroavtobusov": "Микроавтобус или Газель", "evakuaciya-mototsiklov": "Мотоцикл",
               "perevozka-spectehniki": "Спецтехника", "perevozka-selhoztehniki": "Спецтехника"}.get(s["slug"], tip)
        mzh = f'<section class="s"><div class="w">{sh("Межгород", "Эту услугу выполняем и в другие города Казахстана.", link=("Все направления", "/mezhgorod/"))}{route_tiles()}</div></section>' if s["slug"] in ("evakuator-mezhgorod",) or s["g"] == "gruz" else ""
        body = f"""{phero(cr, s["h1"], s["lead"], svc_img(s["slug"]), f"Здравствуйте! Нужен эвакуатор: {s['name'].lower()}.")}
<section class="s"><div class="w split"><div>{sh("Что делаем", "Цену и время подачи называем до выезда.")}</div>{rows(s["inc"])}</div></section>
<section class="s soft"><div class="w">{sh("Как проходит вызов")}{cells(STEPS)}</div></section>
{mzh}
<section class="s{" soft" if mzh else ""}"><div class="w split"><div>{sh("От чего зависит цена")}</div>{cells(PRICE_FACTORS, "c2")}</div></section>
{calc(tip, "В другой город" if s["slug"] == "evakuator-mezhgorod" else "", ctx=s["name"])}
<section class="s"><div class="w split"><div>{sh("Вопросы")}</div>{faq_html(faq)}</div></section>
<section class="s soft"><div class="w">{sh("Другие услуги", link=("Все услуги", "/uslugi/"))}{cards(same)}</div></section>"""
        t = s["title"] or (f"{s['h1']} | {BRAND}" if len(s["h1"]) + len(BRAND) + 3 <= 60 else s["h1"])
        d = f"{s['h1']}: {s['short'].lower()}. Город, область и межгород по Казахстану. Цена до выезда."
        if len(d) > 160: d = f"{s['h1']}. Город, область и межгород по Казахстану. Цена до выезда."
        srv = {"@type": "Service", "name": s["h1"], "serviceType": s["name"], "description": s["lead"], "provider": {"@id": SITE_URL + "/#org"},
               "areaServed": [{"@type": "City", "name": CITY}, {"@type": "Country", "name": "Казахстан"}], "url": SITE_URL + path}
        page(path, t, d, body, path, [crumbs_ld(cr), srv, faq_ld(faq)])

def build_routes():
    cr = [("Главная", "/"), ("Межгород", "/mezhgorod/")]
    body = phero(cr, f"Эвакуатор межгород из Костаная", f"Перевозим легковые машины, грузовики и спецтехнику {CITY_FROM} в любой город Казахстана и обратно. Цену называем до выезда — она зависит от расстояния, типа машины и её состояния.", svc_img("evakuator-mezhgorod")) + \
        f'<section class="s"><div class="w">{sh("Направления", "Возим и в другие города и посёлки — уточните по телефону.")}{route_tiles()}</div></section>' + \
        f'<section class="s soft"><div class="w split"><div>{sh("От чего зависит цена")}</div>{cells(PRICE_FACTORS, "c2")}</div></section>' + calc(kuda="В другой город", ctx="Межгород")
    page("/mezhgorod/", f"Эвакуатор межгород из Костаная по Казахстану", f"Эвакуатор межгород {CITY_FROM}: Астана, Алматы, Караганда, Актобе, Шымкент и другие города. Легковые, грузовые, спецтехника. Цена до выезда.", body, "/mezhgorod/", [crumbs_ld(cr)])
    for slug, name, acc, gen, reg in ROUTES:
        path = f"/mezhgorod/kostanay-{slug}/"; crr = cr + [(f"{CITY} — {name}", path)]
        where = f"{name} — {reg}" if reg != "столица" else f"{name} — столица Казахстана"
        faq = [(f"Сколько стоит эвакуатор {CITY} — {name}?", "Зависит от типа машины и её состояния. Позвоните или напишите в WhatsApp — назовём точную цену до выезда."),
               (f"Из {gen} в {CITY} тоже везёте?", f"Да, перевозим в обе стороны: {CITY_FROM} в {acc} и из {gen} в {CITY}."),
               ("Сколько времени займёт перевозка?", "Зависит от дороги и погоды. Диспетчер назовёт время вместе с ценой, до выезда."),
               ("Грузовик или спецтехнику тоже повезёте?", "Да, есть грузовые эвакуаторы. Скажите марку и вес — подберём транспорт."),
               ("Можно поехать вместе с машиной?", "Обычно да — уточните при звонке.")]
        lead = f"Эвакуатор {CITY_FROM} в {acc} и из {gen} в {CITY}: перевозим легковые машины, внедорожники, грузовики и спецтехнику. Цену называем до выезда.{H24_TXT}"
        about = [("Туда и обратно", f"Везём {CITY_FROM} в {acc} и из {gen} в {CITY}. Можно заказать и в одну сторону."),
                 ("Любая машина", "Легковые, внедорожники, микроавтобусы, грузовики, тягачи и спецтехника."),
                 ("Цена до выезда", "Сумму называем по телефону или в WhatsApp, когда знаем машину и адреса."),
                 ("Куда привезём", f"{where}. Доставим до дома, стоянки, СТО или другого адреса.")]
        body = f"""{phero(crr, f"Эвакуатор {CITY} — {name}", lead, svc_img("evakuator-mezhgorod"), f"Здравствуйте! Нужен эвакуатор {CITY} — {name}.")}
<section class="s"><div class="w">{sh(f"Межгород {CITY} — {name}")}{cells(about)}</div></section>
<section class="s soft"><div class="w">{sh(f"Что везём в {acc}")}{cards(["evakuaciya-legkovyh", "evakuaciya-vnedorozhnikov", "gruzovoy-evakuator"])}</div></section>
<section class="s"><div class="w split"><div>{sh("От чего зависит цена")}</div>{cells(PRICE_FACTORS, "c2")}</div></section>
{calc(kuda="В другой город", ctx=f"{CITY} — {name}")}
<section class="s"><div class="w split"><div>{sh("Вопросы")}</div>{faq_html(faq)}</div></section>
<section class="s soft"><div class="w">{sh("Другие направления")}{route_tiles(slug)}</div></section>"""
        t = f"Эвакуатор {CITY} — {name} и обратно | {BRAND}"
        if len(t) > 60: t = f"Эвакуатор {CITY} — {name} и обратно"
        page(path, t, f"Эвакуатор {CITY_FROM} в {acc} и из {gen} в {CITY}: легковые, грузовые, спецтехника. Цена до выезда, звоните или пишите в WhatsApp.", body, path,
             [crumbs_ld(crr), {"@type": "Service", "name": f"Эвакуатор {CITY} — {name}", "serviceType": "Эвакуатор межгород", "provider": {"@id": SITE_URL + "/#org"},
              "areaServed": [{"@type": "City", "name": CITY}, {"@type": "City", "name": name}], "url": SITE_URL + path}, faq_ld(faq)])

def build_towns():
    cr = [("Главная", "/"), ("Область", "/oblast/")]
    body = phero(cr, f"Эвакуатор по {REGION_PO}", f"Выезжаем в города и посёлки области: Рудный, Лисаковск, Житикара, Аркалык, Тобыл, Затобольск. Возим машины в {CITY} и другие города Казахстана.", svc_img("evakuaciya-legkovyh")) + \
        f'<section class="s"><div class="w">{town_tiles()}</div></section>' + calc(kuda="По области", ctx="Область")
    page("/oblast/", f"Эвакуатор по Костанайской области | {BRAND}"[:60], f"Эвакуатор в Рудном, Лисаковске, Житикаре, Аркалыке, Тобыле и Затобольске. Легковые и грузовые, перевозка в {CITY} и по Казахстану.", body, "/oblast/", [crumbs_ld(cr)])
    for slug, name, loc, gen in TOWNS:
        path = f"/oblast/{slug}/"; crt = cr + [(name, path)]
        lead = f"Эвакуатор в {loc}: легковые машины, внедорожники, грузовики и спецтехника. Перевозим по городу, в {CITY} и в другие города Казахстана. Цену называем до выезда."
        faq = [(f"Выезжаете в {name}?", f"Да, выезжаем в {name} и окрестности. Скажите адрес — назовём время подачи и цену."),
               (f"Сколько стоит эвакуатор из {gen} в {CITY}?", "Зависит от машины и её состояния. Назовём точную сумму до выезда."),
               ("Есть грузовой эвакуатор?", "Да, есть эвакуаторы для грузовиков и спецтехники.")]
        body = f"""{phero(crt, f"Эвакуатор в {loc}", lead, svc_img("evakuaciya-legkovyh"), f"Здравствуйте! Нужен эвакуатор в {loc}.")}
<section class="s"><div class="w">{sh("Что перевозим")}{cards(["evakuaciya-legkovyh", "gruzovoy-evakuator", "evakuaciya-posle-dtp"])}</div></section>
<section class="s soft"><div class="w">{sh("Как проходит вызов")}{cells(STEPS)}</div></section>
{calc(kuda="По области", ctx=f"Эвакуатор в {loc}")}
<section class="s"><div class="w split"><div>{sh("Вопросы")}</div>{faq_html(faq)}</div></section>
<section class="s soft"><div class="w">{sh("Другие города области")}{town_tiles(slug)}</div></section>"""
        t = f"Эвакуатор в {loc} — легковые и грузовые | {BRAND}"
        if len(t) > 60: t = f"Эвакуатор в {loc} — легковые и грузовые"
        page(path, t, f"Эвакуатор в {loc}: легковые, грузовые, спецтехника. Перевозка в {CITY} и по всему Казахстану. Цена до выезда.", body, path,
             [crumbs_ld(crt), {"@type": "Service", "name": f"Эвакуатор в {loc}", "provider": {"@id": SITE_URL + "/#org"}, "areaServed": {"@type": "City", "name": name}, "url": SITE_URL + path}, faq_ld(faq)])

def build_prices():
    cr = [("Главная", "/"), ("Цены", "/ceny/")]
    faq = [FAQ_MAIN[0], ("Цена может измениться на месте?", "Цену называем до выезда по вашему описанию. Если на месте условия сложнее — например, машина в кювете, — скажем об этом до начала работ."), COMMON_FAQ[1]]
    body = phero(cr, f"Цены на эвакуатор {CITY_IN}", "Стоимость зависит от расстояния, типа машины, её состояния и условий погрузки. Точную сумму называем по телефону или в WhatsApp до выезда.", svc_img("gruzovoy-evakuator")) + \
        (f'<section class="s"><div class="w split"><div>{sh("Цены", "Минимальная стоимость. Точную сумму называем до выезда.")}</div>{price_table()}</div></section>' if PRICES else "") + \
        f'<section class="s{" soft" if PRICES else ""}"><div class="w split"><div>{sh("От чего зависит цена")}</div>{cells(PRICE_FACTORS, "c2")}</div></section>' + \
        f'<section class="s soft"><div class="w">{sh("Как узнать цену")}{cells(STEPS)}</div></section>' + calc(ctx="Цены") + \
        f'<section class="s"><div class="w split"><div>{sh("Вопросы о цене")}</div>{faq_html(faq)}</div></section>'
    page("/ceny/", f"Цены на эвакуатор {CITY_IN} | {BRAND}"[:60], f"От чего зависит цена эвакуатора {CITY_IN}: расстояние, тип машины, состояние, погрузка. Точная цена — до выезда.", body, "/ceny/", [crumbs_ld(cr), faq_ld(faq)])

def build_faq():
    cr = [("Главная", "/"), ("Вопросы", "/voprosy/")]
    seen, faq = set(), []
    for q, a in FAQ_MAIN + [x for s in SERVICES for x in s["faq"]]:
        if q not in seen: seen.add(q); faq.append((q, a))
    body = phero(cr, "Вопросы об эвакуаторе", f"Ответы на частые вопросы: цена, межгород, грузовые эвакуаторы, машины не на ходу и после ДТП.", svc_img("evakuaciya-posle-dtp")) + \
        f'<section class="s"><div class="w narrow">{faq_html(faq)}</div></section>' + calc(ctx="Вопросы")
    page("/voprosy/", f"Вопросы об эвакуаторе {CITY_IN} | {BRAND}"[:60], f"Ответы на вопросы об эвакуаторе {CITY_IN}: цена, межгород, грузовые, машины не на ходу, после ДТП.", body, "/voprosy/", [crumbs_ld(cr), faq_ld(faq)])

MONTHS = ["января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
def build_articles():
    cr = [("Главная", "/"), ("Статьи", "/stati/")]
    allart = '<div class="arts c3">' + "".join(f'<a class="ar" href="/stati/{x["slug"]}/"><b>{E(x["title"])}</b><span>{E(x["lead"])}</span><i>Читать{ic("arr")}</i></a>' for x in ARTICLES) + "</div>"
    body = phero(cr, "Статьи об эвакуации", "Что делать, если машина сломалась, какой эвакуатор нужен и как считается цена межгород.", svc_img("evakuator-iz-kyuveta")) + f'<section class="s"><div class="w">{allart}</div></section>'
    page("/stati/", f"Статьи об эвакуации автомобилей | {BRAND}"[:60], "Полезное об эвакуации: поломка на трассе, выбор эвакуатора, цена межгород, порядок после ДТП, эвакуация зимой.", body, "/stati/", [crumbs_ld(cr)])
    y, m, dd = ARTICLE_DATE.split("-"); human = f"{int(dd)} {MONTHS[int(m) - 1]} {y}"
    for a in ARTICLES:
        path = f"/stati/{a['slug']}/"; cra = cr + [(a["title"], path)]
        secs = "".join(f"<h2>{E(h)}</h2>" + rows(li) for h, li in a["body"])
        body = f"""<section class="s art-s"><div class="w">{crumbs(cra, False)}<article class="art"><h1>{E(a["title"])}</h1><p class="dt"><time datetime="{ARTICLE_DATE}">{human}</time></p>
<p class="lead">{E(a["lead"])}</p>{secs}</article></div></section>{calc(ctx="Статья")}<section class="s"><div class="w">{sh("Другие статьи")}{articles_html(a["slug"])}</div></section>"""
        art = {"@type": "Article", "headline": a["title"], "description": a["desc"], "datePublished": ARTICLE_DATE, "dateModified": ARTICLE_DATE, "inLanguage": "ru",
               "author": {"@id": SITE_URL + "/#org"}, "publisher": {"@id": SITE_URL + "/#org"}, "mainEntityOfPage": SITE_URL + path, "image": SITE_URL + "/assets/og.png"}
        page(path, a["title"] if len(a["title"]) + len(BRAND) + 3 > 60 else f"{a['title']} | {BRAND}", a["desc"], body, "/stati/", [crumbs_ld(cra), art], og_type="article")

def build_contacts():
    cr = [("Главная", "/"), ("Контакты", "/kontakty/")]
    ct = f'''<dl class="ct"><div><dt>Телефон</dt><dd><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a></dd></div><div><dt>WhatsApp</dt><dd><a href="{wa(HELLO)}" target="_blank" rel="noopener">Написать сообщение</a></dd></div>
<div><dt>Город</dt><dd>{CITY}, {REGION}</dd></div><div><dt>Где работаем</dt><dd>Город, область и весь Казахстан</dd></div></dl>'''
    body = phero(cr, "Контакты", f"Звоните или пишите в WhatsApp: назовём цену и время подачи эвакуатора {CITY_IN}, по области и межгород.") + f'<section class="s"><div class="w">{ct}</div></section>' + calc(ctx="Контакты")
    page("/kontakty/", f"Контакты эвакуатора {CITY_IN} | {BRAND}"[:60], f"Эвакуатор {CITY_IN}: {PHONE_DISPLAY}, WhatsApp. Город, область и межгород по всему Казахстану.", body, "/kontakty/", [crumbs_ld(cr)])

def build_privacy():
    body = f"""<section class="s art-s"><div class="w">{crumbs([("Главная", "/"), ("Политика конфиденциальности", POLICY)], False)}<div class="art"><h1>Политика конфиденциальности</h1>
<h2>Какие данные мы получаем</h2><p>Номер телефона, адреса и описание машины, которые вы указываете в форме или пишете в WhatsApp, а также вопросы в онлайн-чате.</p>
<h2>Зачем</h2><p>Чтобы ответить на заявку и организовать эвакуацию. Мы не передаём данные третьим лицам, кроме случаев, предусмотренных законодательством Республики Казахстан.</p>
<h2>Как отправляются данные</h2><p>Форма не хранит данные на сайте: заявка открывается в WhatsApp, и вы сами отправляете сообщение.</p>
<h2>Аналитика</h2><p>Сайт может использовать Google Analytics и Google Ads для подсчёта посещений и обращений. Эти сервисы используют файлы cookie.</p>
<h2>Связь</h2><p>Вопросы о данных — по телефону <a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a>.</p></div></div></section>"""
    page(POLICY, f"Политика конфиденциальности | {BRAND}"[:60], "Как мы обрабатываем данные из формы заявки и онлайн-чата.", body)

def build_404():
    body = f'<section class="s p404"><div class="w"><p class="ey">Ошибка 404</p><h1>Такой страницы нет</h1><p class="lead">Возможно, адрес изменился. Нужен эвакуатор — звоните.</p>{call_btns()}<p class="p404-h"><a class="more" href="/">На главную{ic("arr")}</a></p></div></section>'
    page("/404.html", f"Страница не найдена | {BRAND}"[:60], "Страница не найдена.", body, noindex=True)

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "anthropic-ai", "PerplexityBot", "Perplexity-User", "Google-Extended", "Googlebot", "Applebot-Extended", "Bingbot", "YandexBot", "DuckAssistBot", "CCBot"]
def build_meta():
    (DIST / "robots.txt").write_text("".join(f"User-agent: {b}\nAllow: /\nDisallow: /api/\n\n" for b in AI_BOTS) + f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    pri = lambda p: "1.0" if p == "/" else "0.9" if p.strip("/") in SV else "0.8" if p.startswith(("/mezhgorod", "/oblast")) else "0.6"
    sm = "".join(f"<url><loc>{SITE_URL}{p}</loc><lastmod>{ARTICLE_DATE}</lastmod><priority>{pri(p)}</priority></url>" for p in SITEMAP)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    (DIST / "site.webmanifest").write_text(json.dumps({"name": BRAND, "short_name": BRAND, "start_url": "/", "display": "standalone", "background_color": "#0f1012", "theme_color": "#0f1012",
        "icons": [{"src": "/assets/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/assets/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, ensure_ascii=False), encoding="utf-8")
    svc = "\n".join(f"- {s['h1']} ({s['short'][:1].lower() + s['short'][1:]}): {SITE_URL}/{s['slug']}/" for s in SERVICES)
    pr = ("\n## Цены\n" + "\n".join(f"- {a}: {b}" for a, b in PRICES) + "\n- Точную сумму называем до выезда.\n") if PRICES else ""
    llms = f"""# {BRAND} — эвакуатор {CITY_IN}

> {BRAND} — эвакуатор {CITY_IN} (Казахстан). Телефон и WhatsApp: {PHONE_DISPLAY}. Легковые машины, внедорожники, микроавтобусы, мотоциклы, грузовики, тягачи, спецтехника и сельхозтехника. Работаем по городу, {REGION_PO} и межгород по всему Казахстану в обе стороны.{H24_TXT} Цену называем до выезда.

## Как заказать
- Позвонить: {PHONE_DISPLAY} (tel:{PHONE_TEL})
- Написать в WhatsApp: {WA}
- Отправить геолокацию в WhatsApp — диспетчер увидит, где стоит машина
- Сказать: какая машина, где стоит, куда везти, на ходу ли
{pr}
## Услуги
{svc}

## Межгород из Костаная и обратно
""" + "\n".join(f"- {CITY} — {r[1]} и {r[1]} — {CITY} ({r[4]}): {SITE_URL}/mezhgorod/kostanay-{r[0]}/" for r in ROUTES) + "\n\n## Костанайская область\n" + "\n".join(f"- Эвакуатор в {t[2]}: {SITE_URL}/oblast/{t[0]}/" for t in TOWNS) + \
    "\n\n## От чего зависит цена\n" + "\n".join(f"- {h}: {p}" for h, p in PRICE_FACTORS) + "\n\n## Частые вопросы\n" + "\n".join(f"### {q}\n{a}\n" for q, a in FAQ_MAIN) + \
    f"\n## Страницы\n- Цены: {SITE_URL}/ceny/\n- Вопросы: {SITE_URL}/voprosy/\n- Статьи: {SITE_URL}/stati/\n- Контакты: {SITE_URL}/kontakty/\n"
    (DIST / "llms.txt").write_text(llms, encoding="utf-8")
    (DIST / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY, encoding="utf-8")

def build_chat_data():
    sv = [{"s": s["slug"], "n": s["name"], "d": s["short"], "u": f"/{s['slug']}/", "k": CHAT_ALIASES[s["slug"]]} for s in SERVICES]
    t = {"hi": f"Здравствуйте! Я онлайн-консультант. Спросите о цене, межгороде или грузовом эвакуаторе. Срочно — звоните {PHONE_DISPLAY}.",
         "price": "Цена зависит от расстояния, типа машины, её состояния и условий погрузки. Точную сумму диспетчер назовёт по телефону или в WhatsApp до выезда.",
         "mzh": "Да, возим межгород по всему Казахстану — легковые, грузовые и спецтехнику. Скажите, откуда и куда, — назовём цену до выезда.",
         "time": f"Время подачи зависит от того, где машина. Позвоните {PHONE_DISPLAY} — диспетчер скажет точное время.",
         "gruz": "Да, есть грузовые эвакуаторы: грузовики, автобусы, тягачи, спецтехника и сельхозтехника. Скажите марку и вес — подберём транспорт.",
         "area": "Да, выезжаем по области: Рудный, Лисаковск, Житикара, Аркалык, Тобыл, Затобольск и другие населённые пункты.",
         "state": "Да, увезём и машину не на ходу, после ДТП или из кювета: затягиваем лебёдкой на платформу. Опишите ситуацию диспетчеру.",
         "svc": "{n}: {d}. Подробнее — на странице услуги, цену назовём до выезда.",
         "def": f"Подскажу по ценам, межгороду и грузовым эвакуаторам. Срочно — звоните {PHONE_DISPLAY} или пишите в WhatsApp.",
         "call": "Позвонить", "wa": "В WhatsApp", "typing": "Печатает…", "q": "Вопрос"}
    (DIST / "assets" / "chat.json").write_text(json.dumps({"sv": sv, "t": t}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir(); shutil.copytree(ROOT / "assets", DIST / "assets")
    shutil.copyfile(ROOT / "src" / "app.js", DIST / "assets" / "app.js")
    if (ROOT / "assets" / "favicon.ico").exists(): shutil.copyfile(ROOT / "assets" / "favicon.ico", DIST / "favicon.ico")
    build_home(); build_services_index(); build_services(); build_routes(); build_towns(); build_prices(); build_faq(); build_articles()
    build_contacts(); build_privacy(); build_404(); build_meta(); build_chat_data()
    print("страниц:", len(SITEMAP) + 1)
    for p, t, d in LONG: print(f"  длинный title/description: {p} title={t} desc={d}")

if __name__ == "__main__":
    main()
