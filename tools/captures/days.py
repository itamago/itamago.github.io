"""The day of each place, its camera still : eight moments, four seasons (the bar has none). PNG in days/<place>-<season>-<hour>.png."""
import g, sys, time
POSE = {"TeaRoom": ((0.6,0.6,1.7),(-0.2,0.4,-1.5)), "Classroom": ((0.95,0.70,1.6),(-1.8,0.25,-1.6)), "CyberBar": ((-0.95,0.72,1.95),(-0.25,0.28,-1.2))}
HOURS = (1, 6, 8, 11, 14, 17, 18.5, 20.5)
SEASONS = {"TeaRoom": ("Spring","Summer","Autumn","Winter"), "Classroom": ("Spring","Summer","Autumn","Winter"), "CyberBar": ("Spring",)}
OFFSET = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
places = sys.argv[1].split(",") if len(sys.argv) > 1 else list(POSE)
for place in places:
    g.go(place); g.enter(place); ims = []
    for season in SEASONS[place]:
        for i, h in enumerate(HOURS):
            f = g.S / "days" / ("%s-%s-%s.png" % (place, season, h))
            g.T("goban_photo", on=False); g.moment(season, h + OFFSET, wait=6.0 if i == 0 else 4.0)
            g.pose(*POSE[place], wait=0.6); im = g.photo(f); ims.append(("%s %s" % (season, h), im)); print(f.name, flush=True)
    g.sheet(ims, "days-" + place, cols=8, w=400)
