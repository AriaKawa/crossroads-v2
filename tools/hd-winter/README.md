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

## Facing views

`views.py` runs after the winter pass. The view spec asks every facing view for a
visible ground-level entrance, so each set's own front door (cut from a south view, see
`DOORS`) is placed on the side (E/W) and back (N) views that were blank walls (`NEEDS`,
minus `SKIP`): at the base of the wall, on the largest clear stretch of the view's own wall
colours, scaled down only as far as the wall needs. Winter frames get the matching winter
door in the same spot. The same pass also:

- places doors by hand where the search picks a poor spot (`OVERRIDES`);
- adds windows to blank gable ends (`WINDOWS`, Country cottage2);
- gives views drawn without a roof the south view's roof (`ROOFS`, Japanese well);
- on Future capsule ends, puts the door in the single porthole's place (`PORTHOLE_DOOR`).

Cyberpunk's E/W views stay 3/4 corner projections (S/N are flat elevations): changing that
needs those views redrawn, not a post-pass.

## December 2026 art review

The wall-specific placements in THRESHOLDS keep the sill on the ground and clear the windows, crates and trim. The same anchors apply in winter. Keep the SKIP entries for Storybook hunter2 and lumber3. The [final art pass](../art-polish/README.md) supplies illustrated walls with complete entrances beside the drying rack and waterwheel in both side views. Cyberpunk market and lumber2 side widths live in hibit-art/buildings-cp/sprites.json under views. Keep those adjustments when replacing a sheet.

The art-r2 shop previews compare the V2 variants and Classic with Pixel V2. They use seed 31632, 12 seconds at 30 fps, 1280 × 960 VP9 and a 5.6 Mbps target. Capture metadata records each clip’s SHA-256 digest and per-season simulation reference. The reference is the unchanged 850cc17 game, sampled once per second with the same recorder. Each style must match its season on the reference.
