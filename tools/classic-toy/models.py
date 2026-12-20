"""Building models for the Classic toy village, in tile units.

Front (+y) is the S view. Roof colour marks the trade, so a board reads at a
glance: farms mustard, hunters orange, gatherers plum, fishers teal, lumber
green, wolf dens slate, civic buildings blue, homes brick red.
"""
from kit import Model, P

H1 = 0.17          # one storey
WIN = 0.058        # window size
DOOR_W, DOOR_H = 0.07, 0.115
ROOF = {
    "home": P["brick"], "farm": P["mustard"], "hunter": P["orange"], "gatherer": P["plum"],
    "fisher": P["teal"], "lumber": P["green"], "wolves": P["slate"], "civic": P["blue"],
    "wizard": P["lilac"],
}


def walls(m, x0, y0, x1, y1, h, color, doors="SEW", door_u=None, windows=True, door_color=None, storeys=1):
    m.box(x0, y0, 0, x1, y1, h, color)
    w, d = x1 - x0, y1 - y0
    dc = door_color or P["dark"]
    zs = [0.06 + i * H1 for i in range(storeys)]
    # front
    du = door_u if door_u is not None else (x0 + x1) / 2 - DOOR_W / 2
    if "S" in doors:
        m.door(du, y1, DOOR_W, DOOR_H, dc, "S")
    if windows:
        for z in zs:
            spots = _spots(x0, x1, du if ("S" in doors and z < 0.1) else None)
            for u in spots:
                m.window(u, y1, WIN, WIN, "S", z)
    # sides: E wall is x = x1 with u along y; W wall is x = x0.
    for face, plane in (("E", x1), ("W", x0)):
        if face in doors and d >= 0.14:
            m.door((y0 + y1) / 2 - DOOR_W / 2 + (0.03 if d > 0.24 else 0), plane, DOOR_W, DOOR_H, dc, face)
            if windows and d > 0.24:
                for z in zs:
                    m.window(y0 + 0.04, plane, WIN, WIN, face, z)
            if windows:
                for z in zs[1:]:
                    m.window((y0 + y1) / 2 - WIN / 2, plane, WIN, WIN, face, z)
        elif windows and d >= 0.12:
            for z in zs:
                m.window((y0 + y1) / 2 - WIN / 2, plane, WIN, WIN, face, z)
    if windows:
        for z in zs:
            for u in _spots(x0, x1, None, 2 if w > 0.3 else 1):
                m.window(u, y0, WIN, WIN, "N", z)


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


def house(m, x0, y0, x1, y1, h, wall, roof, rh, axis="x", over=0.025, **kw):
    walls(m, x0, y0, x1, y1, h, wall, **kw)
    m.gable(x0, y0, x1, y1, h, rh, roof, axis=axis, over=over, wall=wall)


def chimney(m, x, y, z, h=0.12, s=0.045):
    m.box(x, y, z, x + s, y + s, z + h, P["stone"], top=P["dark"])


def logs(m, x0, x1, y, z, r, rows=2, color=None):
    """A pile of logs lying along y (end grain to the front)."""
    n = int((x1 - x0) / (2 * r))
    for row in range(rows):
        k = n - row
        start = x0 + row * r + (x1 - x0 - 2 * r * n) / 2
        for i in range(k):
            cx = start + r + i * 2 * r
            cz = z + r + row * r * 1.7
            # A cylinder on its side: build as a prism along y.
            m_log(m, cx, y, cz, r, color or P["wood"])


def m_log(m, cx, y, cz, r, color, length=0.12, n=8):
    import math
    pts = [(cx + r * math.cos(2 * math.pi * (i + .5) / n), cz + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
    for i in range(n):
        (ax, az), (bx, bz) = pts[i], pts[(i + 1) % n]
        m.poly([(ax, y - length, az), (bx, y - length, bz), (bx, y, bz), (ax, y, az)], color, "wall-round")
    m.poly([(x, y + 0.002, z) for x, z in pts], P["sand"], "detail")


def fence_run(m, x0, y0, x1, y1, h=0.06, post=0.018):
    import math
    length = math.hypot(x1 - x0, y1 - y0)
    n = max(2, int(length / 0.09) + 1)
    for i in range(n):
        t = i / (n - 1)
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        m.box(x - post / 2, y - post / 2, 0, x + post / 2, y + post / 2, h, P["wood"])
    rail = 0.012
    if abs(y1 - y0) < 1e-6:
        m.box(min(x0, x1), y0 - rail / 2, h * .55, max(x0, x1), y0 + rail / 2, h * .55 + rail, P["sand"])
    else:
        m.box(x0 - rail / 2, min(y0, y1), h * .55, x0 + rail / 2, max(y0, y1), h * .55 + rail, P["sand"])


def crate(m, x, y, s, fill):
    m.box(x, y, 0, x + s, y + s, s * .7, P["wood"], top=fill)


def barrel(m, x, y, r=0.03, h=0.07, color=None):
    m.cylinder(x, y, 0, h, r, color or P["wood"], n=10, top=P["sand"])


# ------------------------------------------------------------- buildings

def cottage():
    m = Model()
    house(m, -0.17, -0.13, 0.17, 0.13, H1, P["cream"], ROOF["home"], 0.15)
    chimney(m, 0.07, -0.07, H1 + 0.03)
    return m


def cottage2():
    m = Model()
    house(m, -0.25, -0.13, 0.08, 0.13, H1, P["cream"], ROOF["home"], 0.15, doors="SW")
    house(m, 0.08, -0.10, 0.25, 0.10, 0.13, P["sky"], ROOF["home"], 0.10, axis="y", over=0.02, doors="E")
    chimney(m, -0.18, -0.07, H1 + 0.03)
    return m


def cottage3():
    m = Model()
    walls(m, -0.22, -0.14, 0.22, 0.14, 2 * H1, P["cream"], storeys=2)
    m.gable(-0.22, -0.14, 0.22, 0.14, 2 * H1, 0.17, ROOF["home"], over=0.025, wall=P["cream"])
    # front cross gable over the door
    m.gable(-0.07, 0.06, 0.07, 0.17, 2 * H1 - 0.02, 0.11, ROOF["home"], axis="y", over=0.015, wall=P["cream"])
    m.box(-0.07, 0.14, 0, 0.07, 0.17, 2 * H1 - 0.02, P["cream"])
    m.window(-0.025, 0.17, 0.05, 0.05, "S", 2 * H1 - 0.005, P["navy"])
    chimney(m, 0.12, -0.08, 2 * H1 + 0.04)
    return m


def barn(m, x0, y0, x1, y1, h=0.19, rh=0.16):
    m.box(x0, y0, 0, x1, y1, h, P["red"])
    w = x1 - x0
    # big double door with a pale frame
    dw, dh = min(0.16, w * .45), 0.15
    cx = (x0 + x1) / 2
    m.slab(cx - dw / 2 - 0.012, y1, dw + 0.024, dh + 0.012, P["cream"], "S", 0, "door")
    m.slab(cx - dw / 2, y1, dw, dh, P["wood"], "S", 0, "door", d=0.03)
    m.slab(cx - 0.004, y1, 0.008, dh, P["cream"], "S", 0, "door", d=0.035)
    m.window(cx - 0.03, y1, 0.06, 0.04, "S", h + 0.02, P["cream"])
    for face, plane in (("E", x1), ("W", x0)):
        m.door((y0 + y1) / 2 - 0.045, plane, 0.09, 0.12, P["wood"], face)
    m.gable(x0, y0, x1, y1, h, rh, ROOF["farm"], over=0.025, wall=P["red"])


def silo(m, x, y, r=0.06, h=0.30):
    m.cylinder(x, y, 0, h, r, P["cream"], n=14)
    m.cone(x, y, h, 0.09, r, ROOF["farm"], n=14, over=0.012)


def farm():
    m = Model()
    barn(m, -0.27, -0.15, 0.27, 0.15)
    m.box(0.16, 0.17, 0, 0.26, 0.24, 0.05, P["mustard"], top=P["gold"])  # hay bale
    return m


def farm2():
    m = Model()
    barn(m, -0.36, -0.15, 0.20, 0.15)
    silo(m, 0.30, -0.02)
    m.box(-0.34, 0.17, 0, -0.24, 0.24, 0.05, P["mustard"], top=P["gold"])
    return m


def farm3():
    m = Model()
    barn(m, -0.37, -0.17, 0.21, 0.17, h=0.21, rh=0.18)
    silo(m, 0.30, -0.07, r=0.065, h=0.36)
    silo(m, 0.33, 0.12, r=0.05, h=0.26)
    m.box(-0.36, 0.19, 0, -0.26, 0.26, 0.05, P["mustard"], top=P["gold"])
    m.box(-0.25, 0.19, 0, -0.15, 0.26, 0.05, P["mustard"], top=P["gold"])
    return m


def market():
    m = Model()
    m.box(-0.26, -0.12, 0, 0.26, -0.08, 0.20, P["cream"])  # back wall
    m.box(-0.22, 0.04, 0, 0.22, 0.12, 0.07, P["wood"], top=P["sand"])  # counter
    for x in (-0.25, 0.235):
        for y in (-0.11, 0.105):
            m.box(x, y, 0, x + 0.016, y + 0.016, 0.20, P["wood"])
    # striped awning: alternate red and cream bands
    bands = 6
    for i in range(bands):
        a = -0.28 + i * 0.56 / bands
        m.gable(a, -0.14, a + 0.56 / bands, 0.15, 0.20, 0.08, P["red"] if i % 2 == 0 else P["white"], over=0.0)
    for i, c in enumerate((P["orange"], P["leaf"], P["red"], P["mustard"])):
        m.box(-0.19 + i * 0.1, 0.06, 0.07, -0.13 + i * 0.1, 0.10, 0.10, c)
    return m


def well():
    m = Model()
    m.cylinder(0, 0, 0, 0.09, 0.13, P["stone"], n=14, top=P["navy"])
    for x in (-0.12, 0.10):
        m.box(x, -0.012, 0.0, x + 0.022, 0.012, 0.26, P["wood"])
    m.gable(-0.16, -0.09, 0.16, 0.09, 0.25, 0.09, ROOF["civic"], over=0.0, wall=P["wood"])
    m.box(-0.10, -0.006, 0.19, 0.10, 0.006, 0.2, P["dark"])
    m.cylinder(0.0, 0.0, 0.11, 0.16, 0.025, P["wood"], n=8)
    return m


def cabin(m, x0, y0, x1, y1, h, roof, rh, **kw):
    house(m, x0, y0, x1, y1, h, P["wood"], roof, rh, door_color=P["dark"], **kw)


def hunter():
    m = Model()
    cabin(m, -0.24, -0.14, 0.24, 0.14, H1, ROOF["hunter"], 0.15)
    chimney(m, -0.16, -0.08, H1 + 0.03)
    m.slab(0.10, 0.14, 0.08, 0.06, P["sand"], "S", 0.10, "detail")  # hide on the wall
    return m


def hunter2():
    m = Model()
    cabin(m, -0.29, -0.14, 0.13, 0.14, H1, ROOF["hunter"], 0.15, doors="SW")
    m.box(0.13, -0.10, 0, 0.30, 0.10, 0.12, P["wood"])
    m.pyramid(0.13, -0.10, 0.30, 0.10, 0.12, 0.06, ROOF["hunter"], over=0.015)
    m.door(-0.04, 0.30, DOOR_W, 0.09, P["dark"], "E")
    m.slab(0.17, 0.10, 0.09, 0.06, P["sand"], "S", 0.04, "detail")
    chimney(m, -0.22, -0.08, H1 + 0.03)
    return m


def tower(m, x, y, s, h, roof, top=0.10):
    for dx in (0, s - 0.018):
        for dy in (0, s - 0.018):
            m.box(x + dx, y + dy, 0, x + dx + 0.018, y + dy + 0.018, h, P["wood"])
    m.box(x - 0.01, y - 0.01, h - 0.07, x + s + 0.01, y + s + 0.01, h, P["wood"], top=P["sand"])
    m.pyramid(x - 0.01, y - 0.01, x + s + 0.01, y + s + 0.01, h, top, roof, over=0.015)


def hunter3():
    m = Model()
    cabin(m, -0.31, -0.15, 0.12, 0.15, H1 + 0.02, ROOF["hunter"], 0.16, doors="SW")
    tower(m, 0.15, -0.07, 0.15, 0.42, ROOF["hunter"])
    chimney(m, -0.24, -0.09, H1 + 0.05)
    return m


def fisher():
    m = Model()
    m.box(-0.30, -0.16, 0, 0.30, 0.20, 0.035, P["wood"], top=P["sand"])  # deck
    house(m, -0.20, -0.12, 0.16, 0.12, H1 - 0.01, P["sky"], ROOF["fisher"], 0.14, doors="SEW")
    for z in (0.035,):
        m.box(-0.30, -0.16, z, 0.30, 0.20, z, P["sand"])
    barrel(m, 0.23, 0.10, h=0.075)
    m.box(0.18, -0.10, 0.035, 0.28, 0.03, 0.06, P["teal"], top=P["ice"])  # fish crate
    return m


def round_hut(m, x, y, r, h, roof, rh, door=True):
    m.cylinder(x, y, 0, h, r, P["sand"], n=14)
    m.cone(x, y, h, rh, r, roof, n=14, over=0.03)
    if door:
        m.door(x - DOOR_W / 2, y + r * 0.97, DOOR_W, DOOR_H * .9, P["dark"], "S")
        m.door(y - DOOR_W / 2, x + r * 0.97, DOOR_W, DOOR_H * .9, P["dark"], "E")
        m.door(y - DOOR_W / 2, x - r * 0.97, DOOR_W, DOOR_H * .9, P["dark"], "W")


def basket(m, x, y, fill):
    m.cylinder(x, y, 0, 0.04, 0.032, P["clay"], n=10, top=fill)


def gatherer():
    m = Model()
    round_hut(m, 0, 0, 0.19, 0.15, ROOF["gatherer"], 0.17)
    basket(m, 0.17, 0.15, P["red"])
    return m


def gatherer2():
    m = Model()
    round_hut(m, -0.12, 0, 0.19, 0.15, ROOF["gatherer"], 0.17)
    house(m, 0.10, -0.12, 0.33, 0.10, 0.12, P["sand"], ROOF["gatherer"], 0.10, doors="E")
    basket(m, 0.12, 0.16, P["red"])
    basket(m, 0.20, 0.16, P["plum"])
    return m


def gatherer3():
    m = Model()
    round_hut(m, -0.15, -0.02, 0.20, 0.17, ROOF["gatherer"], 0.19)
    round_hut(m, 0.19, -0.04, 0.15, 0.13, ROOF["gatherer"], 0.14)
    basket(m, 0.03, 0.17, P["red"])
    basket(m, 0.11, 0.18, P["plum"])
    basket(m, 0.30, 0.13, P["mustard"])
    return m


def cookhouse():
    m = Model()
    house(m, -0.27, -0.14, 0.20, 0.14, H1, P["cream"], ROOF["civic"], 0.15, doors="SW")
    m.box(0.20, -0.08, 0, 0.29, 0.08, 0.12, P["stone"])  # oven
    m.pyramid(0.20, -0.08, 0.29, 0.08, 0.12, 0.04, P["slate"], over=0.01)
    chimney(m, 0.22, -0.03, 0.15, h=0.16, s=0.05)
    chimney(m, -0.19, -0.08, H1 + 0.03)
    return m


def shed(m, x0, y0, x1, y1, h, roof, rh):
    for x in (x0, x1 - 0.02):
        for y in (y0, y1 - 0.02):
            m.box(x, y, 0, x + 0.02, y + 0.02, h, P["wood"])
    m.box(x0, y0, 0, x1, y0 + 0.02, h, P["wood"])  # back wall
    m.gable(x0, y0, x1, y1, h, rh, roof, over=0.02, wall=P["wood"])


def lumber():
    m = Model()
    shed(m, -0.30, -0.14, 0.30, 0.14, 0.17, ROOF["lumber"], 0.14)
    logs(m, -0.25, 0.25, 0.12, 0, 0.035, rows=3)
    return m


def lumber2():
    m = Model()
    shed(m, -0.34, -0.14, 0.08, 0.14, 0.17, ROOF["lumber"], 0.14)
    logs(m, -0.30, 0.04, 0.12, 0, 0.034, rows=3)
    cabin(m, 0.08, -0.12, 0.33, 0.12, 0.15, ROOF["lumber"], 0.12, doors="SE")
    return m


def lumber3():
    m = Model()
    shed(m, -0.37, -0.15, 0.04, 0.15, 0.18, ROOF["lumber"], 0.15)
    logs(m, -0.33, 0.0, 0.13, 0, 0.035, rows=3)
    cabin(m, 0.04, -0.13, 0.36, 0.13, 2 * H1, ROOF["lumber"], 0.14, doors="SE", storeys=2)
    m.cylinder(0.20, 0.135, 0.02, 0.13, 0.055, P["stone"], n=12, top=P["slate"])  # saw wheel
    return m


def tannery():
    m = Model()
    house(m, -0.30, -0.13, 0.10, 0.13, H1, P["cream"], ROOF["civic"], 0.14, doors="SW")
    # drying rack with hides
    for x in (0.13, 0.33):
        m.box(x, 0.0, 0, x + 0.016, 0.016, 0.17, P["wood"])
    m.box(0.13, 0.0, 0.15, 0.346, 0.016, 0.165, P["wood"])
    for i, c in enumerate((P["clay"], P["sand"], P["rust"])):
        m.slab(0.15 + i * 0.065, 0.016, 0.05, 0.08, c, "S", 0.065, "detail")
    barrel(m, 0.17, 0.12, r=0.035, h=0.06, color=P["blue"])
    return m


def kennel(m, x0, y0, x1, y1, h, rh):
    m.box(x0, y0, 0, x1, y1, h, P["stone"])
    m.gable(x0, y0, x1, y1, h, rh, ROOF["wolves"], axis="y", over=0.02, wall=P["stone"])
    w = x1 - x0
    for face in "S":
        m.door((x0 + x1) / 2 - w * .2, y1, w * .4, h * .7, P["black"], face)
    m.door((y0 + y1) / 2 - 0.04, x1, 0.08, h * .6, P["black"], "E")
    m.door((y0 + y1) / 2 - 0.04, x0, 0.08, h * .6, P["black"], "W")


def wolves():
    m = Model()
    kennel(m, -0.20, -0.15, 0.20, 0.15, 0.15, 0.15)
    m.box(0.10, 0.17, 0, 0.18, 0.21, 0.02, P["blue"], top=P["sky"])  # water bowl
    return m


def wolves2():
    m = Model()
    kennel(m, -0.25, -0.14, 0.10, 0.14, 0.15, 0.14)
    fence_run(m, 0.12, -0.12, 0.30, -0.12)
    fence_run(m, 0.30, -0.12, 0.30, 0.14)
    fence_run(m, 0.12, 0.14, 0.30, 0.14)
    return m


def wolves3():
    m = Model()
    kennel(m, -0.33, -0.15, 0.07, 0.15, 0.18, 0.16)
    tower(m, 0.13, -0.08, 0.15, 0.36, ROOF["wolves"])
    fence_run(m, 0.09, 0.17, 0.34, 0.17)
    return m


def paver():
    m = Model()
    house(m, -0.28, -0.13, 0.12, 0.13, H1, P["stone"], ROOF["civic"], 0.14, doors="SW")
    for i in range(3):
        for j in range(3 - i):
            x = 0.15 + j * 0.05 + i * 0.025
            m.box(x, 0.02, i * 0.035, x + 0.045, 0.10, i * 0.035 + 0.035, P["stone"], top=P["white"])
    return m


def roadwright():
    m = Model()
    house(m, -0.37, -0.14, 0.20, 0.14, H1 + 0.02, P["stone"], ROOF["civic"], 0.16, doors="SW", door_u=-0.20)
    m.slab(-0.02, 0.14, 0.14, 0.14, P["wood"], "S", 0, "door")  # wide cart door
    # cart: box on two wheels
    m.box(0.22, -0.02, 0.05, 0.36, 0.10, 0.10, P["wood"], top=P["sand"])
    for y in (-0.03, 0.10):
        m.poly([(0.29 + 0.045 * __import__("math").cos(a / 8 * 6.283), y, 0.05 + 0.045 * __import__("math").sin(a / 8 * 6.283)) for a in range(8)], P["dark"], "detail")
    m.box(0.36, 0.03, 0.06, 0.42, 0.045, 0.075, P["wood"])
    return m


def architect():
    m = Model()
    walls(m, -0.20, -0.13, 0.20, 0.13, 2 * H1, P["cream"], storeys=2)
    m.gable(-0.20, -0.13, 0.20, 0.13, 2 * H1, 0.16, ROOF["civic"], over=0.025, wall=P["cream"])
    # cupola
    m.box(-0.045, -0.045, 2 * H1 + 0.10, 0.045, 0.045, 2 * H1 + 0.18, P["white"])
    m.pyramid(-0.045, -0.045, 0.045, 0.045, 2 * H1 + 0.18, 0.08, ROOF["civic"], over=0.015)
    m.slab(0.08, 0.13, 0.09, 0.09, P["white"], "S", 0.03, "detail")  # plan board
    m.slab(0.095, 0.13, 0.06, 0.06, P["blue"], "S", 0.045, "detail", d=0.03)
    return m


def wizard():
    m = Model()
    m.cylinder(0, 0, 0, 0.42, 0.13, P["stone"], n=16)
    m.cone(0, 0, 0.42, 0.30, 0.13, ROOF["wizard"], n=16, over=0.04)
    m.door(-DOOR_W / 2, 0.128, DOOR_W, DOOR_H, P["plum"], "S")
    m.door(-DOOR_W / 2, 0.128, DOOR_W, DOOR_H, P["plum"], "E")
    m.door(-DOOR_W / 2, -0.128, DOOR_W, DOOR_H, P["plum"], "W")
    for z in (0.20, 0.31):
        m.window(-0.025, 0.129, 0.05, 0.06, "S", z, P["gold"])
        m.window(-0.025, 0.129, 0.05, 0.06, "E", z, P["gold"])
        m.window(-0.025, -0.129, 0.05, 0.06, "W", z, P["gold"])
        m.window(-0.025, -0.129, 0.05, 0.06, "N", z, P["gold"])
    m.cylinder(0, 0, 0.71, 0.75, 0.025, P["gold"], n=8)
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
