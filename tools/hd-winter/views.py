"""Facing-view fixes for the HD building sheets, applied after the winter rebuild.

The view spec asks every facing view for a visible ground-level entrance, but many side (E/W) and back (N)
views were blank walls. Each set's own front door (cut from a south view, see DOORS) is placed on those
views: at the base of the wall, on the largest stretch of the building's own wall colours, scaled down only
as far as the wall needs. Winter frames get the same door, cut from the winter south view, in the same spot.
"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

# set: {building, building family (name without its digits) or "*": (source view, door box x0, y0, x1, y1 in
# that view's frame)}
DOORS = {
    "sb": {"*": ("tannery", (74, 85, 111, 135))},
    "base": {"*": ("lumber_N", (66, 79, 91, 113))},
    "cp": {"*": ("cottage3", (50, 117, 92, 153), "rect")},
    "ft": {"*": ("cottage2", (55, 76, 86, 123))},
    "cl": {"*": ("hunter", (69, 97, 101, 131))},
    "ct": {"*": ("cottage2", (59, 88, 82, 124)), "hunter": ("gatherer", (56, 42, 82, 86), "rect"),
           "farm": ("farm", (58, 68, 122, 118)), "gatherer3": ("farm", (58, 68, 122, 118)),
           "gatherer": ("gatherer", (57, 41, 81, 83)), "lumber": ("gatherer", (57, 41, 81, 83)),
           "tannery": ("tannery", (75, 51, 108, 101)), "roadwright": ("tannery", (75, 51, 108, 101)),
           "paver": ("tannery", (75, 51, 108, 101)), "architect": ("architect", (68, 118, 100, 177))},
}
# views that need an entrance, per set ("*" = every E/N/W view not listed in SKIP)
NEEDS = {
    "sb": "*",
    "ct": "*",
    "base": {"paver_E", "paver_W"},
    "jp": set(),
    "ft": "*",
    "cl": "*",
    "cp": {k + "_N" for k in ("architect cookhouse cottage cottage2 cottage3 farm farm2 farm3 fisher gatherer gatherer2 "
                              "gatherer3 hunter hunter2 hunter3 lumber lumber2 lumber3 market paver roadwright "
                              "tannery").split()},
}
SKIP = {
    # These elevations are filled by the hide rack or waterwheel. Keep the silhouette intact.
    "sb": {"hunter2_E", "hunter2_W", "lumber3_E", "lumber3_W", "hunter3_E", "hunter3_W", "market_E", "market_W", "market_N", "fisher_E", "fisher_W", "well_E", "well_W",
           "well_N", "wolves_E", "wolves_N", "wolves_W", "wolves2_E", "wolves2_N", "wolves2_W", "wolves3_E",
           "wolves3_N", "wolves3_W"},
    "ct": {"market_E", "market_W", "market_N", "well_E", "well_W", "well_N", "wizard_E", "wizard_W", "wizard_N",
           "lumber_E", "lumber_W", "lumber2_E", "lumber2_W", "lumber2_N", "lumber3_E", "lumber3_W", "lumber3_N",
           "wolves_E", "wolves_N", "wolves_W", "wolves2_E", "wolves2_N", "wolves2_W", "wolves3_E", "wolves3_N",
           "wolves3_W"},
    "cl": {"architect_E", "architect_W", "cookhouse_E", "cookhouse_W", "market_E", "market_W", "market_N", "well_E",
           "well_W", "well_N", "wizard_E", "wizard_W", "wizard_N", "wolves_E", "wolves_N", "wolves_W", "wolves2_E",
           "wolves2_N", "wolves2_W", "wolves3_E", "wolves3_N", "wolves3_W"},
    "ft": {"market_N", "well_E", "well_W", "well_N", "wizard_E", "wizard_W", "wizard_N", "wolves_E", "wolves_N",
           "wolves_W", "wolves2_E", "wolves2_N", "wolves2_W", "wolves3_E", "wolves3_N", "wolves3_W"},
}
# share of the door that must land on plain wall: Future's portholes and trims sit on a wall the same white
MIN_FIT = {"ft": .95}
# Future's walls are white: on side views only light clusters count as wall, and the door keeps a clear margin
WALL_MIN_LUMA = {"ft": 150}
MARGIN = {"ft": 1}
# sets whose E/W views are capsule ends with one central porthole: the door takes the porthole's place
PORTHOLE_DOOR = {"ft"}
# "set:view": door scale and its top-left corner in the frame, where the search would pick a poor spot
OVERRIDES = {
    "base:paver_E": dict(scale=1, x0=49, top=78),      # under the window, on the wall above the plinth
    "base:paver_W": dict(scale=1, x0=47, top=78),
    "cp:fisher_N": dict(scale=.85, x0=68, top=72),      # on the hut's wall, not between its stilts
    "ft:hunter2_W": dict(scale=.9, x0=58, top=56),     # mirrors hunter2_E; the chest hides this porthole's edge
    "cl:paver_E": dict(scale=.85, x0=69, top=72),      # in the window's place: the wall beside it is too narrow
    "cl:paver_W": dict(scale=.85, x0=32, top=72),
    "ct:gatherer2_E": dict(scale=1, x0=52, top=75),     # the stall hides the wall base from the search
    "ct:gatherer2_W": dict(scale=1, x0=89, top=75),
    "ct:gatherer2_N": dict(scale=1, x0=88, top=77),
}
# Wall-specific thresholds. Each tuple is the horizontal centre of the door,
# the last row above the foundation, and the scale relative to the donor door.
# Keep side margins symmetrical even where the automatic search finds a prop.
THRESHOLDS = {
    "ct": {
        "cottage2_N": (68, 121, .94), "cottage3_N": (91, 105, .89),
        "cookhouse_N": (79, 101, 1), "fisher_N": (45, 100, .90),
        "hunter_E": (76, 129, 1), "hunter_N": (86, 131, 1),
        "hunter2_E": (74, 121, .91), "hunter2_N": (76, 121, .91),
        "hunter3_E": (69, 122, .91), "hunter3_N": (112, 122, .91),
        "cookhouse_E": (65, 102, 1), "cottage3_E": (49, 105, 1),
    },
    "sb": {
        "hunter_E": (65, 124, .76), "hunter_N": (84, 125, .78),
        "hunter2_N": (93, 142, .75), "hunter3_N": (103, 129, .74),
        "farm_N": (83, 150, .59), "farm2_N": (92, 158, .52),
        "farm3_N": (120, 160, .60), "cottage3_N": (69, 99, .68),
        "lumber2_E": (81, 115, .82), "paver_W": (64, 107, .56),
    },
    "cl": {
        "cottage_E": (50, 75, .93), "cottage_N": (52, 79, .89),
        "cottage2_E": (63, 98, .91), "cottage2_N": (67, 107, .83),
        "cottage3_E": (65, 104, .99), "cottage3_N": (69, 105, .96),
        "farm_E": (66, 111, .79), "farm2_E": (88, 139, .72), "farm3_E": (106, 163, .74),
        "hunter_E": (77, 122, .81), "hunter_N": (83, 132, .95),
        "hunter2_E": (103, 107, .77), "hunter2_N": (91, 118, .95),
        "hunter3_E": (132, 116, .83), "hunter3_N": (100, 127, .99),
        "lumber_E": (41, 99, .78), "lumber2_E": (133, 90, .64), "lumber3_E": (140, 101, .72),
        "tannery_E": (79, 120, .70), "roadwright_E": (85, 128, .75),
        "architect_N": (38, 131, .77), "cookhouse_N": (130, 125, .75),
    },
}


def threshold(name, key, width, door):
    positions = THRESHOLDS.get(name, {})
    reverse = key.endswith("_W") and key not in positions
    entry = positions.get(key[:-1] + "E" if reverse else key)
    if entry is None:
        return OVERRIDES.get(name + ":" + key)
    cx, bottom, scale = entry
    if reverse:
        cx = width - cx
    h = max(8, round(door.shape[0] * scale))
    w = round(door.shape[1] * h / door.shape[0])
    return dict(scale=scale, x0=round(cx - w / 2), top=bottom - h)


# "set:view": [(source view, window box in that view's frame, x0, top)]: windows for blank walls
WINDOWS = {
    "ct:cottage2_E": [("cottage2", (26, 51, 58, 78), 42, 50)],
    "ct:cottage2_W": [("cottage2", (26, 51, 58, 78), 42, 50)],
}
# "set:view": (source view, roof box in that view's frame, scale, x0, top): a roof for views drawn without one.
# Everything of the view above the roof's lower edge and outside the roof is cleared (post tops, windlass).
ROOFS = {
    "jp:well_E": ("well", (0, 0, 118, 47), .92, -2, 0),
    "jp:well_W": ("well", (0, 0, 118, 47), .92, 6, 0),
}


def frame(sheet, r):
    x, y, w, h = r
    return sheet[y:y + h, x:x + w]


def cut_door(S, box, rect=False):
    """The door and its frame from a south view, masked off the wall around it (or the whole box, for doors
    framed by neon pillars on a wall as dark as the door)."""
    x0, y0, x1, y1 = box
    door = S[y0:y1, x0:x1].copy()
    if rect:
        return door, None
    ym = y0 + (y1 - y0) * 2 // 3          # wall beside the door's upper part (not the plinth at its foot)
    ring = np.concatenate([S[y0:ym, max(0, x0 - 5):x0].reshape(-1, 4), S[y0:ym, x1:x1 + 5].reshape(-1, 4)])
    ring = ring[ring[:, 3] > 200]
    wall = np.median(ring[:, :3], 0)
    dist = np.abs(door[..., :3] - wall).sum(-1)
    m = dist > 60
    m = ndi.binary_closing(m, iterations=2)
    m = ndi.binary_fill_holes(m)
    lab, n = ndi.label(m)
    if n:
        m = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    m[-3:] |= door[-3:, :, 3] > 0               # keep the threshold row
    door[~m] = 0
    return door, ring[:, :3]


def wall_palette(samples, k=6):
    rng = np.random.default_rng(0)
    c = samples[rng.choice(len(samples), k, replace=False)].astype(float)
    for _ in range(12):
        lab = np.argmin(((samples[:, None] - c[None]) ** 2).sum(-1), 1)
        c = np.array([samples[lab == i].mean(0) if (lab == i).any() else c[i] for i in range(k)])
    return c


def view_palette(V):
    """The wall's own colours: the dominant clusters in the view's middle band (below the eaves, above the
    plinth and plants), where the wall is in every view."""
    H, W = V.shape[:2]
    cols = np.where((V[..., 3] > 0).any(0))[0]
    band = V[int(H * .55):int(H * .8), cols[0] + (cols[-1] - cols[0]) // 5:cols[-1] - (cols[-1] - cols[0]) // 5]
    px = band[band[..., 3] > 200][:, :3]
    c = wall_palette(px, 6)
    lab = np.argmin(((px[:, None] - c[None]) ** 2).sum(-1), 1)
    share = np.bincount(lab, minlength=len(c)) / len(lab)
    return c[share > .12]


def wallish(V, pal, tol=48):
    d = np.sqrt(((V[..., None, :3] - pal[None, None]) ** 2).sum(-1)).min(-1)
    return (d < tol) & (V[..., 3] > 200)


def resize(door, h):
    if h == door.shape[0]:
        return door
    w = max(3, round(door.shape[1] * h / door.shape[0]))
    pre = door.copy(); pre[..., :3] *= pre[..., 3:] / 255
    out = np.array(Image.fromarray(np.clip(pre, 0, 255).astype("uint8"), "RGBA").resize((w, h), Image.BOX)).astype(float)
    a = out[..., 3:]
    out[..., :3] = np.where(a > 0, out[..., :3] * 255 / np.maximum(a, 1), 0)
    out[..., 3] = np.where(out[..., 3] > 100, 255, 0)
    return out


def best_spot(V, door, pal, strict=True, min_fit=.82, margin=0, cx=None):
    """Largest door scale and position where the door lands on wall, with its foot on the wall base."""
    wm = wallish(V, pal)
    if margin:
        wm &= ~ndi.binary_dilation(~wm & (V[..., 3] > 200), iterations=margin)
    H, W = wm.shape
    cols = np.where((V[..., 3] > 0).any(0))[0]
    mid = (cols[0] + cols[-1]) / 2
    # the wall's base: the lowest row where wall still fills a good share of the middle of the building
    mid_cols = slice(int(cols[0] + (cols[-1] - cols[0]) * .2), int(cols[-1] - (cols[-1] - cols[0]) * .2))
    frac = wm[:, mid_cols].mean(1)
    rows = np.where(frac > .35)[0]
    rows = rows[rows > H * .5]
    base = int(rows[-1]) + 1 if len(rows) else H - 4
    best = None
    for scale in np.linspace(1.0, 0.45, 12):
        d = resize(door, max(8, round(door.shape[0] * scale)))
        dm = d[..., 3] > 0
        dh, dw = dm.shape
        rng_ = range(min(H - 1, base + 3), base - 4, -1) if strict else range(H - 2, int(H * .6), -1)
        for bottom in rng_:
            top = bottom - dh
            if top < 0:
                continue
            xs = range(int(cols[0]), int(cols[-1]) - dw, 2) if cx is None else \
                range(round(cx - dw / 2) - 3, round(cx - dw / 2) + 4)
            for x0 in xs:
                fit = wm[top:bottom, x0:x0 + dw][dm].mean()
                if fit < min_fit:
                    continue
                foot = wm[bottom - 4:bottom, x0:x0 + dw][dm[-4:]].mean()   # standing on wall, not sunk into the plinth
                if foot < .6:
                    continue
                # the foot must sit on the wall base: little wall right below it
                below = wm[bottom:min(H, bottom + 3), x0 + 2:x0 + dw - 2].mean() if bottom < H else 0
                if below > .6:
                    continue
                score = scale * 10 - abs(x0 + dw / 2 - (mid if cx is None else cx)) / W
                if best is None or score > best[0]:
                    best = (score, scale, x0, top, bottom)
        if best:
            return best
    return None


def porthole(V):
    """The largest round teal window (with its rim) in the view's lower two thirds, or None."""
    H, W = V.shape[:2]
    r, g, b = V[..., 0], V[..., 1], V[..., 2]
    teal = (g > 110) & (b > 110) & (r < g - 40) & (V[..., 3] > 200)
    teal[:H // 3] = False
    lab, n = ndi.label(ndi.binary_closing(teal, iterations=1))
    best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h < 10 or not .7 < w / h < 1.4:
            continue
        m = ndi.binary_fill_holes(lab == i)
        off = abs(m.sum() / (h * w) - .785)    # a disc fills ~.785 of its box; signs, stripes and rims don't
        if off < .06 and (best is None or off < best[0]):
            best = (off, m)
    if best is None:
        return None
    return ndi.binary_dilation(best[1], iterations=5) & (V[..., 3] > 200)


def inpaint_rows(V, m):
    """Fill the mask with the wall either side of it, row by row (the capsule walls shade smoothly across):
    each side is the median of a few pixels a little way out, clear of the rim and its highlight."""
    for y in np.where(m.any(1))[0]:
        xs = np.where(m[y])[0]
        l, r = xs[0], xs[-1]
        a, b = V[y, max(0, l - 7):max(0, l - 2)], V[y, r + 3:r + 8]
        if not len(a) or not len(b):
            continue
        a, b = np.median(a, 0), np.median(b, 0)
        t = (xs - l + 1)[:, None] / (r - l + 2)
        V[y, xs] = a * (1 - t) + b * t


def paste(V, door, x0, top, shadow=True):
    m = door[..., 3] > 0
    V[top:top + door.shape[0], x0:x0 + door.shape[1]][m] = door[m]
    if not shadow:
        return
    # a soft contact shadow on the threshold
    y = top + door.shape[0]
    if y < V.shape[0]:
        row = V[y, x0:x0 + door.shape[1]]
        row[row[..., 3] > 0, :3] *= .8


def apply(name, layout, out):
    if name not in NEEDS:
        return []
    frames = layout["frames"]
    kits = {}
    for fam, (src, box, *rect) in DOORS.get(name, {}).items():
        door, _ = cut_door(frame(out, frames["shared"][src]), box, bool(rect))
        winter_door, _ = cut_door(frame(out, frames["Winter"][src]), box, bool(rect))
        kits[fam] = (door, winter_door)
    done = []
    for spec, wins in WINDOWS.items():
        st, key = spec.split(":")
        if st != name:
            continue
        for src, box, x0, top in wins:
            for group in ("shared", "Winter"):
                win, _ = cut_door(frame(out, frames[group][src]), box)
                paste(frame(out, frames[group][key]), win, x0, top, shadow=False)
    for spec, (src, (x0, y0, x1, y1), scale, rx, ry) in ROOFS.items():
        st, key = spec.split(":")
        if st != name:
            continue
        for group in ("shared", "Winter"):
            roof = frame(out, frames[group][src])[y0:y1, x0:x1].copy()
            roof = resize(roof, round(roof.shape[0] * scale))
            V = frame(out, frames[group][key])
            H, W = V.shape[:2]
            sx0, sx1 = max(0, -rx), min(roof.shape[1], W - rx)
            full = np.zeros((roof.shape[0], W, 4))
            full[:, rx + sx0:rx + sx1] = roof[:, sx0:sx1]
            V[:ry] = 0
            V[ry:ry + roof.shape[0]] = full
            # the cleared parts' outline can poke out right under the eave: trim those rows to the body's width
            rb = ry + roof.shape[0]
            cols = np.where(V[rb + 6, :, 3] > 0)[0]
            V[rb:rb + 6, :cols[0]] = 0
            V[rb:rb + 6, cols[-1] + 1:] = 0
        done.append((key, "roof"))
    for key in frames["shared"]:
        if "_" not in key or key in SKIP.get(name, ()):
            continue
        if NEEDS[name] != "*" and key not in NEEDS[name]:
            continue
        base = key.split("_")[0]
        door, winter_door = kits.get(base) or kits.get(base.rstrip("0123456789")) or kits["*"]
        V = frame(out, frames["shared"][key])
        hole = None
        if name in PORTHOLE_DOOR and key[-2:] in ("_E", "_W"):
            hole = porthole(V)
            if hole is not None:
                inpaint_rows(V, hole)
                inpaint_rows(frame(out, frames["Winter"][key]), hole)
        pal = view_palette(V)
        side = key[-2:] in ("_E", "_W")
        if name in WALL_MIN_LUMA and side:
            pal = pal[pal @ np.array([.299, .587, .114]) > WALL_MIN_LUMA[name]]
        o = threshold(name, key, V.shape[1], door)
        if o:
            scale = o["scale"]; d = resize(door, max(8, round(door.shape[0] * scale)))
            x0, top = o["x0"], o["top"]
        else:
            kw = dict(min_fit=MIN_FIT.get(name, .82), margin=MARGIN.get(name, 0)) if side else {}
            if hole is not None:      # in the porthole's place
                kw = dict(cx=np.where(hole)[1].mean())
            spot = best_spot(V, door, pal, **kw) or best_spot(V, door, pal, strict=False, **kw)
            if not spot:
                print("no spot for", name, key)
                continue
            _, scale, x0, top, _ = spot
            d = resize(door, max(8, round(door.shape[0] * scale)))
        # Leave space for the ground outline on the illustrated gables.
        if name in ("cl", "ct", "sb"):
            top = min(top, V.shape[0] - d.shape[0] - 5)
        assert 0 <= top <= V.shape[0] - d.shape[0] and 0 <= x0 <= V.shape[1] - d.shape[1], (name, key)
        paste(V, d, x0, top)
        Wv = frame(out, frames["Winter"][key])
        paste(Wv, resize(winter_door, d.shape[0]), x0, top)
        done.append((key, round(scale, 2), x0, top))
    return done
