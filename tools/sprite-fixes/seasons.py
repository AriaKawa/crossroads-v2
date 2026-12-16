"""Seasonal foliage for two style variants whose seasons looked the same.

- Japanese: adds a Summer group. Cherry and maple crowns (pink or red) turn to fresh summer
  green; trunks, pines and the azalea row of the forest atlas keep their colours.
- Future: the Spring frames get lighter leaves with blossom, the Autumn frames turn the
  topiary amber and the lawn golden. Summer stays the shared art.

Called from build.py, which loads and saves the sheets.
"""
import numpy as np

from fixlib import crop, append


def hsv(a):
    rgb = a[..., :3] / 255
    mx = rgb.max(-1); mn = rgb.min(-1); df = mx - mn + 1e-9
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / df) % 6, np.where(mx == g, (b - r) / df + 2, (r - g) / df + 4)) * 60
    return h, df / (mx + 1e-9), mx


def lum(a):
    return a[..., :3] @ np.array([0.299, 0.587, 0.114])


def ramp(L, stops):
    xs = [s[0] for s in stops]; out = np.zeros(L.shape + (3,))
    for c in range(3):
        out[..., c] = np.interp(L, xs, [s[1][c] for s in stops])
    return out


SUMMER_GREEN = [(20, (24, 44, 26)), (60, (40, 80, 40)), (110, (70, 122, 52)), (160, (112, 160, 66)), (205, (160, 196, 96)), (245, (206, 228, 150))]
AUTUMN_GOLD = [(30, (70, 38, 16)), (80, (140, 74, 22)), (130, (196, 116, 34)), (180, (232, 164, 56)), (230, (248, 210, 116))]


def blossom_foliage(t):
    h, s, v = hsv(t)
    op = t[..., 3] > 0
    pink = ((h >= 290) | (h < 14)) & (s > 0.12)
    red = (h < 26) & (t[..., 0] > 2.4 * t[..., 1]) & (v > 0.35)  # maple reds and their orange highlights
    pale = (t[..., 0] > t[..., 1] + 12) & (t[..., 2] > t[..., 1] - 6) & (v > 0.75)
    return op & (pink | pale | red)


def to_summer(t, limit_rows=None):
    t = t.copy(); m = blossom_foliage(t)
    if limit_rows is not None:
        m[limit_rows:] = False
    t[m, :3] = ramp(lum(t)[m], SUMMER_GREEN)
    return t


def green_foliage(t):
    h, s, v = hsv(t)
    return (t[..., 3] > 0) & (h >= 55) & (h < 160) & (s > 0.22)


def to_autumn(t, rows=None, lawn=False):
    t = t.copy(); m = green_foliage(t)
    if rows is not None:
        m[rows:] = False
    if lawn:
        t[m, :3] = t[m, :3] * 0.55 + np.array([196, 178, 92.]) * 0.45
    else:
        t[m, :3] = ramp(lum(t)[m] * 1.08, AUTUMN_GOLD) * 0.78 + t[m, :3] * 0.22
    return t


def to_spring(t, rows=None, seed=1, blossoms=True, lawn=False):
    t = t.copy(); m = green_foliage(t)
    if rows is not None:
        m[rows:] = False
    rgb = t[..., :3]
    rgb[m] = np.clip(rgb[m] * 1.03 + np.array([8, 8, -4.]), 0, 255)
    if blossoms and not lawn:
        rng = np.random.default_rng(seed)
        inner = m.copy(); inner[1:] &= m[:-1]; inner[:-1] &= m[1:]; inner[:, 1:] &= m[:, :-1]; inner[:, :-1] &= m[:, 1:]
        ys, xs = np.nonzero(inner)
        pick = rng.random(len(ys)) < 0.018
        for y, x in zip(ys[pick], xs[pick]):
            rgb[y, x] = (255, 222, 236)
            if y + 1 < t.shape[0] and m[y + 1, x]:
                rgb[y + 1, x] = (226, 150, 182)
    return t


def japanese(d, im):
    keys = ["forest-canopies", "woodland-birch-0", "woodland-birch-1", "woodland-willow-0", "woodland-willow-1",
            "birch", "willow", "cherryBlossom", "oak"]
    tiles = {k: to_summer(crop(im, d["shared"][k]), limit_rows=280 if k == "forest-canopies" else None) for k in keys}
    return append(im, d, {("Summer", k): t for k, t in tiles.items()})


def future(d, im):
    trees = ["woodland-birch-0", "woodland-birch-1", "woodland-willow-0", "woodland-willow-1", "birch", "willow", "pine", "oak"]
    for i, k in enumerate(trees + ["forest-canopies", "grass"]):
        src = crop(im, d["shared"][k])
        rows = 420 if k == "forest-canopies" else None
        for season, fn in (("Spring", lambda t: to_spring(t, rows, seed=11 + i, lawn=k == "grass")),
                           ("Autumn", lambda t: t if k == "pine" else to_autumn(t, rows, lawn=k == "grass"))):
            x, y, w, h = d[season][k]
            im[y:y + h, x:x + w] = fn(src)
    # village trees draw the forest's own topiary cells ("redwood-<i>"), which had no seasonal frames
    cells = {f"redwood-{i}": crop(im, d["shared"][f"redwood-{i}"]).copy() for i in range(12)}
    frames = {("Spring", k): to_spring(t, None, seed=40 + i) for i, (k, t) in enumerate(cells.items())}
    frames.update({("Autumn", k): to_autumn(t, None) for k, t in cells.items()})
    return append(im, d, frames)
