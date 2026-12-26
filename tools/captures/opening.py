import g, sys, time, hero_poses as H
V = {"d": ((-3.7,2.35,8.05), (-1.25,0.92,-5.45)), "e": ((-3.75,2.0,8.1), (-1.25,1.0,-5.45)), "f": ((-3.75,2.3,8.1), (-1.3,1.12,-5.45))}
ims = []
for n in ("tea", "class", "bar"):
    place, season, h = H.SCENES[n]; g.go(place); g.enter(place); g.moment(season, h, wait=5.0)
    for v in (sys.argv[1].split(",") if len(sys.argv) > 1 else V):
        g.poseWS(*V[v], focus=H.focus(n), wait=1.2); time.sleep(0.8); ims.append((n + " " + v, g.photo(g.S / "hero" / ("%s-%s.png" % (n, v)))))
g.sheet(ims, "hero2", cols=3, w=850)
