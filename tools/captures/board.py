"""board.py <name> <n> ... : the position of a game of games.json after n moves, drawn flat. A plain check of the shape."""
import json, sys
from PIL import Image, ImageDraw
D = json.load(open("games.json")); ims = []
def play(size, moves):
    B = {}; C = "ABCDEFGHJKLMNOPQRST"
    def chain(p):
        s = {p}; q = [p]; lib = set()
        while q:
            x, y = q.pop()
            for d in ((1,0),(-1,0),(0,1),(0,-1)):
                n = (x + d[0], y + d[1])
                if 0 <= n[0] < size and 0 <= n[1] < size:
                    if n not in B: lib.add(n)
                    elif B[n] == B[p] and n not in s: s.add(n); q.append(n)
        return s, lib
    for i, m in enumerate(moves):
        p = (C.index(m[0]), size - int(m[1:])); assert p not in B, m; B[p] = i % 2
        for d in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (p[0] + d[0], p[1] + d[1])
            if n in B and B[n] != i % 2:
                s, l = chain(n)
                if not l:
                    for q in s: del B[q]
    return B, p
a = sys.argv[1:]
for name, n in zip(a[::2], a[1::2]):
    g = D[name]; n = min(int(n), len(g["moves"])); B, last = play(g["size"], g["moves"][:n]); k = 24; W = k * g["size"] + 20; im = Image.new("RGB", (W, W + 16), "#d9a860"); d = ImageDraw.Draw(im); q = lambda v: 10 + k // 2 + k * v
    for i in range(g["size"]): d.line((q(0), q(i), q(g["size"] - 1), q(i)), fill="#533"); d.line((q(i), q(0), q(i), q(g["size"] - 1)), fill="#533")
    for (x, y), c in B.items(): d.ellipse((q(x) - 11, q(y) - 11, q(x) + 11, q(y) + 11), fill=("#111", "#fff")[c], outline="#c00" if (x, y) == last else "#333", width=3 if (x, y) == last else 1)
    d.text((10, W), "%s %d" % (name, n), fill="#000"); ims.append(im)
o = Image.new("RGB", (sum(i.width + 6 for i in ims), max(i.height for i in ims)), "white"); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width + 6
o.save("out/boards.png")
