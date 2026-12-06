"""Rebuild the Pixel V2 boot atlas after editing the source scene PNGs."""
from hashlib import sha256
from pathlib import Path
import json
from PIL import Image

root = Path(__file__).resolve().parents[1] / "hibit-art"
sources = sorted((root / "scene").glob("*.png"))
images = [(path.name, Image.open(path).convert("RGBA")) for path in sources if path.name != "buck-drinking.png"]
images.sort(key=lambda item: -item[1].height)
positions = {}
x = y = row_height = 0
width = 1024
for name, image in images:
    if x + image.width > width:
        x = 0
        y += row_height
        row_height = 0
    positions[name] = [x, y, *image.size]
    x += image.width
    row_height = max(row_height, image.height)

atlas = Image.new("RGBA", (width, y + row_height))
for name, image in images:
    atlas.paste(image, tuple(positions[name][:2]))
file = root / "scene-atlas.png"
atlas.save(file, optimize=True)
with Image.open(file) as check:
    assert check.convert("RGBA").tobytes() == atlas.tobytes()
revision = sha256(file.read_bytes()).hexdigest()[:12]
(root / "scene-atlas.json").write_text(json.dumps({"revision": revision, "frames": positions}, separators=(",", ":")) + "\n")
