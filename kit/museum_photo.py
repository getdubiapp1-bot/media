"""Museum of things that never happened, photo version: our label composited into a real museum photo.
Removes the original label text (OpenCV inpaint), renders our label flat, warps it onto the label's
perspective quad, and frames the result as a 3:4 photo (plus a 9:16 letterboxed version with a header).
Usage: python3 kit/museum_photo.py <photos_dir> <outdir>   (see SPECS for which photo each spec expects)"""
import os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R
FK = os.path.join(HERE, "fonts") + "/"
def font(kind, size):
    return ImageFont.truetype(FK + {"serif": "InstrumentSerif-normal.ttf", "serif-it": "InstrumentSerif-italic.ttf",
                                    "sans": "Inter-Regular.ttf", "sans-med": "Inter-Medium.ttf",
                                    "sans-bold": "Inter-SemiBold.ttf"}[kind], size)

def remove_text(img, poly, dark=True, thresh=28, dil=9, radius=11, soften=0.85):
    """Inpaint text strokes inside poly. dark=True for dark text on a light label, False for light on dark."""
    h, w = img.shape[:2]
    lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(int)
    med = cv2.medianBlur(lum.astype(np.uint8), 61).astype(int)
    pm = np.zeros((h, w), np.uint8); cv2.fillPoly(pm, [np.array(poly, np.int32)], 255)
    hit = (lum < med - thresh) if dark else (lum > med + thresh)
    mask = (hit & (pm > 0)).astype(np.uint8) * 255
    mask = cv2.dilate(mask, np.ones((dil, dil), np.uint8))
    out = cv2.inpaint(img, mask, radius, cv2.INPAINT_TELEA)
    bl = cv2.GaussianBlur(out, (0, 0), 6)
    soft = cv2.GaussianBlur(pm, (0, 0), 8).astype(float)[..., None] / 255 * soften
    return (out * (1 - soft) + bl * soft).astype(np.uint8)

def clean_card(img, poly, k=45, erode=5):
    """Small label cards: replace the card's interior with a median-blurred copy (removes text, keeps lighting)."""
    h, w = img.shape[:2]
    pm = np.zeros((h, w), np.uint8); cv2.fillPoly(pm, [np.array(poly, np.int32)], 255)
    pm = cv2.erode(pm, np.ones((erode, erode), np.uint8))
    med = cv2.medianBlur(cv2.medianBlur(cv2.erode(img, np.ones((11, 11), np.uint8)), k), k)
    n = np.random.default_rng(3).normal(0, 7, img.shape)
    med = (med.astype(float) + n).clip(0, 255).astype(np.uint8)
    a = cv2.GaussianBlur(pm, (0, 0), 1.5).astype(float)[..., None] / 255
    return (img * (1 - a) + med * a).astype(np.uint8)

def standing_card(img, box, lines, ink=(32, 28, 24), paper=(238, 230, 214), grade=(1.0, 0.92, 0.8),
                  pad=(40, 34), shadow_dx=60, tilt=0.04):
    """A small museum label card standing on a surface (warm light from the upper left)."""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    card = Image.new("RGBA", (w, h), paper + (255,)); d = ImageDraw.Draw(card)
    g = Image.linear_gradient("L").rotate(-60, expand=False).resize((w, h))
    card = Image.composite(card, Image.new("RGBA", (w, h), tuple(int(c * 0.82) for c in paper) + (255,)), g.point(lambda v: 255 - v // 2))
    d = ImageDraw.Draw(card)
    y = pad[1]
    for kind, px, txt, gap in lines:
        f = font(kind, px)
        for ln in R.wrap(d, txt, f, w - 2 * pad[0]):
            d.text((pad[0], y), ln, font=f, fill=ink); y += int(px * 1.2)
        y += gap
    r, gg, b, a = card.split()
    card = Image.merge("RGBA", (r.point(lambda v: v * grade[0]), gg.point(lambda v: v * grade[1]), b.point(lambda v: v * grade[2]), a))
    base = to_pil(img).convert("RGBA")
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x0 + 10, y1), (x1 - 10, y1), (x1 + shadow_dx, y1 - 26), (x0 + shadow_dx + 20, y1 - 30)], fill=(0, 0, 0, 150))
    ImageDraw.Draw(sh).rectangle((x0 + 6, y1 - 6, x1 - 6, y1 + 6), fill=(0, 0, 0, 170))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    dx = int(w * tilt)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]),
                                    np.float32([(x0 + dx, y0), (x1 - dx, y0 + 4), (x1, y1), (x0, y1)]))
    warped = cv2.warpPerspective(np.array(card), M, base.size, flags=cv2.INTER_CUBIC)
    warped = Image.fromarray(warped).filter(ImageFilter.GaussianBlur(0.7))
    base.alpha_composite(warped)
    return cv2.cvtColor(np.array(base.convert("RGB")), cv2.COLOR_RGB2BGR)

def flat_label(size, lines, color, pad=(0, 0)):
    """lines: list of (font kind, px, text, gap_after). Returns an RGBA canvas."""
    W, H = size
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = pad[1]
    for kind, px, txt, gap in lines:
        f = font(kind, px)
        for ln in R.wrap(d, txt, f, W - 2 * pad[0]) or [""]:
            d.text((pad[0], y), ln, font=f, fill=color + (255,)); y += int(px * 1.18)
        y += gap
    return im

def warp_onto(img, layer, quad, opacity=0.9, blur=1.0, mode="multiply"):
    """Warp an RGBA PIL layer onto quad (TL, TR, BR, BL) of a BGR image."""
    h, w = img.shape[:2]
    lw, lh = layer.size
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (lw, 0), (lw, lh), (0, lh)]), np.float32(quad))
    rgba = cv2.warpPerspective(np.array(layer), M, (w, h), flags=cv2.INTER_CUBIC)
    if blur: rgba = cv2.GaussianBlur(rgba, (0, 0), blur)
    a = rgba[..., 3:4].astype(float) / 255 * opacity
    col = rgba[..., :3][..., ::-1].astype(float)
    base = img.astype(float)
    top = base * col / 255 if mode == "multiply" else col
    return (base * (1 - a) + top * a).clip(0, 255).astype(np.uint8)

def to_pil(img): return Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

def frames(img, crop, outbase, header="THE MUSEUM OF THINGS THAT NEVER HAPPENED", band=None):
    """3:4 photo (1080x1440) plus a 9:16 letterboxed version with a header and wordmark."""
    x0, y0, x1, y1 = crop
    p = to_pil(img).crop(crop).resize((1080, 1440), Image.LANCZOS)
    n = Image.effect_noise(p.size, 30).convert("L")
    p = Image.blend(p, Image.merge("RGB", (n, n, n)), 0.03)
    p.save(outbase + "_3x4.jpg", quality=92)
    top = 240 if not band else 330
    c = Image.new("RGB", (1080, 1920), (0, 0, 0)); c.paste(p, (0, top))
    d = ImageDraw.Draw(c); f = font("sans-med", 30 if not band else 24)
    words = header.split(" ")
    rows = [" ".join(words[:3]), " ".join(words[3:])] if not band else [header]
    y = 92 if not band else 70
    for ln in rows:
        sp = 7 if not band else 5
        tw = sum(d.textlength(ch, font=f) + sp for ch in ln) - sp
        x = (1080 - tw) / 2
        for ch in ln:
            d.text((x, y), ch, font=f, fill=(236, 232, 222)); x += d.textlength(ch, font=f) + sp
        y += 46
    if band:
        y = 122
        for kind, px, txt in band:
            f2 = font(kind, px)
            for ln in R.wrap(d, txt, f2, 960):
                d.text((540, y), ln, font=f2, fill=(236, 232, 222), anchor="ma"); y += int(px * 1.2)
    R.wordmark(d, 540, 1730 if not band else 1806, 54, (236, 232, 222))
    c.save(outbase + "_9x16.jpg", quality=92)

SPECS = {
    # papyrus under glass, big printed label strip in perspective (Pexels, Alexey K.)
    "paragraph": dict(
        photo="papyrus.jpg",
        text_poly=[(0, 1975), (1940, 2150), (1940, 2576), (905, 2576), (0, 2382)], dark=True,
        size=(1500, 350),
        band=[("serif-it", 58, "412 words, starting \u201cI\u2019m not mad, I just think\u2026\u201d"),
              ("sans", 32, "drafted 2:14 a.m.")],
        lines=[("serif-it", 100, "The 2 a.m. Paragraph", 6),
               ("serif", 76, "Never sent. Shredded at 9 a.m.", 0)],
        color=(30, 26, 24), quad=[(300, 1975), (1700, 2180), (1700, 2540), (300, 2295)], opacity=0.9,
        crop=(4, 0, 1936, 2576)),
    # Troy two-handled cup in a dark case, small dark label card (Pexels, Lokman Sevim)
    "two-theories": dict(
        photo="troy_cup.jpg",
        text_poly=[(990, 1870), (1635, 1858), (1680, 2135), (1003, 2148)], dark=False,
        size=(1290, 560),
        band=[("serif-it", 58, "\u201cGoodnight\u201d at 11:40. Still online at 1:12."), ("sans", 32, "two theories, one cup")],
        lines=[("sans-bold", 84, "Two-Handled Cup", 22),
               ("sans-med", 66, "Left handle: they fell asleep.", 6),
               ("sans-med", 66, "Right handle: someone else.", 22),
               ("sans-bold", 66, "Found at 9 a.m.: left handle.", 0)],
        pad=(56, 46), clean="card",
        color=(246, 242, 236), quad=[(992, 1872), (1634, 1860), (1678, 2134), (1004, 2146)], opacity=0.95,
        mode="normal", crop=(560, 820, 1717, 2363)),
    # faience cup on a plinth, no label: white vinyl lettering on the plinth face (Pexels, Nici Gottstein)
    "one-glass": dict(
        photo="faience_cup.jpg", kind="vinyl", size=(1180, 470),
        lines=[("sans-bold", 50, "Your 2 a.m. Brain", 8),
               ("serif-it", 110, "The Second Glass, 2026", 18),
               ("sans-med", 54, "Found at 9 a.m.: their sister. It was her birthday.", 0)],
        band=[("serif-it", 58, "Their story, 10:47 p.m.: two wine glasses."), ("sans", 32, "no caption")],
        color=(240, 236, 228), quad=[(330, 2020), (1510, 2020), (1510, 2490), (330, 2490)], opacity=0.88,
        crop=(0, 287, 1717, 2576)),
    # silver rotary phone on marble: a label card standing in front of it (Pexels, Clement Proust)
    "talk-tomorrow": dict(
        photo="rotary_phone.jpg", kind="card", box=(30, 1420, 760, 1890),
        band=[("serif-it", 58, "\u201cCan we talk tomorrow?\u201d"), ("sans", 32, "sent 11:58 p.m.")],
        lines=[("serif-it", 82, "Can We Talk Tomorrow?, 2026", 16),
               ("sans-bold", 46, "Found at 9 a.m.: they wanted to plan Thanksgiving.", 0)],
        crop=(0, 300, 1500, 2300)),
    # two-slide pair: backlit urn vs. a hallway vase (Pexels, Anna Romanova / didsss)
    "ex-2am": dict(photo="urn_silhouette.jpg", kind="meme", crop=(0, 373, 1652, 2576),
        band=[("serif-it", 64, "The Ex, as imagined at 2 a.m."), ("sans", 34, "after one \u201chaha\u201d under your partner\u2019s post")]),
    "ex-9am": dict(photo="hallway_vase.jpg", kind="meme", crop=(0, 150, 1714, 2435),
        band=[("serif-it", 64, "The Ex, at 9 a.m."), ("sans", 34, "A normal vase. In a hallway. Next to some pens.")]),
    # conservation lab (Pexels, Daniela Freitas): behind-the-scenes post
    "conservation": dict(photo="conservation_lab.jpg", kind="meme", crop=(0, 0, 1932, 2576),
        band=[("serif-it", 58, "Conservators spend six weeks removing the subtext from one \u201ck.\u201d")]),
}

def build(name, photos, out):
    s = SPECS[name]
    img = cv2.imread(os.path.join(photos, s["photo"]))
    kind = s.get("kind", "replace")
    if kind == "meme":
        frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), header="THE MUSEUM OF THINGS THAT NEVER HAPPENED",
               band=s["band"])
        return
    if kind == "card":
        img = standing_card(img, s["box"], s["lines"])
        frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), band=s.get("band")); return
    if kind == "vinyl":
        layer = flat_label(s["size"], s["lines"], s["color"])
        img = warp_onto(img, layer, s["quad"], s["opacity"], blur=0.7, mode="normal")
        frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), band=s.get("band")); return
    if s.get("clean") == "card": img = clean_card(img, s["text_poly"])
    else: img = remove_text(img, s["text_poly"], dark=s["dark"])
    layer = flat_label(s["size"], s["lines"], s["color"], s.get("pad", (0, 0)))
    img = warp_onto(img, layer, s["quad"], s["opacity"], blur=s.get("blur", 0.8), mode=s.get("mode", "multiply"))
    frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), band=s.get("band"))

if __name__ == "__main__":
    photos, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for n in (sys.argv[3:] or SPECS):
        build(n, photos, out); print("ok", n)
