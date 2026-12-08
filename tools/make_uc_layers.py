#!/usr/bin/env python3
"""Split the supplied ZAC composite (Unified-Communications.png, transparent
background) into separate layers for the Module 4 entrance animation.

Usage: python3 tools/make_uc_layers.py <Unified-Communications.png> <out_dir>

Writes one WebP per layer plus layers.json (position and size of each layer
as a percentage of the stage). Stacked in order at those positions, the
layers reproduce the supplied artwork; nothing is redrawn. Where one element
sits on another, the covered part of the lower element is filled so no hole
shows while the upper one fades in: plain white under the presence card and
chat badge (the desktop window is white there) and a blurred continuation of
the surrounding pixels under the two notification bars and the call badge on
the phone. Those fills are covered again once the animation ends.
"""
import json, os, sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

SRC, OUT = sys.argv[1], sys.argv[2]
SCALE = 0.42
STAGE = (190, 240, 4450, 2830)  # x0, y0, x1, y1 in source pixels

a = np.array(Image.open(SRC).convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]
alpha = a[..., 3]
lab, _ = ndi.label(alpha > 8)
yy, xx = np.mgrid[0:H, 0:W]

def comp_at(x, y):
    return lab == lab[y, x]

def box(x0, y0, x1, y1):
    m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = True; return m

def disc(cx, cy, r):
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r

# Hard shapes (source pixels), measured from the artwork's alpha channel.
WINDOW = box(1763, 502, 4154, 2746)
PHONE = box(887, 928, 1668, 2584)
CARD = box(1036, 334, 2002, 854)
BAR1 = box(216, 1050, 1384, 1198)
BAR2 = box(216, 1222, 1384, 1370)
CALL = disc(775.5, 1611.5, 167)
CHAT = disc(4243.5, 969.5, 167)

def grow(mask, px):
    return ndi.binary_dilation(mask, iterations=px) if px else mask

def feather(mask, px):
    """1 inside mask, falling to 0 over px pixels outside it."""
    d = ndi.distance_transform_edt(~mask)
    return np.clip(1 - d / px, 0, 1)

def top_layer(shape, lower, reach=46):
    """An element that sits on `lower`: its pixels plus its shadow."""
    zone = grow(shape, reach)
    m = np.where(lower, feather(shape, reach), 1.0) * zone
    out = a.copy(); out[..., 3] = alpha * m
    return out

def lower_layer(component, body, tops, fill):
    """`body` with the parts under `tops` filled in and their shadows outside it removed."""
    out = a.copy()
    out[..., 3] = np.where(component, alpha, 0)
    covered = np.zeros((H, W), bool); zone = np.zeros((H, W), bool)
    for t in tops:
        covered |= grow(t, 4) & body; zone |= grow(t, 46)
    out[..., 3] = np.where(zone & ~body, 0, out[..., 3])
    if fill == "white":
        # Also clear the upper element's soft shadow around it; dark text stays.
        light = a[..., :3].min(axis=2) > 200
        covered |= zone & body & light
        out[covered] = (255, 255, 255, 255)
    else:
        # Continue the surrounding pixels of the body only (nothing from outside it).
        hole = grow(covered, 2) | (zone & ~body)
        rgb = cv2.inpaint(a[..., :3].astype(np.uint8), hole.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
        rgb = cv2.GaussianBlur(rgb, (0, 0), 7)
        out[covered, :3] = rgb[covered]; out[covered, 3] = 255
        # Keep the phone's straight left bezel: repeat it from a clean row.
        edge = covered & (xx < 887 + 40)
        out[edge] = a[1410][xx[edge]]
    return out

def round_corner(layer, cx, cy, r):
    """Round the body's top-left corner (hidden under the presence card in the source)."""
    d = np.sqrt((xx - (cx + r)) ** 2 + (yy - (cy + r)) ** 2)
    corner = (xx < cx + r) & (yy < cy + r) & (xx >= cx - 2) & (yy >= cy - 2)
    layer[..., 3] = np.where(corner, layer[..., 3] * np.clip(r - d + 0.5, 0, 1), layer[..., 3])

win_comp, phone_comp = comp_at(3000, 1500), comp_at(1300, 2200)
tiles = comp_at(500, 2000)
layers = [
    ("desktop", lower_layer(win_comp, WINDOW, [CARD, CHAT], "white")),  # corner rounded below
    ("phone", lower_layer(phone_comp, PHONE, [BAR1, BAR2, CALL], "inpaint")),
    ("presence", top_layer(CARD, WINDOW)),
    ("recording", top_layer(BAR1, PHONE)),
    ("transcription", top_layer(BAR2, PHONE)),
    ("call", top_layer(CALL, PHONE)),
    ("chat", top_layer(CHAT, WINDOW)),
]
round_corner(layers[0][1], 1763, 502, 67)
# The transcription bar's zone must not take the recording bar's pixels, and vice versa.
split = 1210
layers[3][1][split:, :, 3] = 0
layers[4][1][:split, :, 3] = 0
iso = a.copy(); iso[..., 3] = np.where(tiles & (yy < 2130), alpha, 0); layers.append(("voicemail", iso))
iso = a.copy(); iso[..., 3] = np.where(tiles & (yy >= 2130), alpha, 0); layers.append(("fax", iso))
iso = a.copy(); iso[..., 3] = np.where(comp_at(4155, 334) | comp_at(4268, 447), alpha, 0); layers.append(("sparkles", iso))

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
    # straight-alpha "over" for the self-check
    fa = arr[..., 3:4] / 255; ba = check[..., 3:4] / 255; oa = fa + ba * (1 - fa)
    check[..., :3] = np.where(oa > 0, (arr[..., :3] * fa + check[..., :3] * ba * (1 - fa)) / np.maximum(oa, 1e-6), 0)
    check[..., 3:4] = oa * 255
    print(f"{name:14s} {w}x{h}")
json.dump(meta, open(os.path.join(OUT, "layers.json"), "w"), indent=1)
# Self-check: the stacked layers against the source, on a dark background.
bg = np.array([10, 30, 80], np.float32)
flat = lambda im: im[..., :3] * im[..., 3:4] / 255 + bg * (1 - im[..., 3:4] / 255)
diff = np.abs(flat(check) - flat(a)).max(axis=2)
print("stack vs source: max diff %.1f, pixels off by >12: %d" % (diff.max(), int((diff > 12).sum())))
