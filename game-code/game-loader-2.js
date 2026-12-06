// This small module can report real work before the main game has downloaded.
export function startGameLoader() {
  const loader = document.getElementById('boot-loader');
  const bar = document.getElementById('boot-progress');
  const number = document.getElementById('boot-percent');
  const status = document.getElementById('boot-status');
  const retry = document.getElementById('boot-retry');
  const layers = document.getElementById('oak-seasons');
  const styles = [...document.querySelectorAll('link[data-game-style]')];
  let downloaded = 0, readyStyles = 0, gameStarted = false, artwork = 0;
  let shown = 0, target = 0, frame = 0, previousTime = 0;
  let painter, stopped = false, layerUrl;
  const request = new XMLHttpRequest();
  const watch = window.bootWatch;

  function paint(percent) {
    bar.setAttribute('aria-valuenow', String(percent));
    bar.removeAttribute('aria-valuetext');
    number.textContent = percent + '%';
    loader.style.setProperty('--loaded', percent + '%');
    painter?.(percent);
  }

  function advance(time) {
    const step = Math.max(0, Math.min(64, time - previousTime));
    previousTime = time;
    const next = target - shown < 0.5 ? target : shown + (target - shown) * (1 - Math.exp(-step / 55));
    if (Math.round(next) !== Math.round(shown)) paint(Math.round(next));
    shown = next;
    frame = shown < target ? requestAnimationFrame(advance) : 0;
  }

  function update() {
    if (stopped) return;
    // Reserve startup units for completed styles, the oak transfer and game initialization.
    const measured = Math.round(3 * readyStyles / styles.length + 5 * downloaded + (gameStarted ? 4 : 0) + 87 * artwork);
    if (measured <= target) return;
    target = measured;
    watch.pulse();
    if (!frame) {
      previousTime = performance.now();
      frame = requestAnimationFrame(advance);
    }
  }

  function stop() {
    stopped = true;
    cancelAnimationFrame(frame);
    request.abort();
    if (layerUrl) URL.revokeObjectURL(layerUrl);
    watch.stop();
    delete window.bootWatch;
    delete window.crossroadsBoot;
  }

  function fail(error) {
    if (stopped) return;
    stop();
    watch.fail(error);
  }

  window.crossroadsBoot = {
    started() {
      gameStarted = true;
      loader.classList.remove('opening');
      status.textContent = 'Loading town artwork…';
      update();
    },
    artwork(fraction) { artwork = Math.max(artwork, fraction); update(); },
    finish() { if (!stopped) { paint(100); retry.hidden = true; stop(); } },
    fail
  };

  // The image is optional for entering the game. Reuse this one response for painting.
  request.open('GET', layers.dataset.src);
  request.responseType = 'blob';
  request.onprogress = event => {
    if (event.lengthComputable && event.total) {
      downloaded = Math.min(1, event.loaded / event.total);
      update();
    }
  };
  const painterModule = import('./season-oak.js?v=smooth-boot-4').catch(() => null);
  request.onload = async () => {
    if (stopped || request.status !== 200) return;
    downloaded = 1;
    update();
    layerUrl = URL.createObjectURL(request.response);
    layers.src = layerUrl;
    const module = await painterModule;
    if (module && !stopped) {
      painter = module.createOakPainter(loader);
      painter(Math.round(shown));
    }
  };
  request.send();

  function waitForStyle(link) {
    return new Promise((resolve, reject) => {
      function detach() {
        link.removeEventListener('load', ready);
        link.removeEventListener('error', failed);
      }
      function ready() { detach(); readyStyles++; update(); resolve(); }
      function failed() { detach(); reject(new Error('Could not load ' + link.href)); }
      if (link.dataset.state === 'ready') ready();
      else if (link.dataset.state === 'failed') failed();
      else {
        link.addEventListener('load', ready, {once: true});
        link.addEventListener('error', failed, {once: true});
      }
    });
  }

  // Module preloading overlaps the CSS downloads. Evaluate in the original order
  // so the Rat City controls attach to the overlay created by the game.
  Promise.all(styles.map(waitForStyle))
    .then(() => import(document.getElementById('game-entry').href))
    .then(() => import('../rat-city/ui/hud.js?v=2').catch(error => console.error(error)))
    .catch(fail);
}
