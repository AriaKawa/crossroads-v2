# Sprite fixes from the art audit

`python tools/sprite-fixes/build.py` rebuilds every sprite changed after the December art audit. It always
starts from the art at git revision `850cc17` (see `fixlib.py`), so running it again gives the same files.
It needs Python 3 with numpy, scipy and Pillow (WebP).

| Module | What it fixes |
| --- | --- |
| `seasons.py` | Japanese summer foliage (green, not cherry pink); Future spring blossom and autumn amber, including the village topiary cells |
| `wolves.py` | The flat placeholder wolf becomes Rat City's painted wolf in Pixel V2, with a pale winter coat; CandyLand gets a green gummy wolf |
| `benches.py` | Clean CandyLand, Cyberpunk and Future HD benches recoloured from the base bench; pixel side and back benches drawn from the HD views |
| `props.py` | Pixel V2 woodpile, tannery vats, handcart, garden bed and ash flakes, redrawn from flat placeholders |
| `willow.py` | A bare weeping willow with golden winter whips for the woodland crowns (base and Cyberpunk), replacing the stiff fishbone |
| `future.py` | Future flowers (clean blooms, seasonal colours) and undergrowth (a low bush drawn from its own topiary) |
| `country.py` | Country winter crops: dry straw stubble with snowy tips instead of grey smudges |
| `tiles.py` | Base paver brush tile in the base tile style; Cyberpunk forest and timber tiles on the set's own ground; base winter road and empty-plot tiles snowed to the bottom edge |
| `candy.py` | CandyLand trees, lamp, bushes and deer the frame cut flat are rounded and outlined; chocolate pond brush tile |

The small pixel fisher huts (base and Japanese) are drawn down from the HD fisher, whose winter roof is now snowed correctly.

The script also repacks the Pixel V2 boot atlas (`tools/pack-scene.py`). After a rebuild, bump the cache keys
that point at the changed files: the variant `revision` in `game-code/v2-variants.js`, the season sheet `?v=`
in `game-code/pixel-seasons-v2.js`, the additions sheet `?v=` in `game-code/pixel-additions.js`, `bench-hd.png?v=` and the wolf `?v=` in `game-code/index-v2jp-1.js`, and
`village-sprites.png?v=` in `game-code/rat-village-art.js`.

See the [final art pass](../art-polish/README.md) for the latest seasonal icons, themed brush tiles, small well and Storybook crops. Rebuilding these sheets from earlier inputs alone can discard those edits.
