#!/usr/bin/env python3
"""Split the updated ZAC composite (Updated-UI.png, 2000x1473, transparent
background, supplied Dec 16 2026) into separate layers for the Module 4
entrance animation. Replaces the cut of the original artwork
(tools/make_uc_layers.py), using the same method.

Usage: python3 tools/make_uc_layers_v2.py <Updated-UI.png> <out_dir>

Writes one WebP per layer plus layers.json (position and size of each layer
as a percentage of the stage). Stacked in order at those positions, the
layers reproduce the supplied artwork; nothing is redrawn. Where one element
sits on another, the covered part of the lower element is filled so no hole
shows while the upper one fades in: plain white under the transcript card,
the playback card and the chat badge (the desktop window is white there) and
a blurred continuation of the phone under the call badge. Those fills are
covered again once the animation ends.
"""
import json, os, sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC, OUT = sys.argv[1], sys.argv[2]
SCALE = 0.9
REACH = 46

a = np.array(Image.open(SRC).convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]
alpha = a[..., 3]
yy, xx = np.mgrid[0:H, 0:W]
STAGE = (0, 0, W, H)

def box(x0, y0, x1, y1):
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; return m

def disc(cx, cy, r):
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

# Hard shapes (source pixels), measured from the artwork's alpha channel.
WINDOW = box(713, 313, 1918, 1437)
PHONE = box(239, 608, 631, 1437)
CARD = box(239, 23, 1022, 380)      # transcript card
PLAYER = box(78, 415, 773, 572)     # recording playback card
CALL = disc(188, 805.5, 83)
CHAT = disc(1909, 1152, 83)

def grow(mask, px):
    return ndi.binary_dilation(mask, iterations=px) if px else mask

def feather(mask, px):
    d = ndi.distance_transform_edt(~mask)
    return np.clip(1 - d / px, 0, 1)

def top_layer(shape, lower, region=None, white=True):
    zone = grow(shape, REACH)
    if region is not None:
        zone &= region
    m = np.where(lower, feather(shape, REACH), 1.0) * zone
    out = a.copy(); out[..., 3] = alpha * m
    # Its shadow on the (white) lower element: black at the strength that
    # gives back the source pixel over white.
    sh = zone & lower & ~shape & white
    light = a[..., :3].min(axis=2) > 200
    s2 = sh & light
    out[s2, :3] = 0
    out[s2, 3] = 255 - a[s2, :3].mean(axis=1)
    return out

def lower_layer(region, body, tops, fill):
    out = a.copy()
    out[..., 3] = np.where(region, alpha, 0)
    covered = np.zeros((H, W), bool); zone = np.zeros((H, W), bool)
    for t in tops:
        covered |= grow(t, 4) & body; zone |= grow(t, REACH)
    out[..., 3] = np.where(zone & ~body, 0, out[..., 3])
    if fill == "white":
        light = a[..., :3].min(axis=2) > 200
        covered |= zone & body & light
        out[covered] = (255, 255, 255, 255)
    else:
        hole = grow(covered, 2) | (zone & ~body)
        rgb = cv2.inpaint(a[..., :3].astype(np.uint8), hole.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
        rgb = cv2.GaussianBlur(rgb, (0, 0), 7)
        out[covered, :3] = rgb[covered]; out[covered, 3] = 255
    return out

def round_corner(layer, cx, cy, r):
    d = np.sqrt((xx - (cx + r)) ** 2 + (yy - (cy + r)) ** 2)
    corner = (xx < cx + r) & (yy < cy + r) & (xx >= cx - 2) & (yy >= cy - 2)
    layer[..., 3] = np.where(corner, layer[..., 3] * np.clip(r - d + 0.5, 0, 1), layer[..., 3])

lab, _ = ndi.label(alpha > 8)
comp_at = lambda x, y: lab == lab[y, x]
TILES = comp_at(80, 980) | comp_at(130, 1120)
phone_region = grow(PHONE, REACH) & (yy >= 590) & (xx < 672) & ~TILES
CARD_LOW = (xx >= 820) & (yy < 430)

win_region = grow(WINDOW, REACH) & (xx >= 713 - REACH)
layers = [
    ("desktop", lower_layer(win_region, WINDOW, [CARD, PLAYER, CHAT], "white")),
    ("phone", lower_layer(phone_region, PHONE, [CALL], "inpaint")),
    ("transcript", top_layer(CARD, WINDOW, (yy < 397) | CARD_LOW)),
    ("player", top_layer(PLAYER, WINDOW, (yy >= 397) & ~CARD_LOW & ((yy < 590) | ((xx >= 640) & (yy < 620))))),
    ("call", top_layer(CALL, PHONE, white=False)),
    ("chat", top_layer(CHAT, WINDOW)),
]
round_corner(layers[0][1], 713, 313, 60)
for name, (x, y) in (("voicemail", (80, 980)), ("fax", (130, 1120))):
    iso = a.copy(); iso[..., 3] = np.where(comp_at(x, y), alpha, 0); layers.append((name, iso))
iso = a.copy(); iso[..., 3] = np.where(comp_at(1100, 30) | comp_at(1165, 105), alpha, 0); layers.append(("sparkles", iso))

sx0, sy0, sx1, sy1 = STAGE
sw, sh = sx1 - sx0, sy1 - sy0
os.makedirs(OUT, exist_ok=True)
meta = {"stage": {"width": round(sw * SCALE), "height": round(sh * SCALE)}, "layers": []}
check = np.zeros((H, W, 4), np.float32)
for name, arr in layers:
    ys, xs = np.where(arr[..., 3] > 4)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    crop = Image.fromarray(arr[y0:y1, x0:x1].clip(0, 255).astype(np.uint8), "RGBA")
    w, h = round((x1 - x0) * SCALE), round((y1 - y0) * SCALE)
    crop.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, f"{name}.webp"), quality=90, method=6)
    meta["layers"].append({"name": name, "width": w, "height": h,
                           "left": round((x0 - sx0) / sw * 100, 3), "top": round((y0 - sy0) / sh * 100, 3),
                           "w": round((x1 - x0) / sw * 100, 3)})
    fa = arr[..., 3:4] / 255; ba = check[..., 3:4] / 255; oa = fa + ba * (1 - fa)
    check[..., :3] = np.where(oa > 0, (arr[..., :3] * fa + check[..., :3] * ba * (1 - fa)) / np.maximum(oa, 1e-6), 0)
    check[..., 3:4] = oa * 255
    print(f"{name:12s} {w}x{h}")
json.dump(meta, open(os.path.join(OUT, "layers.json"), "w"), indent=1)
bg = np.array([10, 30, 80], np.float32)
flat = lambda im: im[..., :3] * im[..., 3:4] / 255 + bg * (1 - im[..., 3:4] / 255)
diff = np.abs(flat(check) - flat(a)).max(axis=2)
print("stack vs source: max diff %.1f, pixels off by >12: %d" % (diff.max(), int((diff > 12).sum())))
Image.fromarray(flat(check).clip(0, 255).astype(np.uint8)).save("/tmp/uc_stack_check.png")
