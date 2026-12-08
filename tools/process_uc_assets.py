#!/usr/bin/env python3
"""Prepare the Unified Communications page images (all except the Module 4 layers).

Usage: python3 tools/process_uc_assets.py <source_dir> <out_dir>

Sources are existing Zultys redesign assets, downloaded from
https://zultysredesdev.wpenginepowered.com/wp-content/themes/zultys-main/assets/redesign/
(the file names below are the names on that server). They are already
cut out on transparent backgrounds; this script only trims, resizes and
converts them to WebP. Nothing is retouched.
"""
import os, sys
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
JOBS = [
    # out name, source file, crop (l, t, r, b as fractions) or None, widths
    ("hero-laptop", "client-refresh-20261109/home-zac-teams.webp", None, (900, 1600)),
    ("hero-phone", "client-refresh-20261022/hero-phone-final.webp", None, (300, 560)),
    ("ai-call", "figma-truth/home/home-ai-289c6.webp", None, (360, 600)),
    ("case-study", "figma-truth/home/home-industry-a57b0.webp", (0.16, 0, 1, 1), (700, 1340)),
    ("card-zac", "f0931.png", None, (640, 1200)),
    ("card-mobile-zac", "client-refresh-20261021/zac-android-ios-parity.webp", (0, 0, 1, 0.925), (640, 1200)),
    ("card-contact-center", "client-refresh-20261021/home-contact-center.webp", None, (640, 1200)),
]
os.makedirs(OUT, exist_ok=True)
for name, src, crop, widths in JOBS:
    path = os.path.join(SRC, src)
    if not os.path.exists(path):
        path = os.path.join(SRC, os.path.basename(src))
    im = Image.open(path)
    im = im.convert("RGBA" if im.mode in ("RGBA", "P", "LA") else "RGB")
    if crop:
        w, h = im.size
        im = im.crop((round(crop[0] * w), round(crop[1] * h), round(crop[2] * w), round(crop[3] * h)))
    if im.mode == "RGBA":
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox())
    for w in widths:
        w = min(w, im.width)
        out = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        out.save(os.path.join(OUT, f"{name}-{w}.webp"), quality=84, method=6)
        print(f"{name}-{w}.webp", out.size, os.path.getsize(os.path.join(OUT, f'{name}-{w}.webp')) // 1024, "KB")
