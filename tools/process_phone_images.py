#!/usr/bin/env python3
"""Prepare the product images for /phones-and-accessories/.

Usage: python3 tools/process_phone_images.py <source_dir>

Source files (supplied by Zultys, all with transparent backgrounds): zip-49ga.png,
zip-47ge.png, zip-45w.png, z-23w.png (the approved Z 23W hero artwork), z-22g.png,
zip-460m.png. The products are only trimmed and scaled, never redrawn.

Every product is placed on the same 1060 x 800 canvas with a shared baseline and left
edge, at a matched visual scale, over the soft ground shadow used for the Z 23W hero
(tools/process_assets.py). The page can then use one image size for every card.
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "phones", "img")
W, H, BASE, LEFT = 1060, 800, 690, 60
WIDTHS = (530, 1060)
SCALE = 2                      # work at 2x, then reduce
PRODUCT_W = {"zip-49ga": 930, "zip-47ge": 850, "zip-45w": 690, "z-23w": 790, "z-22g": 725, "zip-460m": 480}

# The ZIP 45W is photographed at an angle, so a flat ground shadow separates from it: no
# shadow, and placed lower and further right (canvas px), as in the approved mock-up.
NO_SHADOW = {"zip-45w"}
OFFSET = {"zip-45w": (80, 106)}

def clean(im):
    """Trim to the product: drop stray specks and un-matte white in soft edge pixels."""
    a = np.asarray(im).astype(np.float32).copy()
    lab, n = ndi.label(a[..., 3] > 24)
    sizes = ndi.sum(np.ones(lab.shape), lab, range(1, n + 1))
    keep = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > sizes.max() * .002])
    keep = ndi.binary_dilation(keep, iterations=2)
    a[~keep] = 0
    al = a[..., 3:4] / 255
    est = (a[..., :3] - (1 - al) * 255) / np.clip(al, .02, 1)
    edge = (al > .02) & (al < .98) & (a[..., :3].min(2, keepdims=True) > 200)
    a[..., :3] = np.where(edge, np.clip(est, 0, 255), a[..., :3])
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    return im.crop(im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())

os.makedirs(OUT, exist_ok=True)
for name, pw in PRODUCT_W.items():
    im = clean(Image.open(os.path.join(SRC, name + ".png")).convert("RGBA"))
    w = pw * SCALE; h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    dx, dy0 = OFFSET.get(name, (0, 0))
    x, y = (LEFT + dx) * SCALE, (BASE + dy0) * SCALE - h
    assert y >= 0, (name, y)
    canvas = Image.new("RGBA", (W * SCALE, H * SCALE), (0, 0, 0, 0))
    fh = int(h * .2)
    foot = im.getchannel("A").resize((int(w * .97), fh), Image.LANCZOS)
    for blur, opacity, dy in () if name in NO_SHADOW else ((w * .035, .30, int(h * .035)), (w * .012, .22, int(h * .012))):
        m = Image.new("L", canvas.size, 0)
        m.paste(foot, (x + int(w * .015), y + h - fh + dy))
        m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity))
        sh = Image.new("RGBA", canvas.size, (2, 8, 30, 0)); sh.putalpha(m)
        canvas = Image.alpha_composite(canvas, sh)
    fg = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); fg.paste(im, (x, y))
    canvas = Image.alpha_composite(canvas, fg)
    for wd in WIDTHS:
        canvas.resize((wd, round(H * wd / W)), Image.LANCZOS).save(os.path.join(OUT, f"{name}-{wd}.webp"), quality=88, alpha_quality=95, method=6)
    print(name, f"{pw}x{h // SCALE}", "top", y // SCALE)
