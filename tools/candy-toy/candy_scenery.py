"""Trees, ground, props, shop icons and villagers for CandyLand, drawn with
the same flat-colour-and-outline rules as the Simple (classic-toy) style.

Cotton-candy trees on candy-cane trunks, gumdrop pines with icing, lollipop
trees and licorice willows; pink sugar ground with a few sprinkles, chocolate
furrows, biscuit roads and chocolate-bar paving.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "classic-toy"))
from kit import SS, Canvas, Model, downsample, mix, render, tone  # noqa: E402
from scenery import bbox, fit  # noqa: E402,F401

from candy_models import C, sphere, striped  # noqa: E402

SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
SNOW = (246, 246, 252)
CANE = ((252, 246, 242), (222, 58, 78))
CLOUDS = {
    "Spring": [(250, 174, 204), (150, 200, 244), (198, 168, 238), (252, 204, 164)],
    "Summer": [(124, 184, 242), (244, 142, 186), (178, 138, 228), (252, 214, 112)],
    "Autumn": [(250, 166, 108), (238, 120, 140), (240, 186, 92), (196, 140, 214)],
    "Winter": [(170, 206, 246), (246, 176, 206), (204, 182, 240), (252, 214, 188)],
}
GUMPINE = {"Spring": (104, 200, 140), "Summer": (82, 186, 128), "Autumn": (90, 178, 130), "Winter": (92, 180, 150)}
RAINBOW = [(234, 74, 94), (248, 150, 76), (250, 212, 96), (110, 196, 120), (102, 156, 230), (168, 116, 214)]


def lighten(c, t=0.3):
    return mix(c, (255, 252, 250), t)


# ------------------------------------------------------------------ trees

def cane_trunk(c, cx, by, h, w):
    """A candy-cane trunk: white with diagonal red stripes."""
    c.rect(cx - w / 2, by - h, cx + w / 2, by, CANE[0], line=True)
    step = w * 1.5
    n = int(h / step) + 2
    for i in range(n):
        y = by - i * step
        c.clip_shade(lambda d, s, y=y: d.polygon([((cx - w / 2) * s, y * s), ((cx + w / 2) * s, (y - w * .8) * s),
                                                   ((cx + w / 2) * s, (y - w * .8 - step * .45) * s), ((cx - w / 2) * s, (y - step * .45) * s)], fill=255), CANE[1])


def puff(c, x, y, r, col):
    c.circle(x, y, r, col, line=True)


def over(c, top):
    """Lays canvas `top` over `c`, as if its shapes were drawn last, so its
    shading cannot spill onto what is underneath."""
    from PIL import ImageChops
    c.rgb.paste(top.rgb, (0, 0), top.mask)
    c.lines.paste(top.lines, (0, 0), top.mask)
    c.mask = ImageChops.lighter(c.mask, top.mask)
    c.m = ImageDraw.Draw(c.mask)
    c.l = ImageDraw.Draw(c.lines)
    c.d = ImageDraw.Draw(c.rgb)


def cloud(c, cx, cy, rx, ry, col, snow=False):
    """A cotton-candy crown: a cluster of puffs, shaded low-right, lit top-left."""
    base, c = c, Canvas(c.w, c.h)
    spots = [(-.52, .22, .5), (.52, .24, .5), (0, .36, .52), (-.3, -.25, .56), (.32, -.2, .54), (0, -.5, .5)]
    for dx, dy, r in spots:
        puff(c, cx + dx * rx, cy + dy * ry, r * (rx + ry) / 2, col)
    c.clip_shade(lambda d, s: d.ellipse([(cx - rx * .3) * s, (cy + ry * .05) * s, (cx + rx * 1.6) * s, (cy + ry * 1.9) * s], fill=255), tone(col, 1))
    c.clip_shade(lambda d, s: d.ellipse([(cx - rx * .7) * s, (cy - ry * .9) * s, (cx - rx * .15) * s, (cy - ry * .45) * s], fill=255), lighten(col, .4))
    if snow:
        for dx, dy, r in spots[3:]:
            x, y, rr = cx + dx * rx, cy + dy * ry, r * (rx + ry) / 2
            c.clip_shade(lambda d, s, x=x, y=y, rr=rr: d.ellipse([(x - rr) * s, (y - rr * 1.15) * s, (x + rr) * s, (y - rr * .1) * s], fill=255), SNOW)
    over(base, c)


def gumpine(c, cx, by, k, tiers=3, season="Summer", width=1.0):
    col = GUMPINE[season]
    cane_trunk(c, cx, by, 14 * k, 8 * k)
    h = 24 * k
    for i in range(tiers):
        y = by - 12 * k - i * 20 * k
        w = (33 - i * 7) * k * width
        top = (cx, y - h - 8 * k)
        c.polygon([top, (cx + w, y), (cx - w, y)], col, line=True)
        c.polygon([top, (cx + w, y), (cx, y)], tone(col, 1))
        # icing scallops along the bottom edge
        n = 4
        for j in range(n):
            x = cx - w + (j + .5) * 2 * w / n
            c.clip_shade(lambda d, s, x=x, y=y, r=w / n: d.ellipse([(x - r) * s, (y - r * .9) * s, (x + r) * s, (y + r * .5) * s], fill=255),
                         SNOW if (season == "Winter" or j % 2 == 0) else lighten(col, .6))
        if season == "Winter":
            c.polygon([top, (cx + w * .42, y - h * .58), (cx - w * .42, y - h * .58)], SNOW)
    # a gumdrop star on top
    ty = by - 12 * k - (tiers - 1) * 20 * k - h - 8 * k
    c.circle(cx, ty, 4.2 * k, (250, 212, 96), line=True)


def lolli(c, cx, by, k, col, season):
    c.rect(cx - 2.6 * k, by - 64 * k, cx + 2.6 * k, by, CANE[0], line=True)
    cy, r = by - 82 * k, 26 * k
    c.circle(cx, cy, r, col, line=True)
    # white swirl
    pts = []
    for i in range(70):
        t = i / 69
        a = t * 2.6 * 2 * math.pi
        rr = r * .9 * t
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    c.clip_shade(lambda d, s: d.line([(x * s, y * s) for x, y in pts], fill=255, width=int(5.5 * k * s), joint="curve"), (255, 250, 246))
    if season == "Winter":
        c.clip_shade(lambda d, s: d.ellipse([(cx - r * .8) * s, (cy - r * 1.1) * s, (cx + r * .8) * s, (cy - r * .55) * s], fill=255), SNOW)


def licorice(c, cx, by, k, season, v=0):
    cane_trunk(c, cx, by, 40 * k, 9 * k)
    cap = [(178, 120, 220), (238, 120, 168), (120, 170, 236)][v % 3]
    for i in range(7):
        x = cx - 39 * k + i * 13 * k
        col = RAINBOW[(i + v) % 6]
        L = (30, 40, 34, 44, 34, 40, 30)[i] * k
        c.stroke([(x, by - 66 * k), (x + 1.5 * k, by - 66 * k + L)], 7 * k, col)
    c.ellipse(cx, by - 70 * k, 46 * k, 24 * k, cap, line=True)
    c.clip_shade(lambda d, s: d.rectangle([(cx - 50 * k) * s, (by - 70 * k) * s, (cx + 50 * k) * s, (by - 40 * k) * s], fill=255), tone(cap, 1))
    c.clip_shade(lambda d, s: d.ellipse([(cx - 30 * k) * s, (by - 90 * k) * s, (cx - 8 * k) * s, (by - 80 * k) * s], fill=255), lighten(cap, .35))
    if season == "Winter":
        c.clip_shade(lambda d, s: d.ellipse([(cx - 36 * k) * s, (by - 97 * k) * s, (cx + 36 * k) * s, (by - 83 * k) * s], fill=255), SNOW)


def tree(c, kind, cx, by, k, season, v=0):
    """One tree with its base at (cx, by); k = 1 for a 128 x 140 forest cell."""
    cols = CLOUDS[season]
    col = cols[v % 4]
    snow = season == "Winter"
    if kind in ("pine", "bigpine", "slimpine"):
        gumpine(c, cx, by, k, 4 if kind == "bigpine" else 3, season, .72 if kind == "slimpine" else 1.0)
    elif kind == "round":
        cane_trunk(c, cx, by, 36 * k, 9 * k)
        cloud(c, cx, by - 70 * k, 38 * k, 32 * k, col, snow)
    elif kind == "small":
        cane_trunk(c, cx, by, 28 * k, 8 * k)
        cloud(c, cx, by - 54 * k, 28 * k, 24 * k, col, snow)
    elif kind == "twin":
        cane_trunk(c, cx - 12 * k, by, 38 * k, 8 * k)
        cane_trunk(c, cx + 18 * k, by, 24 * k, 7 * k)
        cloud(c, cx - 12 * k, by - 72 * k, 32 * k, 28 * k, col, snow)
        cloud(c, cx + 18 * k, by - 48 * k, 24 * k, 20 * k, cols[(v + 1) % 4], snow)
    elif kind == "tall":
        cane_trunk(c, cx, by, 30 * k, 8 * k)
        cloud(c, cx, by - 58 * k, 26 * k, 22 * k, col, False)
        cloud(c, cx, by - 86 * k, 20 * k, 17 * k, col, snow)
    elif kind == "lolli":
        lolli(c, cx, by, k, RAINBOW[(v * 2) % 6], season)
    elif kind == "willow":
        licorice(c, cx, by, k, season, v)


def tree_sprite(kind, season, w, h, k, v=0, outline=None, by=None):
    c = Canvas(w, h)
    tree(c, kind, w / 2, by if by is not None else h - 5 * k - 1, k, season, v)
    return c.finish(outline or max(0.9, 2.0 * k))


VILLAGE = [("round", 0), ("round", 1), ("small", 2), ("twin", 0), ("lolli", 0), ("tall", 3),
           ("pine", 0), ("slimpine", 0), ("round", 2), ("lolli", 1), ("bigpine", 0), ("willow", 0)]
FOREST = [[("round", 0), ("twin", 1), ("small", 2), ("tall", 3)],
          [("round", 1), ("lolli", 2), ("round", 3), ("willow", 1)],
          [("pine", 0), ("slimpine", 0), ("bigpine", 0), ("pine", 0)]]


def prop(c, kind, cx, by, k, season):
    snow = season == "Winter"
    if kind == "rock":  # rock candy
        for dx, h, w, col in ((-12, 22, 7, (150, 200, 246)), (0, 30, 8, (196, 160, 240)), (12, 20, 7, (130, 220, 200))):
            x = cx + dx * k
            c.polygon([(x - w * k, by), (x - w * k, by - h * .7 * k), (x, by - h * k), (x + w * k, by - h * .7 * k), (x + w * k, by)], col, line=True)
            c.polygon([(x, by - h * k), (x + w * k, by - h * .7 * k), (x + w * k, by), (x, by)], tone(col, 1))
            if snow:
                c.polygon([(x - w * k, by - h * .7 * k), (x, by - h * k), (x + w * k, by - h * .7 * k), (x, by - h * .6 * k)], SNOW)
    elif kind == "bush":  # gumdrops
        for dx, r, col in ((-11, 11, (234, 74, 94)), (10, 10, (110, 196, 120)), (0, 9, (250, 212, 96))):
            gumdrop(c, cx + dx * k, by - (0 if dx else 4) * k, r * k, col, snow)
    elif kind == "flowers":
        if snow:
            prop(c, "rock", cx, by, k * .7, season)
            return
        c.ellipse(cx, by - 5 * k, 22 * k, 7 * k, GUMPINE[season])
        for i, (dx, dy) in enumerate(((-13, -10), (3, -14), (15, -6))):
            peppermint(c, cx + dx * k, by + dy * k, 6.5 * k, RAINBOW[(i * 2) % 6])
    elif kind == "stump":  # cookie stack
        for i, col in enumerate(((214, 156, 92), (238, 206, 160), (196, 132, 76))):
            y = by - i * 7 * k
            c.ellipse(cx, y - 4 * k, 15 * k, 6 * k, col, line=True)
        top = SNOW if snow else (238, 206, 160)
        c.ellipse(cx, by - 18 * k, 15 * k, 6 * k, top, line=True)
        if not snow:
            for dx, dy in ((-6, -1), (4, 1), (1, -3)):
                c.circle(cx + dx * k, by - 18 * k + dy * k, 1.6 * k, (96, 58, 44))


def gumdrop(c, x, by, r, col, snow=False):
    c.polygon([(x - r, by), (x - r * .92, by - r * .7), (x - r * .55, by - r * 1.25), (x, by - r * 1.42),
               (x + r * .55, by - r * 1.25), (x + r * .92, by - r * .7), (x + r, by)], col, line=True)
    c.clip_shade(lambda d, s: d.rectangle([x * s, (by - 2 * r) * s, (x + r) * s, by * s], fill=255), tone(col, 1))
    c.clip_shade(lambda d, s: d.ellipse([(x - r * .6) * s, (by - r * 1.15) * s, (x - r * .2) * s, (by - r * .75) * s], fill=255), lighten(col, .5))
    if snow:
        c.clip_shade(lambda d, s: d.ellipse([(x - r) * s, (by - r * 1.6) * s, (x + r) * s, (by - r * .9) * s], fill=255), SNOW)


def peppermint(c, x, y, r, col):
    c.circle(x, y, r, (255, 250, 246), line=True)
    for i in range(4):
        a0 = i * math.pi / 2
        c.clip_shade(lambda d, s, a0=a0: d.pieslice([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], math.degrees(a0), math.degrees(a0) + 45, fill=255), col)


def forest_atlas(season):
    sheet = Image.new("RGBA", (512, 560))
    for row in range(4):
        for col in range(4):
            if row < 3:
                kind, v = FOREST[row][col]
                img = tree_sprite(kind, season, 128, 140, 1.0, v + row, by=134)
            else:
                c = Canvas(128, 140)
                prop(c, ["rock", "bush", "flowers", "stump"][col], 64, 134, 1.25, season)
                img = c.finish(1.9)
            sheet.alpha_composite(img, (col * 128, row * 140))
    return sheet


# ------------------------------------------------------------------ ground

SUGAR = {"Spring": (246, 198, 212), "Summer": (242, 182, 202), "Autumn": (248, 208, 176), "Winter": (236, 232, 246)}
SPRINKLES = [(255, 250, 246), (122, 196, 226), (250, 214, 110), (130, 204, 150), (196, 150, 226)]


def sprinkled(w, h, base, n, seed, cols=None, size=1.0):
    """A seamless tile of flat colour with a few sprinkles."""
    img = Image.new("RGBA", (w * SS, h * SS), base + (255,))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    cols = cols or SPRINKLES
    for i in range(n):
        x, y, a = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0, math.pi)
        col = cols[i % len(cols)]
        L = 2.2 * size
        for ox in (-w, 0, w):
            for oy in (-h, 0, h):
                X, Y = x + ox, y + oy
                p = [((X - L * math.cos(a)) * SS, (Y - L * math.sin(a)) * SS), ((X + L * math.cos(a)) * SS, (Y + L * math.sin(a)) * SS)]
                d.line(p, fill=col, width=int(1.5 * size * SS))
                for px, py in p:
                    rr = .75 * size * SS
                    d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col)
    return downsample(img)


def grass(season):
    base = SUGAR[season]
    if season == "Winter":
        cols = [(255, 255, 255), (206, 214, 240)]
    else:
        cols = [lighten(base, .6), tone(base, 1)] + [mix(c, base, .15) for c in SPRINKLES[1:]]
    return sprinkled(168, 168, base, 14, 7, cols)


def earth(season):
    """Chocolate furrows: 8 rows of 12 px, seamless both ways."""
    img = Image.new("RGBA", (256 * SS, 96 * SS))
    d = ImageDraw.Draw(img)
    dark, mid, hi = (98, 56, 42), (128, 76, 54), (156, 98, 68)
    if season == "Winter":
        dark, mid, hi = (196, 178, 210), (226, 216, 238), (244, 240, 250)
    for i in range(8):
        y = i * 12 * SS
        d.rectangle([0, y, 256 * SS, y + 12 * SS], fill=mid)
        d.rectangle([0, y + 1 * SS, 256 * SS, y + 5 * SS], fill=hi)
        d.rectangle([0, y + 9 * SS, 256 * SS, y + 12 * SS], fill=dark)
    return downsample(img)


BISCUIT = {"Spring": (236, 196, 136), "Summer": (234, 190, 128), "Autumn": (226, 176, 114), "Winter": (226, 214, 214)}


def road(season, size=52):
    base = BISCUIT[season]
    return sprinkled(size, size, base, 4 if size < 60 else 9, 3, [tone(base, 1), lighten(base, .45)], .9)


def packed(season):
    base = mix(BISCUIT[season], (196, 130, 84), .3)
    return sprinkled(96, 96, base, 12, 5, [tone(base, 1), lighten(base, .35)], .9)


def cobble(season):
    """Chocolate-bar paving: rounded squares with a lit top-left bevel."""
    base = (150, 92, 64) if season != "Winter" else (206, 196, 208)
    gap = (96, 56, 42) if season != "Winter" else (150, 132, 146)
    hi = lighten(base, .25)
    img = Image.new("RGBA", (96 * SS, 96 * SS), gap + (255,))
    d = ImageDraw.Draw(img)
    for row in range(4):
        off = 12 if row % 2 else 0
        for col in range(-1, 5):
            x, y = col * 24 + off, row * 24
            d.rounded_rectangle([(x + 1.5) * SS, (y + 1.5) * SS, (x + 22.5) * SS, (y + 22.5) * SS], radius=3 * SS, fill=tone(base, 1))
            d.rounded_rectangle([(x + 1.5) * SS, (y + 1.5) * SS, (x + 20) * SS, (y + 20) * SS], radius=3 * SS, fill=hi)
            d.rounded_rectangle([(x + 3.5) * SS, (y + 3.5) * SS, (x + 20.5) * SS, (y + 20.5) * SS], radius=2 * SS, fill=base)
    return downsample(img)


COCOA = {"Spring": (164, 110, 82), "Summer": (160, 104, 78), "Autumn": (166, 106, 74), "Winter": (232, 228, 242)}


def rockbed(season):
    """forestFloor: cocoa soil with a few sugar cubes and gumdrops."""
    W = 120
    base = COCOA[season]
    img = sprinkled(W, W, base, 10, 11, [tone(base, 1), lighten(base, .3)])
    c = Canvas(W, W)
    snow = season == "Winter"
    for x, y, s, col in ((34, 46, 15, (252, 236, 240)), (82, 36, 11, (236, 244, 252)), (76, 84, 17, (252, 240, 220)), (100, 64, 8, (252, 236, 240))):
        c.polygon([(x - s, y - s * .35), (x, y - s * .8), (x + s, y - s * .35), (x + s, y + s * .35), (x, y + s * .8), (x - s, y + s * .35)], col)
        c.polygon([(x, y), (x + s, y - s * .35), (x + s, y + s * .35), (x, y + s * .8)], tone(col, 1))
        c.polygon([(x - s, y - s * .35), (x, y - s * .8), (x + s, y - s * .35), (x, y)], SNOW if snow else lighten(col, .5))
    for x, y, col in ((28, 92, (234, 74, 94)), (56, 20, (110, 196, 120))):
        gumdrop(c, x, y, 7, col, snow)
    img.alpha_composite(c.finish(outline=1.0))
    return img


# ------------------------------------------------------------------ props

def lamp():
    c = Canvas(60, 120)
    c.rect(26, 40, 34, 112, CANE[0], line=True)
    for i in range(7):
        y = 112 - i * 11
        c.clip_shade(lambda d, s, y=y: d.polygon([(26 * s, y * s), (34 * s, (y - 6) * s), (34 * s, (y - 10) * s), (26 * s, (y - 4) * s)], fill=255), CANE[1])
    c.rect(18, 110, 42, 116, (222, 58, 78))
    c.ellipse(30, 30, 15, 15, (250, 214, 110), line=True)
    c.clip_shade(lambda d, s: d.ellipse([22 * s, 18 * s, 30 * s, 26 * s], fill=255), (255, 246, 210))
    c.polygon([(12, 30), (30, 8), (48, 30)], (234, 74, 94), line=True)
    c.circle(30, 9, 3.5, (255, 250, 246))
    return c.finish(1.8)


def flowers(season):
    c = Canvas(90, 70)
    leaf = GUMPINE["Summer" if season == "Winter" else season]
    c.ellipse(45, 54, 38, 11, leaf)
    for i, (dx, dy) in enumerate(((-26, -10), (-12, -20), (4, -12), (20, -20), (30, -8), (-2, -2))):
        peppermint(c, 45 + dx, 54 + dy, 7.5, RAINBOW[(i * 2 + (season == "Autumn")) % 6])
    return c.finish(1.8)


def crop(stage):
    """Lollipops growing in four stages: sprouts, small, medium, full swirls."""
    c = Canvas(110, 90)
    for i, x in enumerate((25, 55, 85)):
        by = 84 - (i % 2) * 4
        col = RAINBOW[(i * 2) % 6]
        if stage == 0:
            c.ellipse(x - 5, by - 7, 5, 8, (130, 204, 150))
            c.ellipse(x + 5, by - 7, 5, 8, tone((130, 204, 150), 1))
            continue
        h = [0, 22, 34, 44][stage]
        r = [0, 7, 10, 13][stage]
        c.rect(x - 1.6, by - h, x + 1.6, by, (255, 250, 246), line=True)
        c.circle(x, by - h - r + 2, r, col if stage >= 2 else (130, 204, 150), line=True)
        if stage >= 2:
            pts = []
            for j in range(40):
                t = j / 39
                a = t * 2.2 * 2 * math.pi
                pts.append((x + r * .85 * t * math.cos(a), by - h - r + 2 + r * .85 * t * math.sin(a)))
            c.clip_shade(lambda d, s, pts=pts: d.line([(px * s, py * s) for px, py in pts], fill=255, width=int(2.4 * s)), (255, 250, 246))
    return c.finish(1.8)


def bushes(kind, winter=False):
    """Gumdrop bushes: berries are red and pink drops, orchard lemon and orange."""
    c = Canvas(130, 90)
    if kind == "berries":
        cols = [(234, 74, 94), (244, 142, 186), (234, 74, 94)]
    elif kind == "orchard":
        cols = [(248, 150, 76), (250, 212, 96), (248, 150, 76)]
    else:
        cols = [(130, 204, 150)] * 3
    for (x, y, r), col in zip(((34, 84, 24), (96, 84, 24), (65, 76, 26)), cols):
        gumdrop(c, x, y, r, col, winter)
    return c.finish(1.9)


def undergrowth(season="Summer"):
    c = Canvas(80, 70)
    snow = season == "Winter"
    gumdrop(c, 28, 62, 17, (110, 196, 120), snow)
    gumdrop(c, 52, 64, 14, (178, 138, 228), snow)
    return c.finish(1.8)


def bench_model():
    """A wafer bench on candy-cane legs."""
    m = Model()
    m.box(-0.20, -0.04, 0.07, 0.20, 0.05, 0.09, (232, 184, 120), top=(240, 204, 150))
    m.box(-0.20, -0.06, 0.09, 0.20, -0.04, 0.17, (244, 160, 188))
    for x in (-0.17, 0.17):
        striped(m, x, 0.0, 0, 0.07, 0.012, (C["icing"], C["cherry"]), bands=3, n=6)
    return m


# ------------------------------------------------------------------ villagers

GINGER = (204, 138, 84)
JOB = {  # hat, scarf
    "berry-gatherer": ((178, 138, 228), (244, 142, 186)),
    "farmer": ((250, 212, 96), (110, 196, 120)),
    "fisherman": ((102, 156, 230), (250, 212, 96)),
    "hunter": ((234, 74, 94), (110, 196, 120)),
    "lumberjack": ((110, 196, 120), (234, 74, 94)),
    "wolf-den-worker": ((120, 110, 160), (150, 200, 246)),
}


def gingerbread(job, ref):
    """A gingerbread villager with icing buttons, a coloured hat and scarf."""
    hat, scarf = JOB[job]
    c = Canvas(60, 100)
    body = [(15, 94), (18, 70), (8, 62), (10, 54), (20, 54), (40, 54), (50, 54), (52, 62), (42, 70), (45, 94)]
    c.polygon(body, GINGER, line=True)
    c.polygon([(30, 54), (40, 54), (50, 54), (52, 62), (42, 70), (45, 94), (30, 94)], tone(GINGER, 1))
    c.rect(19, 54, 41, 60, scarf)
    for y in (68, 78):
        c.circle(30, y, 2.4, (255, 250, 246))
    c.circle(30, 38, 15, GINGER, line=True)
    c.clip_shade(lambda d, s: d.ellipse([33 * s, 28 * s, 52 * s, 58 * s], fill=255), tone(GINGER, 1))
    if job == "farmer":
        c.ellipse(30, 26, 22, 6, hat, line=True)
        c.ellipse(30, 21, 11, 8, hat, line=True)
    elif job == "fisherman":
        c.ellipse(30, 25, 18, 6, hat, line=True)
        c.ellipse(30, 22, 13, 9, hat)
    else:
        c.ellipse(30, 26, 15.5, 11, hat, line=True)
        c.rect(14.5, 26, 45.5, 30, hat)
        c.circle(30, 15, 3.5, (255, 250, 246))
    c.circle(25, 38, 1.8, (70, 46, 58))
    c.circle(35, 38, 1.8, (70, 46, 58))
    c.clip_shade(lambda d, s: d.arc([24 * s, 38 * s, 36 * s, 46 * s], 20, 160, fill=255, width=int(1.4 * s)), (255, 250, 246))
    return fit(c.finish(1.9), ref)
