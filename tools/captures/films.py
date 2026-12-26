"""The films : the loops of the opening (the camera still), the visit of the school, the camera of the photo mode in the bar. MKV in films/."""
import g, math, re, subprocess, sys, time
from pathlib import Path
F = g.S / "films"; F.mkdir(exist_ok=True); D = 96
def film(name, seconds, during=None, again=True):
    f = F / (name + ".mkv")
    for x in F.glob(name + "*"): x.unlink()
    g.T("goban_drone", video=str(f)); t = time.time()
    if during: during(t, seconds)
    else: time.sleep(seconds)
    g.T("goban_drone", video=""); t = time.time()
    while time.time() - t < 25 and (not f.exists() or list(F.glob(name + ".timing*")) or f.stat().st_size == 0): time.sleep(0.4)
    if not f.exists() and again: print(name, "not recorded, once more", flush=True); time.sleep(2); return film(name, seconds, during, False)
    time.sleep(0.5); r = subprocess.run([g.FF, "-hide_banner", "-i", str(f)], capture_output=True, text=True, errors="replace").stderr
    print(name, "%.1f MB" % (f.stat().st_size / 1e6), re.findall(r"Duration: ([^,]+)|, (\d+x\d+)|([\d.]+) fps", r)[:4], flush=True)
def smooth(p):                                                   # Catmull-Rom through the poses (eye + look), eased at both ends
    def at(u):
        u = min(max(u, 0.0), 1.0); n = len(p) - 1; x = u * n; i = min(int(x), n - 1); t = x - i
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n)]
        return [0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in range(len(b))]
    return at
if __name__ == "__main__":
    import hero_poses as H
    part = sys.argv[1]
    if part == "hero":
        g.enter(); time.sleep(1.5); g.T("goban_photo", on=True, folded=True); time.sleep(1.0); print(g.full(2160, 1054))
        for n in (sys.argv[2].split(",") if len(sys.argv) > 2 else H.SCENES):
            place, season, h = H.SCENES[n]; g.go(place); g.enter(place); g.moment(season, h, minutes=1440, wait=6.0); g.poseWS(H.EYE, H.LOOK, focus=H.focus(n), wait=1.5); time.sleep(2.0); film("hero-" + n, 12.5)
