# -*- coding: utf-8 -*-
"""Картинка для превью ссылки 1200×630 (крупно, без контактов). Запуск: python3 src/og.py"""
import os, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from data import CITY_IN
from playwright.sync_api import sync_playwright
A = Path(__file__).resolve().parent.parent / "assets"
f = lambda n: (A / "fonts" / n).as_uri()
H = f"""<html><head><style>
@font-face{{font-family:T;src:url({f('tenor-sans-cyrillic-400-normal.woff2')});unicode-range:U+0400-045F}}
@font-face{{font-family:T;src:url({f('tenor-sans-latin-400-normal.woff2')});unicode-range:U+0000-00FF,U+2000-206F}}
@font-face{{font-family:C;src:url({f('commissioner-cyrillic-wght-normal.woff2')});font-weight:100 900;unicode-range:U+0400-045F}}
@font-face{{font-family:C;src:url({f('commissioner-latin-wght-normal.woff2')});font-weight:100 900;unicode-range:U+0000-00FF,U+2000-206F}}
body{{margin:0;width:1200px;height:630px;background:linear-gradient(135deg,#1c1e21 0%,#0f1012 60%,#16181a 100%);color:#e4e6e9;position:relative;overflow:hidden}}
h1{{position:absolute;left:88px;top:150px;margin:0;font:400 92px/1.06 T;width:1020px}}
p{{position:absolute;left:90px;bottom:84px;margin:0;font:600 34px C;padding-top:22px;border-top:2px solid #c3c9d0;width:1020px}}
</style></head><body><h1>Эвакуатор {CITY_IN} и по всему Казахстану</h1><p>Легковые, грузовые, спецтехника</p></body></html>"""
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    fd, t = tempfile.mkstemp(suffix=".html"); os.write(fd, H.encode()); os.close(fd)
    pg.goto(Path(t).as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300); pg.screenshot(path=str(A / "og.png")); os.unlink(t); b.close()
print("og.png")
