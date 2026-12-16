"""Rebuild every sprite fixed after the art audit, from the art as it was at fixlib.SOURCE_REV.

    python tools/sprite-fixes/build.py

Needs Python 3 with numpy, scipy and Pillow (WebP). Afterwards bump the cache keys listed in README.md.
"""
import json
import subprocess
import sys

import numpy as np

import benches
import candy
import seasons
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

    for s, sheet in seasonal.items():
        save_png(f"hibit-art/seasons/{s.lower()}.png", sheet)
        from PIL import Image
        Image.fromarray(np.clip(np.rint(sheet), 0, 255).astype("uint8"), "RGBA").save(
            f"{ROOT}/hibit-art/seasons/{s.lower()}.webp", "WEBP", lossless=True, quality=100, method=6)
    wolves.rat_city()
    subprocess.run([sys.executable, f"{ROOT}/tools/pack-scene.py"], check=True)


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
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("future")
    im = seasons.future(d, im)
    variant_benches(d, im, hd["future"])
    save_sheet(rel, d, im)

    rel, d, im = load_sheet("japanese")
    im = seasons.japanese(d, im)
    save_sheet(rel, d, im)
    print("sprite fixes rebuilt")


if __name__ == "__main__":
    main()
