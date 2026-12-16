"""CandyLand fixes: frame-clipped trees and props, the chocolate pond tile, gummy wolf and benches."""
import numpy as np

from fixlib import crop, put, round_clipped, opaque

CLIPPED = {
    # key: sides the frame cuts the art on
    "oak": "LR", "oakWinter": "LR", "pine": "LRT", "pineWinter": "LRT", "birch": "T", "birchWinter": "T",
    "willow": "LR", "willowWinter": "LR", "cherryBlossom": "LR", "cherryBlossomWinter": "LR",
    "lamp": "T", "orchard": "T", "berries": "T", "strawberryYoung": "T", "strawberryWinter": "T", "animal-deer": "T",
}


def unclip(d, im):
    for g in d:
        for k, sides in CLIPPED.items():
            if k in d[g]:
                put(im, d, g, k, round_clipped(crop(im, d[g][k]), sides))


def _rrect(h, w, x0, y0, x1, y1, r):
    yy, xx = np.mgrid[0:h, 0:w] + .5
    cx = np.clip(xx, x0 + r, x1 - r); cy = np.clip(yy, y0 + r, y1 - r)
    return ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r) & (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)


def pond_tile(grass):
    """A chocolate pond with a caramel bank, matching the in-game CandyLand pond colours."""
    t = grass.copy()
    h, w = t.shape[:2]
    c = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
    layers = [  # (inset, radius, colour)
        (5, 10, c("#4a2210")),    # outline
        (6, 9, c("#dc9f58")),     # caramel bank
        (8, 7, c("#f2c27e")),     # bank highlight ring (top-left lit)
        (9, 6, c("#8d5230")),     # inner rim
        (10, 5, c("#633520")),    # chocolate
    ]
    for i, (ins, r, col) in enumerate(layers):
        m = _rrect(h, w, ins, ins, w - ins, h - ins, r)
        if i == 2:  # light only on the upper-left half of the bank
            yy, xx = np.mgrid[0:h, 0:w]
            m &= (xx + yy) < (w + h) * .5
            m &= ~_rrect(h, w, ins + 1, ins + 1, w - ins, h - ins, r)
        t[m, :3] = col; t[m, 3] = 255
    choc = _rrect(h, w, 10, 10, w - 10, h - 10, 5)
    yy, xx = np.mgrid[0:h, 0:w]
    # slow swirl ripples
    for cx, cy, rad, col in ((26, 27, 9, "#7a4428"), (36, 36, 6, "#7a4428"), (26, 27, 5, "#55301b")):
        ring = np.abs(np.hypot(xx - cx, (yy - cy) * 1.25) - rad) < .6
        sector = (xx - cx) * .8 + (yy - cy) > -2
        m = ring & sector & choc
        t[m, :3] = c(col)
    # glossy shine
    for (x, y, col) in [(15, 14, "#b0703f"), (16, 14, "#b0703f"), (17, 14, "#b0703f"), (14, 15, "#b0703f"),
                        (14, 16, "#9a5c34"), (15, 15, "#f7c9d4"), (44, 44, "#8a4e2c"), (43, 45, "#8a4e2c")]:
        t[y, x, :3] = c(col)
    return t


def snow_cap(t):
    """Fresh snow on the top two pixels of every column of a small prop."""
    t = t.copy()
    m = opaque(t)
    for x in range(m.shape[1]):
        ys = np.where(m[:, x])[0]
        if len(ys) > 4:
            t[ys[0], x, :3] = [214, 226, 238]
            t[ys[0] + 1, x, :3] = [246, 249, 252]
            if ys[0] > 0:
                t[ys[0] - 1, x] = [120, 134, 150, 255]
    return t
