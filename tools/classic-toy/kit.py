"""Drawing kit for the Classic "toy village" style.

Everything is drawn from simple shapes: flat colour, at most three tones per
surface (lit, side, shade), one dark outline round each silhouette and a thin
line between surfaces. No texture, noise or dithering.

Buildings are small 3D models (boxes, gable and pyramid roofs, cylinders and
cones) rendered with a z-buffer at SS x supersampling, so the four facing views
and the winter snow come from the same model. Trees and scenery are 2D shapes
drawn with the same palette and outline rules.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 4  # supersampling factor
OUTLINE = (52, 38, 44)

# Palette: warm painted wood. Keep every colour in the style to this list.
P = {
    "outline": OUTLINE,
    "cream": (240, 226, 192), "sand": (226, 196, 140), "clay": (214, 150, 104),
    "brick": (196, 82, 64), "rust": (170, 72, 52), "mustard": (226, 172, 64),
    "orange": (230, 132, 58), "plum": (128, 76, 112), "rose": (232, 150, 160),
    "pink": (246, 190, 200), "sky": (150, 194, 222), "blue": (74, 116, 168),
    "navy": (52, 74, 120), "teal": (54, 120, 118), "pine": (52, 110, 92),
    "leaf": (104, 160, 84), "fresh": (146, 194, 96), "sage": (178, 196, 140),
    "olive": (150, 150, 72), "wood": (156, 104, 66), "bark": (116, 76, 54),
    "dark": (84, 58, 48), "stone": (170, 166, 158), "slate": (112, 116, 126),
    "white": (246, 244, 236), "snow": (240, 244, 250), "ice": (196, 220, 236),
    "black": (60, 52, 58), "gold": (240, 200, 80), "red": (210, 70, 60),
    "green": (84, 140, 76), "lilac": (176, 150, 204),
}


def mix(a, b, t):
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


SHADE_TINT = (70, 64, 120)


def tone(color, level):
    """level 0 = lit, 1 = side, 2 = shade."""
    if level == 0:
        return color
    r, g, b = color
    if level == 1:
        return mix((int(r * .9), int(g * .9), int(b * .93)), SHADE_TINT, 0.08)
    return mix((int(r * .76), int(g * .76), int(b * .84)), SHADE_TINT, 0.14)


# ---------------------------------------------------------------- 3D models

class Model:
    def __init__(self):
        self.faces = []  # (verts Nx3, color, tag, group)
        self.groups = 0

    def group(self):
        self.groups += 1
        return self.groups

    def poly(self, verts, color, tag="", group=None):
        """Faces in one group (the sides of a cylinder) get no lines between them."""
        self.faces.append((np.array(verts, float), color, tag, group or self.group()))

    def box(self, x0, y0, z0, x1, y1, z1, color, tag="wall", top=None):
        a = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
        b = [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        self.poly([b[0], b[1], b[2], b[3]], top or color, "top" if tag != "roof" else "roof")
        self.poly([a[3], a[2], b[2], b[3]], color, tag)  # +y (south, front)
        self.poly([a[1], a[0], b[0], b[1]], color, tag)  # -y
        self.poly([a[2], a[1], b[1], b[2]], color, tag)  # +x
        self.poly([a[0], a[3], b[3], b[0]], color, tag)  # -x

    def gable(self, x0, y0, x1, y1, z, h, color, axis="x", over=0.0, wall=None):
        """Gable roof on the rectangle, ridge along axis, eaves `over` beyond it.
        Gable-end triangles take `wall` colour (the wall under them)."""
        wall = wall or color
        if axis == "x":
            ym = (y0 + y1) / 2
            X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
            self.poly([(X0, Y1, z), (X1, Y1, z), (X1, ym, z + h), (X0, ym, z + h)], color, "roof")
            self.poly([(X1, Y0, z), (X0, Y0, z), (X0, ym, z + h), (X1, ym, z + h)], color, "roof")
            # eave bands stay roof-coloured under winter snow
            for Ye in (Y1, Y0):
                t = 0.22
                self.poly([(X0, Ye, z + .002), (X1, Ye, z + .002), (X1, Ye + (ym - Ye) * t, z + h * t + .002), (X0, Ye + (ym - Ye) * t, z + h * t + .002)], color, "eave")
            # ridge cap
            t = 0.16
            self.poly([(X0, ym + (Y1 - ym) * t, z + h * (1 - t) + .003), (X1, ym + (Y1 - ym) * t, z + h * (1 - t) + .003),
                       (X1, ym, z + h + .003), (X0, ym, z + h + .003)], tone(color, 2), "trim")
            self.poly([(x0, y1, z), (x0, ym, z + h), (x0, y0, z)], wall, "wall")
            self.poly([(x1, y0, z), (x1, ym, z + h), (x1, y1, z)], wall, "wall")
            # eave thickness
            self.poly([(X0, Y1, z), (X0, Y1, z - 0.02), (X1, Y1, z - 0.02), (X1, Y1, z)], tone(color, 2), "trim")
        else:
            xm = (x0 + x1) / 2
            X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
            self.poly([(X1, Y0, z), (X1, Y1, z), (xm, Y1, z + h), (xm, Y0, z + h)], color, "roof")
            self.poly([(X0, Y1, z), (X0, Y0, z), (xm, Y0, z + h), (xm, Y1, z + h)], color, "roof")
            for Xe in (X1, X0):
                t = 0.22
                self.poly([(Xe, Y0, z + .002), (Xe, Y1, z + .002), (Xe + (xm - Xe) * t, Y1, z + h * t + .002), (Xe + (xm - Xe) * t, Y0, z + h * t + .002)], color, "eave")
            # eave thickness on the front gable end
            self.poly([(X0, Y1, z), (xm, Y1, z + h), (xm, Y1, z + h - 0.02), (X0, Y1, z - 0.02)], tone(color, 2), "trim")
            self.poly([(xm, Y1, z + h), (X1, Y1, z), (X1, Y1, z - 0.02), (xm, Y1, z + h - 0.02)], tone(color, 2), "trim")
            self.poly([(x0, y1, z), (x1, y1, z), (xm, y1, z + h)], wall, "wall")
            self.poly([(x1, y0, z), (x0, y0, z), (xm, y0, z + h)], wall, "wall")

    def pyramid(self, x0, y0, x1, y1, z, h, color, over=0.0, apex=None):
        X0, X1, Y0, Y1 = x0 - over, x1 + over, y0 - over, y1 + over
        ax, ay = apex or ((x0 + x1) / 2, (y0 + y1) / 2)
        top = (ax, ay, z + h)
        c = [(X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z)]
        for i in range(4):
            self.poly([c[i], c[(i + 1) % 4], top], color, "roof")

    def cylinder(self, cx, cy, z0, z1, r, color, n=12, tag="wall", top=None):
        pts = [(cx + r * math.cos(2 * math.pi * (i + .5) / n), cy + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
        g = self.group()
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            self.poly([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], color, tag + "-round", g)
        self.poly([(x, y, z1) for x, y in pts], top or color, "top")

    def cone(self, cx, cy, z, h, r, color, n=12, over=0.0):
        r += over
        pts = [(cx + r * math.cos(2 * math.pi * (i + .5) / n), cy + r * math.sin(2 * math.pi * (i + .5) / n)) for i in range(n)]
        g = self.group()
        for i in range(n):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
            self.poly([(ax, ay, z), (bx, by, z), (cx, cy, z + h)], color, "roof-round", g)

    # Facade details: thin slabs sitting just proud of a wall.
    def door(self, x, y, w, h, color=None, face="S", z=0.0):
        self.slab(x, y, w, h, color or P["dark"], face, z, tag="door")

    def window(self, x, y, w, h, face="S", z=0.0, color=None):
        f = min(w, h) * 0.18
        self.slab(x - f, y, w + 2 * f, h + 2 * f, P["white"], face, z - f, tag="window")
        self.slab(x, y, w, h, color or P["navy"], face, z, tag="window", d=0.026)

    def slab(self, u, v, w, h, color, face, z, tag="detail", d=0.02):
        """A rectangle w x h on the wall plane `face` (S: y=v plane, u along x) bottom at z."""
        if face == "S":
            self.poly([(u, v + d, z), (u + w, v + d, z), (u + w, v + d, z + h), (u, v + d, z + h)], color, tag)
        elif face == "N":
            self.poly([(u + w, v - d, z), (u, v - d, z), (u, v - d, z + h), (u + w, v - d, z + h)], color, tag)
        elif face == "E":
            self.poly([(v + d, u + w, z), (v + d, u, z), (v + d, u, z + h), (v + d, u + w, z + h)], color, tag)
        elif face == "W":
            self.poly([(v - d, u, z), (v - d, u + w, z), (v - d, u + w, z + h), (v - d, u, z + h)], color, tag)


ELEV = math.radians(34)
LIGHT = np.array([-0.55, 0.45, 0.70])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
VIEW_ROT = {"S": 0, "E": 90, "N": 180, "W": -90}


def _normal(v):
    n = np.cross(v[1] - v[0], v[2] - v[0])
    for i in range(2, len(v) - 1):
        if np.linalg.norm(n) > 1e-9:
            break
        n = np.cross(v[i] - v[0], v[i + 1] - v[0])
    ln = np.linalg.norm(n)
    return n / ln if ln > 1e-12 else n


def render(model, view="S", scale=160.0, winter=False, outline=2.0, inner=1.0, center=None):
    """Renders the model. Returns an RGBA image cropped to the opaque bounds plus 2 px."""
    rot = math.radians(VIEW_ROT[view])
    c, s = math.cos(rot), math.sin(rot)
    ce, se = math.cos(ELEV), math.sin(ELEV)
    cx, cy = center or (0.0, 0.0)
    faces = []
    for verts, color, tag, group in model.faces:
        v = verts.copy()
        x, y = v[:, 0] - cx, v[:, 1] - cy
        v[:, 0], v[:, 1] = x * c - y * s, x * s + y * c
        n = _normal(v)
        view_dir = np.array([0, ce, se])
        if n @ view_dir < 0:  # windings vary: light the side that faces the camera
            n = -n
        if n @ view_dir < 1e-4:
            continue
        faces.append((v, n, color, tag, group))
    S = scale * SS
    proj = [(np.stack([v[:, 0] * S, (v[:, 1] * se - v[:, 2] * ce) * S, v[:, 1] * ce + v[:, 2] * se], 1), n, col, tag, g)
            for v, n, col, tag, g in faces]
    allp = np.concatenate([p[:, :2] for p, *_ in proj])
    pad = (outline + 4) * SS
    minx, miny = allp.min(0) - pad
    maxx, maxy = allp.max(0) + pad
    W, H = int(math.ceil(maxx - minx)), int(math.ceil(maxy - miny))
    zbuf = np.full((H, W), -1e9)
    fid = np.full((H, W), -1, int)
    rgb = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    for i, (p, n, color, tag, group) in enumerate(proj):
        pts = p.copy()
        pts[:, 0] -= minx
        pts[:, 1] -= miny
        lit = float(n @ LIGHT)
        level = 0 if lit > 0.62 else 1 if lit > 0.25 else 2
        if "round" in tag:  # cylinders: smoother banding
            level = 0 if lit > 0.45 else 1 if lit > 0.0 else 2
        col = color
        if winter and tag.startswith("roof") and n[2] > 0.35:
            col = P["snow"]
        if winter and tag == "top" and n[2] > 0.9 and color not in (P["navy"], P["ice"]):
            col = P["snow"]
        if tag in ("window", "door", "detail", "trim"):
            level = 0 if tag != "trim" else 2
        shade = np.array(tone(col, level), np.uint8)
        for k in range(1, len(pts) - 1):
            tri = pts[[0, k, k + 1]]
            x0, y0 = np.floor(tri[:, :2].min(0)).astype(int)
            x1, y1 = np.ceil(tri[:, :2].max(0)).astype(int) + 1
            x0, y0 = max(x0, 0), max(y0, 0)
            x1, y1 = min(x1, W), min(y1, H)
            if x1 <= x0 or y1 <= y0:
                continue
            px = xx[y0:y1, x0:x1] + .5
            py = yy[y0:y1, x0:x1] + .5
            (ax, ay, az), (bx, by, bz), (qx, qy, qz) = tri
            den = (by - qy) * (ax - qx) + (qx - bx) * (ay - qy)
            if abs(den) < 1e-9:
                continue
            w1 = ((by - qy) * (px - qx) + (qx - bx) * (py - qy)) / den
            w2 = ((qy - ay) * (px - qx) + (ax - qx) * (py - qy)) / den
            w3 = 1 - w1 - w2
            inside = (w1 >= -1e-6) & (w2 >= -1e-6) & (w3 >= -1e-6)
            depth = w1 * az + w2 * bz + w3 * qz
            if tag in ("window", "door", "detail", "trim"):
                depth = depth + 0.004
            zb = zbuf[y0:y1, x0:x1]
            m = inside & (depth > zb)
            zb[m] = depth[m]
            fid[y0:y1, x0:x1][m] = group
            rgb[y0:y1, x0:x1][m] = shade
    alpha = fid >= 0
    # Lines between surfaces.
    edge = np.zeros_like(alpha)
    edge[:, 1:] |= (fid[:, 1:] != fid[:, :-1])
    edge[1:, :] |= (fid[1:, :] != fid[:-1, :])
    edge &= alpha
    img = _finish(rgb, alpha, edge, outline, inner)
    return img


def _dilate(mask, r):
    if r <= 0:
        return mask
    im = Image.fromarray((mask * 255).astype(np.uint8))
    size = int(r) * 2 + 1
    im = im.filter(ImageFilter.MaxFilter(size if size % 2 else size + 1))
    return np.array(im) > 127


def _finish(rgb, alpha, edge, outline, inner, inner_color=None):
    """Adds the inner lines and the silhouette outline, downsamples, crops."""
    ol = int(round(outline * SS))
    il = max(1, int(round(inner * SS)))
    out_rgb = rgb.copy()
    if inner > 0 and edge is not None:
        e = _dilate(edge, il // 2)
        out_rgb[e & alpha] = inner_color or OUTLINE
    sil = _dilate(alpha, ol)
    ring = sil & ~alpha
    out_rgb[ring] = OUTLINE
    a = sil.astype(np.uint8) * 255
    img = Image.fromarray(np.dstack([out_rgb, a]), "RGBA")
    return crop(downsample(img))


def downsample(img):
    w, h = img.size
    w2, h2 = w // SS, h // SS
    img = img.crop((0, 0, w2 * SS, h2 * SS))
    arr = np.array(img).astype(float)
    a = arr[..., 3:4] / 255
    pre = arr[..., :3] * a
    pre = pre.reshape(h2, SS, w2, SS, 3).mean((1, 3))
    aa = a.reshape(h2, SS, w2, SS, 1).mean((1, 3))
    col = np.where(aa > 0, pre / np.maximum(aa, 1e-6), 0)
    out = np.dstack([col, aa * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def crop(img, pad=2):
    box = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    if not box:
        return img
    x0, y0, x1, y1 = box
    out = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
    out.paste(img.crop(box), (pad, pad))
    return out


# ---------------------------------------------------------------- 2D shapes

class Canvas:
    """A supersampled 2D canvas. Shapes are filled flat; finish() adds the
    outline round everything and thin lines where `lines` were drawn."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = Image.new("RGB", (w * SS, h * SS))
        self.mask = Image.new("L", (w * SS, h * SS))
        self.lines = Image.new("L", (w * SS, h * SS))
        self.d = ImageDraw.Draw(self.rgb)
        self.m = ImageDraw.Draw(self.mask)
        self.l = ImageDraw.Draw(self.lines)

    def _s(self, pts):
        return [(x * SS, y * SS) for x, y in pts]

    def ellipse(self, cx, cy, rx, ry, color, line=False):
        box = [(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS]
        self.d.ellipse(box, fill=color)
        self.m.ellipse(box, fill=255)
        self.l.ellipse(box, fill=0)
        if line:
            self.l.ellipse(box, outline=255, width=max(1, int(SS * .6)))

    def circle(self, cx, cy, r, color, line=False):
        self.ellipse(cx, cy, r, r, color, line)

    def polygon(self, pts, color, line=False):
        p = self._s(pts)
        self.d.polygon(p, fill=color)
        self.m.polygon(p, fill=255)
        self.l.polygon(p, fill=0)
        if line:
            self.l.line(p + [p[0]], fill=255, width=max(1, int(SS * .6)), joint="curve")

    def rect(self, x0, y0, x1, y1, color, line=False):
        self.polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, line)

    def stroke(self, pts, width, color):
        p = self._s(pts)
        self.d.line(p, fill=color, width=int(width * SS), joint="curve")
        self.m.line(p, fill=255, width=int(width * SS), joint="curve")
        r = width * SS / 2
        for x, y in (p[0], p[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=color)
            self.m.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def line(self, pts, width=0.6):
        self.l.line(self._s(pts), fill=255, width=max(1, int(width * SS)))

    def clip_shade(self, shape, color):
        """Paint `color` over already-filled pixels inside `shape` (a callable
        drawing on an L image) without growing the silhouette."""
        tmp = Image.new("L", self.mask.size)
        shape(ImageDraw.Draw(tmp), SS)
        m = Image.fromarray((np.array(tmp) > 127) & (np.array(self.mask) > 127))
        self.rgb.paste(Image.new("RGB", self.rgb.size, color), (0, 0), m.convert("L").point(lambda v: 255 if v else 0))

    def finish(self, outline=1.6, keep_size=True):
        rgb = np.array(self.rgb)
        alpha = np.array(self.mask) > 127
        edge = np.array(self.lines) > 127
        ol = int(round(outline * SS))
        out_rgb = rgb.copy()
        out_rgb[edge & alpha] = OUTLINE
        sil = _dilate(alpha, ol)
        out_rgb[sil & ~alpha] = OUTLINE
        a = sil.astype(np.uint8) * 255
        img = Image.fromarray(np.dstack([out_rgb, a]), "RGBA")
        return downsample(img)


def flat_tile(w, h, color, marks=(), seed=0, mark_color=None):
    """A ground tile: one flat colour with a few sparse marks (tufts, pebbles)."""
    img = Image.new("RGBA", (w * SS, h * SS), color + (255,))
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for kind, count in marks:
        for _ in range(count):
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            for ox in (-w, 0, w):  # wrap so the tile repeats seamlessly
                for oy in (-h, 0, h):
                    _mark(d, kind, (x + ox) * SS, (y + oy) * SS, mark_color or tone(color, 2))
    return downsample(img)


def _mark(d, kind, x, y, color):
    s = SS
    if kind == "tuft":
        d.line([(x - 2 * s, y), (x - 1 * s, y - 2.4 * s), (x, y), (x + 1 * s, y - 2.4 * s), (x + 2 * s, y)], fill=color, width=int(.9 * s), joint="curve")
    elif kind == "dot":
        d.ellipse([x - 1.1 * s, y - 1.1 * s, x + 1.1 * s, y + 1.1 * s], fill=color)
    elif kind == "pebble":
        d.ellipse([x - 2.2 * s, y - 1.4 * s, x + 2.2 * s, y + 1.4 * s], fill=color)
