"""Country winter crops: the five wheat/corn stages were the summer frames washed to grey smudges. Winter
stubble is dry straw with snow on the tips, like the base set's winter wheat: the summer frame's tones map
onto a straw ramp and the top pixel of every stalk takes snow."""
import numpy as np

from fixlib import crop, put, luma, opaque

STRAW = [(30, (78, 58, 44)), (90, (124, 96, 64)), (150, (172, 142, 96)), (210, (214, 190, 142)), (250, (236, 222, 186))]


def winter_crop(t):
    t = t.copy()
    m = opaque(t)
    l = luma(t)
    xs = [s[0] for s in STRAW]
    for c in range(3):
        t[..., c] = np.where(m, np.interp(l * 1.05, xs, [s[1][c] for s in STRAW]), t[..., c])
    for x in range(m.shape[1]):
        ys = np.where(m[:, x])[0]
        if len(ys):
            t[ys[0], x, :3] = (248, 250, 252)
            if len(ys) > 3:
                t[ys[0] + 1, x, :3] = (214, 224, 234)
    t[m, 3] = 255
    return t


def fix(d, im):
    for k in ("wheat", "wheat0", "wheat1", "wheat2", "wheat3"):
        put(im, d, "Winter", k, winter_crop(crop(im, d["shared"][k])))
