"""The route of the visit of the school, read in the game (GobanClassroomVisit.cpp), or a list of points : timed by its speeds, its eye and its gaze smoothed, 60 poses for the player of paths."""
import math, re, sys
import numpy as np
from paths import EASE, SITE
def school(first, last):
    s = open(EASE / "projects/Goban/src/GobanClassroomVisit.cpp", encoding="utf-8").read()
    looks = {m[0]: tuple(float(x.strip().rstrip("f")) for x in m[1].split(",")) for m in re.findall(r"static const Vec3 (Look\w+)\s*\(([^)]*)\)", s)}
    P = [(tuple(float(x.strip().rstrip("f")) for x in a.split(",")), looks[l], float(v)) for a, l, v in re.findall(r"\{ Vec3\(([^)]*)\), (Look\w+),\s*([\d.]+)f", s)]
    return P[first:last]
def poses(P, seconds, smoothEye=0.35, smoothLook=0.8, count=60):
    e = np.array([p[0] for p in P]); k = np.array([p[1] for p in P]); t = [0.0]
    for i in range(1, len(P)): t.append(t[-1] + max(np.linalg.norm(e[i] - e[i - 1]), 0.05) / (0.5 * (P[i][2] + P[i - 1][2])))
    if len(P[0]) > 3: t = [p[3] for p in P]
    t = np.array(t) * seconds / t[-1]; dt = 0.02; T = np.arange(0, seconds + dt / 2, dt); E = np.stack([np.interp(T, t, e[:, c]) for c in range(3)], 1)
    d = k - e; d /= np.linalg.norm(d, axis=1, keepdims=True); D = np.stack([np.interp(T, t, d[:, c]) for c in range(3)], 1)
    def blur(a, s):
        n = int(3 * s / dt); w = np.exp(-0.5 * (np.arange(-n, n + 1) * dt / s) ** 2); w /= w.sum(); b = np.concatenate([np.repeat(a[:1], n, 0), a, np.repeat(a[-1:], n, 0)]); return np.stack([np.convolve(b[:, c], w, "valid") for c in range(3)], 1)
    E = blur(E, smoothEye); D = blur(D, smoothLook); D /= np.linalg.norm(D, axis=1, keepdims=True); I = np.linspace(0, len(T) - 1, count).round().astype(int)
    return [(*E[i], *(E[i] + 6 * D[i])) for i in I]
if __name__ == "__main__":
    if sys.argv[1] == "school": P = school(int(sys.argv[2]), int(sys.argv[3])); sec = float(sys.argv[4]); out = sys.argv[5]
    else: P = [(tuple(v[:3]), tuple(v[3:6]), 0.3, *v[6:7]) for v in ([float(x) for x in l.split()] for l in open(sys.argv[1]) if l.strip())]; sec = float(sys.argv[2]); out = sys.argv[3]
    open(out, "w").write("\n".join(" ".join("%.4f" % x for x in p) for p in poses(P, sec)) + "\n"); print(len(P), "points")
