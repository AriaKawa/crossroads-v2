"""Rebuild the Winter frames of the HD building sheets.

    python tools/hd-winter/build.py [set ...]      # sets: base jp sb ct cl cp ft (default: all)

Source frames come from git revision SOURCE_REV (the last revision with the original
winter art), so the build is repeatable. Only the Winter rectangles change; the JSON
layout is untouched. Bump REVISION in game-code/pixel-buildings-3.js after a rebuild.
Needs Python 3 with numpy, Pillow (WebP) and scipy.
"""
import io, json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wlib
import views

SOURCE_REV = "850cc17"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SETS = {"base": "", "jp": "-jp", "sb": "-sb", "ct": "-ct", "cl": "-cl", "cp": "-cp", "ft": "-ft"}


def git_bytes(path):
    return subprocess.run(["git", "-C", ROOT, "show", f"{SOURCE_REV}:{path}"], check=True, capture_output=True).stdout


def build(name):
    rel = f"hibit-art/buildings{SETS[name]}/"
    layout = json.loads(git_bytes(rel + "sprites.json"))
    sheet = np.array(Image.open(io.BytesIO(git_bytes(rel + "sprites.webp"))).convert("RGBA")).astype(float)
    modes = json.load(open(os.path.join(os.path.dirname(__file__), "modes", name + ".json")))
    default = modes.pop("_default")
    out = sheet.copy()
    for key, rect in layout["frames"]["shared"].items():
        wx, wy, ww, wh = layout["frames"]["Winter"][key]
        S = wlib.frame(sheet, rect)
        W = wlib.frame(sheet, (wx, wy, ww, wh))
        mode, extra = wlib.spec(modes, key, default)
        out[wy:wy + wh, wx:wx + ww] = wlib.fix(S, W, mode, extra)
    views.apply(name, layout, out)
    img = Image.fromarray(np.clip(np.rint(out), 0, 255).astype("uint8"), "RGBA")
    img.save(os.path.join(ROOT, rel, "sprites.webp"), "WEBP", quality=92, method=6, alpha_quality=100)
    print(name, "ok")


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SETS):
        build(n)
