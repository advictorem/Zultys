#!/usr/bin/env python3
"""Images for /zultys-cloud-services/ and /on-premise-and-virtual/ into assets/deployment/img.
Sources: the supplied on-premise header photo and pictures already published on zultys.com
(the two supplied photos are cut to a circle; nothing is retouched).
Usage: DEP_SRC=<folder> python3 tools/process_deployment_images.py
"""
import os
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/deployment/img")
SRC = os.environ.get("DEP_SRC", "/tmp/cl")
os.makedirs(OUT, exist_ok=True)

hero = Image.open(os.path.join(SRC, "premhero.jpg")).convert("RGB")       # supplied, 1200 x 633
hero.save(os.path.join(OUT, "onprem-hero-1200.webp"), quality=90, method=6)
hero.resize((2400, 1266), Image.LANCZOS).save(os.path.join(OUT, "onprem-hero-2400.webp"), quality=80, method=6)

# Circle photos (supplied 29 Dec). Cut to a circle from the photo itself, original background
# kept; nothing is retouched. name: (file, square left, top, side)
from PIL import ImageOps
for name, (f, x, y, side) in {"connected": ("connected-photo.jpg", 400, 0, 1400), "reliability": ("reliability-photo.jpg", 340, 0, 1718)}.items():
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, f))).convert("RGBA").crop((x, y, x + side, y + side)).resize((1100, 1100), Image.LANCZOS)
    mask = Image.new("L", (4400, 4400), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 4399, 4399), fill=255)
    im.putalpha(mask.resize((1100, 1100), Image.LANCZOS))
    im.save(os.path.join(OUT, f"{name}.webp"), quality=88, method=6)
    print(name, im.size)

im = Image.open(os.path.join(SRC, "trio.png")).convert("RGBA")
im = im.crop(im.getbbox())
im.thumbnail((900, 900), Image.LANCZOS)
im.save(os.path.join(OUT, "deployment-models.webp"), quality=92, method=6)
print("models", im.size)

# Data center photo (supplied). Cropped to the drive bays; the equipment maker's badge at the
# bottom of the frame is left out of the crop.
im = Image.open(os.path.join(SRC, "datacenter.jpg")).convert("RGB")
W, H = im.size
im = im.crop((round(W * .10), round(H * .08), round(W * .98), round(H * .08) + round(W * .88 * .65)))
for w in (800, 1400):
    r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"data-center-{w}.webp"), quality=84, method=6)
    print("data-center", r.size)

# Device trio (supplied, 6000 x 3330). Trimmed to its content and resized.
im = Image.open(os.path.join(SRC, "trio-devices.png")).convert("RGBA")
im = im.crop(im.getbbox())
for w in (900, 1800):
    r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"devices-{w}.webp"), quality=88, method=6)
    print("devices", r.size)
