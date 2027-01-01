"""Make TikTok/Instagram-ready 1080x1920 frames from full-size phone26 slides (1284x2778).

Usage: python3 kit/tiktok_fit.py 2026-12/<id> [more dirs...]  ->  <dir>/tt/01.jpg ...

Why this layout (Conor, Jan 1: "make sure text is formatted to be visible"): TikTok draws its own
status bar and search bar over the top ~220 px of a 1080x1920 photo, the caption over everything
below ~1700, and the like/comment/share buttons over x > ~945 from y ~1030 down. The old fit
(whole screenshot shrunk to 1920 high) put the note's title under TikTok's search bar.

So each slide is scaled to 78% (1002 px wide), pinned to the left edge, and starts at y=236:
the fake status bar and the title land just below TikTok's search bar, text lines end by x ~940
(clear of the buttons), and everything to ~1890 px of the original screenshot shows above the
caption. The strip on the right repeats the screenshot's last column, so it blends in.
The Notes toolbar at the very bottom falls off the frame, as in a cropped screenshot.

It warns when text reaches the caption zone (y > 1690) or the buttons zone (x > 945, y > 1030).
Schedule TikTok photo posts with tt/ files; kit/reel.py uses them too when they exist.
"""
import glob, os, sys
import numpy as np
from PIL import Image

TW, TH = 1080, 1920
SCALE, TOP = 0.78, 236
SAFE_BOTTOM, SAFE_RIGHT, BUTTONS_TOP = 1690, 945, 1030


def fit(src, dst):
    im = Image.open(src).convert("RGB")
    w, h = round(im.width * SCALE), round(im.height * SCALE)
    r = im.resize((w, h), Image.LANCZOS)
    c = Image.new("RGB", (TW, TH), (0, 0, 0))
    c.paste(r, (0, TOP))
    if w < TW:   # extend the last column so keyboards and sheets don't stop short
        edge = r.crop((w - 1, 0, w, h)).resize((TW - w, h))
        c.paste(edge, (w, TOP))
    c.save(dst, quality=92)
    # visibility check on the note/thread text (bright pixels), ignoring the status bar rows
    a = np.asarray(c.convert("L")).astype(int)
    body = a[TOP + 110:, :]
    ys, xs = np.nonzero(body > 150)
    warn = []
    if len(ys):
        ys = ys + TOP + 110
        # keyboards are gray (<120) and the Notes toolbar is cut off, so bright = text/bubbles
        if ys.max() > SAFE_BOTTOM:
            warn.append(f"text reaches y={ys.max()} (caption zone starts ~{SAFE_BOTTOM})")
        right = xs[ys > BUTTONS_TOP]
        if len(right) and right.max() > SAFE_RIGHT:
            warn.append(f"text reaches x={right.max()} below y={BUTTONS_TOP} (buttons zone)")
    return warn


for d in sys.argv[1:]:
    out = os.path.join(d, "tt")
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(d, "[0-9][0-9].jpg"))):
        dst = os.path.join(out, os.path.basename(f))
        w = fit(f, dst)
        print(dst, ("WARNING: " + "; ".join(w)) if w else "ok")
