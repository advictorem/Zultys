#!/usr/bin/env python3
"""Images for /business-phone-systems/ into assets/business-phone-systems/img.
Sources: the supplied header photo, and the laptop, MX-E and MX-SE II pictures already
published on zultys.com. Cropped to content and resized only.
Usage: BPS_SRC=<folder> python3 tools/process_bps_images.py
"""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/business-phone-systems/img")
SRC = os.environ.get("BPS_SRC", "/tmp/bps")
os.makedirs(OUT, exist_ok=True)

# Header photo (supplied 29 Dec, replaces the earlier one). EXIF orientation applied; resized only.
from PIL import ImageOps
hero = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "hero-car.jpg"))).convert("RGB")
for w in (1400, 2576):
    w = min(w, hero.width)
    r = hero.resize((w, round(hero.height * w / hero.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"hero-car-{w}.webp"), quality=82, method=6)
    print("hero", r.size)
for name, f, widths in (("laptop", "laptop.png", (560, 975)), ("mx-e", "MX-E.png", (520, 1040)), ("mx-se-ii", "MX-SE-II.png", (520, 1040))):
    im = Image.open(os.path.join(SRC, f)).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox())
    for w in widths:
        w = min(w, im.width)
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{name}-{w}.webp"), quality=90, method=6)
        print(name, r.size)


# HaaS Deployment Options graphic, as published on the current page (trimmed to its artwork only)
g = Image.open(os.path.join(SRC, "haas-options.png")).convert("RGBA")
g = g.crop(g.getbbox())
g.save(os.path.join(OUT, f"haas-options-{g.width}.webp"), quality=90, method=6)
g.resize((640, round(g.height * 640 / g.width)), Image.LANCZOS).save(os.path.join(OUT, "haas-options-640.webp"), quality=88, method=6)

# MXvirtual card photo (supplied 29 Dec). Cropped to the card's image area only.
im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "mxvirtual.jpg"))).convert("RGB")
h = round(im.width * .56); top = round((im.height - h) * .42)
im = im.crop((0, top, im.width, top + h))
for w in (640, 1200):
    im.resize((w, round(h * w / im.width)), Image.LANCZOS).save(os.path.join(OUT, f"mxvirtual-{w}.webp"), quality=82, method=6)

# The cloud module's laptop in two parts, cut at the hinge, so the lid can open on scroll
HINGE = 522
lp = Image.open(os.path.join(OUT, "laptop-975.webp")).convert("RGBA")
lid = lp.copy(); lid.paste((0, 0, 0, 0), (0, HINGE, lp.width, lp.height))
lid.crop((90, 0, 886, HINGE)).save(os.path.join(OUT, "laptop-lid.webp"), quality=92, method=6)
lp.crop((0, HINGE, lp.width, lp.height)).save(os.path.join(OUT, "laptop-base.webp"), quality=92, method=6)
