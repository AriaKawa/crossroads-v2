"""The tilled-earth ground texture (hibit-art/scene/earth.png, also Rat City's copy).

The original was soft, horizontally smeared noise: drawn at 2-3x on the home field and the Rat City
board, its specks came out wider than tall next to crisp square-pixel grass. This is a native-scale
pixel tile of the same size, palette and furrow rhythm: eight ridges lit from above, with clods, specks
and pebbles as hard square pixels. Everything wraps, so it tiles seamlessly both ways.
"""
import numpy as np

W, H, PERIOD = 256, 96, 12
# the original texture's own seven browns, darkest first
PAL = np.array([[74, 35, 41], [96, 45, 45], [115, 54, 47], [131, 62, 48], [150, 72, 49], [169, 86, 53],
                [190, 104, 61]], float)
# palette step down one ridge, from the trough: the upper slope faces the light, the lower slope turns away
PROFILE = [0, 2, 3, 4, 4, 5, 5, 3, 3, 2, 1, 0]


def earth(seed=11):
    rng = np.random.default_rng(seed)
    x = np.arange(W)
    rows = np.zeros((H, W), int)
    for k in range(H // PERIOD):
        # each ridge wanders a pixel or two, with frequencies that divide the tile width so it wraps
        p1, p2 = rng.uniform(0, 2 * np.pi, 2)
        wob = np.round(.7 * np.sin(2 * np.pi * 2 * x / W + p1) + .45 * np.sin(2 * np.pi * 7 * x / W + p2)).astype(int)
        for r in range(PERIOD):
            y = (k * PERIOD + r + wob) % H
            rows[y, x] = r
    idx = np.array(PROFILE)[rows]
    # clods: horizontal pairs one step lighter or darker
    for step, p in ((1, .09), (-1, .09)):
        m = rng.random((H, W)) < p
        m |= np.roll(m, 1, 1)
        idx = np.where(m, idx + step, idx)
    # soil lumps on the ridges: a lit top pair over a shaded pair, so each reads as a little clod
    lump = (rng.random((H, W)) < .03) & np.isin(rows, (3, 4, 5))
    for dy, dx, v in ((0, 0, 6), (0, 1, 5), (1, 0, 3), (1, 1, 2), (1, -1, 3)):
        idx = np.where(np.roll(np.roll(lump, dy, 0), dx, 1), v, idx)
    # bright specks on the lit slopes, dark pebbles (2x2) in the furrow faces
    lit = np.isin(rows, (2, 3, 4, 5, 6))
    idx = np.where(lit & (rng.random((H, W)) < .03), 6, idx)
    peb = (rng.random((H, W)) < .006) & np.isin(rows, (8, 9))
    peb = peb | np.roll(peb, 1, 1) | np.roll(peb, 1, 0) | np.roll(np.roll(peb, 1, 0), 1, 1)
    idx = np.where(peb, 0, idx)
    idx = np.clip(idx, 0, len(PAL) - 1)
    out = np.zeros((H, W, 4))
    out[..., :3] = PAL[idx]
    out[..., 3] = 255
    return out
