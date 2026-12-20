"""Japanese Summer: sakura stay in bloom, maples turn summer green.

The Summer group added in 5ac1d3c turned every cherry and maple crown the same
summer green, so the Japanese woods read as a plain broadleaf forest from June
to August. This puts the round cherry crowns back to their shared sakura pink.
Maple-leaf crowns (red or gold in Autumn) keep their fresh green, and pines,
bamboo, lanterns and the azalea row are untouched.

Run from the repository root. It is idempotent: each listed Summer frame is
replaced by its shared frame. Bump the Japanese revision in
game-code/v2-variants.js after a rebuild.

    python3 tools/japanese-summer/build.py
"""
import json
from pathlib import Path

from PIL import Image

ROOT = Path("hibit-art/japanese")
# Round cherry crowns. The maple-leaf crowns (oak, woodland-willow-*) and the
# bonsai pine ("willow") stay green.
CHERRY_KEYS = ["birch", "cherryBlossom", "woodland-birch-0", "woodland-birch-1"]
# (row, column) of the round cherry crowns in the 4 x 4 forest atlas of 128 x 140 cells.
CHERRY_CELLS = [(0, 1), (0, 2), (1, 2)]
CELL_W, CELL_H = 128, 140


def copy(sheet, src, dst):
    sx, sy, w, h = src
    dx, dy, dw, dh = dst
    assert (w, h) == (dw, dh), (src, dst)
    tile = sheet.crop((sx, sy, sx + w, sy + h))
    sheet.paste(Image.new("RGBA", (w, h)), (dx, dy))
    sheet.paste(tile, (dx, dy))


def main():
    catalog = json.loads((ROOT / "sprites.json").read_text())
    sheet = Image.open(ROOT / "sprites.webp").convert("RGBA")
    shared, summer = catalog["shared"], catalog["Summer"]
    for key in CHERRY_KEYS:
        copy(sheet, shared[key], summer[key])
    ax, ay, _, _ = shared["forest-canopies"]
    bx, by, _, _ = summer["forest-canopies"]
    for row, col in CHERRY_CELLS:
        ox, oy = col * CELL_W, row * CELL_H
        copy(sheet, (ax + ox, ay + oy, CELL_W, CELL_H), (bx + ox, by + oy, CELL_W, CELL_H))
    sheet.save(ROOT / "sprites.webp", lossless=True, quality=100, method=6, exact=True)
    print("japanese: sakura in", len(CHERRY_KEYS), "Summer frames and", len(CHERRY_CELLS), "forest cells")


if __name__ == "__main__":
    main()
