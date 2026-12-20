"""Trees, ground, props, shop icons and villagers for the Classic toy village."""
import json
import math

import numpy as np
from PIL import Image

from kit import Canvas, P, SS, Model, flat_tile, mix, render, tone

SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
CROWNS = {
    "Spring": [P["fresh"], (128, 184, 92), (164, 204, 110), (120, 176, 100)],
    "Summer": [P["leaf"], P["green"], (124, 164, 80), (96, 150, 92)],
    "Autumn": [P["orange"], P["mustard"], (204, 84, 60), (184, 112, 52)],
}
PINE = {"Spring": (72, 136, 88), "Summer": (60, 124, 82), "Autumn": (62, 118, 80), "Winter": (58, 112, 88)}


def lighten(c, t=0.28):
    return mix(c, (255, 252, 236), t)


# ------------------------------------------------------------------ trees

def trunk(c, cx, by, h, w, color=None):
    color = color or P["bark"]
    c.rect(cx - w / 2, by - h, cx + w / 2, by, color)
    c.rect(cx, by - h, cx + w / 2, by, tone(color, 2))


def crown(c, cx, cy, rx, ry, col):
    c.ellipse(cx, cy, rx, ry, col, line=True)
    c.clip_shade(lambda d, s: d.ellipse([(cx - rx * .55) * s, (cy - ry * .05) * s, (cx + rx * 1.5) * s, (cy + ry * 1.9) * s], fill=255), tone(col, 2))
    c.clip_shade(lambda d, s: d.ellipse([(cx - rx * .62) * s, (cy - ry * .66) * s, (cx - rx * .18) * s, (cy - ry * .24) * s], fill=255), lighten(col))


def dots(c, pts, r, col):
    for x, y in pts:
        c.circle(x, y, r, col)


def bare(c, cx, by, k, spread=1.0):
    """A winter tree: a trunk that forks twice, with twigs off each branch."""
    col = P["bark"]
    s = spread
    top = (cx + 2 * k, by - 96 * k)
    fork = (cx, by - 44 * k)
    c.stroke([(cx, by), fork], 8 * k, col)
    left = (cx - 30 * k * s, by - 84 * k)
    right = (cx + 32 * k * s, by - 76 * k)
    mid = (cx - 6 * k, by - 70 * k)
    c.stroke([fork, mid, top], 6 * k, col)
    c.stroke([fork, (cx - 14 * k * s, by - 62 * k), left], 5 * k, col)
    c.stroke([(cx + 1 * k, by - 54 * k), (cx + 18 * k * s, by - 62 * k), right], 5 * k, col)
    twigs = [((cx - 14 * k * s, by - 62 * k), (cx - 34 * k * s, by - 62 * k)),
             ((cx + 18 * k * s, by - 62 * k), (cx + 22 * k * s, by - 88 * k)),
             (mid, (cx - 22 * k * s, by - 98 * k)),
             ((cx + 1 * k, by - 84 * k), (cx + 16 * k * s, by - 100 * k))]
    for a, b in twigs:
        c.stroke([a, b], 3.2 * k, col)


def pine(c, cx, by, k, tiers=3, season="Summer", width=1.0):
    col = PINE[season]
    trunk(c, cx, by, 14 * k, 8 * k)
    h = 26 * k
    for i in range(tiers):
        y = by - 12 * k - i * 21 * k
        w = (34 - i * 7) * k * width
        c.polygon([(cx, y - h - 8 * k), (cx + w, y), (cx - w, y)], col, line=True)
        c.polygon([(cx, y - h - 8 * k), (cx + w, y), (cx, y)], tone(col, 2))
        if season == "Winter":
            c.polygon([(cx, y - h - 8 * k), (cx + w * .42, y - h * .62), (cx - w * .42, y - h * .62)], P["snow"])


def tree(c, kind, cx, by, k, season, v=0):
    """Draws one tree with its base at (cx, by); k = 1 for a 128 x 140 forest cell."""
    cols = CROWNS.get(season)
    col = cols[v % 4] if cols else None
    if kind in ("pine", "bigpine", "slimpine"):
        pine(c, cx, by, k, 4 if kind == "bigpine" else 3, season, .72 if kind == "slimpine" else 1.0)
        return
    if season == "Winter" and kind != "birch":
        bare(c, cx, by, k, 1.15 if kind in ("willow", "twin") else 1.0)
        return
    if kind == "round":
        trunk(c, cx, by, 34 * k, 9 * k)
        crown(c, cx, by - 66 * k, 38 * k, 36 * k, col)
    elif kind == "small":
        trunk(c, cx, by, 26 * k, 8 * k)
        crown(c, cx, by - 50 * k, 28 * k, 27 * k, col)
    elif kind == "twin":
        trunk(c, cx - 12 * k, by, 36 * k, 8 * k)
        trunk(c, cx + 16 * k, by, 24 * k, 7 * k)
        crown(c, cx - 12 * k, by - 70 * k, 32 * k, 31 * k, col)
        crown(c, cx + 18 * k, by - 46 * k, 24 * k, 23 * k, cols[(v + 1) % 4])
    elif kind == "poplar":
        trunk(c, cx, by, 24 * k, 8 * k)
        crown(c, cx, by - 68 * k, 22 * k, 46 * k, col)
    elif kind in ("apple", "cherry"):
        trunk(c, cx, by, 30 * k, 9 * k)
        if kind == "cherry" and season == "Spring":
            col = P["pink"]
        crown(c, cx, by - 62 * k, 36 * k, 33 * k, col)
        fruit = {"Spring": P["white"] if kind == "apple" else P["rose"], "Summer": P["red"], "Autumn": P["red"]}[season]
        if kind == "apple" or season == "Spring":
            dots(c, [(cx + dx * k, by - 62 * k + dy * k) for dx, dy in ((-16, -8), (8, -18), (18, 4), (-4, 10), (-20, 12))], 4.2 * k, fruit)
    elif kind == "birch":
        if season == "Winter":
            trunk(c, cx, by, 72 * k, 8 * k, P["white"])
            for dx, dy in ((-22, -56), (20, -62)):
                c.stroke([(cx, by - 40 * k), (cx + dx * k, by + dy * k)], 3.5 * k, P["white"])
        else:
            trunk(c, cx, by, 40 * k, 8 * k, P["white"])
            crown(c, cx, by - 72 * k, 26 * k, 40 * k, {"Spring": (164, 204, 110), "Summer": (130, 176, 88), "Autumn": P["gold"]}[season])
        for i in range(3):
            y = by - (8 + i * 10) * k
            c.rect(cx - 4 * k, y, cx + (0 if i % 2 else 2) * k, y + 2.4 * k, P["black"])
    elif kind == "willow":
        trunk(c, cx, by, 34 * k, 10 * k)
        wc = {"Spring": (164, 196, 104), "Summer": (132, 170, 92), "Autumn": (196, 168, 70)}[season]
        crown(c, cx, by - 62 * k, 46 * k, 30 * k, wc)
        for i in range(6):
            x = cx - 38 * k + i * 15.2 * k
            c.ellipse(x, by - 40 * k, 9 * k, 12 * k, tone(wc, 1 if i % 2 else 0), line=True)


def tree_sprite(kind, season, w, h, k, v=0, outline=None, by=None):
    c = Canvas(w, h)
    tree(c, kind, w / 2, by if by is not None else h - 5 * k - 1, k, season, v)
    return c.finish(outline or max(0.9, 2.0 * k))


# Village trees (redwood-0..11, drawn at the forest's scale) and the forest atlas.
VILLAGE = [("round", 0), ("round", 1), ("small", 2), ("twin", 0), ("poplar", 1), ("apple", 0),
           ("pine", 0), ("slimpine", 0), ("round", 3), ("cherry", 0), ("bigpine", 0), ("twin", 2)]
FOREST = [[("round", 0), ("twin", 1), ("small", 2), ("apple", 3)],
          [("poplar", 1), ("round", 2), ("round", 3), ("small", 0)],
          [("pine", 0), ("slimpine", 0), ("bigpine", 0), ("pine", 0)]]


def prop(c, kind, cx, by, k, season):
    if kind == "rock":
        c.polygon([(cx - 18 * k, by), (cx - 14 * k, by - 14 * k), (cx - 2 * k, by - 20 * k), (cx + 14 * k, by - 15 * k), (cx + 19 * k, by)], P["stone"], line=True)
        c.polygon([(cx - 2 * k, by - 20 * k), (cx + 14 * k, by - 15 * k), (cx + 19 * k, by), (cx + 2 * k, by)], tone(P["stone"], 2))
        if season == "Winter":
            c.polygon([(cx - 14 * k, by - 14 * k), (cx - 2 * k, by - 20 * k), (cx + 14 * k, by - 15 * k), (cx + 4 * k, by - 12 * k)], P["snow"])
    elif kind == "bush":
        col = P["snow"] if season == "Winter" else CROWNS[season][1]
        crown(c, cx - 9 * k, by - 10 * k, 13 * k, 11 * k, col)
        crown(c, cx + 9 * k, by - 9 * k, 11 * k, 10 * k, col)
    elif kind == "flowers":
        if season == "Winter":
            prop(c, "rock", cx, by, k * .7, season)
            return
        leaf = CROWNS[season][0]
        c.ellipse(cx, by - 5 * k, 22 * k, 7 * k, leaf)
        cols = [P["rose"], P["white"], P["mustard"]] if season != "Autumn" else [P["orange"], P["mustard"], P["rust"]]
        for i, (dx, dy) in enumerate(((-14, -8), (-3, -13), (9, -9), (17, -5), (2, -4))):
            c.circle(cx + dx * k, by + dy * k, 4.4 * k, cols[i % 3])
    elif kind == "stump":
        c.rect(cx - 11 * k, by - 12 * k, cx + 11 * k, by, P["bark"])
        c.rect(cx, by - 12 * k, cx + 11 * k, by, tone(P["bark"], 2))
        c.ellipse(cx, by - 12 * k, 11 * k, 4.5 * k, P["snow"] if season == "Winter" else P["sand"], line=True)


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

GRASS = {"Spring": (138, 184, 94), "Summer": (118, 166, 86), "Autumn": (176, 166, 88), "Winter": (232, 238, 245)}


def grass(season):
    base = GRASS[season]
    mark = tone(base, 1) if season != "Winter" else P["ice"]
    marks = [("tuft", 9), ("dot", 5)] if season != "Winter" else [("dot", 9), ("pebble", 2)]
    return flat_tile(168, 168, base, marks, seed=7, mark_color=mark)


def earth(season):
    img = Image.new("RGBA", (256 * SS, 96 * SS), P["clay"] + (255,))
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    soil = (150, 98, 66)
    for i in range(8):  # 8 furrows of 12 px: seamless both ways
        y = i * 12 * SS
        d.rectangle([0, y, 256 * SS, y + 12 * SS], fill=soil)
        d.rectangle([0, y + 1 * SS, 256 * SS, y + 6 * SS], fill=(176, 118, 80))
        d.rectangle([0, y + 9 * SS, 256 * SS, y + 12 * SS], fill=(124, 80, 56))
    from kit import downsample
    return downsample(img)


ROAD = {"Spring": P["sand"], "Summer": P["sand"], "Autumn": (214, 184, 132), "Winter": (204, 194, 182)}


def road(season, size=52):
    base = ROAD[season]
    return flat_tile(size, size, base, [("pebble", 2 if size < 60 else 5), ("dot", 3 if size < 60 else 6)], seed=3, mark_color=tone(base, 1))


def packed(season):
    base = mix(ROAD[season], P["clay"], .25)
    return flat_tile(96, 96, base, [("dot", 10), ("pebble", 4)], seed=5, mark_color=tone(base, 1))


def cobble(season):
    from PIL import ImageDraw
    from kit import downsample
    base = (186, 178, 164) if season != "Winter" else (204, 204, 206)
    gap = (140, 132, 122) if season != "Winter" else (168, 170, 178)
    img = Image.new("RGBA", (96 * SS, 96 * SS), gap + (255,))
    d = ImageDraw.Draw(img)
    for row in range(4):
        off = 12 if row % 2 else 0
        for col in range(-1, 5):
            x = col * 24 + off
            d.rounded_rectangle([(x + 1.5) * SS, (row * 24 + 1.5) * SS, (x + 22.5) * SS, (row * 24 + 22.5) * SS], radius=5 * SS, fill=base)
            d.rounded_rectangle([(x + 1.5) * SS, (row * 24 + 15) * SS, (x + 22.5) * SS, (row * 24 + 22.5) * SS], radius=4 * SS, fill=tone(base, 1))
            d.rounded_rectangle([(x + 1.5) * SS, (row * 24 + 1.5) * SS, (x + 22.5) * SS, (row * 24 + 17) * SS], radius=5 * SS, fill=base)
    return downsample(img)


ROCKBED = {"Spring": (170, 140, 98), "Summer": (166, 134, 92), "Autumn": (172, 132, 88), "Winter": (230, 236, 244)}


def rockbed(season):
    """The rock-bed lot decoration: flat soil with a few chunky outlined
    stones. The game draws it over the whole tile (as 'forestFloor')."""
    from kit import Canvas
    W = 120
    base = ROCKBED[season]
    img = flat_tile(W, W, base, [("dot", 10), ("pebble", 6)], seed=11,
                    mark_color=tone(base, 1) if season != "Winter" else P["ice"])
    c = Canvas(W, W)
    stone, cap = (150, 146, 140), (186, 182, 174)
    for cx, cy, rx, ry in ((36, 44, 19, 14), (80, 34, 14, 11), (74, 80, 22, 15), (30, 88, 11, 8), (100, 66, 8, 6)):
        c.ellipse(cx, cy, rx, ry, stone)
        top = P["snow"] if season == "Winter" else cap
        c.clip_shade(lambda d, k, cx=cx, cy=cy, rx=rx, ry=ry: d.ellipse(
            [(cx - rx * .8) * k, (cy - ry * 1.1) * k, (cx + rx * .6) * k, (cy + ry * .15) * k], fill=255), top)
    stones = c.finish(outline=1.0)
    img.alpha_composite(stones)
    return img


# ------------------------------------------------------------------ props

def bbox(img):
    return img.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()


def fit(img, ref, frame=None, align="bottom"):
    """Scale `img` to the opaque box of `ref` (keeping aspect) and place it in a
    frame of ref's size, centred on the box and standing on its bottom."""
    fw, fh = frame or ref.size
    x0, y0, x1, y1 = bbox(ref)
    ib = bbox(img)
    img = img.crop(ib)
    s = min((x1 - x0) / img.width, (y1 - y0) / img.height)
    w, h = max(1, round(img.width * s)), max(1, round(img.height * s))
    img = img.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (fw, fh))
    cx = (x0 + x1) / 2
    out.alpha_composite(img, (int(round(cx - w / 2)), int(y1 - h) if align == "bottom" else int((y0 + y1) / 2 - h / 2)))
    return out


def lamp():
    c = Canvas(60, 120)
    c.rect(26, 40, 34, 112, P["black"])
    c.rect(18, 110, 42, 116, P["black"])
    c.polygon([(14, 22), (46, 22), (40, 44), (20, 44)], P["gold"], line=True)
    c.polygon([(30, 22), (46, 22), (40, 44), (30, 44)], tone(P["gold"], 1))
    c.polygon([(10, 22), (30, 8), (50, 22)], P["black"])
    return c.finish(1.8)


def flowers(season):
    c = Canvas(90, 70)
    leaf = CROWNS.get(season, CROWNS["Summer"])[0]
    c.ellipse(45, 54, 38, 11, leaf)
    cols = [P["rose"], P["white"], P["mustard"]] if season != "Autumn" else [P["orange"], P["mustard"], P["rust"]]
    for i, (dx, dy) in enumerate(((-26, -10), (-12, -20), (4, -12), (20, -20), (30, -8), (-2, -2))):
        c.circle(45 + dx, 54 + dy, 7, cols[i % 3])
        c.circle(45 + dx, 54 + dy, 2.4, P["gold"] if cols[i % 3] != P["mustard"] else P["orange"])
    return c.finish(1.8)


def crop(stage):
    """Wheat in four stages: sprouts, green stalks, turning, golden sheaves."""
    c = Canvas(110, 90)
    cols = [(132, 184, 90), (110, 168, 80), (196, 186, 84), P["mustard"]]
    col = cols[stage]
    hts = [18, 34, 46, 54][stage]
    for i, x in enumerate((25, 55, 85)):
        by = 84 - (i % 2) * 4
        if stage == 0:
            c.ellipse(x - 6, by - 8, 6, 9, col)
            c.ellipse(x + 6, by - 8, 6, 9, tone(col, 1))
            continue
        c.polygon([(x - 13, by), (x - 4, by - hts), (x + 4, by - hts), (x + 13, by)], col, line=True)
        c.polygon([(x, by - hts), (x + 4, by - hts), (x + 13, by), (x, by)], tone(col, 1))
        if stage >= 2:
            c.ellipse(x, by - hts - 6, 9, 12, P["gold"] if stage == 3 else (214, 196, 96), line=True)
        if stage == 3:
            c.rect(x - 9, by - hts * .45, x + 9, by - hts * .45 + 5, P["wood"])
    return c.finish(1.8)


def bushes(kind, winter=False):
    c = Canvas(130, 90)
    col = P["snow"] if winter else P["green"]
    for x, y, r in ((34, 60, 26), (96, 60, 26), (65, 46, 28)):
        crown(c, x, y, r, r * .86, col)
    if kind in ("berries", "orchard") and not winter:
        fruit = P["red"] if kind == "berries" else P["orange"]
        for x, y in ((24, 54), (40, 66), (90, 50), (104, 64), (58, 38), (74, 50), (62, 58)):
            c.circle(x, y, 5, fruit)
    return c.finish(1.9)


def undergrowth(season="Summer"):
    c = Canvas(80, 70)
    if season == "Winter":
        a = b = P["snow"]
    else:
        a, b = CROWNS[season][2], CROWNS[season][1]
    crown(c, 28, 44, 20, 18, a)
    crown(c, 52, 46, 18, 16, b)
    return c.finish(1.8)


def bench_model():
    m = Model()
    m.box(-0.20, -0.04, 0.07, 0.20, 0.05, 0.09, P["wood"], top=P["sand"])
    m.box(-0.20, -0.06, 0.09, 0.20, -0.04, 0.17, P["wood"])
    for x in (-0.18, 0.16):
        m.box(x, -0.04, 0, x + 0.02, 0.04, 0.07, P["dark"])
    return m


# ------------------------------------------------------------------ villagers

JOB = {
    "berry-gatherer": (P["plum"], P["rose"]),
    "farmer": (P["mustard"], P["gold"]),
    "fisherman": (P["teal"], P["mustard"]),
    "hunter": (P["orange"], P["green"]),
    "lumberjack": (P["green"], P["red"]),
    "wolf-den-worker": (P["slate"], P["navy"]),
}
SKIN = (240, 200, 162)


def peg(job, ref):
    """A wooden peg villager standing where the Pixel V2 body stands."""
    body, hat = JOB[job]
    c = Canvas(60, 100)
    c.polygon([(16, 94), (20, 52), (40, 52), (44, 94)], body, line=True)
    c.polygon([(30, 52), (40, 52), (44, 94), (30, 94)], tone(body, 2))
    c.rect(20, 66, 40, 71, tone(body, 2))
    c.circle(30, 36, 15, SKIN, line=True)
    c.clip_shade(lambda d, s: d.ellipse([33 * s, 28 * s, 52 * s, 58 * s], fill=255), tone(SKIN, 1))
    if job == "farmer":
        c.ellipse(30, 26, 22, 6, hat, line=True)
        c.ellipse(30, 21, 11, 8, hat, line=True)
    elif job == "fisherman":
        c.ellipse(30, 25, 18, 6, hat, line=True)
        c.ellipse(30, 22, 13, 9, hat)
    else:
        c.ellipse(30, 26, 15.5, 11, hat, line=True)
        c.rect(14.5, 26, 45.5, 30, hat)
    c.circle(25, 38, 1.8, P["black"])
    c.circle(35, 38, 1.8, P["black"])
    return fit(c.finish(1.9), ref)


def fence_atlas():
    """Pixel V2's fence layout (two 12 x 8 rail tiles, a 10 x 15 post at x 32),
    in the browns the game uses for vertical fence runs. Drawn pixel by pixel:
    fences are drawn unsmoothed."""
    dark, fill, hi = (100, 56, 36, 255), (165, 107, 57, 255), (219, 166, 91, 255)
    img = Image.new("RGBA", (64, 24))
    px = img.load()
    for x0 in (0, 12):
        for x in range(x0, x0 + 12):
            px[x, 1] = dark
            px[x, 2] = hi
            for y in (3, 4, 5):
                px[x, y] = fill
            px[x, 6] = dark
    for y in range(1, 15):
        for x in range(34, 41):
            px[x, y] = dark if x in (34, 40) or y == 14 else hi if x == 35 else fill
    for x in range(35, 40):
        px[x, 1] = dark
        px[x, 2] = hi
    for x in (34, 40):
        px[x, 1] = (0, 0, 0, 0)
    px[34, 2] = dark
    px[40, 2] = dark
    return img
