"""The analysis in the three places : the same 13 x 13 game reviewed, the seat ; m13..m16, board, advice, influence. PNG in scenes/."""
import g, json, re, shutil, sys, time
from pathlib import Path
P = {"tea": ("TeaRoom", "Summer", 15.5), "class": ("Classroom", "Spring", 10.0), "bar": ("CyberBar", "Spring", 22.5)}
SEARCH = 45; OUT = g.S / "scenes"; OUT.mkdir(exist_ok=True)
def items(): return g.T("gui_gather_items", ref="MainWindow", depth=-1)["items"]
def item(label, every=False):
    L = [i for i in items() if i["label"].endswith(label)]; return L if every else (L[0] if L else None)
def idle(): g.T("gui_wait_idle")
def key(k): g.T("gui_key_press", key=k); idle()
def snap(name):
    g.T("gui_mouse_move", x=int(W0 + 3700), y=int(H0 + 1300)); time.sleep(1.0); r = g.T("gui_screenshot", embed=False); shutil.copy(r["outputs"]["png"]["path"], OUT / (name + ".png")); print(name, flush=True)
if not g.alive(): g.start("TeaRoom", katago=True, games="games-rev", GOBAN_CLASSROOM_SET="CCC", GOBAN_BAR_CAT="4"); time.sleep(8)
g.resize(3868, 2322); time.sleep(2); g.T("app_take_control", leaseSeconds=1200)
L = item("##GobanWelcomeLater")
if L: g.T("gui_click", id=L["id"]); time.sleep(1)
g.T("goban_look", final=True, statusBar=False); g.T("goban_preferences", cameraIdle=False, cameraIdleInGame=False); g.T("goban_layout", panel="open"); time.sleep(1)
W0, H0 = g.T("app_get_status")["window"]["pos"]
s = item("##GobanGamesSearch"); g.T("gui_set_text", id=s["id"], text="22h06"); idle(); time.sleep(1); g.T("gui_click", id=item("##GobanGame")["id"]); idle(); time.sleep(2)
count = len(json.loads((g.S / "games.json").read_text())["review"]["moves"])
for _ in range(count - 13): g.T("gui_key_press", key="LeftArrow")
g.T("goban_layout", panel="folded"); key("space"); out = {}
for name in (sys.argv[1].split(",") if len(sys.argv) > 1 else P):
    place, season, hour = P[name]; g.go(place); time.sleep(1); key("space"); g.moment(season, hour, wait=7.0, freeze=True)
    snap(name + "-m13")
    for m in (14, 15, 16): key("RightArrow"); time.sleep(0.8); snap("%s-m%d" % (name, m))
    bar = sorted(item("##GobanBarItem", True), key=lambda i: i["rect"]["min"][0]); best, infl = bar[4]["id"], bar[5]["id"]
    snap(name + "-board"); g.T("gui_click", id=best); time.sleep(SEARCH); snap(name + "-advice"); g.T("gui_click", id=best); g.T("gui_click", id=infl); time.sleep(3); snap(name + "-influence"); g.T("gui_click", id=infl)
    out[name] = {"layout": g.T("goban_layout"), "window": g.T("app_get_status")["window"], "bar": [b["label"] for b in bar]}
    for _ in range(3): key("LeftArrow")
    g.T("goban_moment", freeze=False)
(OUT / "layout.json").write_text(json.dumps(out)); g.T("app_release_control"); print("fini")
