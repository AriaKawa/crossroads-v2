// Render directly from the native artwork. The separate grayscale maps describe
// when leaves change; their resolution never determines the resolution of the tree.
const transitions = [
  {start: 0, end: 34, softness: 0.16},
  {start: 34, end: 62, softness: 0.20},
  {start: 62, end: 85, softness: 0.09},
  {start: 88, end: 100, softness: 0.23}
];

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
  const maskCanvas = document.createElement('canvas');
  const overlay = document.createElement('canvas');
  overlay.width = overlay.height = size;
  const overlayCtx = overlay.getContext('2d');
  const maskCtx = maskCanvas.getContext('2d', {willReadFrequently: true});
  let masks, alpha;
  let progress = 0;
  let last = -1;

  function drawLayer(context, layer) {
    if (layer === 0) context.drawImage(poster, 0, 0, size, size);
    else {
      const cell = layer - 1;
      context.drawImage(layers, cell % 2 * size, Math.floor(cell / 2) * size, size, size,
        0, 0, size, size);
    }
  }

  function render() {
    if (!masks || last === progress || !loader.isConnected) return;
    last = progress;
    const index = transitions.findIndex(stage => progress <= stage.end);
    const stage = transitions[index];
    const position = (progress - stage.start) / (stage.end - stage.start);
    drawLayer(ctx, index);
    if (position >= 1) drawLayer(ctx, index + 1);
    else if (position > 0) {
      const weights = new Uint8ClampedArray(256);
      for (let m = 0; m < weights.length; m++) {
        const t = Math.max(0, Math.min(1, (position - m / 255 * (1 - stage.softness)) / stage.softness));
        weights[m] = 255 * t * t * (3 - 2 * t);
      }
      // Only update the 128px timing mask in JS. The browser composites the native art.
      const mask = masks[index];
      for (let i = 0; i < mask.length; i++) alpha.data[i * 4 + 3] = weights[mask[i]];
      maskCtx.putImageData(alpha, 0, 0);
      overlayCtx.globalCompositeOperation = 'source-over';
      drawLayer(overlayCtx, index + 1);
      overlayCtx.globalCompositeOperation = 'destination-in';
      overlayCtx.drawImage(maskCanvas, 0, 0, size, size);
      ctx.drawImage(overlay, 0, 0);
    }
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
    const cell = timing.naturalWidth / 2;
    maskCanvas.width = maskCanvas.height = cell;
    alpha = maskCtx.createImageData(cell, cell);
    masks = transitions.map((_, index) => {
      maskCtx.drawImage(timing, index % 2 * cell, Math.floor(index / 2) * cell, cell, cell,
        0, 0, cell, cell);
      const rgba = maskCtx.getImageData(0, 0, cell, cell).data;
      return Uint8Array.from({length: cell * cell}, (_, i) => rgba[i * 4]);
    });
    render();
  }).catch(() => { /* The full-resolution poster remains visible if decoding fails. */ });

  return value => {
    progress = Math.min(100, Math.max(0, value));
    render();
  };
}
