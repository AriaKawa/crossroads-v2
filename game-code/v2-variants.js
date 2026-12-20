import {loadStyleFauna} from "./style-fauna.js?v=toy-2";
import {loadPixelBuildings} from "./pixel-buildings-3.js?v=toy-3";
// Pixel V2 style variants (Japanese, Storybook, Country, CandyLand, Cyberpunk, Future, Simple): each is a sheet of sprites that replace Pixel V2 slots
// of the same name and size, so the Pixel V2 ground, roads, lighting and seasons stay underneath.
// Worker slots ("worker-<file>-<part>") replace the villagers' layers. (japanese-v2.js is the earlier,
// Japanese-only version, kept for pages still running older bundles.)
const KEY = "crossroads-v2-variant";
const VARIANTS = {
  classic: {style: "current", root: "../hibit-art/classic/", revision: "toy-5", buildings: "ck", trees: 12, forestShadow: .52, smooth: true},
  candyland: {style: "candyland", root: "../hibit-art/candyland/", revision: "candy-toy-1", buildings: "cl", trees: 12, forestShadow: .52, smooth: true},
  japanese: {style: "japanese2", root: "../hibit-art/japanese/", revision: "kawara-10-pixel4", buildings: "jp"},
  storybook: {style: "storybook-hollow2", root: "../hibit-art/storybook/", revision: "sb-8-pixel4", buildings: "sb", trees: 12, forestShadow: .4},
  country: {style: "country", root: "../hibit-art/country/", revision: "ct-4-pixel4", buildings: "ct"},
  cyberpunk: {style: "cyberpunk", root: "../hibit-art/cyberpunk/", revision: "cp-6-pixel4", buildings: "cp"},
  future: {style: "future", root: "../hibit-art/future/", revision: "ft-4-pixel4", buildings: "ft", trees: 12, forestShadow: .5},
};
const loading = {};
const sheets = {};
let variant = "";
const views = new Map();
const brushUrls = new Map();
let roles = {};

try { const saved = localStorage.getItem(KEY); if (Object.hasOwn(VARIANTS, saved)) variant = saved; else if (saved) localStorage.removeItem(KEY); } catch {}

// True while any variant is on (the name is kept for the older call sites).
export function isJapanese() {
  return !!variant;
}

export function v2Variant() {
  return variant;
}

// Style id of the equipped variant (japanese2, storybook-hollow2), or "" for plain Pixel V2.
export function v2VariantStyle() {
  return variant ? VARIANTS[variant].style : "";
}

export function v2VariantForStyle(style) {
  return Object.keys(VARIANTS).find(name => VARIANTS[name].style === style) || "";
}

// HD building set for the equipped variant.
export function v2BuildingSet() {
  return variant ? VARIANTS[variant].buildings : "base";
}

// on: true (Japanese, as before), false, or a variant name.
export function setJapanese(on) {
  variant = on === true ? "japanese" : VARIANTS[on] ? on : "";
  try {
    if (variant) localStorage.setItem(KEY, variant);
    else localStorage.removeItem(KEY);
  } catch {}
  document.documentElement.dataset.variant = variant;
}

if (typeof document !== "undefined" && variant) document.documentElement.dataset.variant = variant;

export function setVariantRoles(map) {
  roles = map || {};
}

export function loadJapaneseArt(name = variant || "japanese") {
  const spec = VARIANTS[name];
  return loading[name] ??= (async () => {
    const root = new URL(spec.root, import.meta.url);
    const sheet = new Image();
    sheet.src = new URL("sprites.webp?v=" + spec.revision, root);
    const [response, fauna] = await Promise.all([fetch(new URL("sprites.json?v=" + spec.revision, root)), loadStyleFauna(name), sheet.decode(),
      (name === "classic" || name === "candyland") ? loadPixelBuildings(spec.buildings) : undefined]);
    if (!response.ok) throw Error("Could not load the " + name + " sprite catalog");
    const catalog = await response.json();
    const decoded = {};
    for (const [group, slots] of Object.entries(catalog)) {
      const images = {};
      for (const [key, [x, y, w, h]] of Object.entries(slots)) {
        const cell = document.createElement("canvas");
        cell.width = w; cell.height = h;
        cell.getContext("2d").drawImage(sheet, x, y, w, h, 0, 0, w, h);
        if (spec.smooth) cell.hd = true; // flat vector-style art: draw smoothed, not pixel-doubled
        images[key] = cell;
      }
      decoded[group] = images;
    }
    for (const [season, images] of Object.entries(fauna)) {
      Object.assign(decoded[season] ??= {}, images);
    }
    sheets[name] = decoded;
  })().catch(error => { loading[name] = undefined; throw error; });
}

function frames() {
  return variant ? sheets[variant] : undefined;
}

function seasonFrames(season) {
  const f = frames();
  return {...f.shared, ...(f[season] || {})};
}

export function japaneseView(base, season) {
  if (!variant || !base || !frames()) return base;
  let cache = views.get(base);
  if (!cache) views.set(base, cache = {});
  if (cache[variant]) return cache[variant];
  const sprites = seasonFrames(season);
  // Future has snowy crowns but no separate snow ground. Keep Pixel V2's
  // winter ground and plants instead of falling back to summer grass.
  if (variant === "future" && season === "Winter") {
    delete sprites.grass;
    delete sprites.flowers;
  }
  const scene = {...base.scene};
  let animals = base.animals;
  for (const [key, sprite] of Object.entries(sprites)) {
    if (key.startsWith("animal-") && animals) {
      if (animals === base.animals) animals = new Map(animals);
      animals.set(key.slice(7), sprite);
    } else if (!key.startsWith("ui-") && !key.startsWith("worker-")) scene[key] = sprite;
  }
  let workers = base.workers;
  if (workers && Object.keys(sprites).some(key => key.startsWith("worker-"))) {
    workers = {};
    for (const [job, layers] of Object.entries(base.workers)) {
      workers[job] = {...layers};
      const file = roles[job]?.file || job;
      for (const part of Object.keys(layers)) {
        const sprite = sprites["worker-" + file + "-" + part];
        if (sprite) workers[job][part] = sprite;
      }
    }
  }
  return cache[variant] = {...base, scene, workers, animals};
}

export function japaneseBrushUrl(key, season) {
  const f = frames();
  if (!f || !season || !screenAllows()) return;
  const sprite = f[season]?.[key] || f.shared?.[key];
  if (!sprite) return;
  const id = variant + "/" + season + "/" + key;
  if (!brushUrls.has(id)) brushUrls.set(id, sprite.toDataURL());
  return brushUrls.get(id);
}

let screenAllows = () => true;
export function setJapaneseScreen(check) {
  screenAllows = check;
}

// Variant stand-ins for Pixel V2 "additions" (the woodland birch and willow crowns).
export function japaneseSprite(key, season) {
  const f = frames();
  if (!f || !screenAllows()) return;
  return f[season]?.[key] || f.shared?.[key];
}

// Variants with their own forest (Storybook's redwoods, Future's clipped topiary): village trees draw one of the forest's own cells
// ("redwood-<i>", 128x140 like the forest canopy cells) at the forest's pixel scale, so trees inside the
// board match the woods around it.
const TREE_KEYS = new Set(["oak", "birch", "pine", "willow", "cherryBlossom"]);
export function variantTree(key, season, seed) {
  const spec = VARIANTS[variant];
  if (!spec?.trees || !TREE_KEYS.has(key)) return;
  const f = frames();
  if (!f || !screenAllows()) return;
  const name = "redwood-" + (Math.abs(Math.floor(seed * 7 + key.length)) % spec.trees);
  return f[season]?.[name] || f.shared?.[name];
}
// Width to draw a forest cell's visible tree at: the forest's scale (cell px per 128 sprite px, x1.03),
// times the caller's size factor around its usual 1.1 (young and regrowing trees stay smaller).
export function variantTreeWidth(bounds, cell, scale) {
  return (bounds.right - bounds.left) * cell / 128 * 1.03 * Math.min(1.15, scale / 1.1);
}
// How strongly the forest's long cast shadows darken its floor (1 = Pixel V2). Storybook's tall redwoods
// would otherwise shade the whole forest floor darker than the open board beside it.
export function forestShadowScale() {
  return VARIANTS[variant]?.forestShadow ?? 1;
}

// Gold purchases: the redrawn V2 styles (Japanese, Storybook, Country, CandyLand, Cyberpunk, Future, Simple) unlock with banked gold, a late-game goal.
// Playtested 2026-12-09 with the balance bot: a full Guildhall costs ~12M; afterwards a steady player banks
// ~1.2M a run (~4.6M an hour) and a quick one ~2.9M (~8.4M an hour), so 20M is 2-5 hours of late play.
const GOLD_KEY = "crossroads-v2-gold-styles";
export const GOLD_STYLE_PRICE = 20_000_000;
function goldList() {
  try {
    const list = JSON.parse(localStorage.getItem(GOLD_KEY) || "[]");
    return Array.isArray(list) ? list.filter(id => !!v2VariantForStyle(id)) : [];
  } catch { return []; }
}
export function goldStyleOwned(style) {
  return goldList().includes(style);
}
export function addGoldStyle(style) {
  const list = goldList();
  if (list.includes(style)) return;
  list.push(style);
  try { localStorage.setItem(GOLD_KEY, JSON.stringify(list)); } catch {}
}
// Website only, once: a player already using a variant when gold prices arrived keeps it.
export function grandfatherGoldStyles() {
  try {
    if (localStorage.getItem(GOLD_KEY) !== null) return;
    localStorage.setItem(GOLD_KEY, JSON.stringify(variant ? [VARIANTS[variant].style] : []));
  } catch {}
}
