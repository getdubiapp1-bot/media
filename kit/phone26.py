"""Render posts as full iOS 26 dark-mode screenshots (1284x2778), built on Conor's reference shots.

Usage: python3 kit/phone26.py spec.json outdir/
spec: list of posts {"id": ..., "slides": [slide, ...]}; each slide is one of:

  post:  {"id": ..., "post_date": "2026-12-29", "slides": [...]}   (or pass --date YYYY-MM-DD)
  notes  {"type": "notes", "time": "1:37 AM", "day": 0, "focus": true, "title": "...",
          "items": ["...", {"text": "...", "strike": true}], "end": "...",
          "keyboard": false}            # keyboard true = editing view (yellow check, keyboard up)
  thread {"type": "thread", "time": "2:14 AM", "focus": true,
          "contact": "Mikey", "initials": "M", "unread": 214,
          "msgs": [{"time": "11:40 PM", "day": -1}, {"text": "...", "me": true}, {"time": "1:52 AM"}, {"text": "..."}],
          "receipt": "Read 1:58 AM", "silenced": "Mikey", "draft": "do you wish you never left"}

Dates follow the post's own date: a slide's "time" lands on the post date, or the evening before
for times from 2 PM ("day" overrides: -1 = the day before). The Notes date line, the status-bar clock
and thread stamps ("Today", "Yesterday", weekday) are all worked out from it, so a post that moves to
another day must be re-rendered. Battery (Conor, Dec 28): always red, under 20%, draining slide to slide.
Run kit/ios26_build_assets.py once to make kit/ios26/ from the reference screenshots.
"""
import json, os, re, sys, zlib
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, "ios26")
FD = os.path.join(HERE, "fonts")
W, H = 1284, 2778
WHITE, GRAY, PURPLE = (255, 255, 255), (141, 141, 147), (109, 124, 255)
INK = (220, 220, 220)   # Notes text in dark mode (measured on Conor's note, Dec 28)


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, f"Inter-{name}.ttf"), size)


def asset(n):
    return Image.open(os.path.join(A, n)).convert("RGB")


def text_w(f, s):
    b = f.getbbox(s)
    return b[2] - b[0]


def wrap(f, s, maxw):
    out, line = [], ""
    for word in s.split(" "):
        t = (line + " " + word).strip()
        if text_w(f, t) <= maxw or not line:
            line = t
        else:
            out.append(line)
            line = word
    if line:
        out.append(line)
    return out


# ---------- status bar ----------
def clock_from(s, default="2:14"):
    m = re.search(r"(\d{1,2}:\d{2})", s or "")
    return m.group(1) if m else default


def draw_status(im, clock, battery, focus=True, signal="status_signal_wifi.png"):
    d = ImageDraw.Draw(im)
    # time: Inter SemiBold, a touch narrower to match SF digits (measured: 42px tall at x=141)
    f = font("SemiBold", 57)
    tw = text_w(f, clock) + 10
    tmp = Image.new("L", (tw, 90), 0)
    ImageDraw.Draw(tmp).text((0 - f.getbbox(clock)[0], 0), clock, font=f, fill=255)
    bb = tmp.getbbox()
    tmp = tmp.crop(bb)
    tmp = tmp.resize((int(tmp.width * 0.88), 42), Image.LANCZOS)
    im.paste(WHITE, (141, 56), tmp)
    x = 141 + tmp.width
    if focus:
        moon = asset("status_moon.png")
        im.paste(moon, (x + 12, 46))
    im.paste(asset(signal), (915, 40))
    draw_battery(im, battery)


def draw_battery(im, level):
    if level == 19:
        im.paste(asset("status_battery19.png"), (1086, 40))
        return
    from PIL import ImageChops
    x0, y0, x1, y1 = 1093, 53, 1178, 97
    body = Image.new("L", im.size, 0)
    ImageDraw.Draw(body).rounded_rectangle((x0, y0, x1, y1), radius=14, fill=255)
    bar = Image.new("L", im.size, 0)
    fw = max(6, int((x1 - x0) * level / 100))
    ImageDraw.Draw(bar).rectangle((x0, y0, x0 + fw, y1), fill=255)
    filled = ImageChops.multiply(body, bar)
    low = level <= 20
    im.paste((76, 76, 76), (0, 0), body)
    im.paste((255, 56, 60) if low else WHITE, (0, 0), filled)
    ImageDraw.Draw(im).rounded_rectangle((1181, 70, 1187, 82), radius=4, fill=(76, 76, 76))
    f = font("Bold", 41)
    s = str(level)
    num = Image.new("L", im.size, 0)
    b = f.getbbox(s)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    ImageDraw.Draw(num).text((cx - (b[2] - b[0]) // 2 - b[0], cy - (b[1] + b[3]) // 2), s, font=f, fill=255)
    on_fill = ImageChops.multiply(num, filled)
    off_fill = ImageChops.subtract(num, on_fill)
    im.paste(WHITE, (0, 0), off_fill)
    im.paste((255, 255, 255) if low else (0, 0, 0), (0, 0), on_fill)


def battery_for(pid, idx, given=None):
    """Conor (Dec 28): the battery is always red, under 20%. It drains slide to slide."""
    if given is not None and 1 <= given <= 19:
        return given
    if given is not None:
        print(f"note {pid} slide {idx + 1}: battery {given} ignored (always under 20)")
    start = 9 + zlib.crc32(pid.encode()) % 11            # 9..19
    drop = sum(1 + (zlib.crc32(f"{pid}{k}".encode()) % 4) for k in range(idx))
    return max(2, start - drop)


def signal_for(pid):
    return "status_signal_full_wifi.png" if zlib.crc32((pid + "sig").encode()) % 2 else "status_signal_wifi.png"


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def parse_time(t):
    m = re.match(r"\s*(\d{1,2}):(\d{2})\s*([AaPp][Mm])", t)
    h, mi, ap = int(m.group(1)), int(m.group(2)), m.group(3).upper()
    return h, mi, ap


def default_day(t):
    h, mi, ap = parse_time(t)
    # posts go out in the afternoon/evening: anything from 2 PM on was written the evening before
    return -1 if (ap == "PM" and h != 12 and h >= 2) else 0


def slide_day(s, post_date):
    import datetime as dt
    return post_date + dt.timedelta(days=s.get("day", default_day(s["time"])))


def notes_date(day, t):
    return f"{MONTHS[day.month - 1]} {day.day}, {day.year} at {t.strip().upper()}"


def stamp(label_day, shot_day, t):
    import datetime as dt
    n = (shot_day - label_day).days
    t = t.strip().upper()
    if n == 0:
        return f"Today {t}"
    if n == 1:
        return f"Yesterday {t}"
    if 1 < n < 7:
        return f"{label_day.strftime('%A')} {t}"
    return f"{label_day.strftime('%a')}, {MONTHS[label_day.month - 1][:3]} {label_day.day} at {t}"


# ---------- Notes ----------
def notes(s, pid, idx=0, post_date=None):
    edit = s.get("keyboard")
    im = asset("notes_edit_base.png" if edit else "notes_base.png")
    d = ImageDraw.Draw(im)
    if s.get("time"):
        if post_date is None:
            raise SystemExit(f"{pid}: slides use 'time', so the post needs a post_date (or --date)")
        s = dict(s, date=notes_date(slide_day(s, post_date), s["time"]))
    clock = s.get("clock") or clock_from(s.get("date"))
    draw_status(im, clock, battery_for(pid, idx, s.get("battery")), s.get("focus", True), signal_for(pid))
    print(f"  {pid} slide {idx + 1}: {s.get('date')}")
    show_date = (not edit) and s.get("date_line", False)   # Conor, Dec 28: realism, real notes with text show no date line
    if show_date:
        fd = font("Regular", 43)
        ds = s.get("date", "")
        d.text(((W - text_w(fd, ds)) // 2 - fd.getbbox(ds)[0], 314 - fd.getbbox("D")[1]), ds, font=fd, fill=GRAY)
    x0, maxw = 86, W - 86 - 80
    ft, fb = font("Bold", 80), font("Regular", 48)
    bottom = 1600 if edit else 2330
    cap_t, cap_b = ft.getbbox("A")[1], fb.getbbox("A")[1]
    y = (430 if show_date else 347)            # cap top of the title
    if s.get("title"):
        for ln in wrap(ft, s["title"], maxw):
            d.text((x0, y - cap_t), ln, font=ft, fill=INK)
            y += 97
        y += 24
    else:
        y += 0
    bx, tx = x0 + 6, x0 + 52
    for it in s.get("items", []):
        t, strike = (it, False) if isinstance(it, str) else (it["text"], it.get("strike", False))
        lines = wrap(fb, t, W - tx - 80)
        d.text((bx, y - cap_b), "•", font=fb, fill=INK)
        for ln in lines:
            d.text((tx, y - cap_b), ln, font=fb, fill=INK)
            if strike:
                ly = y + 20
                d.line((tx, ly, tx + text_w(fb, ln) + 4, ly), fill=INK, width=3)
            y += 66
        y += 12
    if s.get("end"):
        y += 78
        for ln in wrap(fb, s["end"], maxw):
            d.text((x0, y - cap_b), ln, font=fb, fill=INK)
            y += 66
    if edit:  # caret after the last text
        d.rectangle((x0, y - 12, x0 + 5, y + 50), fill=(219, 176, 60))
    if y > bottom:
        print(f"WARNING {pid}: notes text runs to y={y}, past {bottom}")
    return im


# ---------- Messages ----------
def bubble(w, h, me, tail):
    sp = asset("bubble_sent.png" if me else "bubble_recv.png")
    sw, sh = sp.size
    top = 64
    if tail:
        top_s, bot_s = sp.crop((0, 0, sw, top)), sp.crop((0, top, sw, sh))
    else:
        top_s = sp.crop((0, 0, sw, top))
        bot_s = top_s.transpose(Image.FLIP_TOP_BOTTOM)
    col = sp.crop((0, top, sw, top + 1))
    mid_h = max(0, h - top_s.height - bot_s.height)
    v = Image.new("RGB", (sw, top_s.height + mid_h + bot_s.height))
    v.paste(top_s, (0, 0))
    if mid_h:
        v.paste(col.resize((sw, mid_h)), (0, top_s.height))
    v.paste(bot_s, (0, top_s.height + mid_h))
    lw, rw = (66, 75) if me else (70, 62)
    left, right = v.crop((0, 0, lw, v.height)), v.crop((sw - rw, 0, sw, v.height))
    midc = v.crop((lw, 0, lw + 1, v.height))
    mw = max(0, w - lw - rw)
    out = Image.new("RGB", (lw + mw + rw, v.height))
    out.paste(left, (0, 0))
    if mw:
        out.paste(midc.resize((mw, v.height)), (lw, 0))
    out.paste(right, (lw + mw, 0))
    return out


def thread(s, pid, idx=0, post_date=None):
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    fb, fts, ftr = font("Regular", 48), font("SemiBold", 34), font("Regular", 34)
    msgs = s.get("msgs", [])
    if s.get("time"):
        if post_date is None:
            raise SystemExit(f"{pid}: slides use 'time', so the post needs a post_date (or --date)")
        shot = slide_day(s, post_date)
        fixed = []
        for m in msgs:
            if "time" in m and re.match(r"^\s*\d{1,2}:\d{2}\s*[AaPp][Mm]\s*$", m["time"]):
                lday = shot + __import__("datetime").timedelta(days=m.get("day", 0))
                m = dict(m, time=stamp(lday, shot, m["time"]))
            fixed.append(m)
        msgs = fixed
        s = dict(s, clock=s.get("clock") or clock_from(s["time"]))
        print(f"  {pid} slide {idx + 1}: screenshot {shot} {s['time']}; " + ", ".join(m["time"] for m in msgs if "time" in m))
    # lay out from the bottom up, like a thread scrolled to the latest message
    blocks = []
    for i, m in enumerate(msgs):
        if "time" in m:
            blocks.append(("time", m["time"], None))
            continue
        me = bool(m.get("me"))
        nxt = next((n for n in msgs[i + 1:]), None)
        tail = not (nxt and "time" not in nxt and bool(nxt.get("me")) == me)
        lines = wrap(fb, m["text"], 800)
        tw = max(text_w(fb, ln) for ln in lines)
        bw, bh = tw + 90 + 8, 121 + 62 * (len(lines) - 1)
        blocks.append(("msg", (me, tail, lines, bw, bh), m))
    panel = asset("msg_panel_draft.png" if s.get("draft") else "msg_panel_empty.png")
    y = 1630 - (62 if s.get("silenced") else 30)
    if s.get("silenced"):
        txt = f"{s['silenced']} has notifications silenced"
        fs = font("Regular", 33)
        moon = asset("msg_silenced_moon.png")
        tot = moon.width + 8 + text_w(fs, txt)
        sx = (W - tot) // 2
        im.paste(moon, (sx, 1560))
        d.text((sx + moon.width + 8, 1567 - fs.getbbox("C")[1]), txt, font=fs, fill=PURPLE)
        y = 1540
    if s.get("receipt"):
        rec = s["receipt"]
        word, rest = (rec.split(" ", 1) + [""])[:2]
        w1, w2 = text_w(fts, word + " "), text_w(ftr, rest)
        rx = 1198 - w1 - w2
        d.text((rx, y - 40 - fts.getbbox("R")[1] + 15), word, font=fts, fill=GRAY)
        d.text((rx + w1, y - 40 - ftr.getbbox("R")[1] + 15), rest, font=ftr, fill=GRAY)
        y -= 50
    prev_me = None
    for kind, val, m in reversed(blocks):
        if kind == "time":
            y -= 30
            word, rest = (val.split(" ", 1) + [""])[:2]
            w1, w2 = text_w(fts, word + " "), text_w(ftr, rest)
            tx = (W - w1 - w2) // 2
            d.text((tx, y - 40), word, font=fts, fill=GRAY)
            d.text((tx + w1, y - 40), rest, font=ftr, fill=GRAY)
            y -= 70
            prev_me = None
            continue
        me, tail, lines, bw, bh = val
        b = bubble(bw, bh, me, tail)
        if prev_me is not None:
            y -= 10 if prev_me == me else 31
        y -= bh + 4
        bx = 1227 - b.width if me else 56
        im.paste(b, (bx, y - 4))
        tx = bx + 4 + 45
        ty = y + (121 - 58) // 2 - 4
        for ln in lines:
            d.text((tx, ty), ln, font=fb, fill=WHITE)
            ty += 62
        prev_me = me
    # scroll-edge fade under the glass header
    fade = Image.new("L", (W, 470), 0)
    fd = ImageDraw.Draw(fade)
    for yy in range(470):
        fd.line((0, yy, W, yy), fill=int(255 * max(0.0, min(1.0, (430 - yy) / 260)) ** 0.8))
    im.paste((0, 0, 0), (0, 0), fade.resize((W, 470)).crop((0, 0, W, 470)))
    # header: back button, avatar, name, video
    unread = s.get("unread")
    if unread:
        im.paste(asset("msg_backpill.png"), (58, 135))
        fc = font("Medium", 38)
        u = str(unread)
        cw = max(118, text_w(fc, u) + 44)
        d.rounded_rectangle((163, 179, 163 + cw, 235), radius=28, fill=(243, 243, 243))
        d.text((163 + (cw - text_w(fc, u)) // 2 - fc.getbbox(u)[0], 207 - (fc.getbbox(u)[1] + fc.getbbox(u)[3]) // 2), u, font=fc, fill=(0, 0, 0))
    else:
        im.paste(asset("notes_base.png").crop((50, 125, 186, 260)), (50, 125))
    im.paste(asset("msg_video.png"), (1086, 135))
    av = Image.new("RGB", (180, 180))
    ad = ImageDraw.Draw(av)
    for yy in range(180):
        t = yy / 179
        ad.line((0, yy, 180, yy), fill=tuple(int(a + (b - a) * t) for a, b in zip((158, 162, 172), (118, 122, 132))))
    mask = Image.new("L", (180, 180), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 179, 179), fill=255)
    fi = font("SemiBold", 82)
    ini = s.get("initials") or (s.get("contact", "?")[:1].upper())
    ad.text((90 - text_w(fi, ini) // 2 - fi.getbbox(ini)[0], 90 - (fi.getbbox(ini)[1] + fi.getbbox(ini)[3]) // 2), ini, font=fi, fill=WHITE)
    im.paste(av, (552, 141), mask)
    fn = font("SemiBold", 48)
    name = s.get("contact", "")
    chev = asset("msg_chevron.png")
    pl = asset("msg_namepill_l.png").crop((0, 0, 40, 108))
    pr = pl.transpose(Image.FLIP_LEFT_RIGHT)
    pm = asset("msg_namepill_mid.png")
    inner = text_w(fn, name) + 12 + chev.width
    pw = inner + 72
    px = (W - pw) // 2
    im.paste(pl, (px, 300))
    im.paste(pm.resize((pw - 80, 108)), (px + 40, 300))
    im.paste(pr, (px + pw - 40, 300))
    d.text((px + 41 - fn.getbbox(name)[0], 336 - fn.getbbox(name)[1]), name, font=fn, fill=WHITE)
    im.paste(chev, (px + 41 + text_w(fn, name) + 10, 330))
    im.paste(panel, (0, 1630))
    if s.get("draft"):
        ft = font("Regular", 48)
        dr = s["draft"]
        line = dr if text_w(ft, dr) < 790 else dr[: max(1, int(len(dr) * 790 / text_w(ft, dr)))]
        d.text((268 - ft.getbbox(line)[0], 1700 - ft.getbbox("H")[1] + 4), line, font=ft, fill=WHITE)
        cx = 268 + text_w(ft, line) + 6
        d.rectangle((cx, 1688, cx + 5, 1750), fill=(31, 140, 255))
        snd = Image.open(os.path.join(A, "msg_send.png"))
        im.paste(snd, (1085, 1665), snd)
    draw_status(im, s.get("clock") or clock_from(next((m["time"] for m in reversed(msgs) if "time" in m), ""), "2:14"),
                battery_for(pid, idx, s.get("battery")), s.get("focus", True), signal_for(pid))
    return im


def render(spec_path, outdir, date=None):
    import datetime as dt
    posts = json.load(open(spec_path))
    for p in posts:
        pd = p.get("post_date") or date
        pd = dt.date.fromisoformat(pd) if pd else None
        od = os.path.join(outdir, p["id"])
        os.makedirs(od, exist_ok=True)
        for i, s in enumerate(p["slides"]):
            if s.get("date") and pd and not s.get("time"):
                print(f"WARNING {p['id']} slide {i + 1}: fixed date '{s['date']}'; use 'time' so it follows the post date")
            im = {"notes": notes, "thread": thread}[s["type"]](s, p["id"], i, pd)
            im.save(os.path.join(od, f"{i + 1:02d}.jpg"), quality=92)
    print("ok", len(posts))


if __name__ == "__main__":
    a = sys.argv[1:]
    date = a[a.index("--date") + 1] if "--date" in a else None
    render(a[0], a[1], date)
