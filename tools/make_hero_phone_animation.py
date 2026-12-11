#!/usr/bin/env python3
"""Turn the supplied hero phone animation (GIF on a white background) into a
transparent animated WebP for the dark hero, plus a still of the last frame
for visitors who prefer reduced motion.

White is keyed out everywhere except inside the phone itself (its screen is
near-white and must stay opaque); the speech bubbles keep their soft edges.
The phone outline is taken from the first frame, which shows the phone alone.

Usage: python3 tools/make_hero_phone_animation.py <source.gif> <out_dir> [width]
"""
import os, sys
import cv2
import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
WIDTH = int(sys.argv[3]) if len(sys.argv) > 3 else 800
SOFT = 30                                    # distance from white that counts as fully opaque
Q = int(os.environ.get("Q", 72))

gif = Image.open(SRC)
W0, H0 = gif.size

# Crop to everything that is ever drawn (first frame: phone; last frame: all bubbles).
boxes = []
for i in (0, gif.n_frames - 1):
    gif.seek(i)
    ys, xs = np.where(np.array(gif.convert("RGB")).min(-1) < 248)
    boxes.append((xs.min(), ys.min(), xs.max(), ys.max()))
PAD = 12
X0 = max(0, min(b[0] for b in boxes) - PAD); Y0 = max(0, min(b[1] for b in boxes) - PAD)
X1 = min(W0, max(b[2] for b in boxes) + PAD + 1); Y1 = min(H0, max(b[3] for b in boxes) + PAD + 1)
HEIGHT = round((Y1 - Y0) * WIDTH / (X1 - X0))

gif.seek(0)
first = np.array(gif.convert("RGB"))
white = (first.min(-1) > 244).astype(np.uint8)
# Flood the white background from the border; what it cannot reach is the phone.
ff = white.copy()
mask = np.zeros((H0 + 2, W0 + 2), np.uint8)
for x, y in ((0, 0), (W0 - 1, 0), (0, H0 - 1), (W0 - 1, H0 - 1)):
    if ff[y, x] == 1:
        cv2.floodFill(ff, mask, (x, y), 2)
phone = (ff != 2).astype(np.uint8)
inside = cv2.erode(phone, np.ones((7, 7), np.uint8)) > 0

lut = np.clip(np.arange(256, dtype=np.float32) / SOFT, 0, 1)
lut[lut < 0.06] = 0
lut = (lut * 255).astype(np.uint8)

def key(frame):
    rgb = np.array(frame.convert("RGB"))
    a = cv2.LUT(255 - rgb.min(-1), lut)
    a[inside] = 255
    # Remove the white blended into soft edges: c = (p - (1-a)*255) / a
    af = a.astype(np.float32)[..., None] / 255
    soft = (a > 0) & (a < 255)
    un = (rgb.astype(np.float32) - (1 - af) * 255) / np.maximum(af, 1e-3)
    rgb = np.where(soft[..., None], np.clip(un, 0, 255), rgb).astype(np.uint8)
    rgba = np.dstack([rgb, a])[Y0:Y1, X0:X1]
    rgba = cv2.resize(rgba, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA)
    return Image.fromarray(rgba, "RGBA")

frames, durations = [], []
for i in range(gif.n_frames):
    gif.seek(i)
    frames.append(key(gif))
    durations.append(gif.info.get("duration", 40))
os.makedirs(OUT, exist_ok=True)
frames[0].save(os.path.join(OUT, "hero-phone-animation.webp"), save_all=True, append_images=frames[1:],
               duration=durations, loop=0, quality=Q, method=4, minimize_size=True, allow_mixed=True)
frames[-1].save(os.path.join(OUT, "hero-phone-still.webp"), quality=86, method=6)
print("crop", (X0, Y0, X1, Y1), "->", frames[0].size, len(frames), "frames", sum(durations) / 1000, "s")
