# Shop replays

Records the 12-second seasonal replays in `assets/shop-demos` (VP9, 1280 x 960,
360 frames at 30 fps, 5.6 Mbps, seed 31632) with the live V2 bundle. It is a
port of `recordShop` from `crossroads-source` (`crossroads-2/src/shop-record.ts`):
the same seeded town, the same bot moves on every 12th frame and fixed 80 ms
simulation ticks, so a new clip lines up frame for frame with the Pixel V2 clip
it is compared against in the shop.

Serve the repository root on port 8123 (or set `TEST_URL`), then run:

```sh
node tools/shop-demos/record.cjs japanese2 japanese 2 assets/shop-demos/japanese2-summer.webm
```

Arguments: art style id, V2 variant name (`""` for plain Pixel V2), season
(1 spring ... 4 winter) and output file. The script prints `statesHash`; it
must equal the clip's entry in `assets/shop-demos/capture.json` (the hash is
the same for every style in a season). Update that entry's `sha256` and
`revision`, and give the clip a new `?v=` key in `N0` in
`game-code/index-v2jp-1.js` so browsers fetch it.

`recorder.js` uses the bundle's minified names, listed at its top. Update them
if `index-v2jp-1.js` is rebuilt.
