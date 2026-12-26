"""Raw captures (PNG) -> the files of the site. python images.py days|hero|photos|scenes ..."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from paths import EASE, SITE
from PIL import Image
S = Path(__file__).resolve().parent; G = SITE / "assets/goban"; STORE = EASE / "work_dir/goban-release-1.1.0/store-captures-4k"
HOURS = ("1", "6", "8", "11", "14", "17", "18.5", "20.5")
def one(job):
    src, out, widths, box, quality = job; im = Image.open(src).convert("RGB")
    if S in Path(src).parents: im = im.crop((2, 3, im.width - 2, im.height - 2))          # The light line at the top of the photo mode
    if box: im = im.crop(box)
    if out.parent.name == "photos" and im.width / im.height > 1.8: x = (im.width - im.height * 16 // 9) // 2; im = im.crop((x, 0, x + im.height * 16 // 9, im.height))
    for w in widths:
        h = round(im.height * w / im.width); p = Path(str(out) + "-%d.webp" % w); p.parent.mkdir(parents=True, exist_ok=True); im.resize((w, h), Image.LANCZOS).save(p, quality=quality, method=6)
    return out.name
def jobs(part):
    if part == "days":
        for key, place, seasons in (("tea","TeaRoom",("Spring","Summer","Autumn","Winter")), ("class","Classroom",("Spring","Summer","Autumn","Winter")), ("bar","CyberBar",("Spring",))):
            for s in seasons:
                for i, h in enumerate(HOURS):
                    f = S / "days" / ("%s-%s-%s.png" % (place, s, h))
                    if f.exists(): yield (f, G / "days" / ("%s-%s-%d" % (key, "none" if key == "bar" else s.lower(), i)), (900, 1600), None, 78)
    if part == "hero":
        for key in ("tea", "class", "bar"): yield (S / "hero" / (key + ".png"), G / "places" / key, (1200, 2000, 2880), None, 80)
    if part == "photos":
        for f in (S / "photos_raw").glob("*.png"): yield (f, G / "photos" / f.stem, (900, 1800), None, 82)
        for name, f in (("class-yard","12-classe-cour"), ("class-club","11-classe-printemps"), ("class-snow","13-classe-neige"), ("bar-room","17-bar-salle"), ("bar-fish","21-bar-poisson"), ("bar-patrol","22-bar-patrouilleur"), ("bar-city","16-bar-ville")):
            yield (STORE / (f + ".png"), G / "photos" / name, (900, 1800), None, 82)
if __name__ == "__main__":
    for part in sys.argv[1:]:
        with ProcessPoolExecutor(6) as pool: names = list(pool.map(one, list(jobs(part))))
        d = {"days": "days", "hero": "places", "photos": "photos"}[part]; files = list((G / d).glob("*.webp")); print(part, len(names), "%.1f MB" % (sum(f.stat().st_size for f in files) / 1e6), flush=True)
