# Crossroads V2 art and wildlife

Pixel V2 is the visual reference. Compare every subject with the equivalent
original asset. The original deer, wolf, forest animals, insects and high
resolution building atlases each have different pixel grids.

Use Node with Sharp 0.34.5 from the repository root. These two commands
regenerate the current assets in memory and compare them with the files
in the checkout.

```sh
node tools/style-wildlife/pixel-animals.js
node tools/style-wildlife/surfaces.js
```

- `pixel-animals.js` reads the original seasonal sprites. Each deer and
  predator pose must have the same dimensions and color count as its
  Pixel V2 reference. The woodland doe has 22 × 16 cells, rabbits 12 × 9,
  birds 20 × 13, and insects 18 × 18. The 204 main animal frames have
  opaque or transparent pixels only. Validate the layout in
  `game-code/style-fauna.js` with the matching seven sheets in
  `hibit-art/wildlife`. The older PNG concept sheets are kept as references.
- `surfaces.js` uses the artwork at commit
  `e7fb39e0ce24ee188c55a8a87b40f43ef8b5d264` for the style-specific
  designs, their illustrated entrances, grounded trees and straight
  Cyberpunk views. It matches texture scale and local pixel contrast
  against the equivalent Pixel V2 slots. Keep that Git commit available.
- Pass `--classic=<path to the original Windows hibit-art/classic folder>`
  for the Windows-only Classic scenery. Its base files come from the
  Windows release built from `9105d76`. The building sheets and wildlife
  are included in the normal build.
- Both commands accept `--to=<staging folder>` and `--write`. Without a
  target, writing replaces the corresponding files in this checkout.
  Publish frame coordinates, atlases and updated loading modules together.
- `wood.js`, `facades.js` and the earlier art-polish tools target previous
  versions of these sheets. Use those scripts on the original revision
  when revisiting their drawings.

The comparison board uses seed 31632. Check all seasons, all four building
directions, moving and stationary wildlife, then switch back to Pixel V2.
Rat City has its own sprites. Keep the web and desktop shop recordings
synchronized with any further artwork changes.
