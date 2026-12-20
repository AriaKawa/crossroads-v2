"""Thin the soft dark 'sticker' border round every HD building sprite.

    python3 tools/pixel-fix/thin_buildings.py

Run from the repository root. Reads each set's sheet as it was at SOURCE (the
untouched originals) and rewrites hibit-art/buildings*/sprites.webp, so it
can be run again safely. Simple's own toy set (buildings-ck) is left alone.
Bump the set revisions in game-code/pixel-buildings-3.js afterwards.
"""
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from thin import thin  # noqa: E402

SOURCE = "aa51174"
SETS = ["buildings", "buildings-jp", "buildings-sb", "buildings-ct", "buildings-cl", "buildings-cp", "buildings-ft"]


def main():
    for folder in SETS:
        path = "hibit-art/%s/sprites.webp" % folder
        data = subprocess.run(["git", "show", "%s:%s" % (SOURCE, path)], capture_output=True, check=True).stdout
        sheet = Image.open(io.BytesIO(data)).convert("RGBA")
        frames = json.loads(Path("hibit-art/%s/sprites.json" % folder).read_text())["frames"]
        out = sheet.copy()
        n = 0
        for group in frames.values():
            for x, y, w, h in group.values():
                cell = sheet.crop((x, y, x + w, y + h))
                out.paste(thin(cell), (x, y))
                n += 1
        out.save(path, lossless=True, quality=100, method=6, exact=True)
        print(folder, n, "frames")


if __name__ == "__main__":
    main()
