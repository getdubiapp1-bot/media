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
    if kind in ("garamond", "garamond-it", "garamond-med"):
        f = ImageFont.truetype(FK + ("EBGaramond-Italic.ttf" if kind == "garamond-it" else "EBGaramond.ttf"), size)
        if kind == "garamond-med": f.set_variation_by_name("Medium")
        return f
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

def card_quad(img, quad, lines, ink=(28, 24, 20), paper=(240, 232, 216), grade=(1.0, 0.93, 0.82),
              ss=2, pad=(44, 38), shadow=(80, -26)):
    """Standing label card mapped onto quad (TL, TR, BR, BL) so it shares the scene's angle."""
    (tlx, tly), (trx, try_), (brx, bry), (blx, bly) = quad
    w = int(max(trx - tlx, brx - blx)) * ss; h = int(max(bly - tly, bry - try_)) * ss
    card = Image.new("RGBA", (w, h), paper + (255,))
    shade = Image.linear_gradient("L").rotate(-70).resize((w, h)).point(lambda v: 255 - v // 3)
    card = Image.composite(card, Image.new("RGBA", (w, h), tuple(int(c * 0.8) for c in paper) + (255,)), shade)
    d = ImageDraw.Draw(card); y = pad[1] * ss
    for kind, px, txt, gap in lines:
        f = font(kind, px * ss)
        for ln in R.wrap(d, txt, f, w - 2 * pad[0] * ss):
            d.text((pad[0] * ss, y), ln, font=f, fill=ink); y += int(px * ss * 1.18)
        y += gap * ss
    r, g, b, a = card.split()
    card = Image.merge("RGBA", (r.point(lambda v: v * grade[0]), g.point(lambda v: v * grade[1]), b.point(lambda v: v * grade[2]), a))
    base = to_pil(img).convert("RGBA")
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.polygon([(blx, bly), (brx, bry), (brx + shadow[0], bry + shadow[1]), (blx + shadow[0] + 20, bly + shadow[1] - 6)], fill=(0, 0, 0, 160))
    sd.line([(blx, bly + 3), (brx, bry + 3)], fill=(0, 0, 0, 200), width=10)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(quad))
    warped = Image.fromarray(cv2.warpPerspective(np.array(card), M, base.size, flags=cv2.INTER_AREA))
    base.alpha_composite(warped.filter(ImageFilter.GaussianBlur(0.6)))
    return cv2.cvtColor(np.array(base.convert("RGB")), cv2.COLOR_RGB2BGR)

def text_on_plane(img, plane, flat, lines, anchor_src, ink=(34, 30, 27), opacity=0.9, blur=1.1):
    """Print text onto a flat surface seen in perspective. plane = the surface's 4 corners in the photo
    (TL, TR, BR, BL); flat = (w, h) of that surface in its own units. Lines are centered on anchor_src,
    a point in the photo, so the block sits centered where we want it and inherits the true perspective."""
    fw, fh = flat
    H = cv2.getPerspectiveTransform(np.float32([(0, 0), (fw, 0), (fw, fh), (0, fh)]), np.float32(plane))
    u, v = cv2.perspectiveTransform(np.float32([[anchor_src]]), np.linalg.inv(H))[0][0]
    ss = 2
    layer = Image.new("RGBA", (fw * ss, fh * ss), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    rows = [(font(k, px * ss), t, gap * ss) for k, px, t, gap in lines]
    total = sum(int(f.size * 1.15) + g for f, t, g in rows)
    y = v * ss - total / 2
    for f, t, g in rows:
        d.text((u * ss, y), t, font=f, fill=ink + (255,), anchor="ma"); y += int(f.size * 1.15) + g
    S = np.diag([1 / ss, 1 / ss, 1]).astype(np.float64)
    h, w = img.shape[:2]
    rgba = cv2.warpPerspective(np.array(layer), H @ S, (w, h), flags=cv2.INTER_AREA)
    rgba = cv2.GaussianBlur(rgba, (0, 0), blur)
    a = rgba[..., 3:4].astype(float) / 255 * opacity
    col = rgba[..., :3][..., ::-1].astype(float)
    base = img.astype(float)
    return (base * (1 - a) + (base * col / 255) * a).clip(0, 255).astype(np.uint8)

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
        photo="papyrus.jpg", kind="plane",
        text_poly=[(0, 1975), (1940, 2150), (1940, 2576), (905, 2576), (0, 2382)], dark=True,
        band=[("serif-it", 58, "\u201cI\u2019m not mad, I just think\u2026\u201d"), ("sans", 32, "412 words, drafted 2:14 a.m.")],
        plane=[(0, 1792), (1940, 2067), (1940, 2858), (0, 2317)], flat=(1940, 660), anchor=(980, 2265),
        lines=[("garamond-it", 104, "The 2 a.m. Paragraph", 8),
               ("garamond", 80, "Never sent. Shredded at 9 a.m.", 0)],
        crop=(266, 700, 1673, 2576)),
    # Troy two-handled cup in a dark case, small dark label card (Pexels, Lokman Sevim)
    "two-theories": dict(
        photo="troy_cup.jpg", kind="card",
        band=[("serif-it", 58, "\u201cGoodnight\u201d at 11:40. Still online at 1:12."), ("sans", 32, "two theories, one cup")],
        quad=[(905, 1790), (1712, 1776), (1712, 2205), (918, 2222)],
        card=dict(paper=(112, 88, 82), ink=(242, 238, 232), grade=(1.0, 1.0, 1.0)),
        lines=[("sans-bold", 58, "Two-Handled Cup", 14),
               ("sans-med", 48, "Left handle: asleep.", 2),
               ("sans-med", 48, "Right handle: someone else.", 14),
               ("sans-bold", 48, "9 a.m.: left handle.", 0)],
        crop=(520, 760, 1717, 2356)),
    # faience cup on a plinth, no label: white vinyl lettering on the plinth face (Pexels, Nici Gottstein)
    "one-glass": dict(
        photo="faience_cup.jpg", kind="vinyl", size=(1180, 470),
        lines=[("sans-med", 50, "Your 2 a.m. Brain", 10),
               ("garamond-it", 122, "The Second Glass, 2026", 18),
               ("sans-med", 58, "Found at 9 a.m.: their sister. It was her birthday.", 0)],
        band=[("serif-it", 58, "Their story, 10:47 p.m.: two wine glasses."), ("sans", 32, "no caption")],
        color=(240, 236, 228), quad=[(330, 2020), (1510, 2020), (1510, 2490), (330, 2490)], opacity=0.88,
        crop=(150, 683, 1570, 2576)),
    # silver rotary phone on marble: a label card standing in front of it (Pexels, Clement Proust)
    "talk-tomorrow": dict(
        photo="rotary_phone.jpg", kind="card", quad=[(50, 1545), (735, 1468), (735, 1858), (50, 1962)],
        band=[("serif-it", 58, "\u201cCan we talk tomorrow?\u201d"), ("sans", 32, "sent 11:58 p.m.")],
        lines=[("garamond-it", 76, "Can We Talk Tomorrow?, 2026", 16),
               ("garamond-med", 50, "Found at 9 a.m.: they wanted to plan Thanksgiving.", 0)],
        crop=(0, 380, 1350, 2180)),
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
        img = card_quad(img, s["quad"], s["lines"], **s.get("card", {}))
        frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), band=s.get("band")); return
    if kind == "vinyl":
        layer = flat_label(s["size"], s["lines"], s["color"])
        img = warp_onto(img, layer, s["quad"], s["opacity"], blur=0.7, mode="normal")
        frames(img, s["crop"], os.path.join(out, f"museum_photo_{name}"), band=s.get("band")); return
    if kind == "plane":
        img = remove_text(img, s["text_poly"], dark=True, thresh=18, dil=13)
        img = remove_text(img, s["text_poly"], dark=True, thresh=14, dil=9)
        img = text_on_plane(img, s["plane"], s["flat"], s["lines"], s["anchor"])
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
