# Crossroads art review · final pass

The entrance artwork, snow outlines, brush icons, small Japanese well and legacy
Storybook crops are built from the reviewed sheets in Git commit
`3ed2d7f9f87a47dabbe7d3c4187ea606a6cccce7`. The repository must contain that
commit and the original frame coordinates. Use Node.js with Sharp 0.34.5
available to the script.

Run `node tools/art-polish/build.js` from the repository root to verify all 33
outputs. Each file is printed after a successful byte comparison. The checked-in
assets were encoded on Windows. Encoder or SVG library differences may change
the output bytes on another platform.

Use `node tools/art-polish/build.js --write` to replace those outputs from the
pinned originals. This overwrites subsequent edits on the same sheets. Rebase
the inputs and recheck coordinates before using it for a later art pass. Earlier
winter and sprite tools run upstream of these changes.

- `houses.js` places each threshold by wall and uses the same sill height in
  winter. The lodge and mill have individual lower walls, including the hide rack
  and waterwheel. Their roof profiles come from the original sheets.
- `snow.js` outlines the Country elevator and Future roofs in winter.
- `brushes.js` updates the seasonal symbols, terrain colors and well canopy.
  It also clears neighboring slivers in 13 Storybook crops. All canvases and
  frame rectangles stay fixed.
- `parts/` holds the isolated artwork used by these steps. The doors, gables,
  symbols and fruit use generated illustrations with frame-specific fitting.

The corrected Classic sheet in `hibit-art/buildings-ck` comes directly from
the Windows artwork. The web shop uses the Classic preview still and four
recordings. The builder leaves Classic, recordings, posters and loader
revisions alone. Refresh the corresponding cache keys and recapture affected
shop views when making new changes.
