"""CandyLand buildings, in the same tile units and renderer as the Simple
(classic-toy) style: gingerbread walls with icing trim, and roofs that mark
the trade: frosting homes, chocolate-bar farms, strawberry hunters, mint
gatherers, blueberry fishers, wafer lumber yards, rock-candy wolf caves.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "classic-toy"))
from kit import Model  # noqa: E402

C = {
    "ginger": (204, 138, 84), "biscuit": (232, 184, 120), "icing": (255, 248, 242),
    "choc": (118, 70, 52), "darkchoc": (86, 50, 40), "caramel": (226, 166, 90),
    "frost": (246, 160, 188), "rose": (238, 112, 146), "berry": (226, 76, 98),
    "mint": (116, 204, 168), "lemon": (250, 214, 104), "grape": (164, 116, 208),
    "blue": (98, 136, 214), "sky": (150, 196, 238), "orange": (246, 152, 82),
    "cherry": (214, 44, 64), "licorice": (70, 46, 58), "cream": (252, 230, 206),
    "pane": (112, 76, 126), "cone": (222, 170, 96), "green": (96, 180, 110),
    "crystal1": (130, 180, 246), "crystal2": (186, 140, 240), "crystal3": (120, 220, 200),
}
H1 = 0.17
WIN = 0.058
DOOR_W, DOOR_H = 0.07, 0.115
ROOF = {"home": C["frost"], "farm": C["choc"], "hunter": C["berry"], "gatherer": C["mint"],
        "fisher": C["blue"], "lumber": C["caramel"], "civic": C["grape"], "wizard": C["frost"]}


# ---------------------------------------------------------------- primitives

def sphere(m, cx, cy, cz, r, color, n=12, rings=7, squash=1.0):
    """A ball (gumdrop, cherry, scoop). One face group, so no inner lines."""
    g = m.group()
    for j in range(rings):
        a0, a1 = math.pi * j / rings - math.pi / 2, math.pi * (j + 1) / rings - math.pi / 2
        for i in range(n):
            b0, b1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            pts = []
            for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0)):
                pts.append((cx + r * math.cos(a) * math.cos(b), cy + r * math.cos(a) * math.sin(b), cz + r * squash * math.sin(a)))
            m.poly(pts, color, "ball-round", g)


def dome(m, cx, cy, z, r, h, color, n=14, rings=4, tag="roof-round"):
    """Upper half of a squashed sphere sitting on z (gumdrop huts, frosting)."""
    g = m.group()
    for j in range(rings):
        a0, a1 = math.pi / 2 * j / rings, math.pi / 2 * (j + 1) / rings
        for i in range(n):
            b0, b1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            pts = [(cx + r * math.cos(a) * math.cos(b), cy + r * math.cos(a) * math.sin(b), z + h * math.sin(a))
                   for a, b in ((a0, b0), (a0, b1), (a1, b1), (a1, b0))]
            m.poly(pts, color, tag, g)


def striped(m, cx, cy, z0, z1, r, cols, bands=6, n=10, top=None):
    """A candy-cane post: horizontal bands of alternating colours."""
    step = (z1 - z0) / bands
    for i in range(bands):
        m.cylinder(cx, cy, z0 + i * step, z0 + (i + 1) * step, r, cols[i % len(cols)], n=n,
                   top=top if i == bands - 1 else cols[i % len(cols)])


def candy_chimney(m, x, y, z, h=0.13, r=0.022):
    striped(m, x, y, z, z + h, r, (C["icing"], C["cherry"]), bands=5, top=C["icing"])


def icing_band(m, x0, y0, x1, y1, z, faces="SNEW", t=0.022, color=None):
    """A white icing strip along the top of the walls, under the eaves."""
    col = color or C["icing"]
    if "S" in faces:
        m.slab(x0, y1, x1 - x0, t, col, "S", z - t, "detail")
    if "N" in faces:
        m.slab(x0, y0, x1 - x0, t, col, "N", z - t, "detail")
    if "E" in faces:
        m.slab(y0, x1, y1 - y0, t, col, "E", z - t, "detail")
    if "W" in faces:
        m.slab(y0, x0, y1 - y0, t, col, "W", z - t, "detail")


def grid_gable(m, x0, y0, x1, y1, z, h, color, nx=4, ny=2, over=0.025, wall=None, tag="roof"):
    """A gable roof (ridge along x) whose slopes are split into tiles, each its
    own face group, so the renderer draws the grooves of a chocolate bar."""
    wall = wall or color
    X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
    ym = (y0 + y1) / 2
    for Ye in (Y1, Y0):
        for i in range(nx):
            xa, xb = X0 + (X1 - X0) * i / nx, X0 + (X1 - X0) * (i + 1) / nx
            for j in range(ny):
                t0, t1 = j / ny, (j + 1) / ny
                ya, yb = Ye + (ym - Ye) * t0, Ye + (ym - Ye) * t1
                za, zb = z + h * t0, z + h * t1
                m.poly([(xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb)], color, tag)
    m.poly([(x0, y1, z), (x0, ym, z + h), (x0, y0, z)], wall, "wall")
    m.poly([(x1, y0, z), (x1, ym, z + h), (x1, y1, z)], wall, "wall")
    m.poly([(X0, Y1, z), (X0, Y1, z - 0.02), (X1, Y1, z - 0.02), (X1, Y1, z)], color, "trim")


def iced_gable(m, x0, y0, x1, y1, z, h, color, axis="x", over=0.03, wall=None, drips=True):
    """A gable roof with a band of white icing along both eaves and little
    drips hanging over the edge."""
    m.gable(x0, y0, x1, y1, z, h, color, axis=axis, over=over, wall=wall)
    X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
    t, e = 0.12, 0.006
    if axis == "x":
        ym = (y0 + y1) / 2
        for Ye in (Y1, Y0):
            m.poly([(X0, Ye, z + e), (X1, Ye, z + e), (X1, Ye + (ym - Ye) * t, z + h * t + e), (X0, Ye + (ym - Ye) * t, z + h * t + e)], C["icing"], "eave-icing")
        if drips:
            _drips(m, X0, X1, Y1 + 0.003, z, "S")
            _drips(m, X0, X1, Y0 - 0.003, z, "N")
    else:
        xm = (x0 + x1) / 2
        for Xe in (X1, X0):
            m.poly([(Xe, Y0, z + e), (Xe, Y1, z + e), (Xe + (xm - Xe) * t, Y1, z + h * t + e), (Xe + (xm - Xe) * t, Y0, z + h * t + e)], C["icing"], "eave-icing")
        if drips:
            _drips(m, Y0, Y1, X1 + 0.003, z, "E")
            _drips(m, Y0, Y1, X0 - 0.003, z, "W")


def _drips(m, u0, u1, plane, z, face):
    """Rounded icing drips of uneven length under an eave."""
    n = max(3, int((u1 - u0) / 0.07))
    step = (u1 - u0) / n
    lens = (0.052, 0.03, 0.044, 0.024, 0.056, 0.036)
    g = m.group()
    for i in range(n):
        a, b = u0 + i * step + step * 0.2, u0 + (i + 1) * step - step * 0.2
        L = lens[i % len(lens)]
        mid = (a + b) / 2
        r = (b - a) / 2
        pts2 = [(a, z + 0.004), (b, z + 0.004)] + [(mid + r * math.cos(-math.pi * k / 6), z - L + r * math.sin(-math.pi * k / 6)) for k in range(7)]
        if face == "S":
            pts = [(u, plane, zz) for u, zz in pts2]
        elif face == "N":
            pts = [(u, plane, zz) for u, zz in pts2]
        elif face == "E":
            pts = [(plane, u, zz) for u, zz in pts2]
        else:
            pts = [(plane, u, zz) for u, zz in pts2]
        m.poly(pts, C["icing"], "eave-icing", g)


def gumdrops(m, x0, x1, y, z, cols=None, r=0.026):
    cols = cols or (C["berry"], C["lemon"], C["mint"], C["grape"], C["blue"])
    n = max(2, int((x1 - x0) / 0.075))
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        dome(m, x, y, z, r, r * 1.3, cols[i % len(cols)], n=10, rings=3, tag="ball-round")


def cherry(m, x, y, z, r=0.03):
    sphere(m, x, y, z + r, r, C["cherry"], n=10, rings=6)
    m.box(x - 0.003, y - 0.003, z + 2 * r, x + 0.004, y + 0.004, z + 2 * r + 0.03, C["green"])


def lollipop(m, x, y, h=0.16, r=0.045, col=None):
    m.cylinder(x, y, 0, h, 0.007, C["icing"], n=6)
    g = m.group()
    pts = [(x + r * math.cos(2 * math.pi * i / 16), y, h + r + r * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    m.poly(pts, col or C["rose"], "detail", g)
    inner = [(x + r * .55 * math.cos(2 * math.pi * i / 12), y + 0.004, h + r + r * .55 * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    m.poly(inner, C["icing"], "detail")
    core = [(x + r * .25 * math.cos(2 * math.pi * i / 10), y + 0.008, h + r + r * .25 * math.sin(2 * math.pi * i / 10)) for i in range(10)]
    m.poly(core, col or C["rose"], "detail")


# ---------------------------------------------------------------- walls

def walls(m, x0, y0, x1, y1, h, color=None, doors="SEW", door_u=None, windows=True, door_color=None, storeys=1, icing=True):
    color = color or C["ginger"]
    m.box(x0, y0, 0, x1, y1, h, color)
    w, d = x1 - x0, y1 - y0
    dc = door_color or C["rose"]
    zs = [0.06 + i * H1 for i in range(storeys)]
    du = door_u if door_u is not None else (x0 + x1) / 2 - DOOR_W / 2
    if "S" in doors:
        m.slab(du - 0.012, y1, DOOR_W + 0.024, DOOR_H + 0.012, C["icing"], "S", 0, "door", d=0.012)
        m.door(du, y1, DOOR_W, DOOR_H, dc, "S")
    if windows:
        for z in zs:
            for u in _spots(x0, x1, du if ("S" in doors and z < 0.1) else None):
                m.window(u, y1, WIN, WIN, "S", z, C["pane"])
    for face, plane in (("E", x1), ("W", x0)):
        if face in doors and d >= 0.14:
            m.door((y0 + y1) / 2 - DOOR_W / 2, plane, DOOR_W, DOOR_H, dc, face)
            if windows:
                for z in zs[1:]:
                    m.window((y0 + y1) / 2 - WIN / 2, plane, WIN, WIN, face, z, C["pane"])
        elif windows and d >= 0.12:
            for z in zs:
                m.window((y0 + y1) / 2 - WIN / 2, plane, WIN, WIN, face, z, C["pane"])
    if windows:
        for z in zs:
            for u in _spots(x0, x1, None, 2 if w > 0.3 else 1):
                m.window(u, y0, WIN, WIN, "N", z, C["pane"])
    if icing:
        icing_band(m, x0, y0, x1, y1, h)


def _spots(x0, x1, door_u, n=None):
    w = x1 - x0
    if door_u is None:
        n = n or (1 if w < 0.22 else 2 if w < 0.42 else 3)
        step = w / (n + 1)
        return [x0 + step * (i + 1) - WIN / 2 for i in range(n)]
    left, right = door_u - x0, x1 - (door_u + DOOR_W)
    out = []
    if left > 0.09:
        out.append(x0 + left / 2 - WIN / 2)
    if right > 0.09:
        out.append(door_u + DOOR_W + right / 2 - WIN / 2)
    return out


def house(m, x0, y0, x1, y1, h, roof, rh, axis="x", over=0.03, wall=None, **kw):
    wall = wall or C["ginger"]
    walls(m, x0, y0, x1, y1, h, wall, **kw)
    iced_gable(m, x0, y0, x1, y1, h, rh, roof, axis=axis, over=over, wall=wall)


def choc_house(m, x0, y0, x1, y1, h, rh, wall=None, nx=4, **kw):
    wall = wall or C["biscuit"]
    walls(m, x0, y0, x1, y1, h, wall, **kw)
    grid_gable(m, x0, y0, x1, y1, h, rh, C["choc"], nx=nx, ny=2, wall=wall)


def ridge_y(y0, y1):
    return (y0 + y1) / 2


# ---------------------------------------------------------------- homes

def cottage():
    m = Model()
    house(m, -0.17, -0.13, 0.17, 0.13, H1, ROOF["home"], 0.15)
    candy_chimney(m, 0.09, -0.05, H1 + 0.04)
    gumdrops(m, -0.12, 0.04, 0, H1 + 0.15, r=0.022)
    return m


def cottage2():
    m = Model()
    house(m, -0.25, -0.13, 0.08, 0.13, H1, ROOF["home"], 0.15, doors="SW")
    house(m, 0.08, -0.10, 0.25, 0.10, 0.13, C["mint"], 0.10, axis="y", over=0.02, doors="E", wall=C["biscuit"])
    candy_chimney(m, -0.19, -0.05, H1 + 0.04)
    gumdrops(m, -0.13, 0.05, 0, H1 + 0.15, r=0.022)
    lollipop(m, 0.17, 0.17, h=0.10, r=0.035, col=C["berry"])
    return m


def cottage3():
    m = Model()
    walls(m, -0.22, -0.14, 0.22, 0.14, 2 * H1, C["ginger"], storeys=2)
    iced_gable(m, -0.22, -0.14, 0.22, 0.14, 2 * H1, 0.17, ROOF["home"], over=0.03, wall=C["ginger"])
    m.gable(-0.07, 0.06, 0.07, 0.17, 2 * H1 - 0.02, 0.11, C["mint"], axis="y", over=0.015, wall=C["ginger"])
    m.box(-0.07, 0.14, 0, 0.07, 0.17, 2 * H1 - 0.02, C["ginger"])
    m.window(-0.025, 0.17, 0.05, 0.05, "S", 2 * H1 - 0.005, C["pane"])
    candy_chimney(m, 0.13, -0.06, 2 * H1 + 0.05)
    gumdrops(m, -0.18, 0.04, 0, 2 * H1 + 0.17, r=0.024)
    lollipop(m, -0.17, 0.19, h=0.11, r=0.035, col=C["grape"])
    return m


# ---------------------------------------------------------------- farms

def cone_silo(m, x, y, h=0.30, r=0.065, scoop=None):
    """An ice-cream cone: waffle cone pointing down, a scoop, a cherry."""
    m.cone(x, y, h, -(h - 0.02), r, C["cone"], n=14)
    m.cylinder(x, y, h - 0.004, h + 0.008, r * 1.02, C["cone"], n=14, tag="wall")
    sphere(m, x, y, h + r * .75, r * 1.08, scoop or C["frost"], n=14, rings=8)
    cherry(m, x, y, h + r * 1.8, r=0.022)


def farm():
    m = Model()
    choc_house(m, -0.27, -0.15, 0.27, 0.15, 0.18, 0.15, doors="SEW")
    m.box(0.17, 0.17, 0, 0.26, 0.24, 0.05, C["lemon"], top=C["cream"])  # caramel cube
    return m


def farm2():
    m = Model()
    choc_house(m, -0.36, -0.15, 0.20, 0.15, 0.18, 0.15, doors="SW")
    cone_silo(m, 0.30, -0.02)
    m.box(-0.34, 0.17, 0, -0.25, 0.24, 0.05, C["lemon"], top=C["cream"])
    return m


def farm3():
    m = Model()
    choc_house(m, -0.37, -0.17, 0.21, 0.17, 0.20, 0.17, doors="SW", nx=5)
    cone_silo(m, 0.30, -0.07, h=0.34, r=0.07)
    cone_silo(m, 0.33, 0.13, h=0.24, r=0.05, scoop=C["mint"])
    m.box(-0.36, 0.19, 0, -0.27, 0.26, 0.05, C["lemon"], top=C["cream"])
    m.box(-0.25, 0.19, 0, -0.16, 0.26, 0.05, C["frost"], top=C["icing"])
    return m


# ---------------------------------------------------------------- civic

def market():
    m = Model()
    m.box(-0.26, -0.12, 0, 0.26, -0.08, 0.20, C["biscuit"])
    m.box(-0.22, 0.04, 0, 0.22, 0.12, 0.07, C["ginger"], top=C["cream"])
    for x in (-0.25, 0.235):
        for y in (-0.11, 0.105):
            striped(m, x + 0.008, y + 0.008, 0, 0.20, 0.009, (C["icing"], C["cherry"]), bands=6, n=6)
    bands = 6
    for i in range(bands):
        a = -0.28 + i * 0.56 / bands
        m.gable(a, -0.14, a + 0.56 / bands, 0.15, 0.20, 0.08, C["rose"] if i % 2 == 0 else C["icing"], over=0.0)
    for i, c in enumerate((C["berry"], C["lemon"], C["mint"], C["grape"])):
        m.cylinder(-0.16 + i * 0.1, 0.08, 0.07, 0.12, 0.022, C["sky"], n=10, top=c)
    return m


def well():
    m = Model()
    # a cupcake: pleated wrapper, frosting rim
    n = 16
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        r0, r1 = 0.11, 0.13
        col = C["rose"] if i % 2 else C["frost"]
        m.poly([(r0 * math.cos(a0), r0 * math.sin(a0), 0), (r0 * math.cos(a1), r0 * math.sin(a1), 0),
                (r1 * math.cos(a1), r1 * math.sin(a1), 0.09), (r1 * math.cos(a0), r1 * math.sin(a0), 0.09)], col, "wall")
    m.cylinder(0, 0, 0.09, 0.10, 0.135, C["icing"], n=16, top=C["sky"])
    for x in (-0.12, 0.10):
        striped(m, x + 0.011, 0, 0.0, 0.26, 0.011, (C["icing"], C["cherry"]), bands=7, n=6)
    m.gable(-0.16, -0.09, 0.16, 0.09, 0.25, 0.09, C["frost"], over=0.0, wall=C["icing"])
    cherry(m, 0, 0, 0.34, r=0.026)
    m.box(-0.10, -0.006, 0.19, 0.10, 0.006, 0.2, C["choc"])
    return m


def cookhouse():
    m = Model()
    house(m, -0.27, -0.14, 0.20, 0.14, H1, ROOF["civic"], 0.15, doors="SW")
    m.box(0.20, -0.08, 0, 0.29, 0.08, 0.12, C["biscuit"])  # oven
    dome(m, 0.245, 0, 0.12, 0.06, 0.05, C["frost"], n=12, rings=3)
    candy_chimney(m, 0.245, 0, 0.16, h=0.12, r=0.02)
    candy_chimney(m, -0.18, -0.05, H1 + 0.04)
    m.slab(0.215, 0.08, 0.06, 0.06, C["darkchoc"], "S", 0.02, "door")
    return m


def tannery():
    m = Model()
    house(m, -0.30, -0.13, 0.10, 0.13, H1, C["orange"], 0.14, doors="SW")
    for x in (0.13, 0.33):
        striped(m, x + 0.008, 0.008, 0, 0.17, 0.008, (C["icing"], C["cherry"]), bands=5, n=6)
    m.box(0.13, 0.0, 0.15, 0.346, 0.016, 0.165, C["icing"])
    for i, c in enumerate((C["frost"], C["lemon"], C["mint"])):
        m.slab(0.15 + i * 0.065, 0.016, 0.05, 0.08, c, "S", 0.065, "detail")
    m.cylinder(0.17, 0.12, 0, 0.06, 0.035, C["sky"], n=10, top=C["frost"])
    return m


def paver():
    m = Model()
    house(m, -0.28, -0.13, 0.12, 0.13, H1, C["mint"], 0.14, doors="SW", wall=C["biscuit"])
    for i in range(3):
        for j in range(3 - i):
            x = 0.15 + j * 0.05 + i * 0.025
            col = (C["frost"], C["sky"], C["lemon"])[(i + j) % 3]
            m.box(x, 0.02, i * 0.035, x + 0.045, 0.10, i * 0.035 + 0.035, col, top=C["icing"])
    return m


def roadwright():
    m = Model()
    house(m, -0.37, -0.14, 0.20, 0.14, H1 + 0.02, C["berry"], 0.16, doors="SW", door_u=-0.20, wall=C["biscuit"])
    m.slab(-0.02, 0.14, 0.14, 0.14, C["choc"], "S", 0, "door")
    m.box(0.22, -0.02, 0.05, 0.36, 0.10, 0.10, C["ginger"], top=C["cream"])
    for y in (-0.03, 0.10):
        m.poly([(0.29 + 0.045 * math.cos(a / 10 * 6.283), y, 0.05 + 0.045 * math.sin(a / 10 * 6.283)) for a in range(10)], C["rose"], "detail")
        m.poly([(0.29 + 0.018 * math.cos(a / 8 * 6.283), y + (0.004 if y > 0 else -0.004), 0.05 + 0.018 * math.sin(a / 8 * 6.283)) for a in range(8)], C["icing"], "detail")
    return m


def architect():
    m = Model()
    walls(m, -0.20, -0.13, 0.20, 0.13, 2 * H1, C["biscuit"], storeys=2)
    iced_gable(m, -0.20, -0.13, 0.20, 0.13, 2 * H1, 0.16, C["blue"], over=0.03, wall=C["biscuit"])
    cherry(m, 0, 0, 2 * H1 + 0.16, r=0.035)
    m.slab(0.08, 0.13, 0.09, 0.09, C["icing"], "S", 0.03, "detail")
    m.slab(0.095, 0.13, 0.06, 0.06, C["sky"], "S", 0.045, "detail", d=0.03)
    return m


def wizard():
    m = Model()
    # a stacked soft-serve tower
    m.cylinder(0, 0, 0, 0.36, 0.12, C["frost"], n=16)
    for z in (0.12, 0.24):
        m.cylinder(0, 0, z - 0.012, z + 0.012, 0.124, C["icing"], n=16)
    m.door(-DOOR_W / 2, 0.12, DOOR_W, DOOR_H, C["grape"], "S")
    m.door(-DOOR_W / 2, 0.12, DOOR_W, DOOR_H, C["grape"], "E")
    m.door(-DOOR_W / 2, -0.12, DOOR_W, DOOR_H, C["grape"], "W")
    for z in (0.16, 0.27):
        for face, v in (("S", 0.121), ("E", 0.121), ("W", -0.121), ("N", -0.121)):
            m.window(-0.025, v, 0.05, 0.05, face, z, C["lemon"])
    # swirl: three frosting tiers
    for i, (r, h) in enumerate(((0.15, 0.10), (0.11, 0.09), (0.07, 0.10))):
        z = 0.36 + i * 0.085
        m.cone(0, 0, z, h, r, C["icing"] if i % 2 == 0 else C["frost"], n=16)
    star_z = 0.36 + 2 * 0.085 + 0.10
    sphere(m, 0, 0, star_z + 0.02, 0.025, C["lemon"], n=10, rings=6)
    return m


# ---------------------------------------------------------------- hunters

def hunter():
    m = Model()
    house(m, -0.24, -0.14, 0.24, 0.14, H1, ROOF["hunter"], 0.15, wall=C["choc"], door_color=C["frost"])
    candy_chimney(m, -0.15, -0.05, H1 + 0.04)
    m.slab(0.10, 0.14, 0.08, 0.06, C["cream"], "S", 0.10, "detail")
    return m


def hunter2():
    m = Model()
    house(m, -0.29, -0.14, 0.13, 0.14, H1, ROOF["hunter"], 0.15, doors="SW", wall=C["choc"], door_color=C["frost"])
    m.box(0.13, -0.10, 0, 0.30, 0.10, 0.12, C["choc"])
    m.pyramid(0.13, -0.10, 0.30, 0.10, 0.12, 0.06, ROOF["hunter"], over=0.015)
    icing_band(m, 0.13, -0.10, 0.30, 0.10, 0.12)
    m.slab(0.17, 0.10, 0.09, 0.06, C["cream"], "S", 0.04, "detail")
    candy_chimney(m, -0.21, -0.05, H1 + 0.04)
    return m


def hunter3():
    m = Model()
    house(m, -0.31, -0.15, 0.12, 0.15, H1 + 0.02, ROOF["hunter"], 0.16, doors="SW", wall=C["choc"], door_color=C["frost"])
    for dx in (0, 0.132):
        for dy in (0, 0.132):
            striped(m, 0.15 + dx + 0.009, -0.07 + dy + 0.009, 0, 0.42, 0.009, (C["icing"], C["cherry"]), bands=8, n=6)
    m.box(0.14, -0.08, 0.35, 0.31, 0.09, 0.42, C["ginger"], top=C["cream"])
    icing_band(m, 0.14, -0.08, 0.31, 0.09, 0.42)
    m.pyramid(0.14, -0.08, 0.31, 0.09, 0.42, 0.10, ROOF["hunter"], over=0.015)
    candy_chimney(m, -0.23, -0.06, H1 + 0.06)
    return m


# ---------------------------------------------------------------- fishers

def fisher():
    m = Model()
    for x in (-0.28, 0.27):
        for y in (-0.14, 0.18):
            striped(m, x, y, 0, 0.05, 0.012, (C["icing"], C["blue"]), bands=2, n=6)
    m.box(-0.30, -0.16, 0.035, 0.30, 0.20, 0.055, C["biscuit"], top=C["cream"])  # wafer deck
    m.box(-0.20, -0.12, 0.055, 0.16, 0.12, 0.055 + H1 - 0.01, C["sky"])
    for face in "S":
        m.slab(-0.02 - 0.012, 0.12, DOOR_W + 0.024, DOOR_H + 0.012, C["icing"], "S", 0.055, "door", d=0.012)
        m.door(-0.02, 0.12, DOOR_W, DOOR_H, C["blue"], "S", 0.055)
    for u in (-0.15, 0.08):
        m.window(u, 0.12, WIN, WIN, "S", 0.055 + 0.06, C["pane"])
    for face, plane in (("E", 0.16), ("W", -0.20)):
        m.window(-0.03, plane, WIN, WIN, face, 0.055 + 0.06, C["pane"])
    m.window(-0.03, -0.12, WIN, WIN, "N", 0.055 + 0.06, C["pane"])
    icing_band(m, -0.20, -0.12, 0.16, 0.12, 0.055 + H1 - 0.01)
    iced_gable(m, -0.20, -0.12, 0.16, 0.12, 0.055 + H1 - 0.01, 0.14, ROOF["fisher"], over=0.03, wall=C["sky"])
    m.cylinder(0.23, 0.10, 0.055, 0.12, 0.03, C["frost"], n=10, top=C["icing"])
    m.box(0.18, -0.10, 0.055, 0.28, 0.03, 0.08, C["mint"], top=C["icing"])
    return m


# ---------------------------------------------------------------- gatherers

def gumdrop_hut(m, x, y, r, h, col):
    """A gumdrop house: a tall dome with sugar crystals on top and a door."""
    dome(m, x, y, 0, r, h, col, n=16, rings=5, tag="wall-round")
    sphere(m, x, y, h - 0.005, 0.022, C["icing"], n=8, rings=5)
    m.slab(x - DOOR_W / 2 - 0.01, y + r * 0.9, DOOR_W + 0.02, DOOR_H * .85 + 0.01, C["icing"], "S", 0, "door", d=0.012)
    m.door(x - DOOR_W / 2, y + r * 0.9, DOOR_W, DOOR_H * .85, C["choc"], "S")
    m.door(y - DOOR_W / 2, x + r * 0.9, DOOR_W, DOOR_H * .85, C["choc"], "E")
    m.door(y - DOOR_W / 2, x - r * 0.9, DOOR_W, DOOR_H * .85, C["choc"], "W")


def jar(m, x, y, fill):
    m.cylinder(x, y, 0, 0.05, 0.03, C["sky"], n=10, top=C["icing"])
    m.cylinder(x, y, 0.005, 0.035, 0.031, fill, n=10, tag="wall")


def gatherer():
    m = Model()
    gumdrop_hut(m, 0, 0, 0.19, 0.27, ROOF["gatherer"])
    jar(m, 0.17, 0.15, C["berry"])
    return m


def gatherer2():
    m = Model()
    gumdrop_hut(m, -0.12, 0, 0.19, 0.27, ROOF["gatherer"])
    house(m, 0.10, -0.12, 0.33, 0.10, 0.12, C["frost"], 0.10, doors="E", wall=C["biscuit"])
    jar(m, 0.13, 0.16, C["berry"])
    jar(m, 0.21, 0.16, C["grape"])
    return m


def gatherer3():
    m = Model()
    gumdrop_hut(m, -0.15, -0.02, 0.20, 0.30, ROOF["gatherer"])
    gumdrop_hut(m, 0.19, -0.04, 0.15, 0.22, C["lemon"])
    jar(m, 0.03, 0.17, C["berry"])
    jar(m, 0.11, 0.18, C["grape"])
    jar(m, 0.30, 0.13, C["orange"])
    return m


# ---------------------------------------------------------------- lumber

def swiss_rolls(m, x0, x1, y, z, r, rows=2):
    """Logs as swiss rolls: sponge with a pink cream spiral on the end."""
    n = int((x1 - x0) / (2 * r))
    for row in range(rows):
        k = n - row
        start = x0 + row * r + (x1 - x0 - 2 * r * n) / 2
        for i in range(k):
            cx = start + r + i * 2 * r
            cz = z + r + row * r * 1.7
            sides = 10
            pts = [(cx + r * math.cos(2 * math.pi * (j + .5) / sides), cz + r * math.sin(2 * math.pi * (j + .5) / sides)) for j in range(sides)]
            g = m.group()
            for j in range(sides):
                (ax, az), (bx, bz) = pts[j], pts[(j + 1) % sides]
                m.poly([(ax, y - 0.12, az), (bx, y - 0.12, bz), (bx, y, bz), (ax, y, az)], C["caramel"], "wall-round", g)
            m.poly([(x, y + 0.002, zz) for x, zz in pts], C["cream"], "detail")
            ring = [(cx + r * .6 * math.cos(2 * math.pi * j / 10), y + 0.004, cz + r * .6 * math.sin(2 * math.pi * j / 10)) for j in range(10)]
            m.poly(ring, C["frost"], "detail")
            ring2 = [(cx + r * .3 * math.cos(2 * math.pi * j / 8), y + 0.006, cz + r * .3 * math.sin(2 * math.pi * j / 8)) for j in range(8)]
            m.poly(ring2, C["cream"], "detail")


def wafer_shed(m, x0, y0, x1, y1, h, rh):
    for x in (x0, x1 - 0.02):
        for y in (y0, y1 - 0.02):
            striped(m, x + 0.01, y + 0.01, 0, h, 0.01, (C["icing"], C["cherry"]), bands=5, n=6)
    m.box(x0, y0, 0, x1, y0 + 0.02, h, C["biscuit"])
    grid_gable(m, x0, y0, x1, y1, h, rh, C["caramel"], nx=6, ny=2, over=0.02, wall=C["biscuit"])


def lumber():
    m = Model()
    wafer_shed(m, -0.30, -0.14, 0.30, 0.14, 0.17, 0.14)
    swiss_rolls(m, -0.25, 0.25, 0.12, 0, 0.035, rows=3)
    return m


def lumber2():
    m = Model()
    wafer_shed(m, -0.34, -0.14, 0.08, 0.14, 0.17, 0.14)
    swiss_rolls(m, -0.30, 0.04, 0.12, 0, 0.034, rows=3)
    house(m, 0.08, -0.12, 0.33, 0.12, 0.15, C["frost"], 0.12, doors="SE")
    return m


def lumber3():
    m = Model()
    wafer_shed(m, -0.37, -0.15, 0.04, 0.15, 0.18, 0.15)
    swiss_rolls(m, -0.33, 0.0, 0.13, 0, 0.035, rows=3)
    walls(m, 0.04, -0.13, 0.36, 0.13, 2 * H1, C["ginger"], doors="SE", storeys=2)
    iced_gable(m, 0.04, -0.13, 0.36, 0.13, 2 * H1, 0.14, C["frost"], over=0.03, wall=C["ginger"])
    # cookie saw wheel
    g = m.group()
    m.poly([(0.20 + 0.06 * math.cos(a / 12 * 6.283), 0.135, 0.08 + 0.06 * math.sin(a / 12 * 6.283)) for a in range(12)], C["caramel"], "detail", g)
    for a in range(6):
        m.poly([(0.20 + 0.035 * math.cos(a / 6 * 6.283) + 0.008 * math.cos(b / 6 * 6.283), 0.14, 0.08 + 0.035 * math.sin(a / 6 * 6.283) + 0.008 * math.sin(b / 6 * 6.283)) for b in range(6)], C["darkchoc"], "detail")
    return m


# ---------------------------------------------------------------- wolves

def crystal(m, x, y, h, r, col, lean=0.0):
    """A rock-candy crystal: a hexagonal prism with a pointed tip."""
    n = 6
    pts = [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    top = h * 0.8
    tx, ty = x + lean, y
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        m.poly([(ax, ay, 0), (bx, by, 0), (bx + lean * .8, by, top), (ax + lean * .8, ay, top)], col, "wall")
        m.poly([(ax + lean * .8, ay, top), (bx + lean * .8, by, top), (tx, ty, h)], col, "wall")


def cave(m, x0, x1, y, h, cols):
    """A rock-candy cave: a ring of crystals round a dark doorway."""
    w = x1 - x0
    spots = [(-0.46, 0.7, 0.07), (-0.30, 1.0, 0.08), (-0.12, 1.25, 0.08), (0.08, 1.3, 0.085), (0.26, 1.1, 0.08), (0.42, 0.75, 0.07)]
    for i, (fx, fh, r) in enumerate(spots):
        crystal(m, (x0 + x1) / 2 + fx * w, y - 0.06 - (i % 2) * 0.04, h * fh, r * w / 0.4, cols[i % len(cols)], lean=fx * 0.06)
    for i, (fx, fh, r) in enumerate(((-0.36, 0.5, 0.05), (0.0, 0.62, 0.05), (0.34, 0.48, 0.05))):
        crystal(m, (x0 + x1) / 2 + fx * w, y + 0.05, h * fh, r * w / 0.4, cols[(i + 1) % len(cols)])
    m.box(x0 + w * .3, y - 0.02, 0, x1 - w * .3, y + 0.02, h * 0.55, C["licorice"])
    m.door(x0 + w * .34, y + 0.02, w * .32, h * 0.45, C["licorice"], "S")


def wolves():
    m = Model()
    cave(m, -0.22, 0.22, 0.0, 0.22, (C["crystal1"], C["crystal2"], C["crystal3"]))
    m.cylinder(0.17, 0.19, 0, 0.02, 0.035, C["frost"], n=10, top=C["sky"])
    return m


def wolves2():
    m = Model()
    cave(m, -0.27, 0.13, 0.0, 0.22, (C["crystal2"], C["crystal1"], C["crystal3"]))
    for x0, y0, x1, y1 in ((0.15, -0.12, 0.31, -0.12), (0.31, -0.12, 0.31, 0.14), (0.15, 0.14, 0.31, 0.14)):
        n = 3
        for i in range(n):
            t = i / (n - 1)
            striped(m, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 0, 0.07, 0.008, (C["icing"], C["cherry"]), bands=3, n=6)
    return m


def wolves3():
    m = Model()
    cave(m, -0.34, 0.08, 0.0, 0.26, (C["crystal3"], C["crystal2"], C["crystal1"]))
    crystal(m, 0.22, -0.02, 0.42, 0.06, C["crystal2"])
    crystal(m, 0.30, 0.07, 0.30, 0.05, C["crystal1"])
    crystal(m, 0.15, 0.10, 0.22, 0.04, C["crystal3"])
    return m


BUILDINGS = {
    "cottage": cottage, "cottage2": cottage2, "cottage3": cottage3,
    "farm": farm, "farm2": farm2, "farm3": farm3,
    "market": market, "well": well,
    "hunter": hunter, "hunter2": hunter2, "hunter3": hunter3,
    "fisher": fisher,
    "gatherer": gatherer, "gatherer2": gatherer2, "gatherer3": gatherer3,
    "cookhouse": cookhouse,
    "lumber": lumber, "lumber2": lumber2, "lumber3": lumber3,
    "tannery": tannery,
    "wolves": wolves, "wolves2": wolves2, "wolves3": wolves3,
    "paver": paver, "architect": architect, "roadwright": roadwright, "wizard": wizard,
}
