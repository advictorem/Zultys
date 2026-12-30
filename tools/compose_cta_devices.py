#!/usr/bin/env python3
"""Laptop and mobile for the blue "user package" card, from the supplied device trio: the supplied
ZAC Contact Center Log screenshot on the laptop and the Mobile ZAC call screenshot on the phone.
The desk phone is left out (client, 29 Dec). The laptop parts it covered (lower left bezel and
base) are continued from the visible parts of the same laptop, mirrored where needed.
The laptop is 10% larger than in the trio; the mobile is 15% larger and stands in front.
Sources in DEP_SRC: trio-devices.png, ui-laptop.png, ui-mobile.png.
Usage: DEP_SRC=<folder> python3 tools/compose_cta_devices.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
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

# ---- the laptop on its own
LID_L, LID_R, LID_B = 1864, 5472, 2582             # lid edges, and the row where the base starts
MID = (LID_L + LID_R) / 2
src = np.asarray(trio)
L = np.zeros_like(src)
L[:1230] = src[:1230]                               # upper lid: untouched
L[1230:LID_B] = src[1180]                           # side bezels continue straight down
prof = src[ly1:LID_B, 4300:4310].mean(axis=1)       # bezel below the screen
L[ly1:LID_B, lx0 - 60:lx1 + 60] = prof[:, None].round()
L[ly1:LID_B, :lx0 - 60] = src[1180, :lx0 - 60]
L[ly1:LID_B, lx1 + 60:] = src[1180, lx1 + 60:]
# base: visible middle part, then one steady section out to the tips, whose underside curves up
B0, B1 = LID_B, 2680
base = src[B0:B1, 4300:4310].mean(axis=1).round(); base[:, 3] = 255
xs = np.arange(6000)
off = np.abs(xs - MID)
under = np.interp(off, [1820, 1932, 2032, 2132, 2202, 2214, 2216], [2680, 2669, 2657, 2636, 2611, 2600, 2560])
rows = np.arange(B0, B1)[:, None]
L[B0:B1] = np.where((rows < under[None])[..., None], base[:, None], 0)
half = src[B0:B1, 3668:4150].astype(float); half[..., 3] = 255
f = np.clip((np.arange(482) - 380) / 100, 0, 1)[None, :, None]     # ease into the steady section
half = half * (1 - f) + base[:, None] * f
L[B0:B1, 3668:4150] = half; L[B0:B1, 3186:3668] = half[:, ::-1]    # cut-out, left half mirrored
laptop = Image.fromarray(L.astype(np.uint8))
ui = window(f"{SRC}/ui-laptop.png")
bg = Image.new("RGBA", ui.size, (255, 255, 255, 255)); bg.alpha_composite(ui); ui = bg
w = lx1 - lx0; h = round(ui.height * w / ui.width)
ui = ui.resize((w, h), Image.LANCZOS).crop((0, 0, w, ly1 - ly0))
# the original rounded top corners of the screen stay
m = Image.new("L", ui.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, ly1 - ly0 + 200), radius=44, fill=255)
laptop.paste(ui, (lx0, ly0), m)
out = trio.copy()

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
K = 1.10                                            # laptop, about its bottom centre
big = laptop.resize((round(laptop.width * K), round(laptop.height * K)), Image.LANCZOS)
canvas = Image.new("RGBA", (6800, 3900), (0, 0, 0, 0))
dy = 500
canvas.alpha_composite(big, (0, dy - round(2680 * (K - 1)) ))
cx = round(5186 * K)
canvas.alpha_composite(big_phone, (cx - big_phone.width // 2, dy + box[3] + 32 - big_phone.height))
out = canvas
out.save(os.path.join(SRC, "trio-cta-check.png"))
out = out.crop(out.getbbox())
for w in (900, 1800):
    r = out.resize((w, round(out.height * w / out.width)), Image.LANCZOS)
    r.save(os.path.join(OUT, f"devices-cta-{w}.webp"), quality=88, method=6)
    print("devices-cta", r.size)
