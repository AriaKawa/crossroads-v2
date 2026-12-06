// Japanese, redrawn for Pixel V2. Its sprites replace Pixel V2 slots of the same name and size,
// so the Pixel V2 ground, roads, lighting and seasons stay underneath.
const KEY = "crossroads-v2-variant";
const root = new URL("../hibit-art/japanese/", import.meta.url);
const REVISION = "kawara-5";
let loading;
let frames;
let enabled = false;
const views = new WeakMap();
const brushUrls = new Map();

try { enabled = localStorage.getItem(KEY) === "japanese"; } catch {}

export function isJapanese() {
  return enabled;
}

export function setJapanese(on) {
  enabled = !!on;
  try {
    if (enabled) localStorage.setItem(KEY, "japanese");
    else localStorage.removeItem(KEY);
  } catch {}
  document.documentElement.dataset.variant = enabled ? "japanese" : "";
}

if (typeof document !== "undefined" && enabled) document.documentElement.dataset.variant = "japanese";

export function loadJapaneseArt() {
  return loading ??= (async () => {
    const sheet = new Image();
    sheet.src = new URL("sprites.webp?v=" + REVISION, root);
    const [response] = await Promise.all([fetch(new URL("sprites.json?v=" + REVISION, root)), sheet.decode()]);
    if (!response.ok) throw Error("Could not load the Japanese sprite catalog");
    const catalog = await response.json();
    const decoded = {};
    for (const [group, slots] of Object.entries(catalog)) {
      const images = {};
      for (const [key, [x, y, w, h]] of Object.entries(slots)) {
        const cell = document.createElement("canvas");
        cell.width = w; cell.height = h;
        cell.getContext("2d").drawImage(sheet, x, y, w, h, 0, 0, w, h);
        images[key] = cell;
      }
      decoded[group] = images;
    }
    frames = decoded;
  })().catch(error => { loading = undefined; throw error; });
}

function seasonFrames(season) {
  return {...frames.shared, ...(frames[season] || {})};
}

export function japaneseView(base, season) {
  if (!enabled || !base || !frames) return base;
  if (views.has(base)) return views.get(base);
  const scene = {...base.scene};
  for (const [key, sprite] of Object.entries(seasonFrames(season))) {
    if (!key.startsWith("ui-")) scene[key] = sprite;
  }
  const view = {...base, scene};
  views.set(base, view);
  return view;
}

export function japaneseBrushUrl(key, season) {
  if (!enabled || !frames || !season || !screenAllows()) return;
  const sprite = frames[season]?.[key] || frames.shared?.[key];
  if (!sprite) return;
  const id = season + "/" + key;
  if (!brushUrls.has(id)) brushUrls.set(id, sprite.toDataURL());
  return brushUrls.get(id);
}

let screenAllows = () => true;
export function setJapaneseScreen(check) {
  screenAllows = check;
}

// Japanese stand-ins for Pixel V2 "additions" (the woodland birch and willow crowns).
export function japaneseSprite(key, season) {
  if (!enabled || !frames || !screenAllows()) return;
  return frames[season]?.[key] || frames.shared?.[key];
}
