"""Replace the flat placeholder wolves with Rat City's painted wolf.

Rat City already ships a detailed 58x48 wolf (standing, fallen and two walk frames per season) drawn to the
same canvas and baseline as the Pixel V2 slot. This script:
- puts its frames into the Pixel V2 base (animal/, scene/wolf.png and the Spring/Autumn/Winter sheets);
- gives every winter wolf a pale grey winter coat instead of the tan summer-to-brown shift;
- recolours it as a green-apple gummy wolf for CandyLand, to sit beside the pink gummy deer.
"""
import io
import json

import numpy as np
from PIL import Image

from fixlib import git_bytes, save_png, luma, opaque, crop, put

RAT = "rat-city/hibit-art/village-sprites"


def rat_frames():
    d = json.loads(git_bytes(RAT + ".json"))
    im = np.array(Image.open(io.BytesIO(git_bytes(RAT + ".png"))).convert("RGBA")).astype(float)
    return d, im


def winter_coat(t):
    """Thicker, paler winter fur: lift the mid tones and cool them toward blue-grey; keep the darkest ink."""
    t = t.copy()
    m = opaque(t)
    l = luma(t)
    lift = np.clip((l - 45) / 150, 0, 1)                     # outline and deep shadow stay put
    grey = l[..., None] * np.array([0.97, 1.0, 1.07])
    rgb = t[..., :3] * (1 - 0.55 * lift[..., None]) + grey * 0.55 * lift[..., None]
    rgb = rgb + lift[..., None] * 26
    t[..., :3] = np.where(m[..., None], np.clip(rgb, 0, 255), t[..., :3])
    return t


GUMMY = np.array([[22, 74, 40], [38, 118, 52], [58, 152, 60], [88, 184, 70], [126, 210, 84],
                  [164, 228, 104], [204, 242, 150], [238, 252, 206.]])


def gummy(t):
    """Green-apple gummy: each of the wolf's grey tones maps by rank onto a candy-green ramp, with a sugar glint
    on the top-lit back."""
    t = t.copy()
    m = opaque(t)
    l = luma(t)
    tones = np.unique(np.round(l[m]))
    rank = np.searchsorted(tones, np.round(l)) / max(1, len(tones) - 1)
    x = rank * (len(GUMMY) - 1)
    i = np.clip(np.floor(x).astype(int), 0, len(GUMMY) - 2)
    f = (x - i)[..., None]
    rgb = GUMMY[i] * (1 - f) + GUMMY[i + 1] * f
    t[..., :3] = np.where(m[..., None], rgb, t[..., :3])
    # sugar glints: the top pixel of each lit column run along the back
    h, w = m.shape
    for x0 in range(2, w - 2, 5):
        ys = np.where(m[:, x0])[0]
        if len(ys) > 3 and rank[ys[1], x0] > .45:
            t[ys[1], x0, :3] = [250, 255, 236]
    return t


def frames():
    """Rat City's Summer wolf frames, and the Spring/Autumn/Winter sets used for Pixel V2."""
    rd, rim = rat_frames()
    summer = {k: crop(rim, rd["Summer"][k]) for k in ("animal-wolf", "animal-wolf-fallen", "wolf-step-0", "wolf-step-1")}
    season = {s: {k: crop(rim, rd[s][k]) for k in summer} for s in ("Spring", "Autumn")}
    season["Winter"] = {k: winter_coat(t) for k, t in summer.items()}
    season["Summer"] = summer
    return season


def base(seasonal, manifest):
    """Pixel V2: the summer PNGs, plus each season's sheet (seasonal: {season: array}, edited in place)."""
    w = frames()
    save_png("hibit-art/animal/animal-wolf.png", w["Summer"]["animal-wolf"])
    save_png("hibit-art/animal/animal-wolf-fallen.png", w["Summer"]["animal-wolf-fallen"])
    save_png("hibit-art/scene/wolf.png", w["Summer"]["animal-wolf"])
    for s, sheet in seasonal.items():
        for slot, key in (("animal-wolf", "animal-wolf"), ("animal-wolf-fallen", "animal-wolf-fallen"), ("wolf", "animal-wolf")):
            x, y, ww, h = manifest["slots"][slot][s]
            sheet[y:y + h, x:x + ww] = w[s][key]


def rat_city():
    """Rat City's own winter wolf gets the same winter coat."""
    rd, rim = rat_frames()
    for k, t in frames()["Winter"].items():
        x, y, w, h = rd["Winter"][k]
        rim[y:y + h, x:x + w] = t
    save_png(RAT + ".png", rim)


def candyland(d, im):
    w = frames()["Summer"]
    for key, src in (("animal-wolf", "animal-wolf"), ("wolf", "animal-wolf"), ("animal-wolf-fallen", "animal-wolf-fallen")):
        put(im, d, "shared", key, gummy(w[src]))
