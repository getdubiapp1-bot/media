"""Build a 9:16 footage video with text beats.
Usage: python3 footage.py spec.json out.mp4
spec: {"clips_dir": "kit/clips" (default), "beats": [{"src","ss","dur","off"(crop offset 0-1 or null),"text","style":"A|B","wordmark":bool}]}
Style A = small Inter with soft shadow (whisper). Style B = large italic serif (editorial).
"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
W, H = 1080, 1920
def _ffmpeg():
    p = shutil.which("ffmpeg")
    if p: return p
    import imageio_ffmpeg  # pip install imageio-ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
FFMPEG = _ffmpeg()
SERIF_I = os.path.join(FONTS, "InstrumentSerif-italic.ttf")
SERIF = os.path.join(FONTS, "InstrumentSerif-normal.ttf")
SANS = os.path.join(FONTS, "Inter-Medium.ttf")

def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        cur = ""
        for w in [w for w in para.split(" ") if w]:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw: cur = t
            else: out.append(cur); cur = w
        if cur: out.append(cur)
    return out

def text_png(path, text, style, wordmark=False, y=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if style == "B":
        f = ImageFont.truetype(SERIF_I, 96); maxw, lh, yy, blur, sh = 840, 100, int(H * (y or 0.36)), 16, 190
    else:
        f = ImageFont.truetype(SANS, 50); maxw, lh, yy, blur, sh = 680, 66, int(H * (y or 0.32)), 10, 170
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow)
    lines = wrap(d, text, f, maxw)
    # soft scrim behind the text block so it reads on bright footage
    top = yy - 60; bot = yy + lh * len(lines) + (130 if wordmark else 40)
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dsc = ImageDraw.Draw(scrim)
    dsc.rectangle((60, top, W - 60, bot), fill=(0, 0, 0, 120))
    scrim = scrim.filter(ImageFilter.GaussianBlur(70))
    for ln in lines:
        x = (W - d.textlength(ln, font=f)) / 2
        ds.text((x, yy + 3), ln, font=f, fill=(0, 0, 0, sh)); d.text((x, yy), ln, font=f, fill=(255, 255, 255, 255)); yy += lh
    if wordmark:
        wf = ImageFont.truetype(SERIF, 54); t = "dubı"; tw = d.textlength(t, font=wf); x = (W - tw) / 2; wy = yy + 40
        ds.text((x, wy + 2), t, font=wf, fill=(0, 0, 0, sh)); d.text((x, wy), t, font=wf, fill=(235, 235, 235, 255))
        bx = d.textbbox((x + d.textlength("dub", font=wf), wy), "ı", font=wf); ix = (bx[0] + bx[2]) / 2; r = 4.6; cy = bx[1] - r * 3.4
        d.ellipse((ix - r, cy - r, ix + r, cy + r), outline=(235, 235, 235, 255), width=2)
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    Image.alpha_composite(Image.alpha_composite(scrim, shadow), im).save(path)

def build(spec, out):
    tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True); segs = []
    for i, b in enumerate(spec["beats"]):
        png = f"{tmp}/t{i}.png"; text_png(png, b["text"], b.get("style", "A"), b.get("wordmark", False), b.get("y"))
        off = b.get("off")
        crop = "" if off is None else f"crop=ih*9/16:ih:(iw-ih*9/16)*{off}:0,"
        seg = f"{tmp}/s{i}.mp4"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", str(b["ss"]), "-t", str(b["dur"]), "-i", os.path.join(spec.get("clips_dir") or os.path.join(HERE, "clips"), b["src"]), "-i", png,
            "-filter_complex", f"[0:v]{crop}scale={W}:{H},fps=30,format=yuv420p,noise=alls=4:allf=t[v];[v][1:v]overlay=0:0,format=yuv420p[o]",
            "-map", "[o]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", seg], check=True)
        segs.append(seg)
    lst = f"{tmp}/list.txt"; open(lst, "w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    tot = sum(b["dur"] for b in spec["beats"])
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-f", "lavfi", "-t", str(tot), "-i", "anullsrc=r=44100:cl=stereo",
        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "6M", "-bufsize", "12M",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    subprocess.run(["rm", "-rf", tmp])
    print(out, round(tot, 1), "s", os.path.getsize(out) // 1024, "KB")

if __name__ == "__main__":
    build(json.load(open(sys.argv[1])), sys.argv[2])
