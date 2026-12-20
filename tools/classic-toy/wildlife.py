"""Repaint hibit-art/wildlife/classic.webp in the Classic toy look.

The deer and wolves keep their silhouettes (the game's walk animation warps
the sprite by anatomy), but the pixel shading becomes three flat tones and
an outer outline in the toy ink colour. Butterflies, birds, rabbits and the
trout are left as they are. Run from the repo root:
    python3 tools/classic-toy/wildlife.py
Reads the original from git (HEAD~ that still has pixel art) the first time.
"""
import json, re, subprocess, io
import numpy as np
from PIL import Image
from kit import OUTLINE

SRC = "hibit-art/wildlife/classic.webp"
ORIG = "tools/classic-toy/wildlife-pixel-source.webp"

PAL = {  # shade, base, light
    "deer": [(128, 76, 46), (184, 116, 64), (240, 220, 178)],
    "snowdeer": [(108, 92, 86), (156, 136, 120), (226, 216, 202)],
    "wolf": [(160, 66, 40), (226, 122, 56), (248, 226, 186)],
    "snowwolf": [(132, 84, 70), (196, 140, 112), (240, 228, 214)],
}
COLLAR = (64, 150, 170)


def frames():
    src = open("game-code/style-fauna.js").read()
    out = []
    for key, x, y, w, h in re.findall(r'"([\w-]+)": \[(\d+),(\d+),(\d+),(\d+)\]', src.split('"future"')[0]):
        if any(k in key for k in ("deer", "buck", "wolf", "Doe")):
            out.append((key, int(x), int(y), int(w), int(h)))
    return out


def repaint(cell, kind):
    a = cell[..., 3] > 110
    rgb = cell[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    if a.any() and sat[a].mean() < 0.33:
        kind = "snow" + kind
    lum = rgb @ np.array([0.3, 0.55, 0.15])
    blue = (rgb[..., 2] > rgb[..., 0] + 0.08) & a
    dark = (lum < 0.2) & a
    shade, base, light = PAL[kind]
    lo, hi = np.percentile(lum[a & ~blue], [30, 88]) if a.any() else (0.3, 0.7)
    out = np.zeros_like(cell)
    for m, col in ((a, base), (a & (lum < lo), shade), (a & (lum > max(hi, 0.62)), light),
                   (dark, OUTLINE), (blue, COLLAR)):
        out[m] = (*col, 255)
    # drop single-pixel speckle: a pixel unlike all 4 neighbours takes the base tone
    h, w = a.shape
    pad = np.pad(out, ((1, 1), (1, 1), (0, 0)))
    same = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
        same |= (pad[dy:dy + h, dx:dx + w] == out).all(-1)
    lone = a & ~same & ~dark & ~blue
    out[lone] = (*base, 255)
    # outer outline in toy ink
    m = np.pad(a, 1)
    ring = (m[:-2, 1:-1] | m[2:, 1:-1] | m[1:-1, :-2] | m[1:-1, 2:]) & ~a
    out[ring] = (*OUTLINE, 255)
    return out


def main():
    try:
        im = Image.open(ORIG)
    except FileNotFoundError:
        data = subprocess.run(["git", "show", "HEAD:" + SRC], capture_output=True, check=True).stdout
        im = Image.open(io.BytesIO(data))
        im.save(ORIG, lossless=True)
    sheet = np.array(im.convert("RGBA"))
    for key, x, y, w, h in frames():
        kind = "wolf" if "wolf" in key else "deer"
        sheet[y:y + h, x:x + w] = repaint(sheet[y:y + h, x:x + w], kind)
    Image.fromarray(sheet).save(SRC, lossless=True)
    print("wrote", SRC, len(frames()), "frames")


if __name__ == "__main__":
    main()
