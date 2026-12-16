const fs = require('fs'), path = require('path'), sharp = require('sharp'), { execFileSync } = require('child_process');
const read = p => JSON.parse(fs.readFileSync(p)), src = path.resolve(__dirname, '../..') + '/', ver = '3ed2d7f9f87a47dabbe7d3c4187ea606a6cccce7';
const original = f => execFileSync('git', ['-C', src, 'show', ver + ':' + f], { maxBuffer: 80e6 });
const packed = async (input) => { const { data, info } = await sharp(input).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { data, width: info.width, height: info.height }; };
const tile = (width, height) => ({ data: Buffer.alloc(width * height * 4), width, height });
function sub(im, x, y, width, height) { if (x < 0 || y < 0 || x + width > im.width || y + height > im.height)
    throw Error([x, y, width, height, im.width, im.height]); const t = tile(width, height); for (let i = 0; i < height; i++) {
    let s = ((y + i) * im.width + x) * 4;
    im.data.copy(t.data, i * width * 4, s, s + width * 4);
} return t; }
const pic = im => sharp(im.data, { raw: { width: im.width, height: im.height, channels: 4 } });
const flip = im => { let t = tile(im.width, im.height); for (let y = 0; y < t.height; y++)
    for (let x = 0; x < t.width; x++)
        t.data.writeUInt32LE(im.data.readUInt32LE((y * t.width + x) * 4), (y * t.width + t.width - 1 - x) * 4); return t; };
function paste(im, t, x, y, replace = false) { if (x < 0 || y < 0 || x + t.width > im.width || y + t.height > im.height)
    throw Error([x, y, t.width, t.height, im.width, im.height]); for (let j = 0; j < t.height; j++)
    for (let i = 0; i < t.width; i++) {
        let a = 4 * (j * t.width + i), b = 4 * ((j + y) * im.width + x + i);
        const alpha = t.data[a + 3];
        if (replace || alpha === 255) {
            im.data.writeUInt32LE(t.data.readUInt32LE(a), b);
            continue;
        }
        if (!alpha)
            continue;
        const r = alpha / 255, old = im.data[b + 3] / 255 * (1 - r);
        for (let k = 0; k < 3; k++)
            im.data[b + k] = Math.round((r * t.data[a + k] + old * im.data[b + k]) / (r + old));
        im.data[b + 3] = Math.round(255 * (r + old));
    } return im; }
const scale = async (im, w, h, pix = false) => packed(await pic(im).resize(w, h, { fit: 'fill', kernel: pix ? 'nearest' : 'lanczos3' }).png().toBuffer());
const svg = async (w, h, s) => packed(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="' + w + '" height="' + h + '" viewBox="0 0 ' + w + ' ' + h + '">' + s + '</svg>'));
function folder(st) { return 'hibit-art/buildings' + (st === 'base' ? '' : '-' + st); }
async function hd(st, current = false) {
    let f = folder(st), p = f + '/sprites.webp';
    let sheet = await packed(current ? src + p : original(p));
    let d = read(src + f + '/sprites.json');
    return { sheet, d, p, get: (k, z = 'shared') => sub(sheet, ...d.frames[z][k]), set: (k, z, t) => { const [x, y, w, h] = d.frames[z][k]; if (t.width !== w || t.height !== h)
            throw Error(k); paste(sheet, t, x, y, true); } };
}
async function output(name, t, effort = 4) {
    const next = await (name.endsWith('.png') ? pic(t).png() : pic(t).webp({ lossless: true, effort })).toBuffer();
    if (process.argv.includes('--write'))
        fs.writeFileSync(src + name, next);
    else if (!fs.readFileSync(src + name).equals(next))
        throw Error('Mismatch: ' + name);
    console.log(name);
}
module.exports = { read, src, original, packed, tile, sub, pic, flip, paste, scale, svg, hd, output };
