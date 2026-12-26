"""The three scenes of the opening (soft blur, the board sharp) and the photos of the tea room at 16:9. PNG in hero/ and photos_raw/."""
import g, sys, time
EYE, LOOK = (-0.95,0.72,1.95), (-0.25,0.28,-1.2)
SCENES = {"tea": ("TeaRoom", "Autumn", 24*4+13.0), "class": ("Classroom", "Spring", 24*4+9.6), "bar": ("CyberBar", "Spring", 24*4+22.5)}
D = 24 * 4
PHOTOS = {"autumn-maple": ("Autumn", D+13.0, {"view": 22}), "winter-garden": ("Winter", D+10.5, {"eye": [0.30,0.52,1.85], "look": [0.10,0.42,-2.0]}), "class-goban": ("Spring", D+9.6, {"eye": [-0.70,0.66,1.40], "look": [0.24,0.12,-1.10]}, "Classroom", 1.5), "bar-goban": ("Spring", D+22.5, {"eye": [-0.70,0.66,1.02], "look": [0.40,-0.08,-1.10]}, "CyberBar", 1.35), "tea-goban": ("Autumn", D+13.0, {"eye": [-0.62,0.62,1.0], "look": [0.35,-0.06,-1.1]}),
          "summer-garden": ("Summer", D+13.0, {"eye": [0.4,1.45,-2.4], "look": [-0.3,1.9,-9.0]}), "night-house": ("Summer", D+22.0, {"eye": [1.3,1.45,-8.6], "look": [0.6,1.5,-6.8]}),
          "drizzle-basin": ("Autumn", D+15.0, {"eye": [0.1,0.95,-9.6], "look": [-1.28,0.42,-11.4]}), "spring-room": ("Spring", D+13.5, {"eye": [0.1,1.05,1.5], "look": [0.05,0.95,-2.0]})}
part = sys.argv[1]; names = sys.argv[2].split(",") if len(sys.argv) > 2 else None; ims = []
if part == "scenes":
    for n in names or SCENES:
        place, season, h = SCENES[n]; g.go(place); g.enter(place); g.moment(season, h, wait=6.0); g.pose(EYE, LOOK, blur=2.0, wait=1.5); time.sleep(1.0)
        ims.append((n, g.photo(g.S / "hero" / (n + ".png"))))
else:
    for n in names or PHOTOS:
        season, h, p, place, near = (*PHOTOS[n], "TeaRoom", None)[:5]; g.go(place); g.enter(place); g.T("goban_photo", on=False); g.moment(season, h, wait=6.0); g.T("goban_camera", **p); time.sleep(1.5)
        g.T("goban_photo", on=True, folded=False, blur="soft", **({"focusMetres": near} if near else {"focusAuto": True})); g.T("goban_drone", drift=False); time.sleep(2.0); ims.append((n, g.photo(g.S / "photos_raw" / (n + ".png"))))
g.sheet(ims, part, cols=3, w=850)
