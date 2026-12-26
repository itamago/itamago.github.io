"""selfplay.py <name> <size> <moves> <seed> [mistakes 23,31] : a game with KataGo's own moves for both colours, on the free board ; kept in games.json.
A mistake : a move of Black outside its candidates, near the last stones, that costs 3 to 7 points ; KataGo judges none of the opening."""
import g, json, random, sys, time
name, size, target, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); bad = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else []
VIS = int(sys.argv[6]) if len(sys.argv) > 6 else 120
rng = random.Random(seed); moves = sys.argv[7].split(",") if len(sys.argv) > 7 else []; F = g.S / "games.json"; t0 = time.time(); leads = []
def advice(n, visits=VIS):
    end = time.time() + 20
    while time.time() < end:
        a = g.T("goban_advice")
        if isinstance(a, dict) and a["isCurrent"] and a["moveNumber"] == n and a["candidates"] and (a["visits"] >= visits or a["isFinal"]): return a
        time.sleep(0.05)
    return None
L = [x for x in g.T("gui_gather_items").get("items", []) if x["label"] == "##GobanWelcomeLater"]
if L: g.T("app_take_control", leaseSeconds=30); g.T("gui_click", id=L[0]["id"]); g.T("app_release_control"); time.sleep(0.8)
g.T("goban_play", size=size, versusAI=False, moves=moves); g.T("goban_advice", bestMoves=True)
while len(moves) < target:
    a = advice(len(moves))
    if not a: print("no advice", len(moves)); break
    c = sorted(a["candidates"], key=lambda c: -c["visits"]); best = c[0]; pool = [x for x in c[:3] if x["scoreLead"] >= best["scoreLead"] - (0.4 if len(moves) < 12 else 0.1) and x["visits"] >= 0.25 * best["visits"]] or [best]; mv = rng.choice(pool)["move"]
    if len(moves) + 1 in bad:
        known = {x["move"] for x in c}; C = "ABCDEFGHJKLMNOPQRST"[:size]; pts = [q + str(r) for q in C[1:-1] for r in range(2, size)]; rng.shuffle(pts); ok = False
        for mv in pts:
            if mv in known: continue
            r = g.T("goban_play", moves=[mv])
            if not isinstance(r, dict) or r.get("moveNumber") != len(moves) + 1: continue          # Taken, or refused
            b = advice(len(moves) + 1, 200); loss = None if not b else best["scoreLead"] + max(b["candidates"], key=lambda x: x["visits"])["scoreLead"]
            if loss is not None and 3.2 <= loss <= 7: ok = True; print("mistake", len(moves) + 1, mv, "%.1f" % loss, flush=True); break
            g.T("goban_undo") if False else g.T("goban_play", size=size, moves=moves)
        if ok: moves.append(mv); leads.append(None); continue
        mv = best["move"]
    if mv.lower() == "pass": break
    r = g.T("goban_play", moves=[mv])
    if not isinstance(r, dict) or r.get("moveNumber") != len(moves) + 1: print("refused", mv); break
    moves.append(mv); leads.append(round(best["scoreLead"], 1))
g.T("goban_advice", bestMoves=False); d = json.loads(F.read_text()) if F.exists() else {}; d[name] = {"size": size, "moves": moves}; F.write_text(json.dumps(d))
print(name, len(moves), "%.0f s" % (time.time() - t0), "last leads", leads[-4:])
