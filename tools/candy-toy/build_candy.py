"""Builds the CandyLand style in the flat outlined look of Simple.

    python3 tools/candy-toy/build_candy.py

Run from the repository root. Writes hibit-art/candyland/sprites.{webp,json}
(scenery, trees, ground, props, shop icons, villagers),
hibit-art/candyland/bench-hd.png and hibit-art/buildings-cl/sprites.{webp,json}
(27 buildings x 4 views, plus winter). The sheet's animal frames are kept from
the previous sheet: the game draws wildlife from hibit-art/wildlife instead.
Bump the candyland revisions in game-code/v2-variants.js and
pixel-buildings-3.js after a rebuild.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "classic-toy"))
sys.path.insert(0, str(HERE))
from kit import Canvas, Model, render  # noqa: E402
import build as toy  # noqa: E402  (pack, save, base_sprites)
from candy_models import BUILDINGS, swiss_rolls, C  # noqa: E402
import candy_scenery as S  # noqa: E402

ROOT = HERE.parents[1]
ART = ROOT / "hibit-art"
OUT = ART / "candyland"
SCALE = 160
GROW = 1.3  # the same footprint as Simple's toy buildings


def buildings():
    shared, winter, widths, views = {}, {}, {}, {}
    for key, make in BUILDINGS.items():
        model = make()
        front = None
        for view in "SENW":
            name = key if view == "S" else key + "_" + view
            img = render(model, view, SCALE)
            shared[name] = img
            winter[name] = render(model, view, SCALE, winter=True)
            if view == "S":
                front = img.width - 4
                widths[key] = round(front / SCALE * GROW, 3)
                views[key] = 1
            else:
                views[name] = round((img.width - 4) / front, 3)
    sheet, frames = toy.pack({"shared": shared, "Winter": winter}, 4096)
    toy.save(sheet, {"frames": frames, "widths": widths, "views": views}, ART / "buildings-cl")
    print("buildings-cl", sheet.size)
    return shared


def ui_tile(content=None, kind=None):
    tile = S.grass("Summer").crop((0, 0, 60, 60))
    if kind == "road":
        tile.alpha_composite(S.road("Summer").resize((16, 60)), (22, 0))
    if content is not None:
        b = content.crop(S.bbox(content))
        s = min(50 / b.width, 46 / b.height)
        b = b.resize((max(1, round(b.width * s)), max(1, round(b.height * s))), Image.LANCZOS)
        tile.alpha_composite(b, ((60 - b.width) // 2, 55 - b.height))
    return tile


def pond_icon():
    c = Canvas(120, 80)
    c.ellipse(60, 44, 54, 30, (226, 166, 90), line=True)
    c.ellipse(60, 46, 44, 22, (128, 76, 54), line=True)
    c.clip_shade(lambda d, s: d.ellipse([24 * s, 30 * s, 70 * s, 46 * s], fill=255), (156, 98, 68))
    c.ellipse(80, 50, 9, 5, (252, 236, 240), line=True)
    return c.finish(1.8)


def fence_icon():
    c = Canvas(120, 80)
    for x in (16, 60, 104):
        c.rect(x - 4, 22, x + 4, 72, S.CANE[0], line=True)
        for i in range(4):
            y = 70 - i * 13
            c.clip_shade(lambda d, s, x=x, y=y: d.polygon([((x - 4) * s, y * s), ((x + 4) * s, (y - 6) * s), ((x + 4) * s, (y - 10) * s), ((x - 4) * s, (y - 4) * s)], fill=255), S.CANE[1])
    for y in (34, 54):
        c.rect(12, y, 108, y + 6, (244, 160, 188), line=True)
    S.gumdrop(c, 38, 76, 9, (110, 196, 120))
    S.gumdrop(c, 84, 76, 8, (234, 74, 94))
    return c.finish(1.8)


def bench_hd():
    """The HD bench image the game draws for CandyLand, in its old layout."""
    old = Image.open(OUT / "bench-hd.png").convert("RGBA")
    rects = {"S": (0, 0, 111, 83), "N": (113, 0, 111, 79), "W": (226, 0, 52, 103), "E": (280, 0, 51, 103)}
    out = Image.new("RGBA", old.size)
    bench = S.bench_model()
    for view, (x, y, w, h) in rects.items():
        ref = old.crop((x, y, x + w, y + h))
        img = render(bench, view, 420, outline=1.8, inner=0.9)
        out.alpha_composite(S.fit(img, ref), (x, y))
    out.save(OUT / "bench-hd.png", optimize=True)


def main():
    base = toy.base_sprites()
    old = json.loads((OUT / "sprites.json").read_text())
    old_sheet = Image.open(OUT / "sprites.webp").convert("RGBA")
    fronts = buildings()
    groups = {"shared": {}, "Spring": {}, "Autumn": {}, "Winter": {}}
    for season in S.SEASONS:
        g = groups["shared" if season == "Summer" else season]
        for i, (kind, v) in enumerate(S.VILLAGE):
            g["redwood-%d" % i] = S.tree_sprite(kind, season, 128, 140, 1.0, v, by=134)
        for i in range(2):
            g["woodland-birch-%d" % i] = S.tree_sprite("lolli", season, 128, 140, 1.0 - i * .12, i, by=134)
            g["woodland-willow-%d" % i] = S.tree_sprite("willow", season, 128, 140, 1.0 - i * .12, i, by=134)
        g["forest-canopies"] = S.forest_atlas(season)
        slots = (("oak", "small", 2), ("pine", "pine", 0), ("birch", "lolli", 1), ("willow", "willow", 0), ("cherryBlossom", "round", 0))
        for key, kind, v in slots:
            big = S.tree_sprite(kind, season, 160, 170, 1.0, v, by=165)
            g[key] = S.fit(big, base[key])
            if season == "Winter":
                g[key + "Winter"] = S.fit(big, base[key + "Winter"])
        g["grass"] = S.grass(season)
        g["road"] = S.road(season)
        g["packedRoad"] = S.packed(season)
        g["cobbleRoad"] = S.cobble(season)
        g["earth"] = S.earth(season)
        g["lamp"] = S.fit(S.lamp(), base["lamp"])
        g["undergrowth"] = S.fit(S.undergrowth(season), base["undergrowth"])
        g["forestFloor"] = S.rockbed(season)
        g["flowers"] = S.fit(S.flowers(season), base["flowers"])
    sh = groups["shared"]
    for i in range(4):
        sh["wheat%d" % i] = S.fit(S.crop(i), base["wheat%d" % i])
    sh["wheat"] = S.fit(S.crop(3), base["wheat"])
    sh["berries"] = S.fit(S.bushes("berries"), base["berries"])
    sh["orchard"] = S.fit(S.bushes("orchard"), base["orchard"])
    sh["strawberryYoung"] = S.fit(S.bushes("young"), base["strawberryYoung"])
    sh["strawberryWinter"] = S.fit(S.bushes("young", winter=True), base["strawberryWinter"])
    bench = S.bench_model()
    for view, key in (("S", "bench"), ("E", "benchE"), ("N", "benchN"), ("W", "benchW")):
        sh[key] = S.fit(render(bench, view, 160, outline=1.8, inner=0.9), base[key])
    for job in S.JOB:
        ref = Image.open(ART / "worker" / ("worker-%s-body.png" % job)).convert("RGBA")
        sh["worker-%s-body" % job] = S.gingerbread(job, ref)
    icons = {"house": "cottage", "farm": "farm", "hunter": "hunter", "gatherer": "gatherer", "fisher": "fisher",
             "lumber": "lumber", "wolves": "wolves", "market": "market", "well": "well", "cookhouse": "cookhouse",
             "tannery": "tannery", "paver": "paver", "roadwright": "roadwright", "architect": "architect", "wizard": "wizard"}
    for name, key in icons.items():
        sh["ui-tile-" + name] = ui_tile(fronts[key])
    sh["ui-tile-empty"] = ui_tile()
    sh["ui-tile-grass"] = ui_tile()
    sh["ui-tile-road"] = ui_tile(kind="road")
    sh["ui-tile-pond"] = ui_tile(pond_icon())
    sh["ui-tile-pasture"] = ui_tile(fence_icon())
    sh["ui-tile-orchard"] = ui_tile(S.bushes("orchard"))
    sh["ui-tile-wheat"] = ui_tile(S.crop(3))
    c = Canvas(160, 140)
    S.tree(c, "round", 52, 134, .9, "Summer", 1)
    S.tree(c, "pine", 112, 134, .85, "Summer")
    sh["ui-tile-forest"] = ui_tile(c.finish(1.8))
    m = Model()
    swiss_rolls(m, -0.2, 0.2, 0.06, 0, 0.04, rows=3)
    sh["ui-tile-timber"] = ui_tile(render(m, "S", 160))
    # animal frames (wildlife art replaces them in game) and the small pixel fence: kept
    for key, (x, y, w, h) in old["shared"].items():
        if key.startswith("animal-") or key in ("wolf", "fence-atlas"):
            sh[key] = old_sheet.crop((x, y, x + w, y + h))
    missing = [k for k in old["shared"] if k not in sh]
    sheet, frames = toy.pack(groups, 2048)
    toy.save(sheet, frames, OUT)
    bench_hd()
    print("candyland", sheet.size, sum(len(v) for v in frames.values()), "frames; old keys not drawn:", missing)


if __name__ == "__main__":
    main()
