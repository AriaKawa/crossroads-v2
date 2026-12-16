"""Pixel V2 outdoor props, redrawn: the old woodpile, tannery vats, handcart and garden bed were flat 2-3 tone
blocks. These are drawn pixel by pixel in the base palette (plum outline ink, warm wood ramp, light from the
top left) on the same 48x45 canvas and baseline. The ash particles get soft flakes with a dying ember."""
import numpy as np
from PIL import Image, ImageDraw

from fixlib import reoutline

INK = (58, 18, 38)
WOOD = [(92, 38, 30), (128, 58, 34), (164, 84, 42), (196, 112, 56), (226, 152, 84), (246, 196, 128)]
BARK = [(70, 34, 30), (98, 52, 36), (124, 72, 44), (150, 96, 58)]
GRAIN = [(196, 132, 74), (230, 178, 110), (248, 214, 150)]
IRON = [(70, 66, 80), (110, 108, 120), (160, 160, 170)]
LEAF = [(34, 82, 44), (54, 120, 52), (88, 158, 64), (138, 196, 88)]
SOIL = [(70, 40, 34), (98, 60, 44), (124, 80, 56)]


def canvas():
    im = Image.new("RGBA", (48, 45), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def done(im):
    t = np.array(im).astype(float)
    return reoutline(t, np.ones(t.shape[:2], bool), np.array(INK, float))


def woodpile():
    im, d = canvas()
    # log bodies run back to the upper right; draw back rows first
    rows = [(3, 37), (2, 31), (1, 25)]            # (logs in row, end-face centre y)
    for n, cy in rows:
        x0 = 13 + (3 - n) * 4
        for i in range(n):
            cx = x0 + i * 8
            body = [(cx, cy - 4), (cx + 14, cy - 9), (cx + 14, cy - 2), (cx, cy + 3)]
            d.polygon(body, fill=BARK[1])
            d.line([(cx, cy - 4), (cx + 14, cy - 9)], fill=BARK[3])
            d.line([(cx + 2, cy - 1), (cx + 13, cy - 5)], fill=BARK[2])
            d.line([(cx + 1, cy + 2), (cx + 14, cy - 3)], fill=BARK[0])
    for n, cy in rows:
        x0 = 13 + (3 - n) * 4
        for i in range(n):
            cx = x0 + i * 8
            d.ellipse([cx - 4, cy - 4, cx + 3, cy + 3], fill=BARK[0])
            d.ellipse([cx - 3, cy - 3, cx + 2, cy + 2], fill=GRAIN[1])
            d.arc([cx - 2, cy - 2, cx + 1, cy + 1], 200, 360, fill=GRAIN[0])
            d.point([(cx - 1, cy - 1), (cx, cy - 1)], fill=GRAIN[0])
            d.point([(cx - 2, cy - 2)], fill=GRAIN[2])
    # a chopping block and axe beside the pile
    d.rectangle([5, 34, 10, 39], fill=BARK[1]); d.rectangle([5, 33, 10, 34], fill=GRAIN[1])
    d.line([(8, 33), (11, 27)], fill=WOOD[3]); d.rectangle([10, 26, 12, 28], fill=IRON[1]); d.point([(10, 26)], fill=IRON[2])
    return done(im)


def vats():
    im, d = canvas()
    for cx, liquid, top in ((15, [(66, 98, 146), (92, 132, 180)], 22), (32, [(138, 56, 38), (176, 86, 52)], 24)):
        w = 8
        d.rectangle([cx - w, top + 2, cx + w, top + 14], fill=WOOD[2])
        d.ellipse([cx - w, top + 11, cx + w, top + 17], fill=WOOD[1])
        for x in range(cx - w + 2, cx + w, 3):                      # staves
            d.line([(x, top + 4), (x, top + 15)], fill=WOOD[1])
        d.line([(cx - w + 1, top + 3), (cx - w + 1, top + 13)], fill=WOOD[4])  # lit edge
        for y in (top + 5, top + 11):                                 # iron hoops
            d.line([(cx - w, y), (cx + w, y)], fill=IRON[0]); d.line([(cx - w, y - 1), (cx + w, y - 1)], fill=IRON[1])
        d.ellipse([cx - w, top - 1, cx + w, top + 5], fill=WOOD[3])  # rim
        d.ellipse([cx - w + 1, top, cx + w - 1, top + 4], fill=liquid[0])
        d.line([(cx - 4, top + 1), (cx + 1, top + 1)], fill=liquid[1])
    d.line([(36, 14), (31, 26)], fill=WOOD[4]); d.line([(37, 14), (32, 26)], fill=WOOD[2])  # stirring paddle
    # a stretched hide drying on a frame behind
    return done(im)


def cart():
    im, d = canvas()
    d.line([(4, 26), (13, 29)], fill=WOOD[3]); d.line([(4, 27), (13, 30)], fill=WOOD[1])   # handles
    d.line([(5, 30), (13, 32)], fill=WOOD[3]); d.line([(5, 31), (13, 33)], fill=WOOD[1])
    d.rectangle([12, 26, 40, 34], fill=WOOD[2])                    # bed
    d.rectangle([12, 26, 40, 27], fill=WOOD[4])
    for x in (19, 26, 33):
        d.line([(x, 28), (x, 34)], fill=WOOD[1])
    d.line([(12, 34), (40, 34)], fill=WOOD[0])
    # sacks
    for x0, col in ((16, (214, 188, 140)), (25, (198, 170, 120))):
        d.ellipse([x0, 18, x0 + 9, 28], fill=col)
        d.line([(x0 + 3, 19), (x0 + 6, 19)], fill=(150, 116, 76)); d.point([(x0 + 2, 21)], fill=(238, 220, 180))
    d.rectangle([33, 21, 39, 27], fill=(120, 84, 48)); d.rectangle([33, 21, 39, 22], fill=(160, 120, 70))
    # wheel
    d.ellipse([22, 30, 34, 42], fill=WOOD[1]); d.ellipse([24, 32, 32, 40], fill=(0, 0, 0, 0))
    for a in range(0, 360, 60):
        r = np.radians(a)
        d.line([(28, 36), (28 + 4 * np.cos(r), 36 + 4 * np.sin(r))], fill=WOOD[3])
    d.arc([22, 30, 34, 42], 180, 300, fill=WOOD[4])
    d.ellipse([27, 35, 29, 37], fill=IRON[1])
    d.line([(38, 35), (38, 41)], fill=WOOD[1])                     # back leg
    return done(im)


def garden(season="Summer"):
    im, d = canvas()
    d.polygon([(6, 26), (42, 26), (44, 39), (4, 39)], fill=SOIL[1])
    for y in (29, 33, 37):
        d.line([(6, y), (42, y)], fill=SOIL[0]); d.line([(6, y - 1), (42, y - 1)], fill=SOIL[2])
    d.rectangle([4, 39, 44, 41], fill=WOOD[2]); d.line([(4, 39), (44, 39)], fill=WOOD[4])  # front board
    d.line([(6, 25), (42, 25)], fill=WOOD[3])                                               # back board
    rng = np.random.default_rng(7)
    for row, y in enumerate((27, 31, 35)):
        for x in range(9, 41, 6):
            if season == "Winter":
                d.line([(x, y), (x, y - 3)], fill=(140, 116, 80)); d.point([(x - 1, y - 3), (x + 1, y - 2)], fill=(140, 116, 80))
                continue
            if row == 1:                                              # carrot tops
                d.line([(x - 1, y), (x - 2, y - 4)], fill=LEAF[2]); d.line([(x, y), (x, y - 5)], fill=LEAF[3])
                d.line([(x + 1, y), (x + 2, y - 4)], fill=LEAF[1]); d.point([(x, y + 1)], fill=(232, 120, 40))
            else:                                                     # cabbages
                d.ellipse([x - 3, y - 4, x + 3, y + 1], fill=LEAF[1])
                d.ellipse([x - 2, y - 3, x + 1, y], fill=LEAF[2]); d.point([(x - 1, y - 3)], fill=LEAF[3])
                if season == "Autumn" and rng.random() < .5:
                    d.ellipse([x - 3, y - 3, x + 3, y + 1], fill=(220, 120, 40)); d.point([(x - 1, y - 2)], fill=(250, 170, 80))
    return done(im)


ASH = {  # 4x4 particles: g grey flake, l lit edge, e ember, o hot core
    0: [".gl.", "geog", "gee.", ".g.."],
    1: ["..g.", ".lgg", "geo.", ".gg."],
    2: [".gg.", "glgg", ".ggg", "..g."],
    3: ["..l.", ".ggg", "ggg.", ".g.."],
}
ASH_COL = {"g": (150, 150, 158, 220), "l": (206, 206, 212, 235), "e": (226, 112, 50, 255), "o": (255, 196, 108, 255)}


def ash(i, size, box):
    """Weather particle i on its original canvas, at its original spot: a soft grey flake; the first two
    still glow with a dying ember."""
    t = np.zeros((size[1], size[0], 4))
    for y, row in enumerate(ASH[i]):
        for x, ch in enumerate(row):
            if ch != ".":
                t[box[1] + y, box[0] + x] = ASH_COL[ch]
    return t


def align_bottom(new, old):
    """Shift a redrawn prop vertically so its lowest pixel sits where the old one's did."""
    def bottom(t):
        return np.where((t[..., 3] > 40).any(1))[0][-1]
    dy = bottom(old) - bottom(new)
    return np.roll(new, dy, axis=0) if dy else new
