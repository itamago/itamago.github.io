import g, sys, time
if g.alive(): g.stop(); time.sleep(3)
g.start(sys.argv[1] if len(sys.argv) > 1 else "TeaRoom", katago=True, games="games-main", GOBAN_CLASSROOM_SET="CCC", GOBAN_BAR_CAT="4", **({"GOBAN_BAR_TIME": sys.argv[2]} if len(sys.argv) > 2 else {}))
t = time.time()
while time.time() - t < 40:
    r = g.rpc("goban_photo", {"on": True, "folded": True})
    if '"on":true' in r["content"][0]["text"].replace(" ", ""): break
    time.sleep(0.5)
time.sleep(4); g.enter(); time.sleep(1); g.T("goban_photo", on=True, folded=True); time.sleep(1); print(g.full())
