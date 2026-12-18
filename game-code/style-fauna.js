// Shared frame layout, with extra walk poses for Future. CandyLand keeps its hand-painted main animals.
const layout = {
 "common": {
  "forestDoe": [0,0,288,148],
  "animal-deer-fallen": [290,0,116,96],
  "animal-wolf": [0,150,116,96],
  "animal-wolf-fallen": [118,150,116,96],
  "animal-deer": [236,150,120,90],
  "animal-buck-drink-0": [358,150,120,90],
  "animal-buck-drink-1": [0,248,120,90],
  "animal-buck-drink-2": [122,248,120,90],
  "fauna-hare": [244,248,58,77],
  "fauna-rabbit": [304,248,58,72],
  "fauna-kit": [364,248,58,63],
  "fauna-bluebird-up": [424,248,64,48],
  "fauna-bluebird-glide": [0,340,64,48],
  "fauna-goose-up": [66,340,64,48],
  "fauna-goose-glide": [132,340,64,48],
  "fauna-eagle-up": [198,340,64,48],
  "fauna-eagle-glide": [264,340,64,48],
  "fauna-swallow-up": [330,340,64,48],
  "fauna-swallow-glide": [396,340,64,48],
  "fauna-chickadee-up": [0,390,64,48],
  "fauna-chickadee-glide": [66,390,64,48],
  "pondTrout": [132,390,96,24],
  "ambButterflyYellowA": [230,390,18,18],
  "ambButterflyYellowB": [250,390,18,18],
  "ambButterflyWhiteA": [270,390,18,18],
  "ambButterflyWhiteB": [290,390,18,18],
  "ambFirefly": [310,390,18,18],
  "wolf": [0,150,116,96]
 },
 "candyland": {
  "forestDoe": [0,0,288,148],
  "fauna-hare": [290,0,58,77],
  "fauna-rabbit": [350,0,58,72],
  "fauna-kit": [410,0,58,63],
  "fauna-bluebird-up": [0,150,64,48],
  "fauna-bluebird-glide": [66,150,64,48],
  "fauna-goose-up": [132,150,64,48],
  "fauna-goose-glide": [198,150,64,48],
  "fauna-eagle-up": [264,150,64,48],
  "fauna-eagle-glide": [330,150,64,48],
  "fauna-swallow-up": [396,150,64,48],
  "fauna-swallow-glide": [0,200,64,48],
  "fauna-chickadee-up": [66,200,64,48],
  "fauna-chickadee-glide": [132,200,64,48],
  "pondTrout": [198,200,96,24],
  "ambButterflyYellowA": [296,200,18,18],
  "ambButterflyYellowB": [316,200,18,18],
  "ambButterflyWhiteA": [336,200,18,18],
  "ambButterflyWhiteB": [356,200,18,18],
  "ambFirefly": [376,200,18,18]
 },
 "future": {
  "forestDoe": [0,0,288,148],
  "animal-deer-fallen": [290,0,116,96],
  "animal-wolf": [0,150,116,96],
  "animal-wolf-fallen": [118,150,116,96],
  "animal-wolf-step-0": [236,150,116,96],
  "animal-wolf-step-1": [354,150,116,96],
  "animal-deer": [0,248,120,90],
  "animal-buck-drink-0": [122,248,120,90],
  "animal-buck-drink-1": [244,248,120,90],
  "animal-buck-drink-2": [366,248,120,90],
  "fauna-hare": [0,340,58,77],
  "fauna-rabbit": [60,340,58,72],
  "fauna-kit": [120,340,58,63],
  "fauna-bluebird-up": [180,340,64,48],
  "fauna-bluebird-glide": [246,340,64,48],
  "fauna-goose-up": [312,340,64,48],
  "fauna-goose-glide": [378,340,64,48],
  "fauna-eagle-up": [444,340,64,48],
  "fauna-eagle-glide": [0,419,64,48],
  "fauna-swallow-up": [66,419,64,48],
  "fauna-swallow-glide": [132,419,64,48],
  "fauna-chickadee-up": [198,419,64,48],
  "fauna-chickadee-glide": [264,419,64,48],
  "pondTrout": [330,419,96,24],
  "ambButterflyYellowA": [428,419,18,18],
  "ambButterflyYellowB": [448,419,18,18],
  "ambButterflyWhiteA": [468,419,18,18],
  "ambButterflyWhiteB": [488,419,18,18],
  "ambFirefly": [0,469,18,18],
  "wolf": [0,150,116,96]
 }
};

export async function loadStyleFauna(name) {
  const sheet = new Image();
  sheet.src = new URL("../hibit-art/wildlife/" + name + ".webp?v=fauna-1", import.meta.url);
  await sheet.decode();
  const slots = {};
  for (const [key, [x, y, w, h]] of Object.entries(layout[name] || layout.common)) {
    const cell = document.createElement("canvas");
    cell.width = w;
    cell.height = h;
    cell.getContext("2d").drawImage(sheet, x, y, w, h, 0, 0, w, h);
    slots[key] = cell;
  }
  return slots;
}
