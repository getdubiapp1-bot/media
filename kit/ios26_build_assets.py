"""Build clean iOS 26 dark-mode assets from Conor's reference screenshots (Dec 28).

Usage: python3 kit/ios26_build_assets.py /path/to/refs   (refs: note.png, note_text.png, note_edit.png, thread.png, compose.png, 1284x2778)
Writes kit/ios26/*.png. The raw screenshots hold personal details and are never committed;
everything written here has names, initials, message text and ghosts painted out.
"""
import os, sys
import numpy as np
from PIL import Image

REF = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ios26")
os.makedirs(OUT, exist_ok=True)


def load(n):
    return Image.open(os.path.join(REF, n)).convert("RGB")


def save(im, n):
    im.save(os.path.join(OUT, n))


def black(im, box):
    im.paste((0, 0, 0), box)


note = load("note.png")
edit = load("note_edit.png")
thread = load("thread.png")
compose = load("compose.png")

# --- status bar sprites (signal + wifi, moon) ---
save(note.crop((915, 40, 1080, 110)), "status_signal_wifi.png")
save(note.crop((255, 46, 310, 106)), "status_moon.png")
save(note.crop((1086, 40, 1195, 110)), "status_battery19.png")

# --- Notes, reading view: top bar + bottom toolbar, no time, no date, no battery ---
# from the note with text (note_text.png, Dec 28): its share and compose icons are lit, unlike an empty note's
nb = load("note_text.png").copy()
black(nb, (0, 285, 1284, 2340))     # the note's own text
black(nb, (100, 30, 330, 120))      # time + moon
black(nb, (1086, 40, 1200, 112))    # battery (drawn per post)
black(nb, (915, 40, 1080, 110))     # signal/wifi pasted back per post
save(nb, "notes_base.png")
save(load("note_text.png").crop((915, 40, 1080, 110)), "status_signal_full_wifi.png")

# --- Notes, editing view: yellow check, formatting bar, keyboard ---
eb = edit.copy()
black(eb, (100, 30, 330, 120))
black(eb, (1086, 40, 1200, 112))
black(eb, (915, 40, 1080, 110))
black(eb, (60, 300, 120, 460))      # caret
save(eb, "notes_edit_base.png")

# --- Messages: bottom panels ---
save(thread.crop((0, 1630, 1284, 2778)), "msg_panel_empty.png")       # "iMessage" placeholder, caps keyboard
# draft panel: the thread's own input row (black page), placeholder, caret and mic painted out,
# with the compose screen's lowercase keyboard rows color-matched to the thread keyboard
pa = np.array(thread.crop((0, 1630, 1284, 2778))).astype(float)
pa[1668 - 1630:1766 - 1630, 238:1218] = (24, 24, 24)
kb = np.array(compose).astype(float)[1840:2778]
lo = kb <= 64
kb = np.where(lo, 22 + (kb - 27) * (38 / 37), 60 + (kb - 64) * (195 / 191))
pa[1840 - 1630:] = np.clip(kb, 0, 255)
save(Image.fromarray(pa.astype("uint8")), "msg_panel_draft.png")
# blue send button (RGBA), from the compose screen's gray one
sb = np.array(compose.crop((1085, 1665, 1212, 1766))).astype(float)
Ls = sb.mean(axis=2)
alpha = np.clip((Ls - 30) / (49 - 30), 0, 1)
white = np.clip((Ls - 70) / (104 - 70), 0, 1)[..., None]
rgb = (1 - white) * np.array([46, 153, 255]) + white * 255
out = np.dstack([rgb, alpha * 255]).astype("uint8")
Image.fromarray(out, "RGBA").save(os.path.join(OUT, "msg_send.png"))

# --- Messages: header pieces (cropped where they sit over plain black) ---
save(thread.crop((1086, 135, 1230, 280)), "msg_video.png")
t = np.array(thread).astype(int)
# back pill: crop, then paint the count capsule back to pill fill so it can be redrawn
bp = thread.crop((58, 135, 336, 280)).copy()
ba = np.array(bp).astype(int)
ba[179 - 135 - 2:235 - 135 + 3, 160 - 58:286 - 58] = (24, 24, 24)
bp = Image.fromarray(ba.astype("uint8"))
save(bp, "msg_backpill.png")
# name pill caps (for a stretchable pill) and its chevron
save(thread.crop((510, 300, 560, 408)), "msg_namepill_l.png")
save(thread.crop((545, 300, 546, 408)), "msg_namepill_mid.png")
save(thread.crop((726, 300, 774, 408)), "msg_namepill_r.png")
save(thread.crop((712, 330, 742, 380)), "msg_chevron.png")
# moon used in "X has notifications silenced"
save(thread.crop((360, 1560, 402, 1606)), "msg_silenced_moon.png")

# --- bubbles: one gray (received) and one blue (sent), text painted out ---
def clean_bubble(box, color, text_test):
    b = np.array(thread.crop(box)).astype(int)
    h, w, _ = b.shape
    m = text_test(b)
    # only inside the body, away from the antialiased outline
    inner = np.zeros_like(m)
    inner[8:h - 26, 14:w - 14] = True
    b[m & inner] = color
    return Image.fromarray(b.astype("uint8"))

gray = clean_bubble((56, 573, 378, 722), (38, 38, 41), lambda b: b.mean(axis=2) > 45)
blue = clean_bubble((906, 724, 1227, 872), (46, 153, 255), lambda b: b[:, :, 0] > 56)
save(gray, "bubble_recv.png")
save(blue, "bubble_sent.png")
print("assets written to", OUT, sorted(os.listdir(OUT)))
