"""Brush tiles that broke from their set's tile style.

- Base ui-tile-paver: a dark full-bleed ground with an oversized shed; now the olive tile ground of the
  other base tiles with the paver's yard drawn down to the same size as their buildings.
- Cyberpunk ui-tile-forest / ui-tile-timber: a muddy teal square with a generic tree; now Cyberpunk's own
  tile ground with its own oak (forest) and pine (timber).
"""
import numpy as np

from fixlib import crop, put, opaque, load_png, save_png
from benches import pixel_view


def clean_ground(tile, top=14, bottom=52, period=12):
    """The tile's ground with its subject removed: rows below the clean top band repeat that band's texture."""
    g = tile.copy()
    for y in range(top, bottom):
        g[y] = tile[1 + (y - top) % period]
    return g


def place(ground, sprite, bottom, cx=30, shadow=False):
    t = ground.copy()
    if shadow:
        yy, xx = np.mgrid[0:t.shape[0], 0:t.shape[1]]
        sh = ((xx - cx - 2) / 11.5) ** 2 + ((yy - bottom + 1) / 3.2) ** 2 <= 1
        t[sh, :3] *= .72
    m = opaque(sprite)
    ys, xs = np.where(m)
    h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
    y0 = bottom - h; x0 = cx - w // 2
    s = sprite[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sm = opaque(s)
    region = t[y0:y0 + h, x0:x0 + w]
    region[sm] = s[sm]
    return t


def base_paver():
    house = load_png("hibit-art/ui/ui-tile-house.png")
    ground = clean_ground(house)
    paver = pixel_view(load_png("hibit-art/scene/paver.png"), 38, frame=(60, 60))
    save_png("hibit-art/ui/ui-tile-paver.png", place(ground, paver, 48))


def cyberpunk(d, im):
    ground = clean_ground(crop(im, d["shared"]["ui-tile-house"]), bottom=59)
    put(im, d, "shared", "ui-tile-forest", place(ground, crop(im, d["shared"]["oak"]), 51, shadow=True))
    put(im, d, "shared", "ui-tile-timber", place(ground, crop(im, d["shared"]["pine"]), 53, shadow=True))


def snow_to_bottom(tile):
    """Winter brush tiles whose snow stops two-thirds down at a hard line above bare dirt: the snowy rows
    continue to the bottom edge, repeating with the texture's own row rhythm (the empty plot's furrows)."""
    t = tile.copy()
    lum = t[..., :3].mean(-1).mean(1)
    snowy = lum > lum.max() - 40
    cut = int(np.argmax(~snowy[5:]) + 5) if (~snowy[5:]).any() else len(lum)
    if cut >= len(lum) - 1:
        return t
    band = t[1:cut]
    # the period of the snowy rows' brightness pattern (1 for plain noise)
    x = lum[1:cut] - lum[1:cut].mean()
    best, period = 0, 1
    for p in range(3, min(16, len(x) // 2)):
        c = (x[:-p] * x[p:]).mean() / (x.var() + 1e-9)
        if c > best + .15:
            best, period = c, p
    span = (len(band) // period) * period or len(band)
    for y in range(cut, t.shape[0]):
        t[y] = band[len(band) - span + (y - cut) % span]
    return t
