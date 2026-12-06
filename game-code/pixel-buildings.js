// Pixel V2 buildings, redrawn in high resolution (2026-12). The sprites replace Pixel V2's building slots
// and are drawn smoothly at screen resolution. Each building has a world width (in tiles) measured
// from one shared drawing scale, so tiers and building types keep consistent sizes, and each view
// keeps its drawn width relative to the front view. The Japanese style and Rat City keep their own
// buildings: there this layer stands aside.
const root = new URL("../hibit-art/buildings/", import.meta.url);
const REVISION = "hd-1";
let loading;
let catalog;
let allowed = () => true;
const views = new WeakMap();

export function loadPixelBuildings() {
  return loading ??= (async () => {
    const sheet = new Image();
    sheet.src = new URL("sprites.webp?v=" + REVISION, root);
    const [response] = await Promise.all([fetch(new URL("sprites.json?v=" + REVISION, root)), sheet.decode()]);
    if (!response.ok) throw Error("Could not load the Pixel V2 building catalog");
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
    catalog = {groups, widths, ratios};
  })().catch(error => { loading = undefined; throw error; });
}

// The game passes a check for screens and styles where Pixel V2's own buildings must stay.
export function setPixelBuildingsAllowed(check) {
  allowed = check;
}

const active = () => !!catalog && allowed();

export function pixelBuildingsView(base, season) {
  if (!base || !active()) return base;
  let bySeason = views.get(base);
  if (!bySeason) views.set(base, bySeason = {});
  if (bySeason[season]) return bySeason[season];
  const scene = {...base.scene, ...catalog.groups.shared, ...(catalog.groups[season] || {})};
  return bySeason[season] = {...base, scene};
}

// World width of a building, in tiles, or undefined to keep Pixel V2's own sizing.
export function hdBuildingWidth(key) {
  return active() ? catalog.widths[key] : undefined;
}

// Width of a view (cottage_E, ...) relative to the same building's front view.
export function hdViewRatio(viewKey) {
  return active() ? catalog.ratios[viewKey] : undefined;
}
