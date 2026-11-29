# -*- coding: utf-8 -*-
"""Фото → WebP без EXIF и геолокации. Запуск: python3 src/images.py
- orig/hero/pc.jpg   — главный фон на ПК, 16:9, от 1920×1080
- orig/hero/mob.jpg  — главный фон на телефоне, 4:5, от 1080×1350
- orig/uslugi/<адрес-услуги>.jpg — фото услуги 4:3, от 1600×1200 (карточка и фон страницы услуги)"""
from pathlib import Path
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent; O = ROOT / "orig"; A = ROOT / "assets" / "img"
EXT = {".jpg", ".jpeg", ".png", ".webp"}

def save(src, out_base, ratio, sizes, q=80):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        w = max(sizes); im = ImageOps.fit(im, (w, round(w / ratio)), Image.LANCZOS)
        clean = Image.new("RGB", im.size); clean.paste(im)
        out_base.parent.mkdir(parents=True, exist_ok=True)
        for s in sizes: clean.resize((s, round(s / ratio)), Image.LANCZOS).save(f"{out_base}-{s}.webp", "WEBP", quality=q, method=6)

def main():
    n = 0
    for f in sorted((O / "hero").glob("*")):
        if f.suffix.lower() in EXT and f.stem in ("pc", "mob"):
            save(f, A / "hero" / f.stem, 16 / 9 if f.stem == "pc" else 4 / 5, (800, 1200, 1920) if f.stem == "pc" else (480, 800), q=78); n += 1
    for f in sorted((O / "uslugi").glob("*")):
        if f.suffix.lower() in EXT: save(f, A / "uslugi" / f.stem.lower(), 4 / 3, (480, 800, 1200)); n += 1
    print("фото обработано:", n)

if __name__ == "__main__":
    main()
