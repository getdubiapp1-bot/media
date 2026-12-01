"""Museum carousel: slide 1 = the real object (no fake label) with the setup in the caption band,
slide 2 = the photographed wall label with the payoff. Usage: python3 kit/museum_post.py <posts.json> <outdir> [name ...]"""
import json, os, sys
import cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from museum_photo import frames
from museum_label import render

def build(p, outdir):
    img = cv2.imread(os.path.join(HERE, "museum_refs", p["photo"]))
    base = os.path.join(outdir, p["name"])
    frames(img, tuple(p["crop"]), base + "_1", band=[tuple(b) for b in p["band"]])
    render(p["label"], base + "_2_9x16.jpg")
    return base + "_1_9x16.jpg", base + "_2_9x16.jpg"

if __name__ == "__main__":
    posts = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    want = set(sys.argv[3:])
    for p in posts:
        if not want or p["name"] in want: print(*build(p, out))
