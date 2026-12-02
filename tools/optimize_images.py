# tools/optimize_images.py - lancer : python tools/optimize_images.py
from pathlib import Path

from PIL import Image, ImageDraw

SRC, DST = Path("docs/images_originales"), Path("static/images")
DST.mkdir(parents=True, exist_ok=True)
THRESH = 40  # tolerance sur le blanc du fond (un JPEG n'est jamais parfaitement blanc)


def remove_white_background(im: Image.Image) -> Image.Image:
    """Rend transparent le fond blanc relie aux bords ; le blanc interieur reste."""
    im = im.convert("RGBA")
    w, h = im.size
    for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        ImageDraw.floodfill(im, xy, (255, 255, 255, 0), thresh=THRESH)
    return im


for f in SRC.iterdir():
    if f.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        continue
    im = Image.open(f)
    photo = f.stem.startswith(("bg_", "banner_"))  # photos -> JPEG, le reste -> PNG
    max_w = 1920 if photo else 1024
    if im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    if photo:
        out = DST / f"{f.stem}.jpg"
        im.convert("RGB").save(out, quality=80, optimize=True, progressive=True)
    else:
        out = DST / f"{f.stem}.png"
        remove_white_background(im).save(out, optimize=True)
    print(f"{f.name} -> {out.name} : {out.stat().st_size // 1024} Ko")
