"""The interface in the fifteen languages : ui.py <part> [langs]. Each scene is set once, then taken in every language (goban_look language). PNG in ui/<name>-<lang>.png."""
import g, json, re, shutil, sys, time
from PIL import Image
LANGS = ("en","fr","de","es","it","pt","pl","cs","vi","ru","uk","ja","ko","zh-Hans","zh-Hant"); OUT = g.S / "ui"; OUT.mkdir(exist_ok=True)
def items(ref="MainWindow"): return g.T("gui_gather_items", ref=ref, depth=-1)["items"]
def find(label, ref="MainWindow", every=False, contains=False):
    L = [i for i in items(ref) if (label in i["label"] if contains else i["label"].endswith(label))]; return L if every else (L[0] if L else None)
def idle(): g.T("gui_wait_idle")
def click(label, ref="MainWindow", index=0, contains=False, wait=0.5):
    L = find(label, ref, True, contains)
    if len(L) <= index: raise RuntimeError("no item " + label)
    g.T("gui_click", id=L[index]["id"]); idle(); time.sleep(wait)
def key(k): g.T("gui_key_press", key=k); idle()
def windows(): return g.T("gui_list_windows")["windows"]
def rect(name): return next(((w["pos"], w["size"]) for w in windows() if w["name"] == name), None)
def win(): return g.T("app_get_status")["window"]["pos"]
def shot(): r = g.T("gui_screenshot", embed=False); im = Image.open(r["outputs"]["png"]["path"]).convert("RGB"); im.load(); return im
def away(): x, y = win(); g.T("gui_mouse_move", x=x + 3000, y=y + 1650)
def lang(l): g.T("goban_look", language=l); idle(); time.sleep(0.5)
def prepare(place, panel="open"):
    """The window at 3200 x 1800, the look of a Final, the control taken."""
    g.go(place); g.T("app_take_control", leaseSeconds=1500); g.T("goban_photo", on=False); g.resize(3200, 1800); time.sleep(1.5)
    L = find("##GobanWelcomeLater")
    if L: g.T("gui_click", id=L["id"]); time.sleep(0.8)
    g.T("goban_look", final=True, statusBar=False, language="en"); idle(); g.T("goban_preferences", boardAlone=False, cameraIdle=False, cameraIdleInGame=False); g.T("goban_layout", panel=panel); time.sleep(0.8)
def dialog(name, out, margin=48):
    im = shot(); (x, y), (w, h) = rect(name); wx, wy = win(); im.crop((int(x - wx - margin), int(y - wy - margin), int(x - wx + w + margin), int(y - wy + h + margin))).save(OUT / (out + ".png")); return w, h
def each(langs, action):
    for l in langs: lang(l); print(l, action(l), flush=True)
def lesson(langs):
    prepare("Classroom"); g.moment("Spring", 10.0); g.T("goban_lesson", chapter=2, step=1); time.sleep(3)
    def take(l): g.T("goban_lesson", chapter=2, step=1); away(); time.sleep(1.2); shot().save(OUT / ("lesson-%s.png" % l))
    each(langs, take)
def rules(langs):
    prepare("Classroom"); g.moment("Spring", 10.0); g.T("goban_play", size=19, moves=g.MOVES)
    def take(l):
        if rect("GobanDialogRules"): key("Escape"); time.sleep(0.4)
        key("H"); time.sleep(1.0); away(); time.sleep(0.4); return dialog("GobanDialogRules", "rules-" + l)
    each(langs, take); key("Escape")
def sheet(langs):
    prepare("TeaRoom"); g.moment("Autumn", 13.0)
    if find("##GobanWelcomeLater"): click("##GobanWelcomeLater")
    play = find("###GobanPla", contains=True)["id"]          # The labels gathered are cut near 31 bytes : its ID, the same in every language
    def take(l):
        if rect("GobanDialogNewGame"): click("##GobanNewGameClose", "GobanDialogNewGame")
        if find("##GobanWelcomeLater"): click("##GobanWelcomeLater")
        g.T("gui_click", id=play); idle(); time.sleep(0.6); click("##GobanWelcomeTile", wait=0.6); teach()
        away(); time.sleep(0.6); return dialog("GobanDialogNewGame", "new-game-" + l)
    each(langs, take); click("##GobanNewGameClose", "GobanDialogNewGame")
def graphics(langs):
    prepare("CyberBar"); g.moment("Spring", 22.5)
    def take(l):
        if rect("GobanDialogGraphics"): key("Escape"); time.sleep(0.5)
        x, y = win(); w = g.T("app_get_status")["window"]["size"][0]; g.T("gui_mouse_click", x=x + w - 94, y=y + 34); idle(); time.sleep(1.2); away(); time.sleep(0.8); return dialog("GobanDialogGraphics", "graphics-" + l)
    each(langs, take); key("Escape")
def teach():
    """The teaching switch on : it keeps its last state ; its colour read on the window (vermilion when on)."""
    for _ in range(3):
        time.sleep(0.4); r = find("##GobanNewGameTeaching", "GobanDialogNewGame")["rect"]; x, y = win(); im = shot().crop((int(r["min"][0] - x), int(r["min"][1] - y), int(r["max"][0] - x), int(r["max"][1] - y)))
        if sum(1 for p in im.getdata() if p[0] > 140 and p[1] < 90) > 200: return True
        click("##GobanNewGameTeaching", "GobanDialogNewGame", wait=0.4)
    return False
def bar(): return sorted(find("##GobanBarItem", every=True), key=lambda i: i["rect"]["min"][0])
def press(i, wait=1.0): g.T("gui_click", id=i["id"]); idle(); time.sleep(wait)
def number(): return g.T("goban_play", moves=[])["moveNumber"]
def open_game(text):
    """A saved game opened by its hour."""
    if find("##GobanWelcomeLater"): click("##GobanWelcomeLater")
    click("###GobanEditorTab0"); s = find("##GobanGamesSearch"); g.T("gui_set_text", id=s["id"], text=text); idle(); time.sleep(1.0); press(find("##GobanGame", every=True)[0], 2.0)
def hover(out, id=None, x=None, y=None, frames=40):
    """A tooltip lives only inside the call that holds the hover."""
    steps = [] if id else [{"tool": "gui_mouse_move", "args": {"x": x - 6, "y": y}}, {"tool": "gui_wait_idle", "args": {"frames": 4}}]
    steps += [{"tool": "gui_mouse_move", "args": {"id": id} if id else {"x": x, "y": y}}, {"tool": "gui_wait_idle", "args": {"frames": frames}}, {"tool": "gui_list_windows", "args": {}}, {"tool": "gui_screenshot", "args": {"embed": False}}]
    t = json.dumps(g.T("gui_batch", steps=steps)); p = re.findall(r'"path": "([^"]+\.png)"', t)[-1].replace("\\\\", "\\"); shutil.copy(p, OUT / (out + ".png")); return len(re.findall("##Tooltip", t))
def games(langs):
    prepare("CyberBar"); g.moment("Spring", 22.5); click("###GobanEditorTab0")
    def take(l): away(); time.sleep(0.4); return hover("games-" + l, id=find("##GobanGame", every=True)[1]["id"])
    each(langs, take)
def teaching(langs):
    """A teaching game in 9 x 9 : Black B2, that loses points, and the sequence of KataGo on the board."""
    prepare("Classroom"); g.moment("Spring", 10.0)
    if find("##GobanWelcomeLater"): click("##GobanWelcomeLater")
    click("###GobanPla", contains=True, wait=0.8); click("##GobanWelcomeTile", wait=0.8)
    click("9×9", "GobanDialogNewGame"); teach(); away(); time.sleep(0.4); shot().save(OUT / "teaching-sheet.png")
    L = [i for i in items("GobanDialogNewGame") if "###GobanNewGame" in i["label"] and "Cancel" not in i["label"]]; press(L[-1], 9.0)
    play_teaching(); teaching_shots(langs)
def teaching_shots(langs):
    """The mistake held : the sequence of KataGo on the board."""
    click("##GobanTeachSeq", contains=True, wait=1.0); g.T("goban_layout", panel="folded"); away(); time.sleep(5)
    def take(l): away(); time.sleep(1.2); shot().save(OUT / ("teaching-%s.png" % l))
    each(langs, take); g.T("goban_layout", panel="open")
def played(mv):
    """The move of Black, then the answer of KataGo (its number) or the mistake held (True)."""
    n = g.T("goban_play", moves=[mv])["moveNumber"]
    for _ in range(60):
        time.sleep(0.25)
        if any("GobanTeach" in i["label"] for i in items()): return True
        if number() > n: return number()
    return number()
def play_teaching(target=24, seed=5):
    """The opening held for a capture only (1.1.0) : Black by the moves of KataGo up to the middle game, then a mistake of a beginner."""
    import random
    rng = random.Random(seed); n = 0; line = []
    while n < target:
        g.T("goban_advice", bestMoves=True)
        for _ in range(80):
            a = g.T("goban_advice")
            if a["isCurrent"] and a["moveNumber"] == n and a["candidates"] and (a["visits"] >= 150 or a["isFinal"]): break
            time.sleep(0.15)
        best = max(a["candidates"], key=lambda c: c["visits"]); pool = [c for c in a["candidates"][:4] if c["scoreLead"] >= best["scoreLead"] - 1.0]; mv = rng.choice(pool)["move"]
        r = played(mv); line.append(mv)
        if r is True: break
        n = r
    print("line", line, n, flush=True); g.T("goban_advice", bestMoves=False)
    if r is True: return
    a = g.T("goban_advice"); taken = set(line)
    for mv in ("C3", "G3", "C7", "G7", "E3", "E7", "C5", "G5", "D3", "F3", "D7", "F7", "B3", "H3", "B7", "H7", "E8", "E2"):
        try: r = played(mv)
        except Exception: continue
        print("mistake", mv, r, flush=True)
        if r is True: return
        press(bar()[0], 1.5)
def summary(langs, place="Classroom", season="Spring", hour=10.0):
    """The three moves to look at again : the 13 x 13 of 22 h 06 continued, resigned, read by KataGo."""
    prepare(place); g.moment(season, hour); open_game("22h06"); press(bar()[-2], 2.0); press(bar()[3]); press(bar()[-1], 1.0); t = time.time()
    while time.time() - t < 90:
        time.sleep(1.5); L = [i["label"] for i in items() if "GobanSummary" in i["label"]]
        if L and not any("Stop" in x for x in L): break
    print("read in %.0f s" % (time.time() - t), flush=True); g.T("goban_layout", panel="folded"); time.sleep(2.5)
    def take(l): away(); time.sleep(1.2); shot().save(OUT / ("summary-%s.png" % l))
    each(langs, take); g.T("goban_layout", panel="open"); time.sleep(1.0)
def hud(): return {h["name"]: h["rect"] for h in g.T("goban_layout")["hud"]}
def line_x(im, t, vx, vy):
    """The vermilion line of the move shown, on the curve : the column with the most of its colour."""
    x0, x1, y0, y1 = int(vx + t[0]), int(vx + t[2]), int(vy + t[1]), int(vy + t[3]); px = im.load()
    return max(range(x0, x1), key=lambda x: sum(1 for y in range(y0, y1) if px[x, y][0] > 150 and px[x, y][1] < 80))
def timeline(langs, move=39, count=len(json.loads((g.S / "games.json").read_text())["review"]["moves"])):
    """The curve of the review, its tooltip on the move shown ; right after summary."""
    lang("en"); click("##GobanSummaryClose", wait=1.0)
    if find("##GobanWelcomeLater"): click("##GobanWelcomeLater", wait=1.0)
    press(bar()[1], 2.5)
    away(); wx, wy = win(); vx = find("##split_goban_editor_viewport")["rect"]["max"][0] - wx; vy = 68; lang("fr"); t = hud()["timeline"]
    g.T("gui_mouse_click", x=wx + vx + t[0] + 21 + (2123 - 1415) * move / count, y=wy + vy + (t[1] + t[3]) / 2 + 6); idle(); time.sleep(1.5)
    def take(l):
        away(); time.sleep(0.6); h = hud(); t = h["timeline"]; x = line_x(shot(), t, vx, vy); n = hover("timeline-" + l, x=round(wx + x), y=round(wy + vy + (t[1] + t[3]) / 2 + 6))
        json.dump({"t": t, "bar": h["bar"], "v": [vx, vy], "x": x}, open(OUT / ("timeline-%s.json" % l), "w")); return n, x, [round(v) for v in t]
    each(langs, take)
if __name__ == "__main__":
    part = sys.argv[1]; langs = sys.argv[2].split(",") if len(sys.argv) > 2 else LANGS
    globals()[part](langs); g.T("app_release_control")
