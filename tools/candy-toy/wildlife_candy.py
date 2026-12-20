"""Repaint hibit-art/wildlife/candyland.webp in the flat candy look.

Same method as tools/classic-toy/wildlife.py: the gummy deer and gummy wolves
keep their silhouettes (the walk animation warps the sprite by anatomy), but
the pixel shading becomes three flat tones with an outer ink outline. Run
from the repo root:
    python3 tools/candy-toy/wildlife_candy.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "classic-toy"))
from kit import OUTLINE  # noqa: E402
import wildlife as toy  # noqa: E402  (frames)

SRC = "hibit-art/wildlife/candyland.webp"
ORIG = "tools/candy-toy/wildlife-pixel-source.webp"
PAL = {  # shade, base, light
    "deer": [(178, 42, 80), (228, 78, 114), (252, 178, 196)],
    "snowdeer": [(196, 98, 132), (234, 146, 172), (252, 218, 228)],
    "wolf": [(58, 136, 76), (108, 194, 112), (202, 240, 172)],
    "snowwolf": [(104, 156, 128), (158, 204, 170), (228, 246, 228)],
}
COLLAR = (122, 196, 226)


def repaint(cell, kind):
    a = cell[..., 3] > 110
    rgb = cell[..., :3].astype(float) / 255
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    if a.any() and sat[a].mean() < 0.33:
        kind = "snow" + kind
    lum = rgb @ np.array([0.3, 0.55, 0.15])
    blue = (rgb[..., 2] > rgb[..., 0] + 0.15) & (rgb[..., 2] > rgb[..., 1] + 0.05) & a
    dark = (lum < 0.16) & a
    shade, base, light = PAL[kind]
    lo, hi = np.percentile(lum[a & ~blue], [30, 88]) if (a & ~blue).any() else (0.3, 0.7)
    out = np.zeros_like(cell)
    for m, col in ((a, base), (a & (lum < lo), shade), (a & (lum > max(hi, 0.5)), light),
                   (dark, OUTLINE), (blue, COLLAR)):
        out[m] = (*col, 255)
    h, w = a.shape
    pad = np.pad(out, ((1, 1), (1, 1), (0, 0)))
    same = np.zeros((h, w), bool)
    for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
        same |= (pad[dy:dy + h, dx:dx + w] == out).all(-1)
    lone = a & ~same & ~dark & ~blue
    out[lone] = (*base, 255)
    m = np.pad(a, 1)
    ring = (m[:-2, 1:-1] | m[2:, 1:-1] | m[1:-1, :-2] | m[1:-1, 2:]) & ~a
    out[ring] = (*OUTLINE, 255)
    return out


def main():
    sheet = np.array(Image.open(ORIG).convert("RGBA"))
    n = 0
    for key, x, y, w, h in toy.frames():
        kind = "wolf" if "wolf" in key else "deer"
        sheet[y:y + h, x:x + w] = repaint(sheet[y:y + h, x:x + w], kind)
        n += 1
    Image.fromarray(sheet).save(SRC, lossless=True)
    print("wrote", SRC, n, "frames")


if __name__ == "__main__":
    main()
