#!/usr/bin/env python3
"""Give the hero laptop (redesign asset home-zac-teams.webp) a soft blue
gradient like the ZAC page iMac. Only the lid frame, bezel and base change;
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

# Softer, iMac-like treatment: the lid frame takes a muted navy-to-blue
# gradient; the base keeps its silver and only picks up a light blue sheen
# that fades out toward the front edge.
stops = np.array([[22, 50, 98], [38, 90, 160], [74, 138, 206], [140, 190, 232]], np.float32)
t = np.clip((xx / W) * 0.75 + (1 - yy / H) * 0.25, 0, 1)
pos = t * (len(stops) - 1)
i = np.clip(pos.astype(int), 0, len(stops) - 2)
f = (pos - i)[..., None]
grad = stops[i] * (1 - f) + stops[i + 1] * f

rgb = a[..., :3]
lum = (rgb @ np.array([0.299, 0.587, 0.114], np.float32)) / 255
shade = np.clip(0.45 + 0.75 * lum, 0, 1.2)[..., None]
blue = np.clip(grad * shade + np.clip(lum - 0.85, 0, 1)[..., None] * 255 * 0.8, 0, 255)

lid = body & (yy < y1)
base = body & (yy >= y1)
fade = np.clip(1 - (yy - y1) / max(H - y1, 1), 0, 1)  # 1 at the hinge, 0 at the front edge
mix = np.where(lid, 0.82, np.where(base, 0.12 + 0.38 * fade, 0))[..., None]
a[..., :3] = rgb * (1 - mix) + blue * mix

im = Image.fromarray(a.astype(np.uint8), "RGBA")
os.makedirs(OUT, exist_ok=True)
for w in (900, 1600):
    out = im.resize((w, round(H * w / W)), Image.LANCZOS)
    out.save(os.path.join(OUT, f"hero-laptop-{w}.webp"), quality=84, method=6)
    print(f"hero-laptop-{w}.webp", out.size)
