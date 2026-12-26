"""The films of the site. encode.py loop <name> <src.mkv> <start> <seconds> | clip <name> <src.mkv> <start> <seconds> [speed]"""
import subprocess, sys
from pathlib import Path
from paths import EASE, SITE
import g
G = SITE / "assets/goban"
# Goban records its films with the matrix of BT.601 and does not say so ; a browser reads a large film in BT.709 : converted, and said in the file
COLOURS = "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=tv:out_range=tv"; SAID = ",setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709"
def ff(*a): r = subprocess.run([g.FF, "-v", "error", "-y", *map(str, a)], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-1500:]
def two(src, vf, out, kbps, extra=()):
    """Two passes at a mean rate, for a film that weighs what is asked."""
    vf += SAID; log = str(g.S / "films" / ("pass-" + out.stem)); common = ["-an", "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "slower", "-profile:v", "high", "-b:v", "%dk" % kbps, "-maxrate", "%dk" % int(kbps * 2.2), "-bufsize", "%dk" % (kbps * 4), "-passlogfile", log]
    ff("-i", src, "-vf", vf, *common, "-pass", "1", "-f", "null", "NUL"); ff("-i", src, "-vf", vf, *common, "-pass", "2", "-movflags", "+faststart", out); print(out.name, "%.2f MB" % (out.stat().st_size / 1e6), flush=True)
kind, name, src, start, seconds = sys.argv[1], sys.argv[2], g.S / "films" / sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
mid = g.S / "films" / ("%s-%s-mid.mkv" % (name, kind))
if kind == "loop":                     # Its end melts into its start : one second more is read, laid over the first one
    d = 1.0
    ff("-ss", start, "-t", seconds + d, "-i", src, "-filter_complex", "[0:v]" + COLOURS + ",fps=30,fillborders=left=2:right=2:top=3:bottom=2:mode=smear,format=yuv420p,setpts=PTS-STARTPTS,split[a][b];[a]trim=%g:%g,setpts=PTS-STARTPTS[m];[b]trim=0:%g,setpts=PTS-STARTPTS[h];[m][h]xfade=transition=fade:duration=%g:offset=%g,format=yuv420p" % (d, seconds + d, d, d, seconds - d) + SAID, "-c:v", "libx264", "-crf", "10", "-preset", "fast", mid)
    two(mid, "scale=1920:-2:flags=lanczos", G / "places" / (name + "-1920.mp4"), int(sys.argv[6])); two(mid, "scale=960:-2:flags=lanczos", G / "places" / (name + "-960.mp4"), int(sys.argv[7]))
else:
    speed = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0; crop = ("crop=" + sys.argv[9] + ",") if len(sys.argv) > 9 else ""
    ff("-ss", start, "-t", seconds, "-i", src, "-vf", crop + COLOURS + ",setpts=PTS/%g,fps=30,fillborders=left=2:right=2:top=3:bottom=2:mode=smear,format=yuv420p" % speed + SAID, "-c:v", "libx264", "-crf", "10", "-preset", "fast", mid)
    two(mid, "scale=1440:-2:flags=lanczos", G / "films" / (name + "-1440.mp4"), int(sys.argv[6])); two(mid, "scale=720:-2:flags=lanczos", G / "films" / (name + "-720.mp4"), int(sys.argv[7]))
    ff("-i", mid, "-frames:v", "1", g.S / "films" / (name + "-first.png")); from PIL import Image
    Image.open(g.S / "films" / (name + "-first.png")).convert("RGB").resize((1440, 810), Image.LANCZOS).save(G / "films" / (name + "-1440.webp"), quality=80, method=6)
