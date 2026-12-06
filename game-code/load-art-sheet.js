// Report transfer progress while the browser downloads a sprite sheet.
// Leave the final few percent for decoding so a downloaded sheet isn't counted as ready.
export async function loadArtSheet(url, report) {
  const image = new Image();
  if (!report) {
    image.src = url;
    await image.decode();
    return image;
  }

  const response = await fetch(url);
  if (!response.ok) throw new Error('Could not load ' + url.pathname);
  const length = Number(response.headers.get('content-length'));
  let blob;
  if (length > 0 && response.body && !response.headers.has('content-encoding')) {
    const reader = response.body.getReader();
    const chunks = [];
    let received = 0;
    for (;;) {
      const {done, value} = await reader.read();
      if (done) break;
      chunks.push(value);
      received += value.byteLength;
      report(0.96 * Math.min(1, received / length));
    }
    blob = new Blob(chunks, {type: response.headers.get('content-type') || 'application/octet-stream'});
  } else {
    blob = await response.blob();
  }
  const objectUrl = URL.createObjectURL(blob);
  try {
    image.src = objectUrl;
    await image.decode();
    report(1);
    return image;
  } finally {
    URL.revokeObjectURL(objectUrl);
  }
}

export async function loadPixelScene(names, resolveUrl, report) {
  const indexUrl = new URL('../hibit-art/scene-atlas.json?v=1', import.meta.url);
  const response = await fetch(indexUrl);
  if (!response.ok) throw new Error('Could not load scene atlas index');
  const {revision, frames} = await response.json();
  const rects = names.map(name => {
    const source = new URL(resolveUrl(name), document.baseURI);
    const expected = new URL('scene/' + name + '.png', indexUrl);
    if (source.origin !== expected.origin || source.pathname !== expected.pathname || !frames[name + '.png']) {
      throw new Error('Scene atlas lacks ' + name);
    }
    return frames[name + '.png'];
  });
  const sheet = await loadArtSheet(new URL('scene-atlas.png?v=' + revision, indexUrl), report);
  return Object.fromEntries(names.map((name, i) => {
    const [x, y, width, height] = rects[i];
    const canvas = document.createElement('canvas');
    canvas.width = width;
    canvas.height = height;
    canvas.getContext('2d').drawImage(sheet, x, y, width, height, 0, 0, width, height);
    return [name, canvas];
  }));
}
