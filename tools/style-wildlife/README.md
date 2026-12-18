# Crossroads V2 artwork and wildlife

This pass starts from the finished entrances and seasonal art in Git commit
`9105d76cace66be77c66d9836c9a9cab5008eafd`. Keep that commit in the local history.
Use Node and Sharp 0.34.5. From the repository root run these commands to
compare the new sheets and their frame coordinates with the checked-in files.

```sh
node tools/style-wildlife/wood.js
node tools/style-wildlife/facades.js
node tools/style-wildlife/wild.js
```

Pass `--write` to any of the three scripts to regenerate its outputs. Check
for newer art before replacing existing files. The previous art-polish and
winter build tools target earlier versions of these atlases. Run those checks
against the corresponding Git revision.

- `wood.js` draws the trunk ends, reanchors all four seasons of Future trees
  and rebuilds the two forest icons. The game places fewer crowns in Future.
- `facades.js` trims exterior ink and builds the east and west Cyberpunk
  elevations. Repacking changes the Cyberpunk frame coordinates, so deploy
  the WebP and JSON together.
- `wild.js` packs the original generated animal art from the three PNGs.
  It draws the other wildlife and writes the frame layout into
  `game-code/style-fauna.js`. Load this with the matching `hibit-art/wildlife`
  files. Classic is available on Windows. CandyLand retains the main animals
  in its original atlas. Pixel V2 keeps its built-in set.
- Spring, summer and autumn use the common animal frames. The forest doe has
  a winter row, and flyovers, hares and kits follow the existing seasonal rules.
  Rat City continues to use its own sprites.

The comparison board uses seed 31632. Check all four seasons plus switching
back to Pixel V2 after another style to catch stale animal and canopy caches.
Regenerate the affected seasonal shop recordings after changing the art.
