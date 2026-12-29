#!/usr/bin/env python3
"""Device trio for the blue "user package" card: the supplied trio with the supplied ZAC Contact
Center Log screenshot on the laptop and the supplied Mobile ZAC call screenshot on the phone.
The screenshots are placed as they are (scaled to the screens); the desk phone and the mobile
keep their original pixels where they sit in front of the laptop.
Sources in DEP_SRC: trio-devices.png, ui-laptop.png, ui-mobile.png.
Usage: DEP_SRC=<folder> python3 tools/compose_cta_devices.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
SRC = os.environ.get("DEP_SRC", "/tmp/cl")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/deployment/img")
trio = Image.open(f"{SRC}/trio-devices.png").convert("RGBA")
T = np.asarray(trio).astype(int)
lum = T[..., :3].min(axis=2)

def window(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im)[..., 3] > 245
    ys, xs = np.where(a)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return im

# ---- phone screen: measured inside the bezel
mx0, my0, mx1, my1 = 4718, 1288, 5523, 3042
print("mobile screen", mx0, my0, mx1, my1)
# ---- laptop screen
lx0, ly0, lx1, ly1 = 1950, 308, 5381, 2452

out = trio.copy()
# laptop UI, fitted to the screen width, top-aligned
ui = window(f"{SRC}/ui-laptop.png")
bg = Image.new("RGBA", ui.size, (255, 255, 255, 255)); bg.alpha_composite(ui); ui = bg
w = lx1 - lx0; h = round(ui.height * w / ui.width)
ui = ui.resize((w, h), Image.LANCZOS).crop((0, 0, w, ly1 - ly0))
print("laptop ui", (w, h), "screen", (w, ly1 - ly0))
layer = Image.new("RGBA", trio.size, (0, 0, 0, 0)); layer.paste(ui, (lx0, ly0))
# things in front of the laptop screen keep their original pixels:
#  1. the desk phone: the large non-light shape in the lower left of the screen
zone = np.zeros(lum.shape, bool); zone[1100:, :3800] = True
dark = (lum < 175) & zone
dark = ndimage.binary_opening(dark, iterations=11)
lab, n = ndimage.label(dark)
sizes = ndimage.sum(dark, lab, range(1, n + 1)); big = lab == (1 + int(np.argmax(sizes)))
core = ndimage.binary_fill_holes(big)
ring = ndimage.binary_dilation(core, iterations=12) & ~core
# in the ring just outside the opened shape keep only the phone's own near-black edge, so no
# lettering from the old screen survives beside it
big = (core | (ring & (lum < 62))) & zone
big = ndimage.binary_opening(big, iterations=2) | core
#  2. the mobile phone: its whole outline
ph = Image.new("L", trio.size, 0)
a = np.asarray(trio)[..., 3]
ImageDraw.Draw(ph).rounded_rectangle((4695, 1270, 5558, 3076), radius=150, fill=255)
front = np.maximum(np.where(big, 255, 0), np.asarray(ph)).astype(np.uint8)
front = Image.fromarray(front).filter(ImageFilter.GaussianBlur(1.2))
keep = Image.composite(trio, Image.new("RGBA", trio.size, (0, 0, 0, 0)), front)
out.alpha_composite(layer); out.alpha_composite(keep)
# the laptop screen's own outline (rounded corners, bezel) stays as it was
m = np.asarray(out).copy(); m[..., 3] = np.asarray(trio)[..., 3]

out = Image.fromarray(m)
# mobile UI
ui = window(f"{SRC}/ui-mobile.png")
w, h = mx1 - mx0, my1 - my0
s = max(w / ui.width, h / ui.height)
ui = ui.resize((round(ui.width * s), round(ui.height * s)), Image.LANCZOS)
ox, oy = (ui.width - w) // 2, (ui.height - h) // 2
ui = ui.crop((ox, oy, ox + w, oy + h)); ui.putalpha(255)
mask = Image.new("L", (w * 2, h * 2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), radius=180, fill=255)
mask = np.asarray(mask.resize((w, h), Image.LANCZOS)).copy()
# the screen's own corners: wherever the original screen was lit, the new screen goes
mask[lum[my0:my1, mx0:mx1] > 110] = 255
out.paste(ui, (mx0, my0), Image.fromarray(mask))

# the mobile, about 15% larger, standing on the same spot
box = (4695, 1270, 5558, 3076)
pm = Image.new("L", out.size, 0); ImageDraw.Draw(pm).rounded_rectangle(box, radius=150, fill=255)
pm = Image.fromarray(np.minimum(np.asarray(pm), np.asarray(out)[..., 3])).filter(ImageFilter.GaussianBlur(1))
phone = Image.composite(out, Image.new("RGBA", out.size, (0, 0, 0, 0)), pm).crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6))
k = 1.15
big_phone = phone.resize((round(phone.width * k), round(phone.height * k)), Image.LANCZOS)
cx = (box[0] + box[2]) // 2 + 30
canvas = Image.new("RGBA", (out.width, out.height + 40), (0, 0, 0, 0)); canvas.paste(out, (0, 0))
canvas.alpha_composite(big_phone, (cx - big_phone.width // 2, box[3] + 6 + 26 - big_phone.height))
out = canvas
out.save(os.path.join(SRC, "trio-cta-check.png"))
out = out.crop(out.getbbox())
for w in (900, 1800):
    r = out.resize((w, round(out.height * w / out.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"devices-cta-{w}.webp"), quality=88, method=6)
    print("devices-cta", r.size)
