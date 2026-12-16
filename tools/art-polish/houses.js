// Pixel elevations. Coordinates are frame-local [door index, center, sill, width, height].
// The art kit contains separate cedar lattice panels, noren, stone gates and pod portals.
const { hd, packed, scale, flip, paste, svg, tile, output } = require('./kit');
const warm = 'shared', snow = 'Winter';
const details = {
    base: {
        cottage_E: [0, 82, 116, 23, 37], cottage_N: [0, 70, 119, 29, 39],
        cottage2_E: [3, 99, 117, 25, 36], cottage2_N: [3, 114, 121, 30, 40],
        cottage3_E: [0, 107, 183, 29, 43], cottage3_N: [0, 94, 185, 30, 43],
        market_N: [3, 64, 126, 33, 48],
        farm_E: [1, 92, 132, 26, 38], farm2_E: [1, 115, 144, 31, 42], farm3_E: [1, 124, 159, 32, 45],
        hunter_E: [3, 73, 117, 21, 35], hunter2_E: [3, 105, 127, 31, 48], hunter3_E: [3, 100, 134, 29, 41],
        fisher_E: [3, 105, 106, 30, 39], fisher_N: [0, 114, 117, 30, 46],
        gatherer_E: [8, 63, 136, 35, 43], gatherer_N: [8, 67, 135, 38, 44],
        gatherer2_E: [9, 106, 136, 33, 44], gatherer2_N: [9, 102, 137, 33, 48],
        gatherer3_E: [2, 62, 173, 38, 49], gatherer3_N: [2, 99, 174, 42, 50],
        cookhouse_E: [0, 71, 132, 31, 45], cookhouse_N: [3, 117, 142, 28, 39],
        lumber_E: [3, 76, 106, 28, 41], lumber2_E: [3, 81, 113, 28, 41], lumber3_E: [3, 110, 121, 30, 47],
        tannery_E: [3, 114, 105, 30, 44], paver_N: [1, 78, 124, 37, 48],
        architect_E: [3, 60, 136, 23, 43], roadwright_E: [2, 122, 154, 39, 51], roadwright_N: [2, 120, 156, 46, 56],
        wizard_E: [8, 66, 179, 24, 34],
        wolves_E: [3, 98, 110, 27, 38], wolves2_E: [3, 79, 122, 28, 42], wolves3_E: [3, 116, 134, 31, 54]
    },
    jp: {
        cottage_E: [4, 59, 89, 15, 32], cottage_N: [4, 53, 93, 18, 32],
        cottage2_E: [4, 65, 100, 18, 31], cottage2_N: [5, 70, 104, 29, 36],
        cottage3_E: [4, 78, 151, 27, 41], cottage3_N: [6, 72, 156, 32, 41],
        market_N: [5, 56, 129, 33, 44], farm_E: [5, 91, 133, 23, 41], farm_N: [7, 94, 129, 51, 42],
        farm2_E: [5, 102, 137, 35, 42], farm3_E: [5, 114, 144, 41, 54],
        hunter_E: [5, 99, 114, 29, 40], hunter_N: [5, 108, 121, 37, 40],
        hunter2_E: [4, 80, 116, 25, 45], hunter2_N: [5, 111, 125, 38, 44],
        hunter3_E: [4, 93, 137, 29, 45], hunter3_N: [5, 122, 151, 42, 48],
        fisher_E: [5, 109, 109, 32, 40], fisher_N: [4, 75, 114, 30, 41],
        gatherer_E: [4, 70, 122, 30, 43], gatherer_N: [4, 66, 121, 31, 43],
        gatherer2_E: [6, 101, 138, 30, 44], gatherer2_N: [5, 122, 140, 62, 53],
        gatherer3_E: [4, 71, 165, 32, 45], gatherer3_N: [5, 102, 170, 42, 46],
        cookhouse_E: [6, 83, 120, 35, 47], cookhouse_N: [6, 98, 137, 36, 37],
        lumber_E: [5, 85, 114, 31, 45], lumber_N: [5, 86, 115, 33, 43],
        lumber2_E: [5, 77, 131, 29, 46], lumber2_N: [5, 93, 141, 37, 48],
        lumber3_E: [5, 104, 144, 31, 52], lumber3_N: [5, 88, 162, 43, 57],
        tannery_E: [5, 101, 120, 30, 44], tannery_N: [4, 95, 124, 25, 45],
        paver_E: [5, 57, 114, 32, 49], paver_N: [7, 77, 115, 45, 49],
        architect_E: [4, 73, 140, 24, 47], architect_N: [5, 113, 141, 36, 45],
        roadwright_E: [7, 115, 160, 31, 45], roadwright_N: [7, 117, 165, 47, 54],
        wizard_E: [4, 64, 155, 24, 34], wizard_N: [6, 50, 159, 23, 36],
        wolves_N: [4, 83, 111, 31, 36], wolves2_N: [5, 89, 122, 39, 41], wolves3_N: [5, 103, 144, 38, 43]
    },
    ct: { market_N: [1, 111, 116, 23, 32], market_E: [1, 75, 115, 19, 30], lumber_E: [1, 52, 109, 31, 41] },
    sb: { market_N: [9, 78, 111, 30, 37] },
    ft: { wizard_E: [11, 53, 202, 31, 43], wizard_N: [11, 57, 202, 31, 43] },
    cp: { wizard_N: [10, 54, 153, 35, 44], wolves_N: [10, 69, 108, 32, 35] }
};
const mirrored = (k) => k.endsWith('_E') ? [k, k.slice(0, -1) + 'W'] : [k];
const kit = {};
const part = async (name, w, h) => kit[name + '_' + w + '_' + h] ??= await scale(await packed(__dirname + '/parts/' + name + '.png'), w, h);
async function drawDoor(frame, props, st) {
    const [id, c, b, w, h] = props, x = c - Math.floor(w / 2), y = b - h;
    const jp = st === 'jp', future = st === 'ft' || st === 'cp';
    // Custom sill, bevel and contact shadow. Alpha stays inside the original footprint.
    let shadow = future ? '#161839' : '#311b1b', stone = jp ? '#b67c53' : '#cfad86', light = jp ? '#f9d39b' : '#ffe8bd';
    let p = await svg(w + 6, h + 6, '<path d="M3 ' + (h - 3) + 'h' + w + 'l2 7H1Z" fill="' + shadow + '"/><path fill="' + (future ? '#45849c' : stone) + '" d="M4 ' + h + 'h' + (w - 2) + 'l2 3H2Z"/><path stroke="' + (future ? '#8bffff' : light) + '" stroke-width="1.4" d="M3 ' + (h + 1) + 'h' + w + '"/><path stroke="' + shadow + '" d="M' + (3 + Math.floor(w * .63)) + ' ' + (h + 1) + 'v2"/>');
    paste(frame, p, x - 3, y - 1);
    const door = await part('doors' + id, w, h);
    paste(frame, door, x, y);
    if (id === 5) {
        // Restore alternating bars that become subpixel when a cedar screen is reduced.
        let slats = '';
        for (let i = 4; i < w - 3; i += 4)
            slats += '<path d="M' + i + ' 6v' + (h - 10) + '" stroke="#3a1a18" stroke-width="1.5"/><path d="M' + (i + 1) + ' 6v' + (h - 10) + '" stroke="#d98744" stroke-width=".9"/>';
        let m = Math.floor(w / 2);
        slats += '<path d="M3 5h' + (w - 6) + ' M3 ' + (h - 4) + 'h' + (w - 6) + ' M' + m + ' 6v' + (h - 10) + '" stroke="#451818" stroke-width="2"/><path stroke="#ffd98d" stroke-width="1.5" d="M' + (m - 2) + ' ' + Math.round(h * .56) + 'v5m4 -5v5"/>';
        paste(frame, await svg(w, h, slats), x, y);
    }
}
async function gable(im, kind) {
    // Align the new lower wall along the original diagonal bargeboards, retaining
    // the exact upper silhouette, tile colors, chimney and winter snow.
    const lodge = kind === 'hunter2_E';
    const q = await part(lodge ? 'gable0' : 'gable1', lodge ? 146 : 155, lodge ? 157 : 123);
    let out = tile(im.width, im.height);
    paste(out, q, lodge ? 1 : 2, 2);
    const path = lodge ? [[0, 108], [18, 103], [64, 59], [70, 63], [108, 94], [145, 103], [149, 105]] : [[0, 83], [19, 80], [80, 36], [142, 80], [159, 83]];
    for (let x = 0; x < im.width; x++) {
        let i = 1;
        while (path[i][0] < x)
            i++;
        let [a, y] = path[i - 1], [b, z] = path[i], lim = Math.round(y + (z - y) * (x - a) / (b - a));
        for (let j = 0; j <= lim; j++) {
            let idx = (j * im.width + x) * 4;
            out.data.writeUInt32LE(im.data.readUInt32LE(idx), idx);
        }
    }
    return out;
}
async function build(st) {
    let d = await hd(st);
    for (let [key, props] of Object.entries(details[st])) {
        for (let k of mirrored(key))
            for (let z of [warm, snow]) {
                let op = k !== key, frame = d.get(k, z);
                if (op)
                    frame = flip(frame);
                await drawDoor(frame, props, st);
                if (op)
                    frame = flip(frame);
                d.set(k, z, frame);
            }
    }
    if (st === 'sb')
        for (let k of ['hunter2_E', 'lumber3_E'])
            for (let z of [warm, snow]) {
                let frame = await gable(d.get(k, z), k);
                d.set(k, z, frame);
                d.set(k.slice(0, -1) + 'W', z, flip(frame));
            }
    if (['ft', 'ct'].includes(st))
        await require('./snow')(st, d);
    await output(d.p, d.sheet, 3);
}
module.exports = async () => { for (let st of Object.keys(details))
    await build(st); };
