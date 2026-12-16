"""Shared helpers for the sprite fixes: sheet I/O, frame packing and pixel-art edits.

Every sheet is rebuilt from the art as it was at SOURCE_REV, so running the scripts again gives the same result.
"""
import io
import json
import os
import subprocess

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SOURCE_REV = "850cc17"


def git_bytes(rel, rev=SOURCE_REV):
    return subprocess.run(["git", "-C", ROOT, "show", f"{rev}:{rel}"], check=True, capture_output=True).stdout


def load_sheet(variant):
    rel = f"hibit-art/{variant}/"
    d = json.loads(git_bytes(rel + "sprites.json"))
    im = np.array(Image.open(io.BytesIO(git_bytes(rel + "sprites.webp"))).convert("RGBA")).astype(float)
    return rel, d, im


def save_sheet(rel, d, im):
    """Lossless WebP, keeping the JSON layout (compact or default) the file had."""
    Image.fromarray(np.clip(np.rint(im), 0, 255).astype("uint8"), "RGBA").save(
        os.path.join(ROOT, rel, "sprites.webp"), "WEBP", lossless=True, quality=100, method=6)
    compact = git_bytes(rel + "sprites.json").startswith(b'{"shared":{')
    with open(os.path.join(ROOT, rel, "sprites.json"), "w") as f:
        json.dump(d, f, separators=(",", ":") if compact else None)


def load_png(rel, rev=SOURCE_REV):
    return np.array(Image.open(io.BytesIO(git_bytes(rel, rev))).convert("RGBA")).astype(float)


def save_png(rel, t):
    Image.fromarray(np.clip(np.rint(t), 0, 255).astype("uint8"), "RGBA").save(os.path.join(ROOT, rel), optimize=True)


def crop(im, r):
    x, y, w, h = r
    return im[y:y + h, x:x + w].copy()


def put(im, d, group, key, t):
    """Write a frame back in place when it keeps its size; otherwise the caller must use append."""
    x, y, w, h = d[group][key]
    assert t.shape[:2] == (h, w), (group, key, t.shape, (w, h))
    im[y:y + h, x:x + w] = t


def append(im, d, frames):
    """Pack frames ({(group, key): tile}) in rows under the sheet and point the JSON at them.
    Their old cells are cleared so the sheet holds no dead art."""
    for (g, k) in frames:
        if k in d.get(g, {}):
            x, y, w, h = d[g][k]
            im[y:y + h, x:x + w] = 0
    W = im.shape[1]; x = y = rowh = 0; rects = []
    for (g, k), t in sorted(frames.items(), key=lambda it: -it[1].shape[0]):
        h, w = t.shape[:2]
        if x + w > W:
            x = 0; y += rowh + 2; rowh = 0
        rects.append((g, k, t, x, y)); x += w + 2; rowh = max(rowh, h)
    top = im.shape[0] + 2
    out = np.zeros((top + y + rowh, W, 4)); out[:im.shape[0]] = im
    for g, k, t, rx, ry in rects:
        h, w = t.shape[:2]
        out[top + ry:top + ry + h, rx:rx + w] = t
        d.setdefault(g, {})[k] = [rx, top + ry, w, h]
    return out


# ---- colour helpers -------------------------------------------------------------------------------

def luma(t):
    return t[..., :3] @ np.array([0.299, 0.587, 0.114])


def opaque(t, thr=40):
    return t[..., 3] > thr


def outline_color(t):
    """The sprite's own outline ink: the median of the darkest quarter of its silhouette-edge pixels."""
    m = opaque(t)
    edge = m & ~ndi.binary_erosion(m, border_value=0)
    px = t[edge][:, :3]
    if len(px) == 0:
        return np.array([40, 30, 40.])
    l = luma(px[None])[0]
    dark = px[l <= np.percentile(l, 25)]
    return np.median(dark, 0)


def reoutline(t, region, ink=None):
    """Give pixels in `region` that now sit on the silhouette edge the outline ink."""
    ink = outline_color(t) if ink is None else ink
    m = opaque(t)
    edge = m & ~ndi.binary_erosion(m, border_value=0) & region
    t[edge, :3] = ink
    t[edge, 3] = 255
    return t


# ---- clipping fixes -------------------------------------------------------------------------------

def _runs(v):
    """[start, end] (inclusive) of each run of True in a 1-D mask."""
    runs = []; s = None
    for i, on in enumerate(v):
        if on and s is None:
            s = i
        if not on and s is not None:
            runs.append((s, i - 1)); s = None
    if s is not None:
        runs.append((s, len(v) - 1))
    return runs


def _round_top(t, ink, radius):
    m = opaque(t)
    carved = np.zeros(m.shape, bool)
    for a, b in _runs(m[0]):
        n = b - a + 1
        r = radius or max(2, min(6, n // 3))
        if n < 3:
            carved[0, a:b + 1] = True
            continue
        for y in range(r):
            for x in range(a, a + r):
                if (x - (a + r - .5)) ** 2 + (y - (r - .5)) ** 2 > r * r:
                    carved[y, x] = True
            for x in range(b - r + 1, b + 1):
                if (x - (b - r + .5)) ** 2 + (y - (r - .5)) ** 2 > r * r:
                    carved[y, x] = True
    t[carved] = 0
    m = opaque(t)
    rim = np.zeros(m.shape, bool)
    rim[0] = m[0]                                            # the cut itself
    near = ndi.binary_dilation(carved, iterations=1) & m     # the carved corners
    rim |= near & ~ndi.binary_erosion(np.pad(m, 1), border_value=0)[1:-1, 1:-1]
    t[rim, :3] = ink
    t[rim, 3] = 255
    return t


def round_clipped(t, sides="LRT", radius=None):
    """Finish a silhouette that the frame cuts flat, inside the same frame: on each cut side the corners of
    every cut run are carved to a quarter circle and the cut gets the sprite's outline ink."""
    t = t.copy()
    ink = outline_color(t)
    turns = {"T": 0, "L": -1, "R": 1, "B": 2}
    for side in sides:
        k = turns[side]
        r = np.rot90(t, k).copy()
        if opaque(r)[0].sum() > 1:
            r = _round_top(r, ink, radius)
        t = np.rot90(r, -k).copy()
    return t
