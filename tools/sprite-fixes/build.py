"""Rebuild every sprite fixed after the art audit, from the art as it was at fixlib.SOURCE_REV.

    python tools/sprite-fixes/build.py

Needs Python 3 with numpy, scipy and Pillow (WebP). Afterwards bump the cache keys listed in README.md.
"""
import json
import subprocess
import sys

import numpy as np
from PIL import Image

import benches
import props
import candy
import country
import earth
import future
import seasons
import tiles
import willow
import wolves
from fixlib import ROOT, crop, put, opaque, load_sheet, save_sheet, load_png, save_png

SEASONS = ("Spring", "Autumn", "Winter")


def visible_width(t):
    cols = np.where(opaque(t).any(0))[0]
    return cols[-1] - cols[0] + 1


def bench_views(hd, front, winter=False):
    views = benches.pixel_benches(hd, visible_width(front))
    return {k: candy.snow_cap(v) if winter else v for k, v in views.items()}


def base(hd):
    manifest = json.load(open(f"{ROOT}/hibit-art/seasons/manifest.json"))
    seasonal = {s: load_png(f"hibit-art/seasons/{s.lower()}.png") for s in SEASONS}

    wolves.base(seasonal, manifest)

    front = load_png("hibit-art/scene/bench.png")
    for k, t in bench_views(hd["scene"], front).items():
        save_png(f"hibit-art/scene/{k}.png", t)
    for s in SEASONS:
        for k, t in bench_views(hd["scene"], front, s == "Winter").items():
            x, y, w, h = manifest["slots"][k][s]
            seasonal[s][y:y + h, x:x + w] = t

    # props, redrawn
    drawn = {"woodpile": props.woodpile, "vats": props.vats, "cart": props.cart}
    for k in ("woodpile", "vats", "cart", "garden"):
        old = load_png(f"hibit-art/scene/{k}.png")
        summer = props.align_bottom(props.garden() if k == "garden" else drawn[k](), old)
        save_png(f"hibit-art/scene/{k}.png", summer)
        for s in SEASONS:
            if k == "garden":
                t = props.align_bottom(props.garden(s), old)
            else:
                t = candy.snow_cap(summer) if s == "Winter" else summer
            x, y, w, h = manifest["slots"][k][s]
            seasonal[s][y:y + h, x:x + w] = t
    for i in range(4):
        old = load_png(f"hibit-art/scene/ash{i}.png")
        save_png(f"hibit-art/scene/ash{i}.png", props.ash(i, (old.shape[1], old.shape[0]), (Image.fromarray(old.astype("uint8")).getbbox())))

    # the small fisher hut, drawn down from the HD building (whose winter roof is snowed properly)
    old = load_png("hibit-art/scene/fisher.png")
    hd_frames, hd_im = hd_buildings("buildings")
    small = {s: fisher(hd_im, hd_frames, s, old) for s in ("Summer", "Winter")}
    save_png("hibit-art/scene/fisher.png", small["Summer"])
    for s in SEASONS:
        x, y, w, h = manifest["slots"]["fisher"][s]
        seasonal[s][y:y + h, x:x + w] = small["Winter" if s == "Winter" else "Summer"]

    for k in ("ui-tile-road", "ui-tile-empty"):
        x, y, w, h = manifest["slots"][k]["Winter"]
        seasonal["Winter"][y:y + h, x:x + w] = tiles.snow_to_bottom(seasonal["Winter"][y:y + h, x:x + w])

    for s, sheet in seasonal.items():
        save_png(f"hibit-art/seasons/{s.lower()}.png", sheet)
        Image.fromarray(np.clip(np.rint(sheet), 0, 255).astype("uint8"), "RGBA").save(
            f"{ROOT}/hibit-art/seasons/{s.lower()}.webp", "WEBP", lossless=True, quality=100, method=6)
    wolves.rat_city()
    tiles.base_paver()
    # a crisp, seamless tilled-earth ground at native scale (home field, Rat City board)
    for rel in ("hibit-art/scene/earth.png", "rat-city/hibit-art/scene/earth.png"):
        save_png(rel, earth.earth())

    # the woodland "additions" sheet: a real bare weeping willow for winter
    additions = json.load(open(f"{ROOT}/hibit-art/additions/manifest.json"))
    sheet = load_png("hibit-art/additions/winter.png")
    for k, t in winter_willows().items():
        x, y, w, h = additions["seasons"]["Winter"][k]
        sheet[y:y + h, x:x + w] = t
    save_png("hibit-art/additions/winter.png", sheet)
    Image.fromarray(np.clip(np.rint(sheet), 0, 255).astype("uint8"), "RGBA").save(
        f"{ROOT}/hibit-art/additions/winter.webp", "WEBP", lossless=True, quality=100, method=6)
    subprocess.run([sys.executable, f"{ROOT}/tools/pack-scene.py"], check=True)


def winter_willows():
    return {"woodland-willow-0": willow.willow(3), "woodland-willow-1": willow.willow(8, 1.12)}


def hd_buildings(name):
    """An HD building sheet as it is now (its winter frames were rebuilt by tools/hd-winter)."""
    d = json.load(open(f"{ROOT}/hibit-art/{name}/sprites.json"))
    return d["frames"], np.array(Image.open(f"{ROOT}/hibit-art/{name}/sprites.webp").convert("RGBA")).astype(float)


def fisher(hd_im, frames, season, old):
    group = "Winter" if season == "Winter" and "fisher" in frames.get("Winter", {}) else "shared"
    view = crop(hd_im, frames[group]["fisher"])
    return benches.pixel_view(view, visible_width(old), frame=old.shape[:2])


def variant_benches(d, im, hd):
    front = load_png("hibit-art/scene/bench.png")   # one size for every set (CandyLand's front fills its frame)
    for g in d:
        if "benchN" in d[g]:
            for k, t in bench_views(hd, front, g == "Winter").items():
                put(im, d, g, k, t)


def main():
    hd = benches.build()
    base(hd)

    rel, d, im = load_sheet("candyland")
    candy.unclip(d, im)
    wolves.candyland(d, im)
    put(im, d, "shared", "ui-tile-pond", candy.pond_tile(crop(im, d["shared"]["ui-tile-grass"])))
    variant_benches(d, im, hd["candyland"])
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("cyberpunk")
    variant_benches(d, im, hd["cyberpunk"])
    tiles.cyberpunk(d, im)
    for k, t in winter_willows().items():
        put(im, d, "Winter", k, t)
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("future")
    im = seasons.future(d, im)
    future.fix(d, im)
    variant_benches(d, im, hd["future"])
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("country")
    country.fix(d, im)
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("japanese")
    im = seasons.japanese(d, im)
    hd_frames, hd_im = hd_buildings("buildings-jp")
    old = crop(im, d["shared"]["fisher"])
    put(im, d, "shared", "fisher", fisher(hd_im, hd_frames, "Summer", old))
    put(im, d, "Winter", "fisher", fisher(hd_im, hd_frames, "Winter", old))
    save_sheet(rel, d, im)
    print("sprite fixes rebuilt")


if __name__ == "__main__":
    main()
