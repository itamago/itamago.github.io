"""path.py visit <seconds> | path <name> <place> <season> <hour> <seconds> <points file> : the visit of the school ; a path of the free camera (eye, look in metres of the room)."""
import g, sys, time
from films import film
B = {"TeaRoom": (0.22003, 0.00000, 0.25057, 0.0), "Classroom": (0.30360, -0.00293, 0.13800, -0.00045), "CyberBar": (0.22000, -0.00213, 0.05000, -0.00032)}   # metres = a * units + b(x, y, z), from boards.json
import json
R = json.load(open(g.S / "boards.json"))
def units(place, p):
    r = R[place]; a = (r["eye"][1] - r["look"][1]) / (r["eyeWS"][1] - r["lookWS"][1]); return [(p[k] - (r["look"][k] - a * r["lookWS"][k])) / a for k in range(3)]
def size(): g.enter(); time.sleep(1.2); g.T("goban_photo", on=True, folded=True); time.sleep(1.0); print(g.full(1920, 1080))
if sys.argv[1] == "visit":
    g.go("Classroom"); size(); g.moment("Spring", 96 + 10.0, wait=5.0); g.T("goban_photo", on=False); time.sleep(1.0); g.T("goban_preferences", boardAlone=True); time.sleep(0.5)
    print(g.T("goban_visit", start=True)); film("class-visit", float(sys.argv[2])); g.T("goban_visit", start=False)
else:
    name, place, season, hour, seconds = sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), float(sys.argv[6]); P = [[float(x) for x in l.split()] for l in open(sys.argv[7]) if l.strip()]
    g.go(place); size(); g.moment(season, hour, wait=5.0); g.T("goban_photo", on=False); time.sleep(0.4)
    if place == "CyberBar" and len(sys.argv) > 8: g.go("TeaRoom"); time.sleep(1.0); t0 = time.time(); g.go(place); print("back in %.1f s" % (time.time() - t0)); g.T("goban_photo", on=False)      # Its life starts again at GOBAN_BAR_TIME
    W = [units(place, p[:3]) + units(place, p[3:]) for p in P]; g.T("goban_camera", eye=W[0][:3], look=W[0][3:], space="world"); time.sleep(0.6 if len(sys.argv) > 8 else 2.0)
    def go(t, s): time.sleep(0.5); (g.S / "path.tmp").write_text("%g\n" % seconds + "\n".join(" ".join("%.5f" % x for x in w) for w in W) + "\n"); (g.S / "path.tmp").replace(g.S / "path.txt"); time.sleep(seconds + 1.5)
    film(name, seconds + 2, during=go)
