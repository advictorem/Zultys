#!/usr/bin/env python3
"""Give the hero laptop (redesign asset home-zac-teams.webp) the blue gradient
body used on the ZAC page devices. Only the lid frame, bezel and base change;
the screen (the ZAC interface) is left exactly as it is.

Usage: python3 tools/tint_uc_laptop.py <home-zac-teams.webp> <out_dir>
"""
import os, sys
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
SCREEN = (294, 72, 2106, 1092)  # x0, y0, x1, y1: the display area, measured from the image

a = np.array(Image.open(SRC).convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]
x0, y0, x1, y1 = SCREEN
body = (a[..., 3] > 0) & ~((xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1))

# Diagonal gradient, deep navy at the lower left to light cyan at the upper right
stops = np.array([[6, 24, 64], [16, 74, 160], [33, 132, 232], [120, 205, 246]], np.float32)
t = np.clip((xx / W) * 0.8 + (1 - yy / H) * 0.2, 0, 1)
pos = t * (len(stops) - 1)
i = np.clip(pos.astype(int), 0, len(stops) - 2)
f = (pos - i)[..., None]
grad = stops[i] * (1 - f) + stops[i + 1] * f

lum = (a[..., :3] @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
shade = np.clip(0.25 + 1.05 * lum, 0, 1.25)[..., None]
tinted = np.clip(grad * shade + np.clip(lum - 0.82, 0, 1)[..., None] * 255 * 0.9, 0, 255)
a[..., :3] = np.where(body[..., None], tinted, a[..., :3])

im = Image.fromarray(a.astype(np.uint8), "RGBA")
os.makedirs(OUT, exist_ok=True)
for w in (900, 1600):
    out = im.resize((w, round(H * w / W)), Image.LANCZOS)
    out.save(os.path.join(OUT, f"hero-laptop-{w}.webp"), quality=84, method=6)
    print(f"hero-laptop-{w}.webp", out.size)
