"""The analysis scenes cropped alike in the three places, the stones of the review measured. Writes assets/goban/scenes and prints MOVES."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from paths import EASE, SITE
from PIL import Image
S = Path(__file__).resolve().parent; G = SITE / "assets/goban/scenes"; L = json.load(open(S / "scenes/layout.json"))
def homography(points_from, points_to):
    """The 3 x 3 matrix sending four points onto four others, by Gaussian elimination (no numpy)."""
    rows, values = [], []
    for (x, y), (u, v) in zip(points_from, points_to):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); values.append(u)
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y]); values.append(v)
    n = 8
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(rows[r][i]))
        rows[i], rows[pivot] = rows[pivot], rows[i]
        values[i], values[pivot] = values[pivot], values[i]
        for r in range(n):
            if r != i:
                factor = rows[r][i] / rows[i][i]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[i])]
                values[r] -= factor * values[i]
    h = [values[i] / rows[i][i] for i in range(n)] + [1.0]
    return lambda x, y: ((h[0] * x + h[1] * y + h[2]) / (h[6] * x + h[7] * y + 1), (h[3] * x + h[4] * y + h[5]) / (h[6] * x + h[7] * y + 1))
boxes = {}
for p, d in L.items():
    l = d["layout"]; w = d["window"]["pos"]; vx, vy = l["viewport"][0] - w[0], l["viewport"][1] - w[1]; top, bottom = vy + l["freeTop"] + 9, vy + l["freeBottom"] - 3
    h = round(bottom - top); W = round(h * 2000 / 1130); c = vx + sum(q[0] for q in l["outerIntersections"]) / 4; b = (round(c - W / 2), round(top), W, h); boxes[p] = b
    pt = homography([(0, 0), (12, 0), (0, 12), (12, 12)], l["outerStoneTops"]); stone = 2 * l["stoneRadiusNearestRowPx"]; out = []
    for m, at in [(k, json.load(open(S / "games.json"))["review"]["moves"][k - 1]) for k in (13, 14, 15, 16)]:
        x, y = pt("ABCDEFGHJKLMN".index(at[0]), 13 - int(at[1:])); x, y = vx + x - b[0], vy + y - b[1] + 0.1 * stone; out.append("%s %.3f %.3f" % (at, x / W, y / h))
    print(p, b, out, "stone %.3f" % (0.95 * stone / W))
def one(f):
    p = f.stem.split("-")[0]; x, y, w, h = boxes[p]; im = Image.open(f).convert("RGB").crop((x, y, x + w, y + h))
    for s in (1200, 2000): im.resize((s, round(s * 1130 / 2000)), Image.LANCZOS).save(G / ("%s-%d.webp" % (f.stem, s)), quality=80, method=6)
with ThreadPoolExecutor(6) as e: list(e.map(one, sorted((S / "scenes").glob("*.png"))))
print("%.1f MB" % (sum(f.stat().st_size for p in ("tea", "class", "bar") for f in G.glob(p + "-*.webp")) / 1e6))
