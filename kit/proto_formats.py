"""Reference implementation: prototype stills for three Dubi formats (1080x1920): department of overthinking,
breaking news, museum of things that never happened. Adapt into multi-beat slides or footage overlays.
Run from the repo root: python3 kit/proto_formats.py -> kit/examples/formats/proto_*.jpg"""
import sys, random
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1080, 1920
P = os.path.join(HERE, "examples", "formats") + "/"
FK = os.path.join(HERE, "fonts") + "/"
def inter(w, s): return ImageFont.truetype(FK + f"Inter-{w}.ttf", s)
def serif(s, it=False): return ImageFont.truetype(FK + ("InstrumentSerif-italic.ttf" if it else "InstrumentSerif-normal.ttf"), s)
def mono(s, b=False): return ImageFont.truetype(FK + ("CourierPrime-Bold.ttf" if b else "CourierPrime-Regular.ttf"), s)
RED = (214, 40, 40)

def grain(im, amt=10):
    n = Image.effect_noise(im.size, amt).convert("L")
    return Image.blend(im, Image.merge("RGB", (n, n, n)), 0.06)

def wrap_text(d, x, y, text, f, fill, maxw, lh=1.3):
    for para in text.split("\n"):
        for ln in (R.wrap(d, para, f, maxw) or [""]):
            d.text((x, y), ln, font=f, fill=fill); y += int(f.size * lh)
    return y

# 1. Department of Overthinking: case file
def casefile(out):
    bg = Image.new("RGB", (W, H), (16, 16, 18))
    pw, ph = 900, 1180
    paper = Image.new("RGBA", (pw, ph), (240, 235, 222, 255))
    d = ImageDraw.Draw(paper)
    x = 70
    d.text((x, 70), "DEPARTMENT OF OVERTHINKING", font=mono(40, True), fill=(30, 30, 30))
    d.text((x, 124), "case file #0041 · opened 1:12 a.m.", font=mono(32), fill=(70, 70, 70))
    d.line((x, 186, pw - x, 186), fill=(60, 60, 60), width=3)
    y = 225
    rows = [("SUBJECT", "they said \"sure.\" not \"yes!!\""),
            ("EVIDENCE", "one (1) period."),
            ("THEORY", "they're over it. possibly over me. possibly moving to lisbon."),
            ("ACTION", "reread the thread 14 times."),
            ("STATUS", "under investigation")]
    for k, v in rows:
        d.text((x, y), k, font=mono(30, True), fill=(90, 90, 90)); y += 44
        y = wrap_text(d, x, y, v, mono(40), (25, 25, 25), pw - 2 * x) + 34
    stamp = Image.new("RGBA", (720, 200), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle((8, 8, 712, 192), radius=14, outline=RED + (235,), width=9)
    sd.text((360, 100), "CASE DISMISSED", font=mono(78, True), fill=RED + (235,), anchor="mm")
    stamp = stamp.rotate(9, expand=True, resample=Image.BICUBIC)
    paper.alpha_composite(stamp, (90, ph - 330))
    paper = paper.rotate(-1.4, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", paper.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), mask=paper.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    ox, oy = (W - paper.width) // 2, 380
    bg = bg.convert("RGBA"); bg.alpha_composite(sh, (ox + 10, oy + 24)); bg.alpha_composite(paper, (ox, oy))
    bg = bg.convert("RGB"); d = ImageDraw.Draw(bg)
    d.text((W / 2, 200), "the department of overthinking\nhas opened an investigation.", font=inter("SemiBold", 52),
           fill=(245, 245, 245), anchor="ma", align="center", spacing=14)
    R.wordmark(d, W / 2, 1640, 64, (245, 245, 245))
    grain(bg).save(out, quality=92)

# 2. Breaking news: chyron over real night footage
def breaking(out):
    im = Image.open(P + "bg_city_traffic.jpg").convert("RGB").resize((W, H))
    im = ImageEnhance.Brightness(im).enhance(0.55)
    d = ImageDraw.Draw(im)
    d.rectangle((60, 120, 236, 176), fill=RED); d.text((148, 148), "LIVE", font=inter("Bold", 38), fill="white", anchor="mm")
    d.text((256, 148), "1:47 a.m.", font=inter("SemiBold", 38), fill="white", anchor="lm")
    y0 = 760
    d.rectangle((0, y0, 330, y0 + 76), fill=RED)
    d.text((40, y0 + 38), "BREAKING", font=inter("Bold", 44), fill="white", anchor="lm")
    d.rectangle((0, y0 + 76, W, y0 + 300), fill=(248, 248, 248))
    wrap_text(d, 40, y0 + 104, "they viewed the story. no reply to the text.", inter("Bold", 64), (15, 15, 15), 860, 1.12)
    d.rectangle((0, y0 + 300, W, y0 + 372), fill=(20, 20, 24))
    d.text((40, y0 + 336), "DEVELOPING: on delivered, 47 min · SOURCE: 2 a.m. brain",
           font=inter("SemiBold", 30), fill=(220, 220, 220), anchor="lm")
    R.wordmark(d, W / 2, 1700, 58, (245, 245, 245))
    grain(im, 14).save(out, quality=92)

# 3. Museum of Things That Never Happened: exhibit label
def museum(out):
    im = Image.new("RGB", (W, H), (226, 222, 214))
    glow = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(glow)
    gd.ellipse((-200, 300, W + 200, 1500), fill=255); glow = glow.filter(ImageFilter.GaussianBlur(220))
    im = Image.composite(Image.new("RGB", (W, H), (246, 243, 236)), im, glow)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 230), "the museum of\nthings that never happened", font=serif(76, True),
           fill=(40, 38, 35), anchor="ma", align="center", spacing=6)
    lx, ly, lw, lh = 150, 720, 780, 470
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((lx + 8, ly + 14, lx + lw + 8, ly + lh + 14), fill=(0, 0, 0, 70))
    im = im.convert("RGBA"); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((lx, ly, lx + lw, ly + lh), fill=(252, 251, 248))
    x, y = lx + 56, ly + 56
    y = wrap_text(d, x, y, "The Breakup", serif(64), (20, 20, 20), lw - 112, 1.1)
    d.text((x, y + 4), "2 a.m., December 2026", font=inter("Regular", 30), fill=(110, 108, 104)); y += 64
    y = wrap_text(d, x, y, "Mixed media: one \"okay,\" eleven minutes, a very active imagination.",
                  inter("Medium", 32), (45, 45, 45), lw - 112, 1.35) + 30
    y = wrap_text(d, x, y, "On view until 9 a.m., when it was discovered they had been driving.",
                  inter("Regular", 32), (45, 45, 45), lw - 112, 1.35)
    R.wordmark(d, W / 2, 1640, 62, (40, 38, 35))
    grain(im, 8).save(out, quality=92)

casefile(P + "proto_department.jpg"); breaking(P + "proto_breaking.jpg"); museum(P + "proto_museum.jpg")
print("done")
