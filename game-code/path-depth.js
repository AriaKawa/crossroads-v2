// Every style cuts into the grass using the original Pixel V2 geometry.
// Only the soil, grass and light colours change. Road widths stay in the caller.
const meadow = {
  verge: "#64713b70", lip: "#a6a85ed7", face: "#a47548", edge: "#c48c5d",
  shade: "72,51,28", under: "#60493288", low: "#657836", sun: "#c6c369", leaf: "#a5ae57"
};
const snow = {
  verge: "#a0a99aaa", lip: "#d9debd", face: "#8b7b63", edge: "#b0a481", shade: "72,51,28"
};
// Styles whose winter ground is not white-green: banks in their own snow.
const snowThemes = {
  candyland: {verge: "#c8b2c6aa", lip: "#f6eef6", face: "#b88e9c", edge: "#dcc2cc", shade: "96,36,45"}
};
const themes = {
  future: {
    verge: "#41653477", lip: "#a7cd74", face: "#647968", edge: "#9daea1",
    shade: "26,47,46", under: "#33473699", low: "#457833", sun: "#caf08b", leaf: "#85bd54"
  },
  cyberpunk: {
    verge: "#10262199", lip: "#497c68", face: "#14292c", edge: "#507175",
    shade: "3,9,20", under: "#050d1bb0", low: "#0d3328", sun: "#79bd90", leaf: "#407c63"
  },
  candyland: {
    verge: "#af5e7170", lip: "#ffdcbe", face: "#b7634a", edge: "#dc9260",
    shade: "96,36,45", under: "#8d404d88", low: "#c97186", sun: "#fff2d5", leaf: "#f9abb9"
  },
  current: {
    verge: "#455e3070", lip: "#a5bc68", face: "#966736", edge: "#bc8c50",
    shade: "67,41,19", under: "#54422b88", low: "#507436", sun: "#c2de78", leaf: "#8eb357"
  }
};
const grassCache = new Map();

function stroke(ctx, path, width, color) {
  ctx.lineWidth = width;
  ctx.strokeStyle = color;
  ctx.stroke(path);
}

export function pathFloor(path, size) {
  const depth = Math.max(1, size * .055);
  const floor = new Path2D();
  floor.addPath(path, new DOMMatrix().translate(depth * .22, depth * .74));
  return floor;
}

export function paintPathBanks(ctx, paths, view, season, style, light, road, grass, makeTurf) {
  const {s: size, bx, by} = view;
  const winter = season === "Winter";
  const colors = winter ? snowThemes[style] || snow : themes[style] || meadow;
  const depth = Math.max(1, size * .055);
  const floors = paths.map(({floor, width}) => ({path: floor, width}));

  // Paint both networks before moving down to the next layer, so entrances
  // and crossroads share one continuous bank and never get a line across them.
  for (const [extra, color] of [[2.6, colors.verge], [2.03, colors.lip], [1.29, colors.face]]) {
    for (const {path, width} of paths) stroke(ctx, path, width + depth * extra, color);
  }
  if (light > .01) {
    ctx.save();
    ctx.translate(-depth * .3, -depth * .34);
    for (const {path, width} of paths) {
      stroke(ctx, path, width + depth * .82, "rgba(" + colors.shade + "," + light * .62 + ")");
    }
    ctx.restore();
  }
  for (const {path, width} of floors) {
    stroke(ctx, path, width + .48 * depth, colors.edge);
    stroke(ctx, path, width, road);
  }
  // Snow covers grass tufts. At distant zoom a single tuft can span the path.
  if (winter || size < 17) return;
  const transform = ctx.getTransform();
  const pixel = Math.max(1, Math.round(size / 49));
  const {a,b,c,d,e,f} = transform;
  const key = [size,bx,by,a,b,c,d,e,f].map(x => Math.round(x * 100)).join(",") + "|" +
    paths.map(p => p.width.toFixed(2) + ":" + JSON.stringify(p.lines)).join("|");
  let shape = grassCache.get(key);
  if (!shape) {
    shape = makeTurf(ctx, paths, floors, size, bx, by, depth, pixel, transform);
    if (grassCache.size > 24) grassCache.delete(grassCache.keys().next().value);
    grassCache.set(key, shape);
  }
  ctx.save();
  ctx.translate(pixel, pixel);
  ctx.fillStyle = colors.under;
  ctx.fill(shape.turf);
  ctx.restore();
  ctx.fillStyle = grass;
  ctx.fill(shape.turf);
  for (const {x, y, sun} of shape.tufts) {
    ctx.fillStyle = colors.low;
    ctx.fillRect(x - pixel, y, pixel * 3, pixel);
    ctx.fillStyle = sun ? colors.sun : colors.leaf;
    ctx.fillRect(x, y - pixel, pixel, pixel * 2);
  }
}
