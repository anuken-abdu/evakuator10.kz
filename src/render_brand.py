"""Favicon и баннеры превью (assets/img/og/*.jpg) в стиле сайта. Запуск после build.py, затем build.py ещё раз (нужен Playwright)."""
import base64, hashlib, json, pathlib, html, sys
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import CITY, REGION
ROOT = pathlib.Path(__file__).resolve().parent.parent; A = ROOT / "assets"; OUT = A / "img" / "og"; OUT.mkdir(parents=True, exist_ok=True)
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
F = "".join(f'@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b64(A/"fonts"/f)})}}' for n, f in [
    ("H", "tenor-sans-cyrillic-400-normal.woff2"), ("HL", "tenor-sans-latin-400-normal.woff2"),
    ("B", "commissioner-cyrillic-wght-normal.woff2"), ("BL", "commissioner-latin-wght-normal.woff2")])
INK, PAPER, AC = "#1d2023", "#f1efea", "#2f5d50"
def og_html(t):
    size = 118 if len(t) <= 14 else 92 if len(t) <= 24 else 74
    return f'''<html><head><style>{F}body{{margin:0}}.b{{width:1200px;height:630px;position:relative;background:{PAPER};color:{INK};overflow:hidden}}
.l{{position:absolute;left:64px;top:56px;display:flex;font-family:HL,H;font-size:36px;text-transform:uppercase;letter-spacing:.03em}}.l b{{font-weight:400;padding:10px 12px 8px 0}}.l i{{font-style:normal;background:{AC};color:#f9f8f5;padding:10px 12px 8px}}
.r{{position:absolute;left:64px;right:64px;top:150px;height:1px;background:{INK}}}
h1{{position:absolute;left:64px;right:64px;bottom:150px;margin:0;font-family:HL,H;font-weight:400;font-size:{size}px;line-height:1;text-transform:uppercase;letter-spacing:.01em}}
.s{{position:absolute;left:0;right:0;bottom:0;height:96px;background:{AC};color:#fff;font-family:BL,B;font-weight:600;font-size:24px;letter-spacing:.1em;text-transform:uppercase;display:flex;align-items:center;padding:0 64px}}
</style></head><body><div class="b"><div class="l"><b>Эвакуатор</b><i>10</i></div><div class="r"></div><h1>{html.escape(t)}</h1><div class="s">{CITY}, область, межгород по Казахстану</div></div></body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 512, "height": 512})
    pg.set_content(f'<html><head><style>{F}</style></head><body style="margin:0"><div style="width:512px;height:512px;background:{AC};display:flex;align-items:center;justify-content:center;font-family:HL,H;font-size:300px;color:#fff;line-height:1;padding-top:16px;letter-spacing:-.02em">10</div></body></html>')
    pg.wait_for_timeout(300); pg.screenshot(path=str(A / "icon-512.png"))
    im = Image.open(A / "icon-512.png").convert("RGB")
    im.resize((192, 192), Image.LANCZOS).save(A / "icon-192.png"); im.resize((180, 180), Image.LANCZOS).save(A / "apple-touch-icon.png")
    im.resize((48, 48), Image.LANCZOS).save(A / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    OG = json.loads((ROOT / "src" / "og_list.json").read_text()); man_p = OUT / "manifest.json"
    man = json.loads(man_p.read_text()) if man_p.exists() else {}
    pg2 = b.new_page(viewport={"width": 1200, "height": 630}); n = 0
    for url, (slug, title) in OG.items():
        key = hashlib.md5(("k2" + title).encode()).hexdigest()
        if man.get(slug) == key and (OUT / f"{slug}.jpg").exists(): continue
        pg2.set_content(og_html(title)); pg2.wait_for_timeout(150); pg2.screenshot(path=str(OUT / f"{slug}.jpg"), type="jpeg", quality=86); man[slug] = key; n += 1
    man_p.write_text(json.dumps(man, ensure_ascii=False, indent=1)); b.close()
print("og rendered", n)
