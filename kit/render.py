"""Dubi slide renderer (1080x1350 JPEGs). Types: card (one voice per slide, black), sketch (2 a.m. brain vs. dubi dialogue,
one new line per slide), statement, notes, chat. Usage: python3 render.py posts.json outdir -> outdir/<id>/01.jpg ..."""
import json, os, sys, textwrap
HERE = os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
F = os.path.join(HERE, "fonts") + "/"
def font(w, s): return ImageFont.truetype(F + f"Inter-{w}.ttf", s)

BG = (0, 0, 0); WHITE = (245, 245, 245); GREY = (142, 142, 147); SURF = (28, 28, 30); SURF2 = (44, 44, 46)
BLUE = (10, 132, 255)

def wrap(d, text, f, maxw):
    words, lines, cur = [w for w in text.split(" ") if w], [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def block(d, x, y, text, f, fill, maxw, lh=1.25, align="left"):
    for para in text.split("\n"):
        for ln in (wrap(d, para, f, maxw) or [""]):
            if align == "center":
                d.text((W / 2, y), ln, font=f, fill=fill, anchor="ma")
            else:
                d.text((x, y), ln, font=f, fill=fill)
            y += int(f.size * lh)
    return y

def text_height(d, text, f, maxw, lh=1.25):
    n = sum(len(wrap(d, p, f, maxw) or [""]) for p in text.split("\n"))
    return n * int(f.size * lh)

# ---- Verdict / statement slide ----
def statement(s):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if s.get("label"):
        d.text((W / 2, 110), s["label"].upper(), font=font("SemiBold", 34), fill=GREY, anchor="ma")
    f = font("SemiBold", s.get("size", 72))
    h = text_height(d, s["text"], f, 880)
    y = (H - h) // 2
    block(d, 100, y, s["text"], f, WHITE, 880, align="center")
    if s.get("foot"):
        block(d, 100, H - 170, s["foot"], font("Regular", 34), GREY, 880, align="center")
    return im

# ---- Notes list ----
def notes(s):
    im = Image.new("RGB", (W, H), SURF); d = ImageDraw.Draw(im)
    d.text((70, 70), "< Notes", font=font("Regular", 38), fill=(255, 214, 10))
    d.text((W / 2, 150), s.get("date", "Today 2:14 AM"), font=font("Regular", 30), fill=GREY, anchor="ma")
    y = 230
    y = block(d, 70, y, s["title"], font("Bold", 62), WHITE, 940, 1.15) + 30
    fi = font("Regular", 44)
    for it in s["items"]:
        # an item may be {"text": ..., "strike": true} (E2 edited note: struck-through grey line)
        strike = isinstance(it, dict) and it.get("strike")
        txt = it["text"] if isinstance(it, dict) else it
        col = GREY if strike else WHITE
        lines = wrap(d, txt, fi, 860)
        d.ellipse((78, y + 18, 92, y + 32), fill=col)
        for ln in lines:
            d.text((120, y), ln, font=fi, fill=col)
            if strike:
                lw = d.textlength(ln, font=fi)
                d.line((120, y + 28, 120 + lw, y + 28), fill=col, width=3)
            y += 58
        y += 22
    if s.get("end"):
        y += 20; block(d, 70, y, s["end"], font("SemiBold", 46), WHITE, 940)
    return im

EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
def contact_name(im, d, name):
    """Contact name under the avatar; a trailing emoji ("jake 🏈") is drawn with Noto Color Emoji when available."""
    parts = name.rsplit(" ", 1)
    emo = parts[1] if len(parts) == 2 and not parts[1].isascii() else None
    f = font("Regular", 32)
    if not emo or not os.path.exists(EMOJI_FONT):
        txt = parts[0] if emo else name
        d.text((W / 2, 170), txt, font=f, fill=WHITE, anchor="mm"); return
    txt = parts[0]; es = 34
    tw = d.textlength(txt + " ", font=f); total = tw + es
    x0 = W / 2 - total / 2
    d.text((x0, 170), txt, font=f, fill=WHITE, anchor="lm")
    ef = ImageFont.truetype(EMOJI_FONT, 109)
    tile = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((0, 0), emo, font=ef, embedded_color=True)
    tile = tile.crop(tile.getbbox() or (0, 0, 136, 128)).resize((es, es), Image.LANCZOS)
    im.paste(tile, (int(x0 + tw), 170 - es // 2), tile)

# ---- Chat thread ----
def bubble(d, text, y, mine, f):
    lines = wrap(d, text, f, 640)
    tw = max(d.textlength(l, font=f) for l in lines); th = len(lines) * 56
    bw, bh = tw + 56, th + 34
    x = W - 50 - bw if mine else 50
    d.rounded_rectangle((x, y, x + bw, y + bh), radius=40, fill=BLUE if mine else SURF2)
    ty = y + 17
    for l in lines:
        d.text((x + 28, ty), l, font=f, fill=WHITE); ty += 56
    return y + bh + 18

def chat(s):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=(18, 18, 18))
    d.ellipse((W / 2 - 50, 40, W / 2 + 50, 140), fill=SURF2)
    d.text((W / 2, 90), s["contact"][0].upper(), font=font("SemiBold", 48), fill=WHITE, anchor="mm")
    contact_name(im, d, s["contact"])
    f = font("Regular", 42); y = 260
    for m in s.get("msgs", []):
        if "time" in m:
            d.text((W / 2, y), m["time"], font=font("Regular", 28), fill=GREY, anchor="ma"); y += 56; continue
        y = bubble(d, m["text"], y, m["me"], f)
        if m.get("read"):
            d.text((W - 60, y - 6), m["read"], font=font("Regular", 26), fill=GREY, anchor="ra"); y += 36
    if s.get("caption"):
        cf = font("SemiBold", 52)
        ch = text_height(d, s["caption"], cf, 900, 1.2) + 50
        cy = s.get("caption_y", 760 if not s.get("draft") else 520)
        d.rounded_rectangle((70, cy, W - 70, cy + ch), radius=20, fill=(255, 255, 255))
        block(d, 90, cy + 25, s["caption"], cf, (0, 0, 0), 900, 1.2, align="center")
    if s.get("draft") is not None:
        bx = (40, H - 190, W - 40, H - 90)
        d.rounded_rectangle(bx, radius=50, outline=SURF2, width=3)
        txt = s["draft"] or "iMessage"
        col = WHITE if s["draft"] else GREY
        d.text((80, H - 160), txt, font=f, fill=col)
        if s["draft"]:
            cx = 80 + d.textlength(txt, font=f) + 6
            d.rectangle((cx, H - 162, cx + 4, H - 112), fill=BLUE)
    return im

R = {"statement": statement, "notes": notes, "chat": chat}
# ---- 2 a.m. brain vs. dubi sketch ----
SERIF = os.path.join(HERE, "fonts", "InstrumentSerif-normal.ttf")
RED = (255, 69, 58); DIM = (110, 110, 115)

def wordmark(d, cx, y, size, fill):
    f = ImageFont.truetype(SERIF, size)
    txt = "dub\u0131"
    w = d.textlength(txt, font=f); x = cx - w / 2
    d.text((x, y), txt, font=f, fill=fill)
    bx = d.textbbox((x + d.textlength("dub", font=f), y), "\u0131", font=f)
    ix = (bx[0] + bx[2]) / 2; r = size * 0.085
    cy = bx[1] - r * 3.4
    d.ellipse((ix - r, cy - r, ix + r, cy + r), outline=fill, width=max(2, int(size * 0.04)))

def sketch(s):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((W / 2, 100), s.get("time", "2:14 a.m."), font=font("Medium", 36), fill=GREY, anchor="ma")
    lab = font("SemiBold", 28)
    fb = font("Medium", 54); fd = ImageFont.truetype(SERIF, 70)
    lines = s["lines"][: s["show"]]
    def h(l):
        f = fd if l["who"] == "dubi" else fb
        return 48 + text_height(d, l["text"], f, 900, 1.2) + 44
    y0, ymax = 210, H - 150
    if s["show"] == 1:
        l = lines[0]; big = ImageFont.truetype(SERIF, 96) if l["who"] == "dubi" else font("SemiBold", 76)
        th = 48 + text_height(d, l["text"], big, 900, 1.15)
        y = (H - th) // 2 - 40
        d.text((90, y), "2 A.M. BRAIN" if l["who"] != "dubi" else "DUBI", font=lab, fill=GREY)
        block(d, 90, y + 48, l["text"], big, WHITE, 900, 1.15)
        wordmark(d, W / 2, H - 120, 46, GREY)
        return im
    while sum(h(l) for l in lines) > ymax - y0 and len(lines) > 1:
        lines = lines[1:]
    y = y0
    for i, l in enumerate(lines):
        cur = i == len(lines) - 1
        if l["who"] == "dubi":
            d.text((90, y), "DUBI", font=lab, fill=GREY if cur else DIM)
            lw = d.textlength("DUBI", font=lab)
            cx, cy, r = 90 + lw + 22, y + 17, 9
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREY if cur else DIM, width=3)
            f = fd
        else:
            d.text((90, y), "2 A.M. BRAIN", font=lab, fill=GREY if cur else DIM)
            f = fb
        y += 48
        col = (RED if l.get("red") else WHITE) if cur else DIM
        y = block(d, 90, y, l["text"], f, col, 900, 1.2) + 44
    wordmark(d, W / 2, H - 120, 46, GREY)
    return im

R["sketch"] = sketch


# ---- Dubi card: one voice per slide ----
def card(s):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    if s.get("label"):
        d.text((W / 2, 110), s["label"].upper(), font=font("SemiBold", 32), fill=GREY, anchor="ma")
    if s.get("voice", "dubi") == "dubi":
        f = ImageFont.truetype(SERIF, s.get("size", 96)); lh = 1.12
    else:
        f = font("SemiBold", s.get("size", 74)); lh = 1.18
    sf = font("Regular", 40)
    th = text_height(d, s["text"], f, 900, lh)
    sh = (30 + text_height(d, s["sub"], sf, 900, 1.3)) if s.get("sub") else 0
    y = (H - th - sh) // 2 - 30
    y = block(d, 90, y, s["text"], f, RED if s.get("red") else WHITE, 900, lh)
    if s.get("sub"):
        block(d, 90, y + 30, s["sub"], sf, GREY, 900, 1.3)
    if s.get("foot"):
        d.text((W / 2, H - 200), s["foot"], font=font("Regular", 30), fill=GREY, anchor="ma")
    wordmark(d, W / 2, H - 120, 46, GREY)
    return im

R["card"] = card

if __name__ == "__main__":
    posts = json.load(open(sys.argv[1])); out = sys.argv[2]
    for p in posts:
        pdir = os.path.join(out, p["id"]); os.makedirs(pdir, exist_ok=True)
        for i, s in enumerate(p["slides"], 1):
            R[s["type"]](s).save(os.path.join(pdir, f"{i:02d}.jpg"), quality=92)
    print("ok", len(posts))
