"""Museum of things that never happened, video version: real gallery footage + dark museum label cards per beat.
Usage: python3 kit/museum_tour.py <tour.json> <out.mp4>
tour.json: {"clip": "kit/clips/museum_cubbies_5745370.mp4", "ss": 0, "header": true,
            "cards": [{"t0": 0.6, "t1": 4.2, "title": "...", "medium": "...", "finding": "..."}, ...],
            "outro": {"t0": 16, "t1": 19, "text": "On view nightly, 1 a.m. to 9 a.m."}}"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render as R
from museum_photo import font
try:
    import imageio_ffmpeg; FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    FFMPEG = "ffmpeg"
W, H = 1080, 1920
INK, PAPER, GREY = (236, 232, 224), (24, 24, 26), (160, 156, 148)

def plaque(layer, box, radius=6):
    x0, y0, x1, y1 = box
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 4, y0 + 16, x1 + 4, y1 + 16), radius=radius, fill=(0, 0, 0, 120))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(layer).rounded_rectangle(box, radius=radius, fill=PAPER + (246,))

def header_layer():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    plaque(im, (150, 130, 930, 280))
    d = ImageDraw.Draw(im); f = font("sans-med", 30)
    for i, ln in enumerate(("THE MUSEUM OF", "THINGS THAT NEVER HAPPENED")):
        tw = sum(d.textlength(c, font=f) + 7 for c in ln) - 7; x = (W - tw) / 2
        for c in ln:
            d.text((x, 166 + i * 48), c, font=f, fill=INK); x += d.textlength(c, font=f) + 7
    return im

def card_layer(c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, x1, pad = 110, 970, 52
    w = x1 - x0 - 2 * pad
    blocks = [("sans-bold", 34, c.get("artist", "Your 2 a.m. Brain"), INK, 0),
              ("sans", 26, c.get("life", "(b. 1:12 a.m., d. 9:00 a.m.)"), GREY, 22),
              ("serif-it", 66, c["title"], INK, 12),
              ("sans", 32, c["medium"], INK, 22),
              ("sans-med", 32, c["finding"], INK, 0)]
    def layout(draw, y):
        for kind, px, txt, col, gap in blocks:
            f = font(kind, px)
            for ln in R.wrap(draw, txt, f, w):
                if draw is not None: draw.text((x0 + pad, y), ln, font=f, fill=col)
                y += int(px * 1.25)
            y += gap
        return y
    probe = ImageDraw.Draw(Image.new("RGB", (W, H)))
    hgt = layout(probe, 0) + 2 * pad - 10
    y0 = 1450 - hgt
    plaque(im, (x0, y0, x1, y0 + hgt))
    d = ImageDraw.Draw(im); layout(d, y0 + pad)
    return im

def outro_layer(text):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    plaque(im, (110, 1180, 970, 1450))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 1230), text, font=font("serif-it", 58), fill=INK, anchor="ma")
    R.wordmark(d, W / 2, 1330, 60, INK)
    return im

def build(spec, out):
    tmp = tempfile.mkdtemp()
    layers = []
    if spec.get("header", True):
        p = os.path.join(tmp, "header.png"); header_layer().save(p); layers.append((p, 0, spec["dur"]))
    for i, c in enumerate(spec["cards"]):
        p = os.path.join(tmp, f"card{i}.png"); card_layer(c).save(p); layers.append((p, c["t0"], c["t1"]))
    if spec.get("outro"):
        o = spec["outro"]; p = os.path.join(tmp, "outro.png"); outro_layer(o["text"]).save(p); layers.append((p, o["t0"], o["t1"]))
    cmd = [FFMPEG, "-nostdin", "-loglevel", "error", "-y", "-ss", str(spec.get("ss", 0)), "-t", str(spec["dur"]), "-i", spec["clip"]]
    for p, _, _ in layers: cmd += ["-loop", "1", "-t", str(spec["dur"]), "-i", p]
    cmd += ["-f", "lavfi", "-t", str(spec["dur"]), "-i", "anullsrc=r=44100:cl=stereo"]
    fc, last = [], "[0:v]"
    for i, (p, t0, t1) in enumerate(layers, start=1):
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st={t0}:d=0.25:alpha=1,fade=t=out:st={max(t0, t1 - 0.25)}:d=0.25:alpha=1[l{i}]")
        fc.append(f"{last}[l{i}]overlay=0:0:enable='between(t,{t0},{t1})'[v{i}]"); last = f"[v{i}]"
    fc.append(f"{last}noise=alls=4:allf=t,format=yuv420p[vout]")
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{len(layers) + 1}:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
            "-c:a", "aac", "-shortest", out]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1])); build(spec, sys.argv[2]); print("ok", sys.argv[2])
