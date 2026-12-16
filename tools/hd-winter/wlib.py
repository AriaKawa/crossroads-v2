"""Winter frames for the HD building sheets (hibit-art/buildings*/sprites.webp).

Each winter view is rebuilt from its summer frame S and the original winter frame W:
the old winter pixels stay only where snow belongs, everything else returns to summer
colours, and protrusions above the roof line (chimneys, finials, rooftop fruit) get
summer colours with a small snow cap.

Modes (per sprite, see modes/*.json):
  keep    W everywhere except protrusions
  eave    W above the first thick dark outline under the roof top
  pal:X   W above the run of roof-coloured pixels (palette X) from the roof top
  summer  S only (plus caps); combine with a "W" region for the roof
  mode+"+s" paints synthesized snow instead of W

Extra edits are [kind, polygon] pairs applied in order:
  S        restore summer            S~lo-hi  restore summer except hue lo-hi (sat >= 0.3)
  W        force the old winter      Scap     restore summer, then a 4 px snow cap per segment
  capN     snow on the first N px    topN     snow under the silhouette's top outline
  ctopN    bright snow band + shadow row for pale buildings
  panel    snow drifts on dark-blue solar panels
  snow     snow over the whole polygon
"""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

def frame(im, r):
    x, y, w, h = r
    return im[y:y + h, x:x + w].copy()


def lum(S):
    c = S[..., :3] / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    Y = c @ np.array([0.2126, 0.7152, 0.0722])
    f = np.where(Y > 0.008856, np.cbrt(Y), 7.787 * Y + 16 / 116)
    return 116 * f - 16


def hsv(a):
    rgb = a[..., :3] / 255
    mx = rgb.max(-1); mn = rgb.min(-1); df = mx - mn + 1e-9
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h = np.where(mx == r, ((g - b) / df) % 6, np.where(mx == g, (b - r) / df + 2, (r - g) / df + 4)) * 60
    return h, df / (mx + 1e-9), mx


def snowcol(S):
    t = np.clip((lum(S) - 30) / 55, 0, 1)
    lo = np.array([162, 182, 214.]); hi = np.array([248, 251, 255.])
    return lo + (hi - lo) * (t[..., None] ** 0.5)


def tops(mask):
    h = mask.shape[0]
    return np.where(mask.any(0), mask.argmax(0), h)


def eave_from(S, start, minroof=6, run=3, T=32):
    op = S[..., 3] > 128; L = lum(S); h, w = op.shape
    dark = (L < T) | ~op; ey = np.full(w, h)
    for x in range(w):
        y = int(start[x])
        if y >= h:
            continue
        while y < h and dark[y, x] and op[y, x]:
            y += 1
        lit = 0
        while y < h:
            if dark[y, x]:
                r = 0
                while y + r < h and dark[y + r, x]:
                    r += 1
                if lit >= minroof and r >= run:
                    ey[x] = y; break
                y += r
            else:
                lit += 1; y += 1
    return ey


PAL = {
    # hue ranges (degrees) that count as roof material
    "sb": [(60, 225), (45, 60, 0.35)],
    "cp": [(220, 345, 0.05, 0.36), (0, 360, 0, 0.62)],
}


def roof_run(S, start, ranges, dark_v=0.30, gap=3):
    op = S[..., 3] > 128; h, s, v = hsv(S); H, Wd = op.shape
    isroof = np.zeros_like(op)
    for r in ranges:
        lo, hi = r[0], r[1]; ms = r[2] if len(r) > 2 else 0.08; mv = r[3] if len(r) > 3 else 0
        isroof |= (h >= lo) & (h < hi) & (s >= ms) & (v >= mv)
    dk = (v < dark_v) & op
    isroof &= op & ~dk
    ey = np.zeros(Wd, int)
    for x in range(Wd):
        y = int(start[x])
        if y >= H:
            ey[x] = H; continue
        miss = 0; last = y
        while y < H and op[y, x]:
            if isroof[y, x]:
                miss = 0; last = y
            elif not dk[y, x]:
                miss += 1
                if miss > gap:
                    break
            y += 1
        ey[x] = last + 1
    return ey


def fix(S, W, mode="eave", extra=None, prot_frac=0.2, cap=4):
    op = S[..., 3] > 128; h, w = op.shape; yy = np.arange(h)[:, None]
    outline = lum(S) < 26
    synth = mode.endswith("+s")
    base = mode[:-2] if synth else mode
    k = max(5, int(w * prot_frac))
    body = ndi.binary_opening(op, np.ones((1, k)))
    body = ndi.binary_opening(body, np.ones((3, 1))) & op
    tb = tops(body)
    prot = op & ~body & (yy < tb[None, :])
    if base == "summer":
        allow = np.zeros_like(op)
    elif base == "keep":
        allow = op.copy()
    elif base.startswith("pal:"):
        ey = roof_run(S, tb, PAL[base[4:]]); ey = ndi.median_filter(ey, 5)
        allow = op & (yy < ey[None, :])
    elif base == "eave":
        ey = eave_from(S, tb); ey = ndi.percentile_filter(ey, 75, size=11); ey = ndi.median_filter(ey, 5)
        allow = op & (yy < ey[None, :])
    else:
        raise ValueError(mode)
    allow &= ~prot
    out = S.copy()
    sc = snowcol(S)
    if synth:
        m = allow & ~outline; out[m, :3] = sc[m]
    else:
        out[allow] = W[allow]
    if prot.any():
        dep = np.zeros((h, w), int); run = np.zeros(w, int)
        for y in range(h):
            run = np.where(op[y] & ~outline[y], run + 1, np.where(op[y], run, 0)); dep[y] = run
        capm = prot & ~outline & (dep >= 1) & (dep <= cap)
        out[capm, :3] = sc[capm]
    for kind, poly in (extra or []):
        msk = Image.new("L", (w, h), 0); ImageDraw.Draw(msk).polygon([tuple(p) for p in poly], fill=255)
        msk = np.array(msk) > 0
        if kind == "S":
            out[msk] = S[msk]
        elif kind.startswith("S~"):
            # restore summer except pixels in hue range lo-hi with sat>=0.3 (e.g. canvas that should stay snowy)
            lo, hi = map(float, kind[2:].split("-"))
            hh, ss, vv = hsv(S)
            ex = (hh >= lo) & (hh < hi) & (ss >= 0.3)
            out[msk & ~ex] = S[msk & ~ex]
        elif kind == "W":
            out[msk & op] = W[msk & op]
        elif kind == "Scap":
            out[msk] = S[msk]
            dep = np.zeros((h, w), int); run = np.zeros(w, int)
            for y in range(h):
                run = np.where(op[y] & ~outline[y], run + 1, np.where(op[y], run, 0)); dep[y] = run
            capm = msk & ~outline & (dep >= 1) & (dep <= cap)
            out[capm, :3] = sc[capm]
        elif kind.startswith("cap"):
            n = int(kind[3:] or 6)
            for x in range(w):
                col = np.nonzero(msk[:, x] & op[:, x] & ~outline[:, x])[0]
                if len(col):
                    y0 = col[0]
                    sel = col[col < y0 + n]
                    out[sel, x, :3] = sc[sel, x]
        elif kind.startswith("panel"):
            # snow drifts on dark-blue solar panels: upper part of every vertical panel run
            frac = float(kind[5:] or 0.55)
            hh, ss, vv = hsv(S)
            inner = ndi.binary_erosion(S[..., 3] >= 245, np.ones((7, 7)))
            pan = msk & inner & (hh >= 205) & (hh < 250) & (ss > 0.3) & (vv < 0.8) & (vv > 0.22)
            pan = ndi.binary_closing(pan, np.ones((3, 1))) & op
            Ls = lum(S)
            for x in range(w):
                ys = np.nonzero(pan[:, x])[0]
                if not len(ys):
                    continue
                runs = np.split(ys, np.nonzero(np.diff(ys) > 1)[0] + 1)
                for r in runs:
                    if len(r) < 3:
                        continue
                    k2 = max(2, int(round(len(r) * frac)))
                    for yy2 in r[:k2]:
                        t = min(1.0, max(0.0, (Ls[yy2, x] - 10) / 60))
                        out[yy2, x, :3] = np.array([214, 226, 246.]) + np.array([36, 26, 9.]) * t
                    yb = r[k2] if k2 < len(r) else None
                    if yb is not None:
                        out[yb, x, :3] = out[yb, x, :3] * 0.8
        elif kind.startswith("ctop"):
            Ls = lum(S)
            # visible snow cap for pale buildings: bright snow band under the top outline + a cool shadow row
            n = int(kind[4:] or 4)
            for x in range(w):
                y = 0
                while y < h and not op[y, x]:
                    y += 1
                while y < h and op[y, x] and (Ls[y, x] < 48 or S[y, x, 3] < 245):
                    y += 1
                if y >= h or not msk[y, x]:
                    continue
                band = [yy2 for yy2 in range(y, min(h, y + n)) if S[yy2, x, 3] >= 245 and Ls[yy2, x] >= 48]
                for i, yy2 in enumerate(band):
                    t = min(1.0, max(0.0, (Ls[yy2, x] - 30) / 55))
                    out[yy2, x, :3] = np.array([236, 243, 255.]) + np.array([16, 10, 0.]) * t
                yb = y + n
                if yb < h and S[yb, x, 3] >= 245 and Ls[yb, x] >= 48:
                    out[yb, x, :3] = out[yb, x, :3] * np.array([0.80, 0.87, 0.97])
        elif kind.startswith("top"):
            # snow on the first N material pixels under the silhouette's top outline (real upward surfaces only)
            n = int(kind[3:] or 3)
            for x in range(w):
                y = 0
                while y < h and not op[y, x]:
                    y += 1
                while y < h and op[y, x] and outline[y, x]:
                    y += 1
                for yy2 in range(y, min(h, y + n)):
                    if msk[yy2, x] and op[yy2, x] and not outline[yy2, x]:
                        out[yy2, x, :3] = sc[yy2, x]
        elif kind == "snow":
            m = msk & op & ~outline; out[m, :3] = sc[m]
    return out


def spec(modes, key, default):
    m = modes.get(key, default)
    if isinstance(m, str):
        return m, None
    return m[0], m[1]
