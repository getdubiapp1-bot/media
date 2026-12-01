"""Museum of things that never happened: four layout variants (1080x1920), drawn at 2x and downsampled.
Usage: python3 kit/museum.py outdir  -> outdir/museum_{frame,vitrine,label,ticket}.jpg"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R

S = 2
W, H = 1080, 1920
FK = os.path.join(HERE, "fonts") + "/"
def s(v): return int(round(v * S))
def inter(w, z): return ImageFont.truetype(FK + f"Inter-{w}.ttf", s(z))
def serif(z, it=False): return ImageFont.truetype(FK + ("InstrumentSerif-italic.ttf" if it else "InstrumentSerif-normal.ttf"), s(z))
def mono(z, b=False): return ImageFont.truetype(FK + ("CourierPrime-Bold.ttf" if b else "CourierPrime-Regular.ttf"), s(z))
RED = (196, 30, 36)

def canvas(color): return Image.new("RGB", (s(W), s(H)), color)

def finish(im, out, grain=7):
    im = im.resize((W, H), Image.LANCZOS)
    n = Image.effect_noise((W, H), 40).convert("L")
    im = Image.blend(im, Image.merge("RGB", (n, n, n)), grain / 255 * 2)
    im.save(out, quality=92)

def glow(im, cx, cy, rx, ry, color, strength=1.0, blur=180):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)), fill=int(255 * strength))
    m = m.filter(ImageFilter.GaussianBlur(s(blur)))
    return Image.composite(Image.new("RGB", im.size, color), im, m)

def shadow(im, box, offset=(0, 18), blur=26, alpha=110, radius=0):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(sh).rounded_rectangle((s(x0 + offset[0]), s(y0 + offset[1]), s(x1 + offset[0]), s(y1 + offset[1])),
                                         radius=s(radius), fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(s(blur)))
    base = im.convert("RGBA"); base.alpha_composite(sh); return base.convert("RGB")

def text(d, xy, t, f, fill, anchor="la", spacing=0):
    x, y = xy
    if spacing:
        for ch in t:
            d.text((s(x), s(y)), ch, font=f, fill=fill)
            x += d.textlength(ch, font=f) / S + spacing
        return x
    d.text((s(x), s(y)), t, font=f, fill=fill, anchor=anchor)

def tracked_width(d, t, f, spacing):
    return sum(d.textlength(ch, font=f) / S + spacing for ch in t) - spacing

def tracked_center(d, cx, y, t, f, fill, spacing):
    text(d, (cx - tracked_width(d, t, f, spacing) / 2, y), t, f, fill, spacing=spacing)

def para(d, x, y, t, f, fill, maxw, lh=1.32):
    for p in t.split("\n"):
        for ln in (R.wrap(d, p, f, s(maxw)) or [""]):
            d.text((s(x), s(y)), ln, font=f, fill=fill); y += f.size / S * lh
    return y

def wall_label(d, x, y, w, artist, life, title, year, medium, credit, ink=(28, 27, 25), grey=(112, 108, 102), z=1.0):
    """Museum wall-label hierarchy: artist (bold), life dates, title (italic) + year, medium, credit."""
    y = para(d, x, y, artist, inter("SemiBold", 31 * z), ink, w, 1.2)
    y = para(d, x, y + 2, life, inter("Regular", 25 * z), grey, w, 1.3) + 18 * z
    f_t = serif(52 * z, True)
    lines = R.wrap(d, title + ",", f_t, s(w - 120 * z))
    for i, ln in enumerate(lines):
        d.text((s(x), s(y)), ln, font=f_t, fill=ink)
        if i == len(lines) - 1:
            d.text((s(x) + d.textlength(ln + " ", font=f_t), s(y)), year, font=serif(52 * z), fill=ink)
        y += 52 * z * 1.08
    y = para(d, x, y + 10 * z, medium, inter("Regular", 26 * z), (60, 58, 55), w, 1.35) + 16 * z
    y = para(d, x, y, credit, inter("Regular", 22 * z), grey, w, 1.3)
    return y

EXHIBIT = dict(artist="Your 2 a.m. Brain", life="(b. 1:12 a.m., d. 9:00 a.m.)", title="The Breakup", year="2026",
               medium="Three paragraphs sent. One “okay.” back. Then eleven minutes of nothing.",
               credit="Gift of the overthinker. On view until 9 a.m., when it was discovered they had been driving.")

def chat_art(d, x0, y0, x1, y1, dark=True):
    """The 'painting': a dark phone screen with one received bubble."""
    d.rectangle((s(x0), s(y0), s(x1), s(y1)), fill=(14, 14, 16))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    text(d, (cx, cy - 110), "Today 1:12 a.m.", inter("Medium", 22), (140, 140, 146), anchor="ma")
    bx, by = x0 + 46, cy - 50
    f = inter("Regular", 44)
    tw = d.textlength("okay.", font=f) / S
    d.rounded_rectangle((s(bx), s(by), s(bx + tw + 56), s(by + 84)), radius=s(40), fill=(58, 58, 62))
    text(d, (bx + 28, by + 42), "okay.", f, (240, 240, 242), anchor="lm")

# 1. Old-masters gallery: deep green wall, gilt frame, spotlight, label beside
def v_frame(out):
    im = canvas((34, 52, 45))
    im = glow(im, 540, 760, 520, 560, (78, 104, 90), 0.9, 160)
    d = ImageDraw.Draw(im)
    d.rectangle((0, s(1660), s(W), s(H)), fill=(58, 40, 28))
    d.rectangle((0, s(1640), s(W), s(1662)), fill=(24, 36, 31))
    tracked_center(d, 540, 150, "THE MUSEUM OF", inter("Medium", 30), (226, 220, 200), 9)
    tracked_center(d, 540, 196, "THINGS THAT NEVER HAPPENED", inter("Medium", 30), (226, 220, 200), 9)
    fx0, fy0, fx1, fy1 = 230, 340, 850, 1120
    im = shadow(im, (fx0, fy0, fx1, fy1), (0, 34), 34, 150); d = ImageDraw.Draw(im)
    def bevel(o, i, top, left, right, bottom):
        a, b = (fx0 + o, fy0 + o, fx1 - o, fy1 - o), (fx0 + i, fy0 + i, fx1 - i, fy1 - i)
        P = lambda pts: [(s(x), s(y)) for x, y in pts]
        d.polygon(P([(a[0], a[1]), (a[2], a[1]), (b[2], b[1]), (b[0], b[1])]), fill=top)
        d.polygon(P([(a[0], a[1]), (b[0], b[1]), (b[0], b[3]), (a[0], a[3])]), fill=left)
        d.polygon(P([(a[2], a[1]), (a[2], a[3]), (b[2], b[3]), (b[2], b[1])]), fill=right)
        d.polygon(P([(a[0], a[3]), (b[0], b[3]), (b[2], b[3]), (a[2], a[3])]), fill=bottom)
    bevel(0, 26, (226, 190, 110), (204, 164, 84), (138, 102, 40), (116, 84, 32))
    bevel(26, 34, (150, 112, 46), (140, 104, 42), (214, 178, 100), (226, 192, 116))
    bevel(34, 56, (210, 172, 92), (192, 152, 74), (132, 98, 38), (112, 80, 30))
    bevel(56, 62, (80, 58, 24), (80, 58, 24), (160, 124, 56), (170, 132, 60))
    chat_art(d, fx0 + 62, fy0 + 62, fx1 - 62, fy1 - 62)
    im = glow(im, 540, 380, 300, 120, (255, 244, 214), 0.25, 90); d = ImageDraw.Draw(im)
    lx0, ly0, lx1 = 300, 1200, 850
    e = EXHIBIT
    args = (lx0 + 34, ly0 + 32, lx1 - lx0 - 68, e["artist"], e["life"], e["title"], e["year"], e["medium"], "Gift of the overthinker")
    ly1 = wall_label(ImageDraw.Draw(canvas((0, 0, 0))), *args, z=0.92) + 26
    im = shadow(im, (lx0, ly0, lx1, ly1), (0, 8), 10, 120); d = ImageDraw.Draw(im)
    d.rectangle((s(lx0), s(ly0), s(lx1), s(ly1)), fill=(244, 241, 234))
    wall_label(d, *args, z=0.92)
    R.wordmark(d, s(540), s(1730), s(56), (232, 226, 210))
    finish(im, out)

# 2. Contemporary white cube: plinth, vitrine, velvet rope, label on the plinth
def v_vitrine(out):
    im = canvas((238, 236, 231))
    d = ImageDraw.Draw(im)
    d.rectangle((0, s(1380), s(W), s(H)), fill=(204, 200, 193))
    im = glow(im, 540, 640, 330, 520, (252, 251, 248), 1.0, 120); d = ImageDraw.Draw(im)
    tracked_center(d, 540, 150, "THE MUSEUM OF", inter("Medium", 30), (60, 58, 54), 9)
    tracked_center(d, 540, 196, "THINGS THAT NEVER HAPPENED", inter("Medium", 30), (60, 58, 54), 9)
    px0, px1, ptop, pbot = 340, 740, 1000, 1500
    im = shadow(im, (px0 - 10, pbot - 30, px1 + 40, pbot + 10), (20, 10), 24, 90); d = ImageDraw.Draw(im)
    d.polygon([(s(px1), s(ptop)), (s(px1 + 40), s(ptop - 26)), (s(px1 + 40), s(pbot - 26)), (s(px1), s(pbot))], fill=(214, 212, 207))
    d.polygon([(s(px0), s(ptop)), (s(px0 + 40), s(ptop - 26)), (s(px1 + 40), s(ptop - 26)), (s(px1), s(ptop))], fill=(250, 250, 248))
    d.rectangle((s(px0), s(ptop), s(px1), s(pbot)), fill=(244, 243, 240))
    # phone on a stand inside the vitrine
    ph0, ph1, pt0, pt1 = 470, 630, 690, 975
    d.rounded_rectangle((s(ph0), s(pt0), s(ph1), s(pt1)), radius=s(26), fill=(20, 20, 22))
    d.rounded_rectangle((s(ph0 + 8), s(pt0 + 8), s(ph1 - 8), s(pt1 - 8)), radius=s(20), fill=(10, 10, 12))
    d.rounded_rectangle((s(ph0 + 24), s(pt0 + 120), s(ph0 + 110), s(pt0 + 164)), radius=s(22), fill=(58, 58, 62))
    for i in range(3):
        cx = ph0 + 46 + i * 21
        d.ellipse((s(cx - 6), s(pt0 + 136), s(cx + 6), s(pt0 + 148)), fill=(170, 170, 176))
    # glass case
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(gl)
    vx0, vx1, vt = 360, 720, 560
    g.rectangle((s(vx0), s(vt), s(vx1), s(ptop)), fill=(220, 232, 236, 40), outline=(160, 172, 178, 170), width=s(3))
    g.polygon([(s(vx0), s(vt)), (s(vx0 + 34), s(vt - 22)), (s(vx1 + 34), s(vt - 22)), (s(vx1), s(vt))], fill=(230, 238, 242, 70), outline=(160, 172, 178, 150))
    g.line((s(vx1), s(vt), s(vx1 + 34), s(vt - 22)), fill=(160, 172, 178, 150), width=s(3))
    g.line((s(vx1 + 34), s(vt - 22), s(vx1 + 34), s(ptop - 22)), fill=(160, 172, 178, 120), width=s(3))
    g.polygon([(s(vx0 + 60), s(vt + 20)), (s(vx0 + 110), s(vt + 20)), (s(vx0 + 40), s(ptop - 30)), (s(vx0 + 14), s(ptop - 30))], fill=(255, 255, 255, 70))
    im = im.convert("RGBA"); im.alpha_composite(gl); im = im.convert("RGB"); d = ImageDraw.Draw(im)
    # label on the plinth
    lx0, ly0, lx1 = px0 + 30, ptop + 40, px1 - 30
    d.rectangle((s(lx0), s(ly0), s(lx1), s(ly0 + 250)), fill=(252, 252, 250), outline=(222, 220, 214), width=s(2))
    y = para(d, lx0 + 22, ly0 + 20, "Your 2 a.m. Brain", inter("SemiBold", 24), (28, 27, 25), lx1 - lx0 - 44, 1.2)
    y = para(d, lx0 + 22, y, "(b. 1:12 a.m., d. 9:00 a.m.)", inter("Regular", 19), (112, 108, 102), lx1 - lx0 - 44) + 8
    y = para(d, lx0 + 22, y, "The Typing Bubble, 2026", serif(36, True), (28, 27, 25), lx1 - lx0 - 44, 1.1) + 4
    para(d, lx0 + 22, y, "Three dots, appearing and disappearing for six minutes. They were typing “lol same.”",
         inter("Regular", 19), (60, 58, 55), lx1 - lx0 - 44, 1.35)
    # velvet rope + brass stanchions in front
    for x in (150, 930):
        im = shadow(im, (x - 40, 1680, x + 40, 1700), (0, 0), 10, 90, 20); d = ImageDraw.Draw(im)
        d.ellipse((s(x - 46), s(1672), s(x + 46), s(1704)), fill=(150, 112, 44))
        d.rectangle((s(x - 9), s(1420), s(x + 9), s(1688)), fill=(184, 144, 64))
        d.rectangle((s(x - 3), s(1420), s(x + 2), s(1688)), fill=(228, 196, 120))
        d.ellipse((s(x - 22), s(1394), s(x + 22), s(1438)), fill=(196, 154, 70))
    pts = [(150 + t * 780, 1430 + 90 * math.sin(math.pi * t)) for t in [i / 60 for i in range(61)]]
    d.line([(s(x), s(y)) for x, y in pts], fill=(120, 14, 22), width=s(22), joint="curve")
    d.line([(s(x), s(y - 5)) for x, y in pts], fill=(170, 30, 40), width=s(6), joint="curve")
    R.wordmark(d, s(540), s(1770), s(54), (60, 58, 54))
    finish(im, out)

# 3. The label itself, photographed close: full museum conventions + audio-guide number
def v_label(out):
    im = canvas((232, 227, 218))
    im = glow(im, 470, 860, 560, 640, (246, 243, 236), 1.0, 220)
    d = ImageDraw.Draw(im)
    text(d, (110, 250), "Gallery 2  ·  Late Works", inter("Medium", 28), (96, 92, 86))
    d.line((s(110), s(300), s(970), s(300)), fill=(170, 164, 154), width=s(2))
    lx0, ly0, lx1, ly1 = 110, 400, 970, 1190
    im = shadow(im, (lx0, ly0, lx1, ly1), (6, 14), 18, 110); d = ImageDraw.Draw(im)
    d.rectangle((s(lx0), s(ly0), s(lx1), s(ly1)), fill=(250, 249, 245))
    x, w = lx0 + 64, lx1 - lx0 - 128
    # audio guide badge
    bx, by = lx1 - 150, ly0 + 56
    d.rounded_rectangle((s(bx), s(by), s(bx + 96), s(by + 52)), radius=s(26), fill=(28, 27, 25))
    d.arc((s(bx + 14), s(by + 12), s(bx + 40), s(by + 40)), 180, 360, fill=(250, 249, 245), width=s(3))
    d.rectangle((s(bx + 13), s(by + 26), s(bx + 19), s(by + 38)), fill=(250, 249, 245))
    d.rectangle((s(bx + 35), s(by + 26), s(bx + 41), s(by + 38)), fill=(250, 249, 245))
    text(d, (bx + 70, by + 26), "212", inter("SemiBold", 22), (250, 249, 245), anchor="mm")
    e = EXHIBIT
    y = wall_label(d, x, ly0 + 60, w, e["artist"], e["life"], e["title"], e["year"], e["medium"], "", z=1.12)
    d.line((s(x), s(y + 6), s(x + 80), s(y + 6)), fill=(28, 27, 25), width=s(3))
    y = para(d, x, y + 40, "Made in bed in under eleven minutes, the work imagines the end of a relationship from a single "
             "word. Critics note the artist did not consider traffic.", inter("Regular", 30), (52, 50, 47), w, 1.45) + 26
    para(d, x, y, "On view until 9 a.m., when it was discovered they had been driving.", inter("Medium", 30), (28, 27, 25), w, 1.45)
    text(d, (x, ly1 - 70), "Gift of the overthinker  ·  2026.12.01", inter("Regular", 22), (130, 126, 118))
    R.wordmark(d, s(540), s(1370), s(58), (60, 58, 54))
    finish(im, out)

# 4. Admission ticket on black (brand colors): series cover
def v_ticket(out):
    im = canvas((10, 10, 11))
    tk = Image.new("RGBA", (s(860), s(430)), (0, 0, 0, 0)); t = ImageDraw.Draw(tk)
    t.rounded_rectangle((0, 0, s(860), s(430)), radius=s(14), fill=(238, 230, 212))
    for cy in (0, 430):
        t.ellipse((s(640 - 22), s(cy - 22), s(640 + 22), s(cy + 22)), fill=(0, 0, 0, 0))
    for yy in range(30, 410, 22):
        t.ellipse((s(637), s(yy), s(643), s(yy + 6)), fill=(150, 140, 120))
    t.rectangle((s(26), s(26), s(614), s(404)), outline=(140, 40, 36), width=s(3))
    text(t, (56, 56), "THE MUSEUM OF", inter("SemiBold", 24), (140, 40, 36), spacing=6)
    text(t, (56, 90), "THINGS THAT NEVER HAPPENED", inter("SemiBold", 24), (140, 40, 36), spacing=6)
    text(t, (56, 150), "Admit one", serif(76, True), (26, 24, 22))
    para(t, 56, 250, "Tonight: The Breakup", inter("Medium", 28), (26, 24, 22), 540)
    para(t, 56, 292, "Doors 1:12 a.m.  ·  Closes 9:00 a.m.", inter("Regular", 24), (80, 76, 70), 540)
    text(t, (56, 352), "No. 000412", mono(24, True), (80, 76, 70))
    stub = Image.new("RGBA", (s(380), s(200)), (0, 0, 0, 0)); sd = ImageDraw.Draw(stub)
    text(sd, (190, 60), "ADMIT ONE", inter("SemiBold", 30), (140, 40, 36), anchor="mm")
    random.seed(4)
    x = 40
    while x < 340:
        wbar = random.choice([2, 3, 5]); sd.rectangle((s(x), s(100), s(x + wbar), s(160)), fill=(26, 24, 22)); x += wbar + random.choice([3, 4, 6])
    stub = stub.rotate(90, expand=True)
    tk.alpha_composite(stub, (s(660), s(25)))
    tk = tk.rotate(-5, expand=True, resample=Image.BICUBIC)
    im = shadow(im, (130, 700, 950, 1150), (0, 30), 40, 200)
    im = im.convert("RGBA"); im.alpha_composite(tk, ((s(W) - tk.width) // 2, s(680))); im = im.convert("RGB")
    d = ImageDraw.Draw(im)
    text(d, (540, 380), "now open, every night", inter("SemiBold", 52), (245, 245, 245), anchor="ma")
    R.wordmark(d, s(540), s(1500), s(64), (245, 245, 245))
    finish(im, out, 9)

if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "examples", "formats")
    os.makedirs(o, exist_ok=True)
    v_frame(f"{o}/museum_frame.jpg"); v_vitrine(f"{o}/museum_vitrine.jpg")
    v_label(f"{o}/museum_label.jpg"); v_ticket(f"{o}/museum_ticket.jpg")
    print("ok")
