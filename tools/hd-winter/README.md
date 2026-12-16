# HD building winter frames

`build.py` rebuilds the Winter rectangle of every view in the seven HD building sheets
(`hibit-art/buildings*/sprites.webp`). Snow stays on roofs and other upward surfaces;
walls, signs, windows and props keep their summer colours, and rooftop objects
(chimneys, apples, stars, kettles) get summer colours with a light snow cap.

Each sheet has a mode file in `modes/`. `_default` is the mode for views not listed;
other entries are either a mode string or `[mode, [[kind, polygon], ...]]`, with polygons
in the view's own pixel coordinates. `wlib.py` documents the modes and edit kinds.

```sh
python tools/hd-winter/build.py            # all sets
python tools/hd-winter/build.py cp ft      # selected sets
```

The source frames are read from git revision `SOURCE_REV` in `build.py`, so a rebuild
always starts from the original winter art. After a rebuild, bump the set's entry in
`REVISION` in `game-code/pixel-buildings-3.js` so browsers fetch the new sheet.
