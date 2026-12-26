"""Where the site, Ease and FFmpeg are : ITAMAGO_SITE, EASE and FFMPEG in the environment. The captures are written beside these scripts : run a copy of the folder."""
import os, shutil, sys
from pathlib import Path
SITE = Path(os.environ.get("ITAMAGO_SITE", "")); EASE = Path(os.environ.get("EASE", "")); FFMPEG = os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg"
if not (SITE / "src/site.json").is_file(): sys.exit("ITAMAGO_SITE : the folder of the site")
if not (EASE / "projects/Goban").is_dir(): sys.exit("EASE : the folder of Ease")
if (SITE / "tools/captures").resolve() == Path(__file__).resolve().parent: sys.exit("Copy tools/captures out of the repository first : the captures weigh gigabytes")
