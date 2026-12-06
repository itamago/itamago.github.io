"""The scenes of the previews of the Analysis section, captured in Goban : the same game, the same seat, the same hour.

    py -3 tools/capture_scenes.py [--ease <path>] [--config RelWithDebInfo] [--hour 15.5] [--keep]

Needs a Development build of Goban (it carries the MCP server ; a Final build does not), ImageMagick (`magick`) and a
window as large as the screen allows : the crops below are fractions of the window, measured on a window of 3142 x 1913
(the screen of 3840 x 2160 at 150 %, Goban maximised). Another size frames the board a little differently : check the
images, then the positions of the stones in assets/site/inline-previews.js (SEQUENCE).

What it does, so that two images compared in the page differ only by what they show :
  - a copy of Goban.exe beside it, Goban_capture.exe : the build keeps its place, the copy finds the same assets ;
  - settings of its own in a scratch folder (EASE_SETTINGS), the newest of yours copied, the season forced to Summer ;
    the games of its own (GOBAN_GAMES) : only GAME below, nothing written in Documents/Goban/Games ;
  - the hour held (Dev > Render > Ambience : Time Fixed, HOUR), no visitor (Activity 0, Board visitors, Ants, Ladybug,
    Spider and Moth off), the window light still (Key light drift off). The clouds alone keep changing (sums of sines of
    47 and 83 s, 4 % deep at most in summer, 0.4 % measured in 15 s) : each pair is captured within two seconds ;
  - the panel folded, the camera on the seat (##GobanCameraSeat), the review stepped with the arrow keys ;
  - the best moves after KataGo has searched SECONDS_SEARCH (its visits on this computer's CPU), then the board alone,
    then the areas of influence.
Writes assets/goban/scenes/<name>-1200.webp and -2000.webp : m<n> for each move of MOVES, board, advice, influence.
The two scenes of the tea room (day-<w>.webp and night-<w>.webp) are not captured here : made before this script,
from a camera low by the goban facing the garden, in summer ; keep them, or capture them again by hand.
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
OUT     = os.path.join(ROOT, "assets", "goban", "scenes")
PORT    = 8771
WIDTHS  = (1200, 2000)

# The game : a 13 x 13 against KataGo 10 kyu, even around these moves (Black 45 to 57 % from move 8 to 16)
GAME    = os.path.join(os.path.expanduser("~"), "Documents", "Goban", "Games", "2026", "2026-11-30-22h06-KataGo-10k.sgf")
MOVES   = (13, 14, 15, 16)            # The review shows these, the analysis the last one
HOUR    = 15.5                        # Summer, the light of the afternoon from the west window
SECONDS_SEARCH = 50

# The 3D view without the HUD : under the players at the top, over the bar of the review, the board in the middle (fractions
# of the window, aspect 1.77)
CROP    = (116 / 1400, 75 / 852, 1284 / 1400, 735 / 852)

# The ambience toggles switched off : on by default at each launch (Render and Ambience are never saved)
TOGGLES_OFF = ["##GobanAmbienceBoardVisitors", "##GobanAmbienceAnts", "##GobanAmbienceLadybug", "##GobanAmbienceSpider",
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
        self.call("app_take_control", {})

    def call(self, tool, arguments=None):
        _, _, message = self.client.call(tool, arguments or {})
        if "error" in message:
            sys.exit("%s : %s" % (tool, message["error"]))
        result = message.get("result", {})
        text = next((c.get("text", "") for c in result.get("content", []) if c.get("type") == "text"), "{}")
        if result.get("isError"):
            sys.exit("%s : %s" % (tool, text))
        try:
            return json.loads(text)
        except ValueError:
            return text

    def idle(self):
        self.call("gui_wait_idle", {})

    def items(self):
        return self.call("gui_gather_items", {"window": "MainWindow"})["items"]

    def item(self, label):
        """The item whose label ends with this one (the visible text before ## or ### varies with the language)."""
        found = [i for i in self.items() if i["label"].endswith(label) or i["label"] == label]
        return found[0] if found else None

    def click(self, label):
        item = self.item(label)
        if item is None:
            sys.exit("No item %s" % label)
        self.call("gui_click", {"id": item["id"]})
        self.idle()
        return item

    def scroll_to(self, label, x, y):
        """The Dev page draws only what is in view : scroll it until the item shows."""
        for _ in range(80):
            item = self.item(label)
            if item is not None:
                return item
            self.call("gui_mouse_move", {"x": x, "y": y})
            self.call("gui_mouse_wheel", {"dy": -3})
            self.idle()
        sys.exit("No item %s in the Dev page" % label)

    def shot(self, path):
        result = self.call("gui_screenshot", {"embed": False})
        shutil.copy(result["outputs"]["png"]["path"], path)


def launch(ease, config, scratch):
    folder = os.path.join(ease, "work_dir", "bin", "vs2026-dev", config)
    exe    = os.path.join(folder, "Goban_capture.exe")
    shutil.copy(os.path.join(folder, "Goban.exe"), exe)

    settings = os.path.join(scratch, "settings", "goban")
    games    = os.path.join(scratch, "games")
    os.makedirs(settings)
    os.makedirs(games)
    shutil.copy(GAME, games)
    mine = os.environ.get("EASE_SETTINGS", folder)
    xml  = [f for f in os.listdir(os.path.join(mine, "goban")) if f.endswith(".xml") and not f.startswith("tmp_")]
    if xml:
        newest = max(xml, key=lambda f: os.path.getmtime(os.path.join(mine, "goban", f)))
        with open(os.path.join(mine, "goban", newest), encoding="utf-8") as file:
            text = file.read()
        for season in ("Spring", "Autumn", "Winter", "Cycle", "RealDate"):
            text = text.replace("<seasonMode>%s</seasonMode>" % season, "<seasonMode>Summer</seasonMode>")
        with open(os.path.join(settings, newest), "w", encoding="utf-8") as file:
            file.write(text)

    if os.path.isdir(os.path.join(mine, "config")):      # The window : its size, LDR
        shutil.copytree(os.path.join(mine, "config"), os.path.join(scratch, "settings", "config"),
                        ignore=shutil.ignore_patterns("tmp_*"))

    environment = dict(os.environ, EASE_SETTINGS=os.path.join(scratch, "settings"), GOBAN_GAMES=games, EASE_MCP_PORT=str(PORT))
    log = open(os.path.join(scratch, "goban.log"), "w")
    return subprocess.Popen([exe], cwd=folder, env=environment, stdout=log, stderr=subprocess.STDOUT)


def wait_ready(module):
    for _ in range(120):
        try:
            goban = Goban(module)
            if goban.item("##GobanGame") is not None:
                return goban
        except SystemExit:
            pass
        time.sleep(2)
    sys.exit("Goban did not show its games in 4 minutes")


def crop_and_write(png, name, size):
    width, height = size
    x0, y0, x1, y1 = (round(CROP[0] * width), round(CROP[1] * height), round(CROP[2] * width), round(CROP[3] * height))
    for w in WIDTHS:
        out = os.path.join(OUT, "%s-%d.webp" % (name, w))
        subprocess.run(["magick", png, "-crop", "%dx%d+%d+%d" % (x1 - x0, y1 - y0, x0, y0), "+repage",
                        "-resize", "%dx" % w, "-quality", "82", "-define", "webp:method=6", out], check=True)
    print("  %s : %d x %d of the window" % (name, x1 - x0, y1 - y0))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--ease", default=os.path.join(os.path.dirname(ROOT), "ease"))
    parser.add_argument("--config", default="RelWithDebInfo")
    parser.add_argument("--hour", type=float, default=HOUR)
    parser.add_argument("--keep", action="store_true", help="leave Goban open and the scratch folder in place")
    args = parser.parse_args()

    module  = load_client(args.ease)
    scratch = tempfile.mkdtemp(prefix="goban-scenes-")
    process = launch(args.ease, args.config, scratch)
    try:
        goban = wait_ready(module)
        done = goban.item("###GobanWhatsNewDone")
        if done is not None:
            goban.click("###GobanWhatsNewDone")
        goban.click("##GobanGame")

        # The hour held, no visitor, the window light still
        goban.click("###GobanEditorTab3")
        panel = goban.item("###GobanEditorTab3")["rect"]
        activity = goban.scroll_to("##GobanAmbienceActivity", panel["min"][0], panel["min"][1] + 600)
        goban.call("gui_set_value", {"id": activity["id"], "value": 0})
        combo = goban.item("##GobanAmbienceTime")
        if combo is None:          # Its label is the current mode : the combo is the item left of the minutes
            minutes = goban.scroll_to("##GobanAmbienceMinutes", panel["min"][0], panel["min"][1] + 600)
            combo = [i for i in goban.items() if abs(i["rect"]["min"][1] - minutes["rect"]["min"][1]) < 2 and i["rect"]["min"][0] < minutes["rect"]["min"][0]][-1]
        goban.call("gui_click", {"id": combo["id"]})
        goban.idle()
        rows = combo["rect"]["max"][1] - combo["rect"]["min"][1]
        goban.call("gui_mouse_click", {"x": combo["rect"]["min"][0] + 24, "y": combo["rect"]["min"][1] + 2.4 * rows})   # RealClock, Fixed, Cycle : the second
        goban.idle()
        hour = goban.item("##GobanAmbienceHour")
        if hour is None:
            sys.exit("The Time combo is not on Fixed")
        goban.call("gui_set_value", {"id": hour["id"], "value": args.hour})
        x, y = activity["rect"]["min"][0] + 100, activity["rect"]["min"][1]
        for label in TOGGLES_OFF:
            toggle = goban.scroll_to(label, x, y)
            goban.call("gui_click", {"id": toggle["id"]})
            goban.idle()

        # The view : the panel folded, the seat, the last move of the game
        goban.click("##GobanHandlePanel")
        goban.click("##GobanCameraSeat")
        status = goban.call("app_get_status")
        size = tuple(int(v) for v in status["window"]["size"])
        time.sleep(5)

        shots = os.path.join(scratch, "shots")
        os.makedirs(shots)
        with open(GAME, encoding="utf-8") as file:          # The game opens on its last move
            count = len(re.findall(r";[BW]\[", file.read()))
        for _ in range(count - MOVES[0]):
            goban.call("gui_key_press", {"key": "Left"})
        goban.idle()
        for index, move in enumerate(MOVES):
            if index:
                goban.call("gui_key_press", {"key": "Right"})
                goban.idle()
            time.sleep(1)
            goban.shot(os.path.join(shots, "m%d.png" % move))

        # The bar of the review, left to right : first, previous, next, last, best moves, influence, analyse, continue, close
        bar = sorted([i for i in goban.items() if i["label"] == "##GobanBarItem"], key=lambda i: i["rect"]["min"][0])
        best, influence = bar[4]["id"], bar[5]["id"]
        goban.call("gui_click", {"id": best})
        time.sleep(SECONDS_SEARCH)
        goban.shot(os.path.join(shots, "advice.png"))
        goban.call("gui_click", {"id": best})
        goban.idle()
        time.sleep(1)
        goban.shot(os.path.join(shots, "board.png"))
        goban.call("gui_click", {"id": influence})
        goban.idle()
        time.sleep(2)
        goban.shot(os.path.join(shots, "influence.png"))
        goban.call("gui_click", {"id": influence})
        goban.call("app_release_control", {})

        for name in ["m%d" % move for move in MOVES] + ["board", "advice", "influence"]:
            crop_and_write(os.path.join(shots, name + ".png"), name, size)
    finally:
        if args.keep:
            print("Goban left open ; its files in %s" % scratch)
        else:
            process.terminate()
            time.sleep(2)
            shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    main()
