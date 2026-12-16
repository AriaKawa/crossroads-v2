"""Future scenery: the flowers were blocky white smears and the undergrowth a blurry green blob.

- flowers: a tidy clump of five-petal blooms (white with cyan hearts; pink in spring, amber in autumn)
  on fine stems, outlined like the rest of the set;
- undergrowth: the dome of Future's own clipped topiary, drawn down to a low hedge-bush, so it shares the
  topiary's leaf texture and light.
"""
import numpy as np
from PIL import Image

from fixlib import crop, put, reoutline, opaque
import seasons

INK = np.array([34, 58, 52.])
STEM = [(58, 128, 62), (92, 168, 76)]
PETALS = {"Summer": [(250, 252, 253), (206, 220, 230)], "Spring": [(255, 222, 236), (228, 168, 196)],
          "Autumn": [(250, 206, 120), (214, 150, 66)]}
HEART = {"Summer": (70, 206, 238), "Spring": (255, 214, 90), "Autumn": (176, 84, 40)}


def flowers(season, size=(25, 29)):
    from scipy import ndimage as ndi
    t = np.zeros((size[0], size[1], 4))
    petal, shade = PETALS[season]
    blooms = [(5, 11), (14, 6), (23, 10), (9, 17), (19, 16)]        # centres (x, y)
    for x, y in blooms:                                               # stems with a leaf
        for yy in range(y + 2, 23):
            t[yy, x] = (*STEM[0], 255)
        t[y + 5, x + 1] = (*STEM[1], 255); t[y + 6, x + 2] = (*STEM[1], 255); t[y + 6, x + 1] = (*STEM[0], 255)
    t[22, 2:27] = (*STEM[0], 255); t[21, 3:26:3] = (*STEM[1], 255); t[21, 4:26:5] = (*STEM[0], 255)
    petals = np.zeros(t.shape[:2], bool)
    shape = [(-1, -2), (0, -2), (1, -2), (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1), (-2, 0), (-1, 0), (1, 0), (2, 0),
             (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (-1, 2), (1, 2)]
    for x, y in blooms:
        for dx, dy in shape:
            t[y + dy, x + dx] = (*(shade if dy + dx > 1 else petal), 255)
            petals[y + dy, x + dx] = True
        t[y, x] = (*HEART[season], 255)
        t[y - 1, x - 1] = (*petal, 255)
    ring = ndi.binary_dilation(petals) & ~petals                      # outline the blooms only
    t[ring] = (*INK, 255)
    return t


def undergrowth(d, im, size):
    cell = crop(im, d["shared"]["redwood-6"])                          # the low dome topiary
    h, s, v = seasons.hsv(cell)
    green = opaque(cell) & (h > 55) & (h < 160) & (s > .2)
    rows = np.where(green.any(1))[0]; cols = np.where(green.any(0))[0]
    from scipy import ndimage as ndi
    lab, n = ndi.label(green)
    green = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)       # just the dome, not trunk flecks
    rows = np.where(green.any(1))[0]; cols = np.where(green.any(0))[0]
    dome = cell[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1].copy()
    dome[~green[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]] = 0
    H, W = size
    w = W - 2; hgt = max(4, round(dome.shape[0] * w / dome.shape[1] * .85))
    pre = dome.copy(); pre[..., :3] *= pre[..., 3:] / 255
    small = np.array(Image.fromarray(np.clip(pre, 0, 255).astype("uint8"), "RGBA").resize((w, hgt), Image.BOX)).astype(float)
    a = small[..., 3]
    small[..., :3] = np.where(a[..., None] > 0, small[..., :3] * 255 / np.maximum(a[..., None], 1), 0)
    small[..., 3] = np.where(a > 100, 255, 0)
    out = np.zeros((H, W, 4)); out[H - 1 - hgt:H - 1, 1:1 + w] = small
    return reoutline(out, np.ones(out.shape[:2], bool), INK)


def fix(d, im):
    fl = d["shared"]["flowers"]; ug = d["shared"]["undergrowth"]
    bush = undergrowth(d, im, (ug[3], ug[2]))
    put(im, d, "shared", "flowers", flowers("Summer", (fl[3], fl[2])))
    put(im, d, "shared", "undergrowth", bush)
    for s in ("Spring", "Autumn"):
        put(im, d, s, "flowers", flowers(s, (fl[3], fl[2])))
        put(im, d, s, "undergrowth", seasons.to_spring(bush, None, seed=5, blossoms=False) if s == "Spring" else seasons.to_autumn(bush))
