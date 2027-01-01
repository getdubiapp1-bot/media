"""Turn a folder of 1080x1350 slides (or full-height phone screenshots) into a 9:16 Instagram Reel (silent track), timed by word count.
Usage: python3 reel.py slides_dir out.mp4 [words_per_slide_json]
"""
import glob, json, os, shutil, subprocess, sys
def ffmpeg():
    p = shutil.which("ffmpeg")
    if p: return p
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()
d, out = sys.argv[1], sys.argv[2]
slides = sorted(glob.glob(os.path.join(d, "*.jpg")))
# phone26 posts: use the 1080x1920 safe-zone frames from kit/tiktok_fit.py when they exist
if os.path.isdir(os.path.join(d, "tt")):
    slides = sorted(glob.glob(os.path.join(d, "tt", "[0-9][0-9].jpg")))
words = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [6] * len(slides)
# long notes/chat slides (over 14 words) get reading time, up to 9 s
durs = [min(3.4, max(1.6, 1.0 + 0.24 * w)) if w <= 14 else min(9.0, 0.8 + 0.19 * w) for w in words]; durs[-1] += 0.8
cmd = [ffmpeg(), "-nostdin", "-v", "error", "-y"]
for s, du in zip(slides, durs): cmd += ["-loop", "1", "-t", f"{du:.2f}", "-i", s]
n = len(slides); cmd += ["-f", "lavfi", "-t", f"{sum(durs):.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
from PIL import Image
w0, h0 = Image.open(slides[0]).size
fit = "scale=1080:1350,pad=1080:1920:0:285:black" if h0 / w0 < 1.5 else "scale=-2:1920,pad=1080:1920:(ow-iw)/2:0:black"
fc = "".join(f"[{i}]scale={w0}:{h0},setsar=1[s{i}];" for i in range(n)) + "".join(f"[s{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,{fit},format=yuv420p,fps=30[v]"
cmd += ["-filter_complex", fc, "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True); print(out, round(sum(durs), 1), "s")
