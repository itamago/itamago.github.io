"""The games of the list and of the review, written as Goban writes them, from games.json (KataGo's moves for both colours). No rank : Goban keeps its words in the language of the day it was written."""
import json, shutil
from pathlib import Path
S = Path(__file__).resolve().parent; D = json.load(open(S / "games.json")); C = "ABCDEFGHJKLMNOPQRST"
def xy(m, n): return C.index(m[0]), n - int(m[1:])
def turn(p, n, k): x, y = p; return [(x, y), (n - 1 - x, y), (y, x), (n - 1 - y, n - 1 - x)][k]
def write(folder, name, game, count=None, result="", you="B", k=0):
    n = D[game]["size"]; M = [turn(xy(m, n), n, k) for m in D[game]["moves"][:count]]; f = S / folder / "2026" / (name + ".sgf"); f.parent.mkdir(parents=True, exist_ok=True)
    who = "PB[You]PW[KataGo]GBK[KataGo]GBP[B]" if you == "B" else "PB[KataGo]PW[You]GBK[KataGo]GBP[W]"
    f.write_text("(;FF[4]GM[1]CA[UTF-8]AP[Goban:1.1.0]SZ[%d]KM[6.5]RU[Japanese]DT[%s]%sGBL[]%s\n" % (n, name[:10], who, "RE[%s]" % result if result else "PL[B]") + "\n".join(";%s[%s%s]" % ("BW"[i % 2], chr(97 + x), chr(97 + y)) for i, (x, y) in enumerate(M)) + ")\n", encoding="utf-8")
for d in ("games-list", "games-rev"): shutil.rmtree(S / d, ignore_errors=True)
write("games-list", "2026-12-20-22h10-KataGo", "small"); write("games-list", "2026-12-19-21h30-KataGo", "nine", you="W"); write("games-list", "2026-12-18-20h31-KataGo", "two"); write("games-list", "2026-12-16-09h56-KataGo", "main")
write("games-list", "2026-12-14-14h06-KataGo", "three", you="W"); write("games-list", "2026-12-13-19h37-KataGo", "review", result="W+R", k=1); write("games-list", "2026-12-12-15h18-KataGo", "two", 91, "B+R", k=3); write("games-list", "2026-12-12-14h02-KataGo", "main", 113, "W+R", "W", k=1)
for d in ("games-list", "games-rev"): write(d, "2026-11-30-22h06-KataGo", "review", result="W+R")
print("ok", {k: len(v["moves"]) for k, v in D.items()})
