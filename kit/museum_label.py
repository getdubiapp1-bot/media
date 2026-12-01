"""A museum wall label, rendered to look photographed on a phone (1080x1920).
Modeled on real labels: left-aligned block, artist in bold, life dates, title, medium and date,
a short curator paragraph, a small credit line. Foam-core card on a painted wall, slight angle,
uneven light, soft shadow, phone-camera grain and JPEG softness.
Usage: python3 kit/museum_label.py <spec.json> <out.jpg>
spec: {"style": "sans" | "serif" | "black", "artist": "...", "life": "...", "title": "...",
       "medium": "...", "body": ["para", "para"], "credit": "...", "seed": 3}"""
import io, json, math, os, random, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R
FK = os.path.join(HERE, "fonts") + "/"
W, H = 1080, 1920
SS = 2  # supersample the card

def F(name, size, var=None):
    f = ImageFont.truetype(FK + name, size)
    if var: f.set_variation_by_name(var)
    return f

STYLES = {
    # white card, humanist sans (like most contemporary museum labels)
    "sans": dict(card=(247, 246, 242), ink=(30, 30, 32), grey=(92, 92, 96), wall=(232, 228, 220),
                 artist=("Inter-SemiBold.ttf", 44, None), life=("Inter-Regular.ttf", 36, None),
                 title=("Inter-SemiBold.ttf", 44, None), medium=("Inter-Regular.ttf", 36, None),
                 body=("Inter-Regular.ttf", 31, None), credit=("Inter-Regular.ttf", 26, None),
                 title_italic=False, credit_italic=True),
    # classic serif label (encyclopedic museums)
    "serif": dict(card=(248, 247, 243), ink=(26, 24, 22), grey=(88, 84, 80), wall=(226, 222, 214),
                  artist=("EBGaramond.ttf", 50, "SemiBold"), life=("EBGaramond.ttf", 40, None),
                  title=("EBGaramond-Italic.ttf", 50, None), medium=("EBGaramond.ttf", 40, None),
                  body=("EBGaramond.ttf", 36, None), credit=("EBGaramond.ttf", 29, None),
                  title_italic=True, credit_italic=False),
    # black card, white sans (science / history museums)
    "black": dict(card=(24, 24, 26), ink=(240, 238, 234), grey=(170, 168, 164), wall=(236, 234, 230),
                  artist=("Inter-SemiBold.ttf", 44, None), life=("Inter-Regular.ttf", 36, None),
                  title=("Inter-SemiBold.ttf", 44, None), medium=("Inter-Regular.ttf", 36, None),
                  body=("Inter-Regular.ttf", 31, None), credit=("Inter-Regular.ttf", 26, None),
                  title_italic=False, credit_italic=True),
}

def sheared_text(text, font, fill, shear=0.18):
    """Fake italic for sans fonts that ship without one."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    l, t, r, b = d0.textbbox((0, 0), text, font=font)
    im = Image.new("RGBA", (r + int(font.size * 0.6), b + 10), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), text, font=font, fill=fill)
    return im.transform(im.size, Image.AFFINE, (1, shear, -shear * im.height, 0, 1, 0), Image.BICUBIC)

def card_image(spec, st, width=960):
    w = width * SS; pad = 70 * SS
    blocks = []  # (font, text, color, gap_after, italic)
    def add(key, text, gap, color=None, italic=False):
        if not text: return
        name, px, var = st[key]
        blocks.append((F(name, px * SS, var), text, color or st["ink"], gap * SS, italic))
    add("artist", spec.get("artist"), 4)
    add("life", spec.get("life"), 30, st["grey"])
    add("title", spec.get("title"), 4)
    add("medium", spec.get("medium"), 40)
    for i, p in enumerate(spec.get("body", [])):
        add("body", p, 26)
    add("credit", spec.get("credit"), 0, st["grey"], st["credit_italic"])
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lay, y = [], pad
    for f, text, col, gap, it in blocks:
        lh = int(f.size * (1.45 if f.size <= 36 * SS else 1.22))
        for ln in R.wrap(probe, text, f, w - 2 * pad):
            lay.append((y, f, ln, col, it)); y += lh
        y += gap
    h = y + pad - 10 * SS
    card = Image.new("RGBA", (w, h), st["card"] + (255,)); d = ImageDraw.Draw(card)
    for yy, f, ln, col, it in lay:
        if it: card.alpha_composite(sheared_text(ln, f, col + (255,)), (pad, int(yy)))
        else: d.text((pad, yy), ln, font=f, fill=col)
    # paper tooth
    n = np.random.default_rng(1).normal(0, 2.2, (h, w, 1))
    a = np.array(card).astype(float); a[..., :3] = (a[..., :3] + n).clip(0, 255)
    return Image.fromarray(a.astype(np.uint8))

def wall_texture(st, rng):
    base = np.ones((H, W, 3)) * np.array(st["wall"], float)
    fine = rng.normal(0, 3.0, (H, W, 1))
    blot = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    blot = cv2.resize(blot, (W, H))[..., None] * 3.5
    yy, xx = np.mgrid[0:H, 0:W]
    lx, ly = rng.uniform(0.2, 0.45) * W, rng.uniform(0.15, 0.3) * H
    light = 1.06 - 0.22 * np.clip(np.hypot((xx - lx) / W, (yy - ly) / H) / 0.9, 0, 1)
    return (base * light[..., None] + fine + blot).clip(0, 255)

def render(spec, out):
    rng = np.random.default_rng(spec.get("seed", 3)); random.seed(spec.get("seed", 3))
    st = STYLES[spec.get("style", "sans")]
    wall = wall_texture(st, rng)
    card = card_image(spec, st)
    cw, ch = card.size[0] // SS, card.size[1] // SS
    cx, cy = W / 2 + rng.uniform(-10, 10), 900
    x0, y0 = cx - cw / 2, cy - ch / 2
    # slight angle: the phone isn't square to the wall
    yaw, roll = rng.uniform(-0.035, 0.035), rng.uniform(-0.012, 0.012)
    k = yaw * ch / 2
    corners = np.float32([(x0, y0 - k), (x0 + cw, y0 + k), (x0 + cw, y0 + ch - k), (x0, y0 + ch + k)])
    cxr, cyr = cx, cy
    rot = np.array([[math.cos(roll), -math.sin(roll)], [math.sin(roll), math.cos(roll)]], np.float32)
    corners = ((corners - [cxr, cyr]) @ rot.T + [cxr, cyr]).astype(np.float32)
    # shadow + foam-core edge
    img = Image.fromarray(wall.astype(np.uint8)).convert("RGBA")
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.polygon([tuple(p + [14, 20]) for p in corners], fill=(0, 0, 0, 95))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    edge = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ed = ImageDraw.Draw(edge)
    ec = tuple(int(c * 0.78) for c in st["card"]) + (255,)
    ed.polygon([tuple(corners[1]), tuple(corners[1] + [6, 5]), tuple(corners[2] + [6, 5]), tuple(corners[2])], fill=ec)
    ed.polygon([tuple(corners[3]), tuple(corners[2]), tuple(corners[2] + [6, 5]), tuple(corners[3] + [6, 5])], fill=ec)
    img.alpha_composite(edge)
    sw, shh = card.size
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (sw, 0), (sw, shh), (0, shh)]), corners)
    warped = Image.fromarray(cv2.warpPerspective(np.array(card), M, (W, H), flags=cv2.INTER_AREA))
    img.alpha_composite(warped)
    a = np.array(img.convert("RGB")).astype(float)
    if spec.get("shade", True):
        band = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(band)
        sx = rng.uniform(-260, -120)
        bd.polygon([(sx, -200), (sx + 420, -200), (sx + 300, H + 200), (sx - 120, H + 200)], fill=255)
        band = np.array(band.filter(ImageFilter.GaussianBlur(70))).astype(float) / 255
        a *= (1 - 0.16 * band)[..., None]
    # same light falloff over the card, warm phone white balance, vignette
    yy, xx = np.mgrid[0:H, 0:W]
    fall = 1.03 - 0.10 * np.clip(np.hypot((xx - 0.3 * W) / W, (yy - 0.25 * H) / H), 0, 1.2)
    a *= fall[..., None]
    a *= np.array([1.01, 1.0, 0.975])
    vig = 1 - 0.16 * (np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / 1.414) ** 2
    a *= vig[..., None]
    out_img = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.55))
    out_img = out_img.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    g = np.random.default_rng(7).normal(0, 3.2, (H, W, 1))
    out_img = Image.fromarray((np.array(out_img).astype(float) + g).clip(0, 255).astype(np.uint8))
    buf = io.BytesIO(); out_img.save(buf, "JPEG", quality=78); buf.seek(0)
    Image.open(buf).save(out, quality=92)

if __name__ == "__main__":
    render(json.load(open(sys.argv[1])), sys.argv[2]); print("ok", sys.argv[2])
