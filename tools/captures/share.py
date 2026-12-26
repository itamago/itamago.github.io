"""The image of the shares, 1200 x 630 : the three places joined on the same board."""
from pathlib import Path
from paths import EASE, SITE
from PIL import Image, ImageDraw
S = Path(__file__).resolve().parent; G = SITE / "assets/goban"
W, H, K = 2700, 1418, 2400; x0, y0 = 4424 - W, 640; cuts = (0, 1000, 1760, W); o = Image.new("RGB", (W, H))
for i, n in enumerate(("tea", "class", "bar")):
    im = Image.open(S / "hero" / (n + ".png")).convert("RGB"); o.paste(im.crop((x0 + cuts[i], y0, x0 + cuts[i + 1], y0 + H)), (cuts[i], 0))
d = ImageDraw.Draw(o)
for c in cuts[1:3]: d.rectangle((c - 3, 0, c + 3, H), fill=(255, 253, 248))
o.resize((1200, 630), Image.LANCZOS).save(G / "og-1200x630.jpg", quality=88, optimize=True, progressive=True); print("ok")
for n in ("tea", "class", "bar"):
    im = Image.open(S / "hero" / (n + ".png")).convert("RGB").crop((292, 3, 4132, 2157)); im.resize((320, 180), Image.LANCZOS).save(G / "places" / (n + "-thumb.webp"), quality=84, method=6)
