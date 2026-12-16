"""A bare winter weeping willow for the woodland crowns (128x140), replacing the stiff symmetrical "fishbone".

A thick trunk forks into arching limbs; thinner branches climb, arch over and droop; from them hang long
curtains of golden winter whips, the way a willow looks in January. Snow lies along the upper side of the
thicker, flatter limbs. Same trunk position, baseline and spread as the summer crown.
"""
import math

import numpy as np

BARK = [(52, 44, 44), (78, 66, 60), (108, 92, 80), (134, 118, 100)]
WHIP = [(128, 108, 66), (160, 138, 82), (190, 166, 104)]
SNOW = [(214, 224, 234), (246, 249, 252)]


class Canvas:
    def __init__(self, w=128, h=140):
        self.t = np.zeros((h, w, 4))
        self.kind = np.zeros((h, w), np.int8)   # 0 empty, 1 whip, 2 branch, 3 limb

    def dot(self, x, y, col, kind):
        x, y = int(round(x)), int(round(y))
        h, w = self.kind.shape
        if 0 <= x < w and 0 <= y < h and kind >= self.kind[y, x]:
            self.t[y, x, :3] = col; self.t[y, x, 3] = 255; self.kind[y, x] = kind

    def stroke(self, pts, width, kind, lit=True):
        """A thick polyline: dark core with a lit left/top edge."""
        for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
            for i in range(n + 1):
                f = i / n
                x, y, wd = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, w0 + (w1 - w0) * f
                r = max(0.5, wd / 2)
                for dx in np.arange(-r, r + .01, .5):
                    edge = dx < -r + 1
                    col = BARK[3] if (edge and lit and wd > 2) else BARK[2] if wd > 2.5 and dx < 0 else BARK[1] if wd > 1.5 else BARK[0]
                    self.dot(x + dx, y, col, kind)


def _bezier(p0, p1, p2, n):
    return [((1 - f) ** 2 * p0[0] + 2 * (1 - f) * f * p1[0] + f * f * p2[0],
             (1 - f) ** 2 * p0[1] + 2 * (1 - f) * f * p1[1] + f * f * p2[1]) for f in np.linspace(0, 1, n)]


def _line(c, pts, kind, width):
    for j, (x, y) in enumerate(pts):
        wd = width[j] if hasattr(width, "__len__") else width
        if wd >= 2:
            c.dot(x, y - 1, BARK[3], kind)   # lit upper edge
            c.dot(x, y, BARK[1], kind)
            if wd >= 3:
                c.dot(x - 1, y, BARK[2], kind); c.dot(x + 1, y, BARK[0], kind)
        else:
            c.dot(x, y, BARK[1] if kind == 3 else BARK[2], kind)


def willow(seed, spread=1.0, w=128, h=140, base_x=64, base_y=133):
    rng = np.random.default_rng(seed)
    c = Canvas(w, h)
    lean = rng.uniform(-2.5, 2.5)
    # trunk, 6 px at the foot narrowing to 4, with a lit left side
    for y in range(base_y, base_y - 52, -1):
        f = (base_y - y) / 52
        x = base_x + lean * f * f
        half = 3 - f * 1.2
        for dx in np.arange(-half, half + .01, 1):
            col = BARK[3] if dx <= -half + .6 else BARK[2] if dx < 0 else BARK[1] if dx < half - .6 else BARK[0]
            c.dot(x + dx, y, col, 3)
    c.dot(base_x - 4, base_y, BARK[1], 3); c.dot(base_x + 4, base_y, BARK[0], 3)
    tx, ty = base_x + lean, base_y - 51
    hang = []
    # five arching limbs: up and out to an apex, then over and down
    for k, side in enumerate([-1, -1, -.45, .45, 1, 1]):
        reach = [40, 25, 14, 14, 25, 40][k] * spread * rng.uniform(.9, 1.1)
        rise = [30, 44, 52, 50, 44, 30][k] * rng.uniform(.92, 1.06)
        dirx = side
        start = (tx + dirx * 1.5, ty + 3)
        apex = (tx + dirx * reach * .55, ty - rise)
        end = (tx + dirx * reach, ty - rise * .45)
        pts = _bezier(start, apex, end, 70)
        widths = np.linspace(3.2, 1, len(pts))
        _line(c, pts, 3, widths)
        hang += pts[18::2]
        # twigs off the upper part of the limb
        for j in range(22, 66, 9):
            x0, y0 = pts[j]
            d = dirx if dirx else rng.choice([-1, 1])
            tw = _bezier((x0, y0), (x0 + d * rng.uniform(5, 9), y0 - rng.uniform(5, 9)), (x0 + d * rng.uniform(9, 15), y0 - rng.uniform(0, 4)), 22)
            _line(c, tw, 2, 1)
            hang += tw[6::2]
    # a curtain of golden whips hanging from every arch
    for x, y in hang:
        if rng.random() < .55:
            continue
        L = rng.uniform(.3, 1.0) ** .7 * (base_y - 6 - y)
        sway = rng.uniform(-.08, .08)
        col = WHIP[rng.integers(0, 3)]
        for k in range(1, int(L)):
            c.dot(x + sway * k + .5 * math.sin(k / 7 + x), y + k, col if k % 9 else WHIP[0], 1)
    # snow on the upper side of limbs and twigs that run flat enough to hold it
    t, kind = c.t, c.kind
    for yy in range(1, h):
        for xx in range(1, w - 1):
            if kind[yy, xx] >= 2 and kind[yy - 1, xx] <= 1 and (kind[yy, xx - 1] >= 2 and kind[yy, xx + 1] >= 2):
                t[yy - 1, xx] = (*SNOW[1], 255)
                t[yy, xx, :3] = SNOW[0] if kind[yy, xx] == 3 else t[yy, xx, :3]
    return t
