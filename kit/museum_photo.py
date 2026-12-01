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

def frames(img, crop, outbase, header="THE MUSEUM OF THINGS THAT NEVER HAPPENED"):
    """3:4 photo (1080x1440) plus a 9:16 letterboxed version with a header and wordmark."""
    x0, y0, x1, y1 = crop
    p = to_pil(img).crop(crop).resize((1080, 1440), Image.LANCZOS)
    n = Image.effect_noise(p.size, 30).convert("L")
    p = Image.blend(p, Image.merge("RGB", (n, n, n)), 0.03)
    p.save(outbase + "_3x4.jpg", quality=92)
    c = Image.new("RGB", (1080, 1920), (0, 0, 0)); c.paste(p, (0, 240))
    d = ImageDraw.Draw(c); f = font("sans-med", 30)
    words = header.split(" ")
    l1, l2 = " ".join(words[:3]), " ".join(words[3:])
    for i, ln in enumerate((l1, l2)):
        tw = sum(d.textlength(ch, font=f) + 7 for ch in ln) - 7
        x = (1080 - tw) / 2
        for ch in ln:
            d.text((x, 92 + i * 46), ch, font=f, fill=(236, 232, 222)); x += d.textlength(ch, font=f) + 7
    R.wordmark(d, 540, 1730, 54, (236, 232, 222))
    c.save(outbase + "_9x16.jpg", quality=92)

SPECS = {
    # papyrus under glass, big printed label strip in perspective (Pexels, Alexey K.)
    "paragraph": dict(
        photo="papyrus.jpg",
        text_poly=[(0, 1975), (1940, 2150), (1940, 2576), (905, 2576), (0, 2382)], dark=True,
        size=(1500, 330),
        lines=[("serif-it", 96, "The 2 a.m. Paragraph", 6),
               ("serif", 70, "Ink on regret. Drafted 2:14 a.m., never sent.", 4),
               ("serif", 70, "On view until 9 a.m., then shredded.", 0)],
        color=(30, 26, 24), quad=[(300, 1985), (1700, 2190), (1700, 2520), (300, 2282)], opacity=0.9,
        crop=(4, 0, 1936, 2576)),
    # Troy two-handled cup in a dark case, small dark label card (Pexels, Lokman Sevim)
    "two-theories": dict(
        photo="troy_cup.jpg",
        text_poly=[(990, 1870), (1635, 1858), (1680, 2135), (1003, 2148)], dark=False,
        size=(1290, 560),
        lines=[("sans-bold", 80, "Two-Handled Cup", 4),
               ("sans", 54, "Your 2 a.m. Brain, 1:12 a.m.", 30),
               ("sans", 54, "One handle for “they’re asleep,” one for “they’re with someone.”", 30),
               ("sans", 54, "Both dropped at 9 a.m.", 0)],
        pad=(56, 46), clean="card",
        color=(236, 230, 222), quad=[(992, 1872), (1634, 1860), (1678, 2134), (1004, 2146)], opacity=0.95,
        mode="normal", crop=(450, 700, 1717, 2389)),
}

def build(name, photos, out):
    s = SPECS[name]
    img = cv2.imread(os.path.join(photos, s["photo"]))
    if s.get("clean") == "card": img = clean_card(img, s["text_poly"])
    else: img = remove_text(img, s["text_poly"], dark=s["dark"])
    layer = flat_label(s["size"], s["lines"], s["color"], s.get("pad", (0, 0)))
    img = warp_onto(img, layer, s["quad"], s["opacity"], blur=s.get("blur", 0.8), mode=s.get("mode", "multiply"))
    frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"))

if __name__ == "__main__":
    photos, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    for n in (sys.argv[3:] or SPECS):
        build(n, photos, out); print("ok", n)
