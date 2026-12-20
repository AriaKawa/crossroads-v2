"""Builds the Classic "toy village" style.

    python3 tools/classic-toy/build.py

Run from the repository root. Writes hibit-art/classic/sprites.{webp,json}
(scenery, trees, ground, props, shop icons, villagers) and
hibit-art/buildings-ck/sprites.{webp,json} (27 buildings x 4 views, plus
winter). Small props are fitted into the opaque box of the Pixel V2 sprite
they replace, so they stand exactly where the originals stood. Bump the
classic revisions in game-code/v2-variants.js and pixel-buildings-3.js after
a rebuild.
"""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from kit import Canvas, P, render  # noqa: E402
from models import BUILDINGS  # noqa: E402
import scenery as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "hibit-art"
SCALE = 160  # building pixels per tile
GROW = 1.3   # toy buildings stand a little larger on their plots than Pixel V2's


def base_sprites():
    atlas = json.loads((ART / "scene-atlas.json").read_text())["frames"]
    sheet = Image.open(ART / "scene-atlas.png").convert("RGBA")
    out = {}
    for name, f in atlas.items():
        f = f.get("frame", f) if isinstance(f, dict) else f
        x, y, w, h = (f["x"], f["y"], f["w"], f["h"]) if isinstance(f, dict) else f
        out[name[:-4]] = sheet.crop((x, y, x + w, y + h))
    return out


def pack(images, width):
    """Shelf packer. images: {group: {key: Image}} -> sheet, {group: {key: [x,y,w,h]}}"""
    items = [(g, k, im) for g, d in images.items() for k, im in d.items()]
    items.sort(key=lambda t: (-t[2].height, -t[2].width))
    x = y = row = 0
    places = []
    for g, k, im in items:
        if x + im.width > width:
            x, y, row = 0, y + row + 2, 0
        places.append((g, k, im, x, y))
        x += im.width + 2
        row = max(row, im.height)
    sheet = Image.new("RGBA", (width, y + row))
    frames = {g: {} for g in images}
    for g, k, im, x, y in places:
        sheet.paste(im, (x, y))
        frames[g][k] = [x, y, im.width, im.height]
    return sheet, frames


def save(sheet, frames, folder):
    folder.mkdir(parents=True, exist_ok=True)
    sheet.save(folder / "sprites.webp", lossless=True, quality=100, method=6, exact=True)
    (folder / "sprites.json").write_text(json.dumps(frames, separators=(",", ":")))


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
        print("building", key, widths[key])
    sheet, frames = pack({"shared": shared, "Winter": winter}, 4096)
    save(sheet, {"frames": frames, "widths": widths, "views": views}, ART / "buildings-ck")
    return shared


def ui_tile(content=None, kind=None):
    tile = S.grass("Summer").crop((0, 0, 60, 60))
    if kind == "road":
        road = S.road("Summer").resize((16, 60))
        tile.alpha_composite(road, (22, 0))
    if content is not None:
        b = content.crop(S.bbox(content))
        s = min(50 / b.width, 46 / b.height)
        b = b.resize((max(1, round(b.width * s)), max(1, round(b.height * s))), Image.LANCZOS)
        tile.alpha_composite(b, ((60 - b.width) // 2, 55 - b.height))
    return tile


def main():
    base = base_sprites()
    fronts = buildings()
    groups = {"shared": {}, "Spring": {}, "Autumn": {}, "Winter": {}}
    for season in S.SEASONS:
        g = groups["shared" if season == "Summer" else season]
        # village and woodland trees, drawn at the forest's scale
        for i, (kind, v) in enumerate(S.VILLAGE):
            g["redwood-%d" % i] = S.tree_sprite(kind, season, 128, 140, 1.0, v, by=134)
        for i in range(2):
            g["woodland-birch-%d" % i] = S.tree_sprite("birch", season, 128, 140, 1.0 - i * .12, by=134)
            g["woodland-willow-%d" % i] = S.tree_sprite("willow", season, 128, 140, 1.0 - i * .12, by=134)
        g["forest-canopies"] = S.forest_atlas(season)
        # Pixel V2 tree slots, fitted to the originals
        for key, kind in (("oak", "small"), ("pine", "pine"), ("birch", "birch"), ("willow", "willow"), ("cherryBlossom", "cherry")):
            big = S.tree_sprite(kind, season, 160, 170, 1.0, by=165)
            g[key] = S.fit(big, base[key])
            if season == "Winter":
                g[key + "Winter"] = S.fit(big, base[key + "Winter"])
        g["grass"] = S.grass(season)
        g["road"] = S.road(season)
        g["packedRoad"] = S.packed(season)
        g["cobbleRoad"] = S.cobble(season)
        g["lamp"] = S.fit(S.lamp(), base["lamp"])
        g["undergrowth"] = S.fit(S.undergrowth(season), base["undergrowth"])
        g["forestFloor"] = S.rockbed(season)
        if season != "Winter":
            g["earth"] = S.earth(season)
            g["flowers"] = S.fit(S.flowers(season), base["flowers"])
    sh = groups["shared"]
    # props and crops (shared across seasons, like Pixel V2's own)
    for i in range(4):
        sh["wheat%d" % i] = S.fit(S.crop(i), base["wheat%d" % i])
    sh["wheat"] = S.fit(S.crop(3), base["wheat"])
    sh["berries"] = S.fit(S.bushes("berries"), base["berries"])
    sh["orchard"] = S.fit(S.bushes("orchard"), base["orchard"])
    sh["strawberryYoung"] = S.fit(S.bushes("young"), base["strawberryYoung"])
    sh["strawberryWinter"] = S.fit(S.bushes("young", winter=True), base["strawberryWinter"])
    bench = S.bench_model()
    for view, key in (("S", "bench"), ("E", "benchE"), ("N", "benchN"), ("W", "benchW")):
        sh[key] = S.fit(render(bench, view, 160, outline=3.2, inner=1.5), base[key])
    # villagers
    for job in S.JOB:
        ref = Image.open(ART / "worker" / ("worker-%s-body.png" % job)).convert("RGBA")
        sh["worker-%s-body" % job] = S.peg(job, ref)
    # shop and piece icons
    icons = {"house": "cottage", "farm": "farm", "hunter": "hunter", "gatherer": "gatherer", "fisher": "fisher",
             "lumber": "lumber", "wolves": "wolves", "market": "market", "well": "well", "cookhouse": "cookhouse",
             "tannery": "tannery", "paver": "paver", "roadwright": "roadwright", "architect": "architect", "wizard": "wizard"}
    for name, key in icons.items():
        sh["ui-tile-" + name] = ui_tile(fronts[key])
    sh["ui-tile-empty"] = ui_tile()
    sh["ui-tile-road"] = ui_tile(kind="road")
    c = Canvas(160, 140)
    S.tree(c, "round", 52, 134, .9, "Summer", 0)
    S.tree(c, "pine", 112, 134, .85, "Summer")
    sh["ui-tile-forest"] = ui_tile(c.finish(3.2))
    c = Canvas(160, 100)
    import models
    from kit import Model
    m = Model()
    models.logs(m, -0.2, 0.2, 0.06, 0, 0.04, rows=3)
    sh["ui-tile-timber"] = ui_tile(render(m, "S", 160))
    sh["fence-atlas"] = S.fence_atlas()
    sheet, frames = pack(groups, 2048)
    save(sheet, frames, ART / "classic")
    print("classic scenery", sheet.size, sum(len(v) for v in frames.values()), "frames")


if __name__ == "__main__":
    main()
