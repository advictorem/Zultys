#!/usr/bin/env python3
"""Prepare the Content Hub images (run once when an image changes).

Sources (all real Zultys assets, nothing generated):
  brand-guidelines-grid.png   brand guidelines artwork supplied by the client (Dec 2026)
  wp1.pdf, wp2.pdf            the two whitepaper PDFs on zultys.com: page 1 is the cover
  automotive.webp, finance.webp
                              industry photos from the redesign site (zultysredesdev, home page)
  poa-doctor-1400.webp        POA case-study photo already on the staging site (Unified Communications)
  *-logo / *_600x400.jpg      case-study logos, the featured images of the case studies on zultys.com
  hero-laptop-1600.webp       ZAC on the blue laptop, already on the staging site (Unified Communications)

Usage: python3 tools/process_hub_assets.py <source_dir>
"""
import os, subprocess, sys
from PIL import Image

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/content-hub/img")
os.makedirs(OUT, exist_ok=True)


def save(im, name, widths, q=82):
    for w in widths:
        r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{name}-{w}.webp"), "WEBP", quality=q, method=6)
        print(f"{name}-{w}.webp", r.size)


def src(name):
    return os.path.join(SRC, name)


# Brand guidelines artwork
save(Image.open(src("brand-guidelines-grid.png")).convert("RGB"), "brand-guidelines", [800, 1400])

# Whitepaper covers: first page of each PDF
for pdf, name in (("wp1.pdf", "whitepaper-hybrid-uc"), ("wp2.pdf", "whitepaper-ai-receptionist")):
    base = os.path.join(SRC, name)
    subprocess.run(["pdftoppm", "-r", "150", "-png", "-f", "1", "-l", "1", "-singlefile", src(pdf), base], check=True)
    save(Image.open(base + ".png").convert("RGB"), name, [360, 720])

# Case-study photos (cropped to 3:2) and logos
def crop32(im):
    w, h = im.size
    t = round(w * 2 / 3)
    if t <= h:
        y = (h - t) // 3
        return im.crop((0, y, w, y + t))
    t = round(h * 3 / 2)
    x = (w - t) // 2
    return im.crop((x, 0, x + t, h))

for f, name in (("poa-doctor-1400.webp", "case-poa"), ("automotive.webp", "case-ken-garff"), ("finance.webp", "case-provident")):
    save(crop32(Image.open(src(f)).convert("RGB")), name, [480, 675])
for f, name in (("POA-logo.jpg", "logo-poa"), ("KenGarff_600x400.jpg", "logo-ken-garff"), ("Provident_600x400.jpg", "logo-provident")):
    im = Image.open(src(f)).convert("RGB")
    # trim the white margin so every logo sits optically the same size in its chip
    bg = Image.new("RGB", im.size, (255, 255, 255))
    from PIL import ImageChops
    box = ImageChops.difference(im, bg).point(lambda v: 255 if v > 18 else 0).getbbox()
    im = im.crop((max(0, box[0] - 6), max(0, box[1] - 6), min(im.width, box[2] + 6), min(im.height, box[3] + 6)))
    save(im, name, [320], q=90)

# Software releases banner: ZAC on the blue laptop (transparent)
im = Image.open(src("hero-laptop-1600.webp"))
for w in (700, 1200):
    im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(os.path.join(OUT, f"releases-laptop-{w}.webp"), "WEBP", quality=84, method=6)
    print(f"releases-laptop-{w}.webp")
