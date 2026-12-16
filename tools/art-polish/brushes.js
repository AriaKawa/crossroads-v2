// Season sheets, brush symbols and the legacy crops use the original canvas and pivot.
const { src, original, packed, sub, hd, scale, paste, tile, read, output } = require('./kit');
async function eraseEdges() {
    const crops = { benchE: [40, 164], benchW: [34, 164], berries: [0, 90], farm2_E: [26, 149], farm2_W: [37, 158], fisher: [0, 134], gatherer2_E: [14, 145], gatherer2_W: [24, 150], lumber3: [0, 154], lumber3_E: [11, 164], market_W: [14, 158], strawberryWinter: [12, 116], strawberryYoung: [0, 86] };
    for (const [name, [a, b]] of Object.entries(crops)) {
        const file = 'assets/packs/storybook-hollow/scene/' + name + '.webp', t = await packed(original(file));
        for (let y = 0; y < t.height; y++)
            for (let x = 0; x < t.width; x++)
                if (x < a || x >= b)
                    t.data.writeUInt32LE(0, (y * t.width + x) * 4);
        if (name === 'berries') {
            t.data.fill(0);
            paste(t, await packed(__dirname + '/parts/berries.png'), 2, 2);
        }
        await output(file, t);
    }
}
// Keep the existing seasonal ground textures. Reconstruct covered ground from a
// clear band on that same icon and anchor the new symbols on it.
async function symbol(q, z, k) {
    let pond = k === 'ui-tile-pond', winter = z === 'Winter';
    let ground = tile(q.width, q.height), period = pond ? 8 : 17;
    for (let y = 0; y < 60; y++)
        for (let x = 0; x < 60; x++) {
            const row = pond ? (y < 8 || y >= 52 ? y : (y + 3) % period) : (y < 17 || y >= 55 ? y : (y + 3) % period);
            ground.data.writeUInt32LE(q.data.readUInt32LE((row * 60 + x) * 4), (y * 60 + x) * 4);
        }
    let id = pond ? (winter ? 1 : 0) : (winter ? 2 : 3), im = await scale(await packed(__dirname + '/parts/icons' + id + '.png'), pond ? 50 : 46, pond ? 41 : 39);
    if (z === 'Autumn')
        for (let i = 0; i < im.data.length; i += 4) {
            let [r, g, b] = im.data.subarray(i, i + 3);
            if (g > r && g > b + 8) {
                im.data[i] = Math.min(255, Math.round(g * 1.17));
                im.data[i + 1] = Math.round(g * .73);
                im.data[i + 2] = Math.max(12, b);
            }
        }
    paste(ground, im, pond ? 5 : 7, pond ? 10 : 12);
    return ground;
}
const art = 'hibit-art/', keys = ['ui-tile-pond', 'ui-tile-orchard'];
async function seasonal() {
    const d = read(src + art + 'seasons/manifest.json').slots;
    const a = read(src + art + 'additions/manifest.json').seasons;
    for (const z of ['Summer', 'Spring', 'Autumn', 'Winter']) {
        if (z === 'Summer') {
            for (let k of keys) {
                let f = art + d[k].base, q = await symbol(await packed(original(f)), z, k);
                for (let root of ['', 'rat-city/'])
                    await output(root + f, q);
            }
        }
        else {
            let f = art + 'seasons/' + z.toLowerCase() + '.webp', im = await packed(original(f));
            for (let k of keys) {
                let box = d[k][z], q = await symbol(sub(im, ...box), z, k);
                paste(im, q, box[0], box[1], true);
            }
            await output(f, im);
        }
        let f = art + 'additions/' + z.toLowerCase() + '.webp', im = await packed(original(f));
        let box = a[z][keys[1]], q = await symbol(sub(im, ...box), z, keys[1]);
        paste(im, q, box[0], box[1], true);
        await output(f, im);
    }
}
async function japanese() {
    const p = art + 'japanese/sprites', d = read(src + p + '.json'), im = await packed(original(p + '.webp'));
    let jp = await hd('jp', true);
    for (let z of ['shared', 'Winter']) {
        for (let k of ['well_E', 'well_W']) {
            let box = d[z][k], out = tile(box[2], box[3]);
            let well = await scale(jp.get(k, z), 36, 39);
            paste(out, well, 26, 27);
            paste(im, out, box[0], box[1], true);
        }
        if (z === 'Winter') {
            const box = d[z][keys[1]], t = await symbol(sub(im, ...box), z, keys[1]);
            paste(im, t, box[0], box[1], true);
        }
    }
    await output(p + '.webp', im);
}
// The V2 brush background comes from a shared grass palette and its shadows. Only these
// palette entries are replaced so trim, lights and foliage stay intact.
const swatches = [[137, 150, 72], [166, 171, 85], [186, 196, 103], [101, 126, 65], [85, 95, 61], [105, 120, 55], [125, 135, 64], [148, 162, 92]];
async function themed(v) {
    let p = art + v + '/sprites', d = read(src + p + '.json').shared, im = await packed(original(p + '.webp'));
    let lawn = await scale(sub(im, ...d.grass), 60, 60);
    const neon = v === 'cyberpunk';
    for (let [k, box] of Object.entries(d)) {
        if (!k.startsWith('ui-tile-') || ['ui-tile-road', 'ui-tile-empty'].includes(k))
            continue;
        const t = sub(im, ...box);
        for (let i = 0; i < t.data.length; i += 4) {
            let j = swatches.findIndex(([r, g, b]) => Math.abs(t.data[i] - r) + Math.abs(t.data[i + 1] - g) + Math.abs(t.data[i + 2] - b) < 23);
            if (j < 0 || (!neon && /forest|timber/.test(k) && j > 4))
                continue;
            let x = i / 4 % 60, y = Math.floor(i / 240), off = [0, 4, 7, -4, -17, -18, -6, 1][j];
            for (let n = 0; n < 3; n++) {
                let m = lawn.data[i + n] + off;
                if (neon) {
                    m = .75 * m + [11, 10, 20][n];
                    if (x === 5 || x === 54 || y === 54 || y === 5)
                        m = [43, 109, 109][n];
                    if ((x === 5 || x === 54) && (y < 12 && y >= 5 || y > 47 && y <= 54))
                        m = [90, 217, 217][n];
                }
                else
                    m += ((x + Math.floor(y / 3)) % 24 < 12 ? 6 : -6);
                t.data[i + n] = Math.max(0, Math.min(255, Math.round(m)));
            }
        }
        paste(im, t, box[0], box[1], true);
    }
    await output(p + '.webp', im);
}
async function go() {
    await eraseEdges();
    await seasonal();
    await japanese();
    await themed('cyberpunk');
    await themed('future');
}
module.exports = go;
