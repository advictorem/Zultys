#!/usr/bin/env python3
"""Prepare images for /video-tutorials/ into assets/video-tutorials/img.

Sources (kept outside the repo, in /tmp/vtsrc and the supplied files):
  - frames/<name>.jpg   frames taken from the Zultys tutorial videos themselves (authentic UI,
                        nothing redrawn); FRAMES below records the crop used for each.
  - supplied artwork    hero and tips portraits, the two featured device images and the
                        ZAC Headsets and Softphone screenshot.
  - phone images        the transparent phones already prepared for /phones-and-accessories/.
Only cropping, resizing and removal of cut-out leftovers is done. No UI is drawn or altered.
Usage: python3 tools/process_video_images.py
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets/video-tutorials/img")
SRC = os.environ.get("VT_SRC", "/tmp/vtsrc")
UP = os.environ.get("VT_UPLOADS", "/mnt/user-data/uploads")

# name: (frame file, crop box). Boxes are measured on the frame fitted to 1920x1080 (1280x720 where
# a third value says so) and scaled to the real frame size.
FRAMES = {
    "video-calling": ("videocall.jpg", (198, 28, 1796, 995)),
    "call-handling": ("callhandling.jpg", (128, 140, 1440, 820)),   # presenter inset sits lower right
    "notification": ("notification.jpg", (160, 170, 1440, 850)),
    "sms": ("sms.jpg", (170, 4, 1832, 1056)),
    "cad": ("cad.jpg", (10, 14, 1900, 775)),                         # presenter inset sits lower left
    "call-recording": ("recording.jpg", (288, 116, 1684, 918)),
    "outbound-dialer": ("outbound.jpg", (0, 0, 1920, 860)),
    "webchat": ("webchat.jpg", (698, 98, 1898, 1078)),
    "teams": ("teams.jpg", (56, 28, 1900, 1010)),
    "custom-buttons": ("buttons.jpg", (0, 0, 1920, 1080)),
    "contact-center": ("cc.jpg", (6, 0, 1276, 520), 1280),
    "mxreport": ("mxr.jpg", (0, 0, 1280, 720), 1280),
    "salesforce": ("sf.jpg", (0, 0, 1280, 720), 1280),
}
# Work Smarter Tips: the original page thumbnails (clean ZAC windows). Cropped to the window for
# the card; kept whole as the video poster.
TIPS = {
    "voicemail-text": ("Thumbnail_03_VoicemailTranscription-1-1.jpg", (50, 62, 890, 652)),
    "delete-voicemails": ("Thumbnail_04_DeletingMultiple-1-1.jpg", (90, 87, 852, 613)),
    "presence-alerts": ("Thumbnail_02_SettingPresenceAlert-1-1.jpg", (41, 42, 808, 629)),
}
PHONES = ["zip-49ga", "zip-47ge", "zip-45w", "z-23w", "z-22g"]


def save(im, name, widths, q=86):
    out = []
    for w in widths:
        w = min(w, im.width)
        r = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(os.path.join(OUT, f"{name}-{w}.webp"), quality=q, method=6)
        out.append((w, r.height))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for name, spec in FRAMES.items():
        f, box = spec[0], spec[1]
        im = Image.open(os.path.join(SRC, "frames", f)).convert("RGB")
        ref = spec[2] if len(spec) > 2 else 1920
        kx, ky = im.width / ref, im.height / (ref * 9 / 16)
        im = im.crop((round(box[0] * kx), round(box[1] * ky), round(box[2] * kx), round(box[3] * ky)))
        meta["ui-" + name] = save(im, "ui-" + name, (520, 1040))

    for name, (f, box) in TIPS.items():
        im = Image.open(os.path.join(SRC, "tips", f)).convert("RGB")
        meta["ui-tip-" + name] = save(im.crop(box), "ui-tip-" + name, (520, 760), q=90)
        im.save(os.path.join(OUT, f"tip-{name}-poster.webp"), quality=86, method=6)

    # ZAC Headsets and Softphone: the supplied screenshot. The ZAC window is cropped out of it;
    # the corner the reference's play button covered is filled with the window's own sidebar colour
    # (our play button sits over the same corner).
    im = Image.open(os.path.join(UP, "978eea52-image.png")).convert("RGB")
    win = im.crop((240, 72, 1209, 633))
    a = np.asarray(win).copy()
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    cover = (xx + 240 - 197) ** 2 + (yy + 72 - 583) ** 2 < 74 ** 2
    cover |= (xx < 30) & (yy > 430)                       # soft shadow of the button
    a[cover] = a[300, 12]
    meta["ui-headsets"] = save(Image.fromarray(a), "ui-headsets", (520, 969))

    # Featured ZAC Training: supplied laptop artwork, trimmed to its content.
    im = Image.open(os.path.join(UP, "b115ae02-image.png")).convert("RGBA")
    meta["featured-zac"] = save(im.crop(im.getbbox()), "featured-zac", (760, 1400), q=88)

    # Featured Mobile ZAC: supplied phones artwork. Remove what the cut-out left behind:
    # a speck upper left and flat navy patches (30,41,61) behind the right-hand phones.
    im = Image.open(os.path.join(UP, "631a88b4-image.png")).convert("RGBA")
    a = np.asarray(im).copy()
    a[:220, :1480, 3] = 0
    rgb = a[..., :3].astype(int)
    navy = (np.abs(rgb - np.array([30, 41, 61])).max(axis=2) <= 6) & (a[..., 3] > 0)
    region = np.zeros(navy.shape, bool)
    region[0:240, 2900:] = True
    region[760:1260, 2900:3230] = True
    lab, n = ndimage.label(navy & region)
    for i in range(1, n + 1):
        if (lab == i).sum() > 400:
            m = ndimage.binary_dilation(lab == i, iterations=2) & region
            a[m & (np.abs(rgb - np.array([30, 41, 61])).max(axis=2) <= 40), 3] = 0
    im = Image.fromarray(a)
    meta["featured-mobile"] = save(im.crop(im.getbbox()), "featured-mobile", (760, 1400), q=88)

    # Phones: the images prepared for the Phones page, trimmed to the product (shadow kept).
    for p in PHONES:
        im = Image.open(os.path.join(ROOT, f"assets/phones/img/{p}-1060.webp")).convert("RGBA")
        meta["phone-" + p] = save(im.crop(im.getbbox()), "phone-" + p, (360, 720), q=90)

    # Portraits (supplied, transparent circles). Resized only.
    for name, f in (("hero-headset", "42412dc9-image.png"), ("tips-laptop", "e5d0752e-image.png")):
        im = Image.open(os.path.join(UP, f)).convert("RGBA")
        meta[name] = save(im.crop(im.getbbox()), name, (480, 960), q=90)

    import json
    json.dump(meta, open(os.path.join(ROOT, "tools/video-images.json"), "w"), indent=1)
    for k, v in meta.items():
        print(k, v)


if __name__ == "__main__":
    main()
