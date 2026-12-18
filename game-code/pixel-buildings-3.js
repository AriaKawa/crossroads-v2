// Pixel V2 buildings, redrawn in high resolution (2026-12). The sprites replace Pixel V2's building slots
// and are drawn smoothly at screen resolution. Each building has a world width (in tiles) measured
// from one shared drawing scale, so tiers and building types keep consistent sizes, and each view
// keeps its drawn width relative to the front view. Sets include Pixel V2's own ("base") and the
// Japanese style's ("jp"), Storybook's ("sb"), Country's ("ct"), CandyLand's ("cl") and Cyberpunk's ("cp") and Future's ("ft"), which share the base set's sizes. Rat City keeps its own buildings.
// (pixel-buildings.js and pixel-buildings-2.js are earlier versions, kept for pages still running older bundles.)
const roots = {
  ck: new URL("../hibit-art/buildings-ck/", import.meta.url),
  cl: new URL("../hibit-art/buildings-cl/", import.meta.url),
  base: new URL("../hibit-art/buildings/", import.meta.url),
  jp: new URL("../hibit-art/buildings-jp/", import.meta.url),
  sb: new URL("../hibit-art/buildings-sb/", import.meta.url),
  ct: new URL("../hibit-art/buildings-ct/", import.meta.url),
  cp: new URL("../hibit-art/buildings-cp/", import.meta.url),
  ft: new URL("../hibit-art/buildings-ft/", import.meta.url),
};
const REVISION = {ck: "hd-ck-pixel4", cl: "hd-cl-pixel4", base: "hd-5", jp: "hd-jp-pixel4", sb: "hd-sb-pixel4", ct: "hd-ct-pixel4", cp: "hd-cp-pixel4", ft: "hd-ft-pixel4"}; // rebuilt by tools/hd-winter (snow on roofs only, entrances on facing views)
const loading = {};
const catalogs = {};
let allowed = () => true;
let variant = () => "base";
const views = new WeakMap();

export function loadPixelBuildings(set = "base") {
  return loading[set] ??= (async () => {
    const root = roots[set];
    const sheet = new Image();
    sheet.src = new URL("sprites.webp?v=" + REVISION[set], root);
    const [response] = await Promise.all([fetch(new URL("sprites.json?v=" + REVISION[set], root)), sheet.decode()]);
    if (!response.ok) throw Error("Could not load the " + set + " building catalog");
    const {frames, widths, views: ratios} = await response.json();
    const groups = {};
    for (const [group, slots] of Object.entries(frames)) {
      const images = {};
      for (const [key, [x, y, w, h]] of Object.entries(slots)) {
        const cell = document.createElement("canvas");
        cell.width = w; cell.height = h;
        cell.getContext("2d").drawImage(sheet, x, y, w, h, 0, 0, w, h);
        cell.hd = true; // drawn with smoothing: these are downscaled, not pixel-doubled
        images[key] = cell;
      }
      groups[group] = images;
    }
    catalogs[set] = {groups, widths, ratios};
  })().catch(error => console.warn("Using Pixel V2 buildings", error)); // no retry until the next page load
}

// The game passes a check for screens where Pixel V2's own buildings must stay.
export function setPixelBuildingsAllowed(check) {
  allowed = check;
}

// The game passes which set to show ("base" or "jp").
export function setPixelBuildingsVariant(pick) {
  variant = pick;
}

// The catalog to draw with now, loading it on first use (until then the older art shows).
function current() {
  if (!allowed()) return;
  const set = variant();
  if (!catalogs[set]) loadPixelBuildings(set);
  return catalogs[set];
}

export function pixelBuildingsView(base, season) {
  const catalog = current();
  if (!base || !catalog) return base;
  let cache = views.get(base);
  if (!cache) views.set(base, cache = {});
  const id = variant() + "/" + season;
  if (cache[id]) return cache[id];
  const scene = {...base.scene, ...catalog.groups.shared, ...(catalog.groups[season] || {})};
  return cache[id] = {...base, scene};
}

// World width of a building, in tiles, or undefined to keep Pixel V2's own sizing.
export function hdBuildingWidth(key) {
  return current()?.widths[key];
}

// Width of a view (cottage_E, ...) relative to the same building's front view.
export function hdViewRatio(viewKey) {
  return current()?.ratios[viewKey];
}
