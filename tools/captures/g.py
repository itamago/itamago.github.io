"""The isolated Goban of the site : one instance, port 8771, its own settings, games, photos ; its 3D at 3840 x 2160, behind every window."""
import base64, ctypes, http.client, io, json, os, re, subprocess, sys, time
from ctypes import wintypes as W
from pathlib import Path
from PIL import Image, ImageDraw
from paths import EASE, FFMPEG
S = Path(__file__).resolve().parent
PORT = 8771; OUT = S / "out"; FF = FFMPEG
U = ctypes.windll.user32; U.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
src = (EASE / "Tools/Nsight/goban-scenes.py").read_text(encoding="utf-8")
ns = {}; exec(src[src.index("SETTINGS_CONFIG"):src.index("def find_nsys")], ns)
C = "ABCDEFGHJKLMNOPQRST"
MOVES = json.loads((S / "games.json").read_text())["main"]["moves"]          # KataGo for both colours (selfplay.py)

def rpc(tool, args, timeout=60):
    c = http.client.HTTPConnection("127.0.0.1", PORT, timeout=timeout)
    c.request("POST", "/mcp", body=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}}),
              headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    a = json.loads(c.getresponse().read().decode("utf-8", "replace")); c.close()
    if "error" in a: raise RuntimeError(a["error"])
    return a["result"]
def T(tool, **k):
    r = rpc(tool, k); x = next((c["text"] for c in r["content"] if c["type"] == "text"), "")
    if r.get("isError"): print("ERROR", tool, k, x[:300], flush=True)
    try: return json.loads(x)
    except Exception: return x
def grab(**k):
    for c in rpc("gui_screenshot", k)["content"]:
        if c["type"] == "image": return Image.open(io.BytesIO(base64.b64decode(c["data"]))).convert("RGB")
def pid(): return int((S / "pid").read_text())
def alive():
    try: rpc("goban_camera", {}, 3); return True
    except Exception: return False
def gobans():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="replace").stdout
    return [l for l in out.splitlines() if l.lower().startswith('"goban') and "tests" not in l.lower()]
def start(place="TeaRoom", size="2560x1440", fps="60", katago=False, games="games", hdr="false", **env):
    if alive(): sys.exit("already running")
    if len(gobans()) >= 3: sys.exit("three Gobans already open")
    run = S / "run"; n = "%s_1_0.xml" % os.environ["COMPUTERNAME"]
    for d in ("settings/config", "settings/goban", "temp"): (run / d).mkdir(parents=True, exist_ok=True)
    (S / games).mkdir(exist_ok=True); (S / "photos").mkdir(exist_ok=True)
    for d in ("settings/config", "settings/goban"):
        for x in (run / d).glob("*.xml"): x.unlink()
    w, h = size.split("x")
    (run / "settings/config" / n).write_text(ns["SETTINGS_CONFIG"].replace("<VSync>", "<ShowTestEngineUI>false</ShowTestEngineUI>\n        <VSync>").format(width=w, height=h, hdr=hdr), encoding="utf-8")
    t = ns["SETTINGS_GOBAN"].replace("0.1.0", "1.1.0").format(preset="Beautiful", fps3d=fps)
    t = t.replace("<editorMinimized>false</editorMinimized>", "<editorMinimized>true</editorMinimized>\n        <photoFolded>true</photoFolded>\n        <coachPhotoSeen>true</coachPhotoSeen>\n        <coachQuitSeen>true</coachQuitSeen>")
    t = t.replace("<boardSize>", "<rules>japanese</rules>\n        <boardSize>")
    if katago: t = re.sub(r"(<AI>\s*<enabled>)false", r"\1true", t)
    (run / "settings/goban" / n).write_text(t, encoding="utf-8")
    e = dict(os.environ, EASE_SETTINGS=str(run / "settings"), GOBAN_GAMES=str(S / games), GOBAN_PHOTOS=str(S / "photos"), TMP=str(run / "temp"), TEMP=str(run / "temp"),
             EASE_MCP_PORT=str(PORT), OGS_PROFILE="claude-site", GOBAN_PLACE=place, GOBAN_SITE_CLEAN="1", GOBAN_SITE_PATH=str(S / "path.txt"), GOBAN_ASSETS_LOCAL=str(EASE / "projects/Goban/assets"), **env)
    p = subprocess.Popen([str(S / "bin" / os.environ.get("GOBAN_EXE", "Goban_clean2.exe")), "--background"], cwd=str(S / "bin"), env=e, stdout=open(run / "out.log", "w"), stderr=subprocess.STDOUT,
                         creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    (S / "pid").write_text(str(p.pid)); t0 = time.time()
    while time.time() - t0 < 120 and not alive():
        if p.poll() is not None: sys.exit("ended : " + (run / "out.log").read_text(errors="replace")[-1500:])
        time.sleep(0.5)
    print("pid", p.pid, "%.1f s" % (time.time() - t0), flush=True)
def stop(): print(subprocess.run(["taskkill", "/PID", str(pid()), "/F"], capture_output=True, text=True).stdout.strip())
def window():
    L = []; me = pid(); CB = ctypes.WINFUNCTYPE(ctypes.c_int, W.HWND, W.LPARAM)
    def f(h, _):
        p = W.DWORD(); U.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == me and U.IsWindowVisible(h):
            r = W.RECT(); U.GetWindowRect(h, ctypes.byref(r)); L.append(((r.right - r.left) * (r.bottom - r.top), h))
        return 1
    U.EnumWindows(CB(f), 0); return max(L)[1]
def resize(w, h): U.SetWindowPos(window(), 1, -8, -40, w, h, 0x0410)
def photo(dest=None):
    before = {p: p.stat().st_mtime for p in (S / "photos").rglob("*.png")}
    T("goban_photo", take=True); t = time.time(); r = {}
    while time.time() - t < 20:
        r = T("goban_photo")
        if r.get("path") and "aved" in str(r.get("shot")) and Path(r["path"]).is_file(): break
        time.sleep(0.08)
    p = Path(r.get("path") or "none")
    if S not in p.resolve().parents: sys.exit("photo elsewhere : %s" % p)
    im = Image.open(p).convert("RGB"); im.load(); p.unlink()
    if dest: Path(dest).parent.mkdir(parents=True, exist_ok=True); im.save(dest)
    return im
def full(w=3840, h=2160):
    """The 3D of the photo mode at exactly w x h."""
    a, b = w + 28, h + 162; resize(a, b); time.sleep(1.0); T("goban_photo", on=True, folded=True); time.sleep(1.0)
    for _ in range(4):
        im = photo()
        if im.size == (w, h): break
        a += w - im.width; b += h - im.height; resize(a, b); time.sleep(1.2)
    return im.size
def enter(place=None, moves=126, size=19):
    if place: go(place)
    T("goban_look", final=True, statusBar=False); T("goban_preferences", boardAlone=True, cameraIdle=False, cameraIdleInGame=False); T("goban_layout", panel="folded")
    L = [x for x in T("gui_gather_items").get("items", []) if x["label"] == "##GobanWelcomeLater"]
    if L: T("app_take_control", leaseSeconds=30); T("gui_click", id=L[0]["id"]); T("app_release_control"); time.sleep(0.8)
    if moves: T("goban_play", size=size, moves=MOVES[:moves])
def go(place):
    if T("goban_place").get("place") != place: T("goban_place", place=place)
    t = time.time()
    while time.time() - t < 60:
        s = T("goban_place")
        if s.get("place") == place and not s.get("changing"): break
        time.sleep(0.3)
    time.sleep(0.6)
def moment(season, hours, minutes=1440, freeze=False, wait=3.0):
    T("goban_moment", freeze=False); time.sleep(0.2); T("goban_moment", season=season, hours=hours, minutesDay=minutes); time.sleep(wait)
    if freeze: T("goban_moment", freeze=True); time.sleep(0.2)
def pose(eye, look, blur=None, wait=1.0):
    """blur : None the depth of field off, else the metres of the focus."""
    T("goban_photo", on=False); time.sleep(0.15); T("goban_camera", eye=list(eye), look=list(look)); time.sleep(wait)
    if blur: T("goban_photo", on=True, folded=False, blur="soft", focusMetres=blur)
    else: T("goban_photo", on=True, folded=False, blur="none")
    T("goban_drone", drift=False); time.sleep(0.8)
def sheet(ims, name, cols=4, w=640):
    h = int(w * ims[0][1].height / ims[0][1].width); o = Image.new("RGB", (cols * (w + 4), ((len(ims) + cols - 1) // cols) * (h + 4)))
    for i, (n, im) in enumerate(ims):
        s = im.resize((w, h), Image.LANCZOS); ImageDraw.Draw(s).text((6, 5), n, fill="white", stroke_width=2, stroke_fill="black"); o.paste(s, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
    p = OUT / (name + ".jpg"); o.save(p, quality=88); print(p)
def poseWS(eye, look, focus=None, wait=1.0):
    """A pose in the units of the world, where the board is the same in every place ; focus in metres of the room, None : all sharp."""
    T("goban_photo", on=False); time.sleep(0.15); T("goban_camera", eye=list(eye), look=list(look), space="world"); time.sleep(wait)
    if focus: T("goban_photo", on=True, folded=False, blur="soft", focusMetres=focus)
    else: T("goban_photo", on=True, folded=False, blur="none")
    T("goban_drone", drift=False); time.sleep(0.8)
