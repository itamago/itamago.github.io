"""The images of Goban's room on the site, captured in Goban itself : the same game, the same seat, the same hours.

    python tools/capture_scenes.py [--ease <path>] [--config RelWithAsserts] [--only scenes|room|reel] [--keep]

Needs a Development build of Goban (it carries the MCP server ; a Final build does not) and ImageMagick (`magick`).
Captured last on 2026-12-17 with the build of that day (RelWithAsserts), in a window of 3200 x 1800, LDR.

What it does, so that two images compared in the page differ only by what they show :
  - the build copied into a scratch folder and launched there (the exe of work_dir/bin never locked), its settings, its
    games (GOBAN_GAMES : only GAME below) and its photos (GOBAN_PHOTOS) in that folder, a profile of Online-Go.com of
    its own (OGS_PROFILE : a guest) ;
  - the window at 3200 x 1800 and LDR, the welcome closed, the idle camera off (goban_preferences) ;
  - no visitor and the window light still : Dev > Ambience, Activity 0, Board visitors, Ants, Ladybug, Spider, Moth and
    Key light drift off (never saved : on again at each launch) ;
  - the hour and the season put by goban_moment, then frozen (the clouds, the wind and the life of the room stopped).

Writes, in the repository :
  scenes  assets/goban/scenes/<name>-1200.webp and -2000.webp (2000 x 1130) : m13 .. m16, board, advice, influence.
          GAME reviewed on the seat, summer 15:30, the panel folded ; the 3D view between the strip of the players and
          the timeline, centred on the board. advice : the best moves after KataGo searched SECONDS_SEARCH. Then prints
          the positions of the stones for MOVES in assets/site/inline-previews.js (the stone tops of the outer
          intersections given by goban_layout, a homography, the centre of a stone a little under its top).
  room    day and night (scenes/, 2000 x 1130) : a 19 x 19 free board holding OPENING, the camera low by the board facing
          the garden, summer 15:30 and 22:00, the photo mode without blur.
  reel    the shots of the banner, assets/goban/<name>-1200.jpg and -2000.jpg (2000 x 820) : REEL, each a photo of the
          photo mode (soft blur, autofocus) from a pose of the free camera, at its season and hour.
The images of the interface (the lessons, the windows, the cards, in three languages) are not captured here : README.
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOBAN   = os.path.join(ROOT, "assets", "goban")
PORT    = 8771

# The game : a 13 x 13 against KataGo 10 kyu, even around these moves (Black 47 % at move 16)
GAME    = os.path.join(os.path.expanduser("~"), "Documents", "Goban", "Games", "2026", "2026-11-30-22h06-KataGo-10k.sgf")
MOVES   = (13, 14, 15, 16)            # The review shows these, the analysis the last one
COORDS  = {13: "B4", 14: "D3", 15: "D5", 16: "F4"}
SECONDS_SEARCH = 50
SCENE   = (2000, 1130)

# The free board of the two scenes of the room
OPENING = ["Q16", "D4", "Q3", "D16", "R5", "C14", "O17", "F3", "C6", "D6", "D7", "E6", "C9", "R14", "Q14", "P15", "P14",
           "O15", "N14", "N16", "K16", "K4", "O4", "Q10"]
ROOM    = {"eye": [0.55, 0.75, 1.35], "look": [-0.25, 0.3, -2.5]}           # metres of the room file, the garden toward -z

# The banner : name -> season, hours, pose of the camera (or a view of the details), the top of the 2.44 : 1 crop in the photo
REEL = {
    "spring-room":   ("Spring", 13.5,  {"eye": [0.1, 1.05, 1.5],   "look": [0.05, 0.95, -2.0]},  191),
    "summer-garden": ("Summer", 13.0,  {"eye": [0.4, 1.45, -2.4],  "look": [-0.3, 2.0, -9.0]},   191),
    "autumn-light":  ("Autumn", 16.8,  {"eye": [1.2, 1.25, 1.2],   "look": [-1.0, 0.7, -1.2]},   191),
    "spring-basin":  ("Spring", 15.0,  {"eye": [0.3, 1.0, -9.0],   "look": [-1.28, 0.45, -11.4]}, 191),
    "autumn-maple":  ("Autumn", 13.0,  {"view": 22},                                              191),
    "night-house":   ("Summer", 22.0,  {"eye": [1.3, 1.45, -8.6],  "look": [0.6, 1.5, -6.8]},    100),
    "winter-garden": ("Winter", 10.5,  {"eye": [0.1, 1.05, 1.5],   "look": [0.05, 0.95, -2.0]},  191),
    "drizzle-basin": ("Autumn", 15.0,  {"eye": [0.1, 0.95, -9.6],  "look": [-1.28, 0.42, -11.4]}, 191),
    "night-room":    ("Summer", 22.0,  {"eye": [1.3, 1.5, 1.4],    "look": [-0.5, 0.3, -0.8]},   191),
    "autumn-room":   ("Autumn", 16.8,  {"eye": [0.2, 1.35, -5.0],  "look": [0.0, 0.7, 0.5]},    191),
    "spring-tea":    ("Spring", 15.0,  {"view": 19},                                              383),
}

OFF = ["##GobanAmbienceBoardVisitors", "##GobanAmbienceAnts", "##GobanAmbienceLadybug", "##GobanAmbienceSpider",
       "##GobanAmbienceMoth", "##GobanAmbienceKeyLightDrift"]


def load_client(ease):
    spec = importlib.util.spec_from_file_location("mcp_client", os.path.join(ease, "Tools", "mcp-client.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Goban:
    def __init__(self, module):
        self.client = module.Client(PORT)
        self.client.initialize()

    def call(self, tool, arguments=None):
        _, _, message = self.client.call(tool, arguments or {})
        if "error" in message:
            raise RuntimeError("%s : %s" % (tool, message["error"]))
        result = message.get("result", {})
        text = next((c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"), "{}")
        if result.get("isError"):
            raise RuntimeError("%s : %s" % (tool, text))
        try:
            return json.loads(text)
        except ValueError:
            return text

    def idle(self):
        self.call("gui_wait_idle", {})

    def items(self):
        return self.call("gui_gather_items", {"ref": "MainWindow", "depth": -1})["items"]

    def item(self, label, all=False):
        """The items whose label ends with this one (the visible text before ## or ### varies with the language)."""
        found = [i for i in self.items() if i["label"].endswith(label)]
        return found if all else (found[0] if found else None)

    def click(self, label, wait=0.4):
        item = self.item(label)
        if item is None:
            raise RuntimeError("No item %s" % label)
        self.call("gui_click", {"id": item["id"]})
        self.idle()
        time.sleep(wait)

    def scroll_to(self, label):
        """The Dev page draws only what is in view : scroll it until the item shows."""
        for direction in (3, -3):
            for _ in range(90):
                item = self.item(label)
                if item is not None:
                    return item
                self.call("gui_mouse_move", {"x": 600, "y": 1200})
                self.call("gui_mouse_wheel", {"dy": direction})
                self.idle()
        raise RuntimeError("No item %s in the Dev page" % label)

    def shot(self, path):
        result = self.call("gui_screenshot", {"embed": False})
        shutil.copy(result["outputs"]["png"]["path"], path)

    def moment(self, season, hours):
        """The hour and the season put, the light let glide there, then everything frozen."""
        self.call("goban_moment", {"season": season, "hours": hours, "freeze": False})
        time.sleep(7)
        self.call("goban_moment", {"freeze": True})
        time.sleep(0.5)

    def photo(self, path, blur):
        self.call("goban_photo", {"on": True, "blur": blur, "focusAuto": True})
        time.sleep(2.5)
        self.call("goban_photo", {"take": True})
        for _ in range(40):
            time.sleep(0.5)
            state = self.call("goban_photo", {})
            if state.get("shot") in ("Saved", "Failed") and state.get("path"):
                break
        if state.get("shot") != "Saved":
            raise RuntimeError("The photo was not saved : %s" % state)
        shutil.copy(state["path"], path)
        self.call("goban_photo", {"on": False})
        time.sleep(0.3)


def launch(ease, config, scratch):
    folder = os.path.join(scratch, "bin")
    shutil.copytree(os.path.join(ease, "work_dir", "bin", "vs2026-dev", config), folder)
    games = os.path.join(scratch, "games")
    os.makedirs(os.path.join(games, "2026"))
    shutil.copy(GAME, os.path.join(games, "2026"))
    environment = dict(os.environ, EASE_SETTINGS=os.path.join(scratch, "settings"), GOBAN_GAMES=games, EASE_MCP_PORT=str(PORT),
                       GOBAN_PHOTOS=os.path.join(scratch, "photos"), OGS_PROFILE="site-capture")
    log = open(os.path.join(scratch, "goban.log"), "w")
    return subprocess.Popen([os.path.join(folder, "Goban.exe")], cwd=folder, env=environment, stdout=log, stderr=subprocess.STDOUT)


def wait_ready(module):
    for _ in range(120):
        try:
            goban = Goban(module)
            if goban.item("###GobanEditorTab0") is not None:
                return goban
        except (RuntimeError, OSError):
            pass
        time.sleep(2)
    sys.exit("Goban did not show its panel in 4 minutes")


def prepare(goban):
    goban.call("app_take_control", {"leaseSeconds": 3600})
    for window in goban.call("gui_list_windows")["windows"]:
        if window["name"] == "Dear ImGui Test Engine":
            goban.call("gui_window_close", {"window": window["name"]})
    for label in ("##GobanWelcomeTour", "##GobanWelcomeLater"):         # Getting started first, off ; then Not now
        if goban.item(label) is not None:
            goban.click(label)
    goban.call("app_set_display_mode", {"mode": "windowed", "width": 3200, "height": 1800})
    time.sleep(2)
    if goban.call("app_get_status")["isHDR"]:
        goban.click("##GobanRangeDisplay")
    goban.call("goban_preferences", {"cameraIdle": False, "cameraIdleInGame": False})
    goban.click("###GobanEditorTab4")
    activity = goban.scroll_to("##GobanAmbienceActivity")
    goban.call("gui_set_value", {"id": activity["id"], "value": 0})
    for label in OFF:
        toggle = goban.scroll_to(label)
        goban.call("gui_click", {"id": toggle["id"]})
        goban.idle()
    goban.click("###GobanEditorTab0")


def crop(source, box, size, target, quality=None):
    x, y, w, h = box
    arguments = ["magick", source, "-crop", "%dx%d+%d+%d" % (w, h, x, y), "+repage", "-resize", "%dx" % size, "-strip"]
    if target.endswith(".webp"):
        arguments += ["-quality", "82", "-define", "webp:method=6"]
    else:
        arguments += ["-sampling-factor", "4:2:0", "-interlace", "Plane", "-quality", str(quality or 86)]
    subprocess.run(arguments + [target], check=True)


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


def scenes(goban, scratch):
    out = os.path.join(scratch, "scenes")
    os.makedirs(out)
    search = goban.item("##GobanGamesSearch")
    goban.call("gui_set_text", {"id": search["id"], "text": "22h06"})
    goban.idle()
    time.sleep(0.8)
    goban.call("gui_click", {"id": goban.item("##GobanGame")["id"]})        # The game opens in review, on its last move
    goban.idle()
    time.sleep(2)
    with open(GAME, encoding="utf-8") as file:
        count = len(re.findall(r";[BW]\[", file.read()))
    for _ in range(count - MOVES[0]):
        goban.call("gui_key_press", {"key": "LeftArrow"})
    goban.call("goban_layout", {"panel": "folded"})
    goban.call("gui_key_press", {"key": "space"})                         # The seat
    goban.moment("Summer", 15.5)

    def snap(name):
        goban.call("gui_mouse_move", {"x": 3450, "y": 1300})
        time.sleep(1.2)
        goban.shot(os.path.join(out, name + ".png"))
        print("  " + name)
    snap("m%d" % MOVES[0])
    for move in MOVES[1:]:
        goban.call("gui_key_press", {"key": "RightArrow"})
        goban.idle()
        time.sleep(1)
        snap("m%d" % move)
    # The bar of the review, left to right : first, previous, next, last, best moves, influence, continue, close
    bar = sorted(goban.item("##GobanBarItem", all=True), key=lambda i: i["rect"]["min"][0])
    best, influence = bar[4]["id"], bar[5]["id"]
    snap("board")
    goban.call("gui_click", {"id": best})
    time.sleep(SECONDS_SEARCH)
    snap("advice")
    goban.call("gui_click", {"id": best})
    goban.call("gui_click", {"id": influence})
    time.sleep(3)
    snap("influence")
    goban.call("gui_click", {"id": influence})

    # The crop : the 3D between the strip and the timeline, centred on the board, in window pixels
    layout = goban.call("goban_layout", {})
    window = goban.call("app_get_status")["window"]["pos"]
    view_x, view_y = layout["viewport"][0] - window[0], layout["viewport"][1] - window[1]
    top, bottom = view_y + layout["freeTop"] + 9, view_y + layout["freeBottom"] - 3
    height = round(bottom - top)
    width = round(height * SCENE[0] / SCENE[1])
    centre = view_x + sum(p[0] for p in layout["outerIntersections"]) / 4
    box = (round(centre - width / 2), round(top), width, height)
    for name in ["m%d" % move for move in MOVES] + ["board", "advice", "influence"]:
        for size in (1200, 2000):
            crop(os.path.join(out, name + ".png"), box, size, os.path.join(GOBAN, "scenes", "%s-%d.webp" % (name, size)))
    print("  crop %s of the window" % (box,))

    # Where the stones lie on the scenes : the board's 13 x 13 points through the stone tops of its corners
    tops = layout["outerStoneTops"]                                   # A13, N13, A1, N1, in pixels of the view
    point = homography([(0, 0), (12, 0), (0, 12), (12, 12)], tops)
    stone = 2 * layout["stoneRadiusNearestRowPx"]
    print("  MOVES of inline-previews.js (STONE about %.3f) :" % (0.95 * stone / width))
    for move in MOVES[1:]:
        at = COORDS[move]
        x, y = point("ABCDEFGHJKLMN".index(at[0]), 13 - int(at[1:]))
        x, y = view_x + x - box[0], view_y + y - box[1] + 0.1 * stone      # The centre of the stone, under its top
        print("    { n: %d, at: \"%s\", x: %.3f, y: %.3f }" % (move, at, x / width, y / height))
    goban.call("gui_key_press", {"key": "Escape"})


def room(goban, scratch):
    out = os.path.join(scratch, "room")
    os.makedirs(out)
    goban.call("goban_play", {"size": 19, "moves": OPENING})
    goban.call("goban_layout", {"panel": "folded"})
    for name, hours in (("day", 15.5), ("night", 22.0)):
        goban.moment("Summer", hours)
        goban.call("goban_camera", dict(ROOM, space="room"))
        time.sleep(2)
        path = os.path.join(out, name + ".png")
        goban.photo(path, "none")
        width, height = [int(v) for v in subprocess.run(["magick", "identify", "-format", "%w %h", path], capture_output=True, text=True).stdout.split()]
        w = round(height * SCENE[0] / SCENE[1])
        for size in (1200, 2000):
            crop(path, ((width - w) // 2, 0, w, height), size, os.path.join(GOBAN, "scenes", "%s-%d.webp" % (name, size)))
        print("  " + name)
    goban.call("goban_camera", {"view": 0})


def reel(goban, scratch):
    out = os.path.join(scratch, "reel")
    os.makedirs(out)
    goban.call("goban_layout", {"panel": "folded"})
    for name, (season, hours, pose, top) in REEL.items():
        goban.moment(season, hours)
        goban.call("goban_camera", pose if "view" in pose else dict(pose, space="room"))
        time.sleep(2)
        path = os.path.join(out, name + ".png")
        goban.photo(path, "soft")
        width = int(subprocess.run(["magick", "identify", "-format", "%w", path], capture_output=True, text=True).stdout)
        for size in (1200, 2000):
            crop(path, (0, top, width, round(width / 2.44)), size, os.path.join(GOBAN, "%s-%d.jpg" % (name, size)))
        print("  " + name)
    goban.call("goban_camera", {"view": 0})


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ease", default=os.path.join(os.path.dirname(ROOT), "ease"))
    parser.add_argument("--config", default="RelWithAsserts")
    parser.add_argument("--only", choices=["scenes", "room", "reel"])
    parser.add_argument("--keep", action="store_true", help="leave Goban open and the scratch folder in place")
    args = parser.parse_args()

    module  = load_client(args.ease)
    scratch = tempfile.mkdtemp(prefix="goban-site-")
    process = launch(args.ease, args.config, scratch)
    try:
        goban = wait_ready(module)
        prepare(goban)
        for part, run in (("scenes", scenes), ("room", room), ("reel", reel)):
            if args.only in (None, part):
                print(part)
                run(goban, scratch)
        goban.call("app_release_control", {})
    finally:
        if args.keep:
            print("Goban left open ; its files in %s" % scratch)
        else:
            process.terminate()
            time.sleep(2)
            shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
