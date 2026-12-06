// Render directly from the native artwork. The separate grayscale maps describe
// when leaves change; their resolution never determines the resolution of the tree.
const transitions = [
  {start: 0, end: 34, softness: 0.16},
  {start: 34, end: 62, softness: 0.20},
  {start: 62, end: 85, softness: 0.09},
  {start: 88, end: 100, softness: 0.23}
];

function readTile(ctx, image, index, columns) {
  const size = ctx.canvas.width;
  const sourceSize = image.naturalWidth / columns;
  ctx.drawImage(image, index % columns * sourceSize, Math.floor(index / columns) * sourceSize,
    sourceSize, sourceSize, 0, 0, size, size);
  return ctx.getImageData(0, 0, size, size);
}

function paintLeaves(ctx, particles, percent, size) {
  for (const [sx, sy, start, duration, phase, wind, color] of particles) {
    const autumn = start > 50;
    const age = (percent - start) / duration;
    if (age <= 0 || (age >= 1 && (!autumn || percent > 90 + 4 * (wind + 1)))) continue;
    const t = Math.min(age, 1);
    const x = sx + t * (22 + 28 * wind) + Math.sin(t * 10 + phase) * 18 * Math.sin(Math.PI * t);
    const y = sy + (size * (0.78 + 0.09 * Math.cos(phase)) - sy) * t ** 1.13;
    const span = (autumn ? 2 : 1) + Math.abs(Math.sin(phase + t * 13)) * 2;
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.moveTo(x - span, y);
    ctx.lineTo(x, y - (t === 1 ? 1 : 2));
    ctx.lineTo(x + span, y + 1);
    ctx.lineTo(x, y + 2);
    ctx.fill();
  }
}

export function createOakPainter(loader) {
  const canvas = loader?.querySelector('.oak-portrait canvas');
  const ctx = canvas?.getContext('2d');
  if (!ctx) return () => {};
  const poster = loader.querySelector('.oak-poster');
  const layers = loader.querySelector('#oak-seasons');
  const timing = loader.querySelector('#oak-timing');
  const particles = JSON.parse(loader.querySelector('#oak-leaves').textContent);
  const size = canvas.width;
  let frames, masks, output;
  let progress = 0;
  let pending = false;

  function render() {
    pending = false;
    if (!frames || !loader.isConnected) return;
    const index = transitions.findIndex(stage => progress <= stage.end);
    const stage = transitions[index];
    const a = frames[index].data, b = frames[index + 1].data;
    const weights = new Float32Array(256);
    const position = (progress - stage.start) / (stage.end - stage.start);
    for (let m = 0; m < 256; m++) {
      const t = Math.max(0, Math.min(1, (position - m / 255 * (1 - stage.softness)) / stage.softness));
      weights[m] = t * t * (3 - 2 * t);
    }
    const mask = masks[index], dest = output.data;
    for (let j = 0, i = 0; j < mask.length; j++, i += 4) {
      const w = weights[mask[j]];
      dest[i] = a[i] + (b[i] - a[i]) * w;
      dest[i+1] = a[i+1] + (b[i+1] - a[i+1]) * w;
      dest[i+2] = a[i+2] + (b[i+2] - a[i+2]) * w;
    }
    ctx.putImageData(output, 0, 0);
    paintLeaves(ctx, particles, progress, size);
    if (progress > 90) {
      for (let i = 0; i < (progress - 90) * 6; i++) {
        const y = ((i * 107 + (progress - 90) * (5 + i % 4)) % size);
        const x = (i * 83 + 9 * Math.sin(i + progress / 3) + size) % size;
        ctx.fillStyle = i % 2 ? '#e3eaf0' : '#f4f6f7';
        ctx.fillRect(Math.round(x), Math.round(y), i % 3 ? 2 : 3, 2);
      }
    }
  }

  Promise.all([poster.decode(), layers.decode(), timing.decode()]).then(() => {
    if (!loader.isConnected) return;
    const tile = document.createElement('canvas');
    tile.width = tile.height = size;
    const scratch = tile.getContext('2d', {willReadFrequently:true});
    const next = [readTile(scratch, poster, 0, 1)];
    masks = transitions.map((_, i) => {
      next.push(readTile(scratch, layers, i, 2));
      const rgba = readTile(scratch, timing, i, 2).data;
      const mask = new Uint8Array(size * size);
      for (let j = 0; j < mask.length; j++) mask[j] = rgba[j*4];
      return mask;
    });
    output = ctx.createImageData(size, size);
    output.data.fill(255);
    frames = next;
    render();
  }).catch(() => { /* The full-resolution poster remains visible if decoding fails. */ });

  return value => {
    progress = Math.min(100, Math.max(0, value));
    if (frames && !pending) {
      pending = true;
      requestAnimationFrame(render);
    }
  };
}
