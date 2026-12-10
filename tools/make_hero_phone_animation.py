#!/usr/bin/env python3
"""Turn the supplied hero phone animation (GIF on a white background) into a
transparent animated WebP for the dark hero, plus a still for visitors who
prefer reduced motion.

The GIF is 1080x1080, 251 frames at 25 fps on solid white. White is keyed out
everywhere except inside the phone itself (its screen is near-white and must
stay opaque); the speech bubbles keep their soft edges.

Usage: python3 tools/make_hero_phone_animation.py <source.gif> <out_dir> [width]
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT = sys.argv[1], sys.argv[2]
WIDTH = int(sys.argv[3]) if len(sys.argv) > 3 else 800
TOP, BOTTOM = 135, 945           # vertical crop; the phone stays centred horizontally
SOFT = 30                        # how far from white a pixel must be to count as fully opaque

gif = Image.open(SRC)
gif.seek(0)
first = np.array(gif.convert("RGB")).astype(np.int16)
# Frame 1 shows the phone alone: everything not connected to the white border is the phone.
whiteish = first.min(-1) > 244
lab, _ = ndimage.label(whiteish)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
phone = ~np.isin(lab, list(border))
phone = ndimage.binary_fill_holes(phone)
inside = ndimage.binary_erosion(phone, iterations=3)     # leave the antialiased rim to the keyer

def key(frame):
    rgb = np.array(frame.convert("RGB")).astype(np.float32)
    dist = 255 - rgb.min(-1)
    a = np.clip(dist / SOFT, 0, 1)
    a[a < 0.06] = 0                                        # GIF dither specks in the white
    a[inside] = 1
    # Remove the white that was blended into soft edges.
    safe = np.maximum(a, 1e-3)[..., None]
    un = (rgb - (1 - a[..., None]) * 255) / safe
    rgb = np.where((a[..., None] > 0) & (a[..., None] < 1), np.clip(un, 0, 255), rgb)
    out = np.dstack([rgb, a * 255]).astype(np.uint8)
    im = Image.fromarray(out, "RGBA").crop((0, TOP, 1080, BOTTOM))
    return im.resize((WIDTH, round((BOTTOM - TOP) * WIDTH / 1080)), Image.LANCZOS)

frames, durations = [], []
for i in range(gif.n_frames):
    gif.seek(i)
    frames.append(key(gif))
    durations.append(gif.info.get("duration", 40))
os.makedirs(OUT, exist_ok=True)
frames[0].save(os.path.join(OUT, "hero-phone-animation.webp"), save_all=True, append_images=frames[1:],
               duration=durations, loop=0, quality=int(os.environ.get("Q", 72)), method=4, minimize_size=True, allow_mixed=True)
frames[-1].save(os.path.join(OUT, "hero-phone-still.webp"), quality=86, method=6)
print(frames[0].size, len(frames), "frames")
