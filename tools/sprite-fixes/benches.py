"""Benches: the CandyLand, Cyberpunk and Future HD benches, plus small pixel side views to match.

The three themed bench-hd sheets were per-pixel recolours whose highlight lines came out broken and jagged.
They are rebuilt here from the clean base wooden bench: every pixel's brightness is mapped onto the theme's
tone ramp, so plank edges stay as smooth as the original, and the brightest plank edges take the theme's
glaze (strawberry on chocolate, neon on metal).

The 48x45 pixel benches (shown only until bench-hd has loaded, or where it is not used) had crude angled
blobs for their side and back views. Those are now area-downsampled from the matching bench-hd view.
"""
import numpy as np
from PIL import Image

from fixlib import load_png, save_png, luma, opaque

HD_VIEWS = {"S": [0, 0, 111, 83], "N": [113, 0, 111, 79], "W": [226, 0, 52, 103], "E": [280, 0, 51, 103]}

THEMES = {
    # dark -> light tone ramp, then the glaze colour for the brightest edges
    "candyland": ([[46, 20, 14], [84, 40, 24], [118, 62, 36], [150, 86, 50], [178, 112, 70]], [255, 170, 196]),
    "cyberpunk": ([[22, 22, 32], [44, 46, 60], [66, 70, 88], [92, 98, 118], [118, 126, 148]], [92, 236, 255]),
    "future": ([[70, 84, 102], [170, 184, 198], [214, 224, 232], [236, 242, 247], [250, 252, 254]], [120, 226, 255]),
}


def themed(base, theme):
    ramp, glaze = THEMES[theme]
    ramp = np.array(ramp, float); glaze = np.array(glaze, float)
    t = base.copy()
    m = opaque(t)
    l = luma(t)
    lo, hi = np.percentile(l[m], 2), np.percentile(l[m], 99.5)
    x = np.clip((l - lo) / (hi - lo), 0, 1)
    pos = x * (len(ramp) - 1)
    i = np.clip(np.floor(pos).astype(int), 0, len(ramp) - 2)
    f = (pos - i)[..., None]
    rgb = ramp[i] * (1 - f) + ramp[i + 1] * f
    g = np.clip((x - 0.80) / 0.14, 0, 1)[..., None]            # only the brightest plank edges
    rgb = rgb * (1 - g) + glaze * g
    t[..., :3] = np.where(m[..., None], rgb, t[..., :3])
    return t


def pixel_view(hd_view, width, frame=(45, 48), ink=None):
    """Area-downsample an HD bench view so its visible width is `width` px, harden the alpha and outline it,
    then place it bottom-centred in a 48x45 frame (one row of padding below, like the other benches)."""
    img = Image.fromarray(np.clip(hd_view, 0, 255).astype("uint8"), "RGBA")
    bbox = img.getbbox(); img = img.crop(bbox)
    scale = width / img.width
    w, h = max(1, round(img.width * scale)), max(1, round(img.height * scale))
    # premultiplied box downsample keeps edges from going dark
    pre = np.array(img).astype(float); pre[..., :3] *= pre[..., 3:] / 255
    small = np.array(Image.fromarray(pre.astype("uint8"), "RGBA").resize((w, h), Image.BOX)).astype(float)
    a = small[..., 3]
    small[..., :3] = np.where(a[..., None] > 0, small[..., :3] * 255 / np.maximum(a[..., None], 1), 0)
    small[..., 3] = np.where(a > 110, 255, 0)
    out = np.zeros((frame[0], frame[1], 4))
    y0 = frame[0] - 2 - h; x0 = (frame[1] - w) // 2
    out[y0:y0 + h, x0:x0 + w] = small
    from fixlib import reoutline
    return reoutline(out, np.ones(out.shape[:2], bool), ink)


def build():
    base = load_png("hibit-art/scene/bench-hd.png")
    sheets = {"scene": base}
    for theme in THEMES:
        sheets[theme] = themed(base, theme)
        save_png(f"hibit-art/{theme}/bench-hd.png", sheets[theme])
    return sheets


def pixel_benches(sheet, reference_width, ink=None):
    """Pixel benchN/E/W frames from a bench-hd sheet; the side views keep the side/front width ratio of the HD art."""
    out = {}
    sw = HD_VIEWS["S"][2]
    for view in ("N", "W", "E"):
        x, y, w, h = HD_VIEWS[view]
        v = sheet[y:y + h, x:x + w]
        vis = Image.fromarray(np.clip(v, 0, 255).astype("uint8"), "RGBA").getbbox()
        width = max(4, round(reference_width * (vis[2] - vis[0]) / sw))
        out["bench" + view] = pixel_view(v, width, ink=ink)
    return out
