#!/usr/bin/env python3
"""Give the hero laptop a blue gradient body, like the laptop on the redesign
homepage. Works on the silver laptop mockup supplied by Zultys (Dec 2026):
only the silver shell (lid edge, hinge, base) is recoloured and the black
bezel is nudged toward navy. The screen (the ZAC interface) is left exactly
as it is, and so is the soft contact shadow baked into the mockup.

Usage: python3 tools/tint_uc_laptop.py <laptop.png> <out_dir>
"""
import os, sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
im = Image.open(SRC).convert("RGBA")
im = im.crop(im.getbbox())
W0 = 3200
im = im.resize((W0, round(im.height * W0 / im.width)), Image.LANCZOS)
a = np.array(im).astype(np.float32)
H, W = a.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
rgb, alpha = a[..., :3], a[..., 3]
lum = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
sat = rgb.max(-1) - rgb.min(-1)

# Screen rectangle: inside the black bezel. Found by scanning the middle row/column.
def run(vals, start, step, test):
    i = start
    while 0 <= i < len(vals) and not test(vals[i]):
        i += step
    return i
row, col = lum[int(H * .45)], lum[:, W // 2]
arow, acol = alpha[int(H * .45)], alpha[:, W // 2]
x_b0 = run(list(zip(row, arow)), 0, 1, lambda v: v[1] > 250 and v[0] < .2)          # bezel starts
x0 = run(row, x_b0, 1, lambda v: v > .5)                                            # screen starts
x_b1 = run(list(zip(row, arow)), W - 1, -1, lambda v: v[1] > 250 and v[0] < .2)
x1 = run(row, x_b1, -1, lambda v: v > .5)
y_b0 = run(list(zip(col, acol)), 0, 1, lambda v: v[1] > 250 and v[0] < .2)
y0 = run(col, y_b0 + 30, 1, lambda v: v > .5)                                       # skip the camera dot
c3, a3 = lum[:, int(W * .3)], alpha[:, int(W * .3)]
y_chin = run(list(zip(c3, a3)), H - 1, -1, lambda v: v[1] > 250 and v[0] < .15)     # black chin, from below
y_b1 = run(c3, y_chin, -1, lambda v: v > .5)                                        # last screen row above the chin
screen = (xx >= x0 - 6) & (xx <= x1 + 6) & (yy >= y0 - 6) & (yy <= y_b1 + 6)
print("screen box", x0, y0, x1, y_b1, "of", W, H)

solid = (alpha > 250) & ~screen
silver = solid & (sat < 26) & (lum > .34)
bezel = solid & (sat < 26) & (lum <= .34)

# Blue gradient across the body: deep navy on the left to a lighter steel blue on the right,
# shaded by the mockup's own light and dark so edges and the hinge keep their form.
stops = np.array([[26, 58, 120], [44, 96, 172], [72, 132, 204], [118, 170, 226]], np.float32)
t = np.clip((xx / W) * 0.85 + (1 - yy / H) * 0.15, 0, 1)
pos = t * (len(stops) - 1)
i = np.clip(pos.astype(int), 0, len(stops) - 2)
f = (pos - i)[..., None]
grad = stops[i] * (1 - f) + stops[i + 1] * f
shade = np.clip(0.30 + 0.92 * lum, 0, 1.25)[..., None]
blue = np.clip(grad * shade + np.clip(lum - .9, 0, 1)[..., None] * 255 * .9, 0, 255)

# Soft edge between silver and bezel so the recolour has no hard seam.
w_silver = np.clip((lum - .26) / .16, 0, 1)[..., None] * (solid & (sat < 26))[..., None]
navy = rgb * .82 + np.array([8, 18, 46], np.float32) * .55
out = np.where(bezel[..., None], navy, rgb)
out = out * (1 - w_silver) + blue * w_silver
a[..., :3] = np.clip(out, 0, 255)

res = Image.fromarray(a.astype(np.uint8), "RGBA")
os.makedirs(OUT, exist_ok=True)
for w in (900, 1600):
    o = res.resize((w, round(H * w / W)), Image.LANCZOS)
    o.save(os.path.join(OUT, f"hero-laptop-{w}.webp"), quality=86, method=6)
    print(f"hero-laptop-{w}.webp", o.size)
