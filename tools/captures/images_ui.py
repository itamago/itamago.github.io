"""The images of the interface of the site, in each language, from ui/*.png. images_ui.py [names] : prints what is missing."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from paths import EASE, SITE
from PIL import Image
S = Path(__file__).resolve().parent; UI = S / "ui"; G = SITE / "assets/goban"
LANGS = ("en","fr","de","es","it","pt","pl","cs","vi","ru","uk","ja","ko","zh-Hans","zh-Hant")
# name of the site -> raw, crop (w, h, x, y), widths
JOBS = {"lesson": ("lesson", (1920, 1200, 604, 74), [1000, 1920]), "rules": ("rules", None, [600, 1176]), "teaching": ("teaching", (2304, 1440, 612, 74), [1200, 2300]),
        "new-game": ("new-game", None, [800]), "games": ("games", (1380, 862, 0, 0), [700, 1380]), "review-timeline": ("timeline", (1030, 644, 0, 0), [1030]),
        "summary": ("summary", (1700, 1062, 0, 0), [1000, 1700]), "graphics": ("graphics", None, [1000])}
def one(name, l):
    raw, crop, widths = JOBS[name]; f = UI / ("%s-%s.png" % (raw, l))
    if not f.exists(): return "missing " + f.name
    im = Image.open(f).convert("RGB")
    if name == "games": crop = (1380, 862, 0, json.load(open(UI / "games.json"))["y"])
    if name == "summary": crop = tuple(json.load(open(UI / "summary.json"))["crop"])
    if name == "review-timeline":
        d = json.load(open(UI / ("timeline-%s.json" % l))); t, b, v = d["t"], d["bar"], d["v"]; mid = v[0] + (t[0] + t[2]) / 2; bottom = v[1] + b[3] + 14; crop = (1030, 644, round(mid - 515), round(bottom - 644))
    if crop: w, h, x, y = crop; im = im.crop((x, y, x + w, y + h))
    for w in widths:
        o = im if im.width == w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); o.save(G / ("%s-%s-%d.jpg" % (name, l, w)), quality=84, optimize=True, progressive=True)
names = sys.argv[1:] or list(JOBS)
with ThreadPoolExecutor(6) as e: R = [r for r in e.map(lambda a: one(*a), [(n, l) for n in names for l in LANGS]) if r]
print(R[:8], len(R), "missing ;", "%.1f MB" % (sum(f.stat().st_size for n in names for f in G.glob(n + "-*.jpg")) / 1e6))
