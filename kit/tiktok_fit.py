"""Fit full-size phone26 slides (1284x2778) into TikTok's photo limit (max 1080x1920).

TikTok rejected the Dec 29 posts: "max. 1080p, the maximum allowed height and width was exceeded".
Usage: python3 kit/tiktok_fit.py 2026-12/<id> [more dirs...]  ->  <dir>/tt/01.jpg ...
Each slide is scaled to 1920 high and centred on a 1080x1920 canvas filled with the slide's own
top-left pixel colour (black in dark mode), the same fit reel.py uses. Schedule TikTok with tt/ files.
"""
import glob, os, sys
from PIL import Image

TW, TH = 1080, 1920


def fit(src, dst):
    im = Image.open(src).convert("RGB")
    s = min(TW / im.width, TH / im.height)
    r = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    c = Image.new("RGB", (TW, TH), im.getpixel((2, im.height // 2)))
    c.paste(r, ((TW - r.width) // 2, (TH - r.height) // 2))
    c.save(dst, quality=92)


for d in sys.argv[1:]:
    out = os.path.join(d, "tt")
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(d, "[0-9][0-9].jpg"))):
        fit(f, os.path.join(out, os.path.basename(f)))
        print(os.path.join(out, os.path.basename(f)))
