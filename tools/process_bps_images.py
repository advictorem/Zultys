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

hero = Image.open(os.path.join(SRC, "hero.jpg")).convert("RGB")      # supplied, 1002 x 528
hero.save(os.path.join(OUT, "hero-1002.webp"), quality=90, method=6)
# smoother than letting the browser stretch it; adds no detail
big = hero.resize((hero.width * 2, hero.height * 2), Image.LANCZOS)
big.save(os.path.join(OUT, "hero-2004.webp"), quality=80, method=6)
print("hero", hero.size, big.size)
for name, f, widths in (("laptop", "laptop.png", (560, 975)), ("mx-e", "MX-E.png", (520, 1040)), ("mx-se-ii", "MX-SE-II.png", (520, 1040))):
    im = Image.open(os.path.join(SRC, f)).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox())
    for w in widths:
        w = min(w, im.width)
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{name}-{w}.webp"), quality=90, method=6)
        print(name, r.size)

# Hardware as a Service module photo (supplied, 1966 x 1037), cropped towards the person and screens
im = Image.open(os.path.join(SRC, "haas.jpg")).convert("RGB")
im = im.crop((150, 0, 150 + round(im.height * 1.34), im.height))
for w in (700, 1380):
    r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"haas-{w}.webp"), quality=86, method=6)
    print("haas", r.size)
